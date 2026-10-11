# Local-first (Phase 20)

The device, not the server, is the home of the email corpus. The server keeps
only what it needs to do the two jobs a phone cannot do for itself: sync Gmail
while the app is closed, and call an LLM with a key that must not ship inside
an APK.

---

## 1. Why the server cannot simply be deleted

Two constraints survive every version of this design:

**The LLM key.** `LLM_PROVIDER=gemini` means classification needs a secret.
Shipping it in the app binary means anyone can extract it, so the classify step
stays server-side.

**Category B.** `frontend/lib/services/local_schedule_service.dart` already
names the split this design extends:

> **Category A** — everything time-based the device already knows about.
> Firing never depends on an API call, a poll, a Gmail sync, or the app being
> open.
> **Category B** — an email the device has not learned about yet. That is
> backend Gmail monitoring + push.

For the user to be told about a deadline in mail that arrived while the app was
closed, *something* must sync Gmail on their behalf. Device background work
(Android `WorkManager`) is throttled by Doze and killed aggressively by Samsung,
which is the one failure a deadline app cannot absorb. So the server keeps
syncing — it just stops keeping the results.

---

## 2. Shape

```
 Gmail ──► worker: sync (last_history_id) ──► classify ──► pending_deliveries
                                                                  │
                                      content-free push ("N new") │
                                                                  ▼
                                               device: pull ──► SQLite corpus
                                                                  │
                                                      LocalScheduleService
                                                       (Category A alarms)
```

The server is a **relay with a retention window**, not an archive. It does not
need a server-side copy of the corpus to know what is new: Gmail's `history_id`
already gives it exactly the delta, and that checkpoint lives in
`gmail_sync_state`.

---

## 3. The cursor lives on the device

`pending_deliveries.id` is the cursor. The device sends the highest id it has
stored (`GET /api/v1/sync/deliveries?after=`) and receives what follows.

The server stores **no per-device state at all**. Multi-device is correct for
free: two devices are simply two different cursors.

Three properties make this safe:

| Property | Why it matters |
|---|---|
| Rows are returned **ascending** | A crash mid-page leaves the cursor on a contiguous prefix, so the next pull resumes without a gap |
| The cursor advances only past **stored** rows | A row is never skipped because the app died before writing it |
| The id is **never reused** | See below — this one is subtle |

### The id must never be reused

A reprocess *replaces* the queued payload (delete + insert) so a device never
receives a stale classification. That makes the primary key a correctness
concern, not just an identifier.

Plain `INTEGER PRIMARY KEY` in SQLite hands out `max(id) + 1`, so the row freed
by a re-queue is immediately reissued to its own replacement. A device that had
already pulled the old version would be sitting on a cursor *at or past* the new
row and would never see the correction.

Both the model and the migration therefore declare `sqlite_autoincrement=True`.
Postgres identity columns are already monotonic. This is covered by
`test_reprocessing_replaces_rather_than_duplicates`, which caught it.

---

## 4. Retention

Two independent sweeps, both run from the scheduler's reminder loop:

| Sweep | Default | What it removes |
|---|---|---|
| `delivery_service.prune` | 30 days | Outbox rows. An uninstalled device never pulls again, so age is the only bound that always holds |
| `retention_service.sweep` | **disabled** | Whole emails, cascading to actions, deadlines, runs and notifications |

`RETENTION_DAYS=0` (the default) means deletion is **opt-in** — upgrading can
never silently delete someone's mail. When enabled, the window must exceed the
outbox TTL; `sweep` raises `RetentionError` otherwise, and independently refuses
to delete any email that still has a delivery queued. Nothing swept is the only
copy: the device holds the archive and Gmail holds the mail.

---

## 5. Push carries no content

Already true before this work, and worth keeping true. `push_service._COPY`
sends fixed strings per notification type — "Important email", "Deadline
approaching" — and the FCM `data` block carries `email_id`, type and severity.
The subject, sender and snippet never leave the server in a push; the device
looks them up in its own store.

---

## 6. What the device stores

`sqflite`, not `drift`: this project has no codegen step, and the row payload is
`Email.toJson()` — the model's own serialisation — so there is no second schema
to drift out of sync. Scalar columns beside the payload exist only so SQL can
filter and sort; they are rederived on every write.

`shared_preferences` was right for `ScheduledEventStore` (a short list of
pending alarms, rewritten whole) and is wrong for the corpus, which grows
without bound.

The local store is wiped on logout and on Gmail disconnect — the corpus is
personal data and must not outlive the session on a shared device. The delivery
cursor lives in the same database, so it resets with it; a cursor that survived
a wipe would make the device skip everything it had just discarded.

---

## 7. Status

| Phase | State |
|---|---|
| 1 — device SQLite corpus, write-through, offline fallback | **Done** |
| 2 — delivery outbox, device cursor, drain on refresh | **Done** |
| 3 — server retention window | **Done** (opt-in, disabled by default) |
| 4 — content-free push | **Already true**; verified, not rewritten |

### Phase 3 is retention, not table-dropping

The original sketch said "drop the 7 content tables". That was not built, on
purpose. Those tables back roughly fifteen read endpoints, the deadline monitor,
the reminder cycle and the push pipeline; removing them is a rewrite of the
backend's read layer, not a migration, and it would have left the project
without a working demo.

Retention reaches the same goal — the server holds a recent working window
instead of every email forever — for a fraction of the risk, and it is
reversible. If the corpus should later leave the server entirely, the device is
now the thing that already has it, which is the hard part and is done.

### Not yet done

* The device still reads lists from `GET /emails` and falls back to the cache.
  Phase 2 built the delivery channel; flipping the *read* path to local-first is
  a further step.
* Mutations still require the network. Offline queueing needs conflict
  resolution against Gmail state.
* A device offline longer than the outbox TTL silently misses those rows. It
  recovers them on a full refresh — until retention is enabled, after which
  they are gone from the server.
