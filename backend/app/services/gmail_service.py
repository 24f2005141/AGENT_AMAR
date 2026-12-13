"""Gmail message fetching + parsing support.

Two responsibilities, kept separate from everything else:

* **Parsing helpers** (module-level functions) — turn a raw Gmail API message
  resource (``users.messages.get`` with ``format=full``) into the raw pieces the
  :class:`~app.agents.intake_agent.MailIntakeAgent` needs.
* **:class:`GmailService`** — a thin authenticated client that lists unread
  message ids and fetches full messages. It returns **raw** Gmail payloads; it
  never normalizes them and never performs AI analysis.

Normalization stays entirely in the Mail Intake Agent.
"""

from __future__ import annotations

import base64
import binascii
from collections.abc import Iterator
from datetime import datetime, timezone
from email.message import EmailMessage
from email.utils import getaddresses, parsedate_to_datetime, parseaddr
from typing import TYPE_CHECKING, Any
from zoneinfo import ZoneInfo

from app.core.errors import (
    GmailApiError,
    GmailHistoryExpiredError,
    GmailNotConnectedError,
    MessageNotFoundError,
)
from app.services.gmail_auth_service import GMAIL_SEND_SCOPE

if TYPE_CHECKING:  # avoid importing google libs at module import time for tests
    from google.oauth2.credentials import Credentials

# ---------------------------------------------------------------------------
# Header helpers
# ---------------------------------------------------------------------------


def get_header(headers: list[dict[str, str]] | None, name: str) -> str | None:
    """Return the first header value matching ``name`` (case-insensitive).

    Gmail delivers headers as ``[{"name": "...", "value": "..."}, ...]``.
    Missing headers return ``None`` rather than raising.
    """
    if not headers:
        return None
    target = name.lower()
    for header in headers:
        if str(header.get("name", "")).lower() == target:
            value = header.get("value")
            return value if value is not None else None
    return None


def parse_address(raw: str | None) -> tuple[str | None, str | None]:
    """Split a header value like ``"Placement Cell <placement@x.edu>"``.

    Returns ``(display_name_or_None, email_or_None)``.
    """
    if not raw:
        return None, None
    name, addr = parseaddr(raw)
    name = name.strip() or None
    addr = addr.strip().lower() or None
    return name, addr


def parse_address_list(raw: str | None) -> list[str]:
    """Parse a ``To`` / ``Cc`` header into a list of bare email addresses."""
    if not raw:
        return []
    addresses: list[str] = []
    for _name, addr in getaddresses([raw]):
        addr = addr.strip().lower()
        if addr:
            addresses.append(addr)
    return addresses


# ---------------------------------------------------------------------------
# Date helpers
# ---------------------------------------------------------------------------


def internal_date_to_datetime(
    internal_date_ms: str | int | None,
    tz_name: str = "UTC",
) -> datetime | None:
    """Convert Gmail ``internalDate`` (epoch milliseconds, UTC) to a datetime.

    The result is timezone-aware and expressed in ``tz_name`` so the intake
    agent can render an ISO 8601 string with an explicit offset.
    """
    if internal_date_ms is None:
        return None
    try:
        seconds = int(internal_date_ms) / 1000.0
    except (TypeError, ValueError):
        return None
    dt_utc = datetime.fromtimestamp(seconds, tz=timezone.utc)
    try:
        return dt_utc.astimezone(ZoneInfo(tz_name))
    except Exception:  # unknown tz name -> keep UTC
        return dt_utc


def rfc2822_date_to_datetime(
    raw: str | None,
    tz_name: str = "UTC",
) -> datetime | None:
    """Parse an RFC 2822 ``Date`` header. Fallback when ``internalDate`` is absent."""
    if not raw:
        return None
    try:
        dt = parsedate_to_datetime(raw)
    except (TypeError, ValueError):
        return None
    if dt is None:
        return None
    if dt.tzinfo is None:  # some senders omit the offset
        dt = dt.replace(tzinfo=timezone.utc)
    try:
        return dt.astimezone(ZoneInfo(tz_name))
    except Exception:
        return dt


# ---------------------------------------------------------------------------
# MIME payload traversal
# ---------------------------------------------------------------------------


def iter_parts(payload: dict[str, Any] | None) -> Iterator[dict[str, Any]]:
    """Depth-first walk over a Gmail payload and every nested ``parts`` entry.

    Yields the payload itself and all descendants (multipart containers
    included), so callers can filter by ``mimeType``.
    """
    if not payload:
        return
    yield payload
    for part in payload.get("parts", []) or []:
        yield from iter_parts(part)


def decode_base64url(data: str | None) -> tuple[bytes, bool]:
    """Decode Gmail's URL-safe base64 body data.

    Returns ``(decoded_bytes, had_error)``. On failure returns ``(b"", True)``
    so the caller can set ``body_parse_error`` instead of crashing.
    """
    if not data:
        return b"", False
    padded = data + "=" * (-len(data) % 4)
    try:
        return base64.urlsafe_b64decode(padded.encode("ascii")), False
    except (binascii.Error, ValueError):
        return b"", True


def _part_charset(part: dict[str, Any]) -> str:
    """Best-effort charset from a part's Content-Type header; default utf-8."""
    ctype = get_header(part.get("headers"), "Content-Type") or ""
    for token in ctype.split(";"):
        token = token.strip()
        if token.lower().startswith("charset="):
            return token.split("=", 1)[1].strip().strip('"') or "utf-8"
    return "utf-8"


def _decode_part_text(part: dict[str, Any]) -> tuple[str | None, bool]:
    """Decode a single leaf part's body to text. Returns ``(text, had_error)``."""
    body = part.get("body") or {}
    raw_data = body.get("data")
    if raw_data is None:
        return None, False
    decoded, err = decode_base64url(raw_data)
    if err:
        return None, True
    charset = _part_charset(part)
    try:
        return decoded.decode(charset, errors="replace"), False
    except (LookupError, ValueError):
        return decoded.decode("utf-8", errors="replace"), False


def _is_attachment(part: dict[str, Any]) -> bool:
    disposition = (get_header(part.get("headers"), "Content-Disposition") or "").lower()
    if disposition.startswith("attachment"):
        return True
    body = part.get("body") or {}
    return bool(part.get("filename")) and bool(body.get("attachmentId"))


def extract_plain_text_body(payload: dict[str, Any] | None) -> tuple[str | None, bool]:
    """Return the first ``text/plain`` body found (skipping attachments).

    Returns ``(text_or_None, body_parse_error)``.
    """
    parse_error = False
    for part in iter_parts(payload):
        if part.get("mimeType") != "text/plain":
            continue
        if _is_attachment(part):
            continue
        text, err = _decode_part_text(part)
        parse_error = parse_error or err
        if text is not None:
            return text, parse_error
    return None, parse_error


def extract_html_body(payload: dict[str, Any] | None) -> tuple[str | None, bool]:
    """Return the first ``text/html`` body found (skipping attachments).

    Returns ``(html_or_None, body_parse_error)``.
    """
    parse_error = False
    for part in iter_parts(payload):
        if part.get("mimeType") != "text/html":
            continue
        if _is_attachment(part):
            continue
        text, err = _decode_part_text(part)
        parse_error = parse_error or err
        if text is not None:
            return text, parse_error
    return None, parse_error


def extract_attachments(payload: dict[str, Any] | None) -> list[dict[str, Any]]:
    """Collect attachment *metadata* (never contents).

    Each item: ``{filename, mime_type, size_bytes, attachment_id}``.
    """
    attachments: list[dict[str, Any]] = []
    for part in iter_parts(payload):
        if not _is_attachment(part):
            continue
        body = part.get("body") or {}
        attachments.append(
            {
                "filename": part.get("filename") or "unnamed",
                "mime_type": part.get("mimeType") or "application/octet-stream",
                "size_bytes": int(body.get("size") or 0),
                "attachment_id": body.get("attachmentId"),
            }
        )
    return attachments


def extract_labels(message: dict[str, Any] | None) -> list[str]:
    """Return ``labelIds`` from a Gmail message resource."""
    if not message:
        return []
    labels = message.get("labelIds") or []
    return [str(label) for label in labels]


# ---------------------------------------------------------------------------
# Authenticated Gmail client
# ---------------------------------------------------------------------------


class GmailFetchNotConfigured(GmailNotConnectedError):
    """Backwards-compatible alias (Slice 1 name) for "no credentials".

    Subclasses :class:`~app.core.errors.GmailNotConnectedError` so new code can
    catch the base class and old tests can still catch this exact name.
    """

    http_status = 401
    public_message = "Gmail is not connected. Visit /api/v1/auth/google/login first."


_UNREAD_QUERY_LABEL = "UNREAD"
_MAX_RESULTS_CAP = 100

# Gmail's own system label for spam — the single source of truth. We never
# attempt to detect spam ourselves; we only ever check for this label's
# presence in Gmail-supplied metadata (`labelIds`), as early as possible in
# every ingestion path.
SPAM_LABEL = "SPAM"


def is_spam_message(raw_or_labels: dict[str, Any] | list[str] | None) -> bool:
    """True if a raw Gmail message resource (or a bare ``labelIds`` list)
    carries the Gmail ``SPAM`` system label.

    Accepts either a full raw message resource (reads its ``labelIds``) or an
    already-extracted label list (e.g. from a Gmail History API event), so
    every call site can use whichever it already has on hand.
    """
    if raw_or_labels is None:
        return False
    if isinstance(raw_or_labels, dict):
        labels = raw_or_labels.get("labelIds") or []
    else:
        labels = raw_or_labels
    return SPAM_LABEL in labels


class GmailService:
    """Thin authenticated Gmail client.

    Pass either an authorized ``Credentials`` object (production) or a
    pre-built ``service`` resource (tests / dependency injection). With
    neither, any API call raises :class:`GmailFetchNotConfigured`.
    """

    def __init__(
        self,
        credentials: "Credentials | None" = None,
        *,
        service: Any = None,
        user_id: str = "me",
    ) -> None:
        self._credentials = credentials
        self._service = service
        self.user_id = user_id

    # -- client construction --------------------------------------------

    @property
    def service(self) -> Any:
        """The googleapiclient Gmail resource, built lazily from credentials."""
        if self._service is not None:
            return self._service
        if self._credentials is None:
            raise GmailFetchNotConfigured()
        from googleapiclient.discovery import build

        self._service = build(
            "gmail", "v1", credentials=self._credentials, cache_discovery=False
        )
        return self._service

    # -- public API ------------------------------------------------------

    def list_unread_message_ids(self, max_results: int = 25) -> list[str]:
        """Return ids of unread messages, newest first.

        ``max_results`` is clamped to ``[1, 100]``. An empty inbox (no unread
        messages) returns ``[]`` — not an error.
        """
        limit = max(1, min(int(max_results or 1), _MAX_RESULTS_CAP))
        try:
            response = (
                self.service.users()
                .messages()
                .list(
                    userId=self.user_id,
                    labelIds=[_UNREAD_QUERY_LABEL],
                    maxResults=limit,
                )
                .execute()
            )
        except GmailNotConnectedError:
            raise
        except Exception as exc:  # HttpError and friends
            raise _translate_api_error(exc) from exc

        messages = response.get("messages") or []
        return [m["id"] for m in messages if m.get("id")]

    def get_message(self, message_id: str) -> dict[str, Any]:
        """Fetch one full raw Gmail message resource (``format=full``).

        The payload is returned **unmodified**. Normalization is the Mail
        Intake Agent's job.
        """
        if not message_id:
            raise MessageNotFoundError("No message id provided.")
        try:
            return (
                self.service.users()
                .messages()
                .get(userId=self.user_id, id=message_id, format="full")
                .execute()
            )
        except GmailNotConnectedError:
            raise
        except Exception as exc:
            raise _translate_api_error(exc, message_id=message_id) from exc

    def send_reply(
        self,
        *,
        raw_message: bytes,
        thread_id: str | None = None,
    ) -> dict[str, Any]:
        """Send a pre-built RFC 5322 message via ``users.messages.send``.

        ``From`` is set by Gmail to the authenticated account — the caller
        cannot spoof it. ``thread_id`` (the RAW Gmail thread id) keeps the reply
        inside the original conversation.

        Raises :class:`GmailNotConnectedError` when the stored credentials do not
        carry the ``gmail.send`` scope (a user connected before the reply feature
        existed must reconnect once).
        """
        creds_scopes = set(getattr(self._credentials, "scopes", None) or [])
        if self._credentials is not None and creds_scopes and GMAIL_SEND_SCOPE not in creds_scopes:
            raise GmailNotConnectedError(
                "Sending a reply needs additional Google permission. "
                "Please reconnect your Gmail account."
            )
        body: dict[str, Any] = {
            "raw": base64.urlsafe_b64encode(raw_message).decode("ascii")
        }
        if thread_id:
            body["threadId"] = thread_id
        try:
            return (
                self.service.users()
                .messages()
                .send(userId=self.user_id, body=body)
                .execute()
            )
        except GmailNotConnectedError:
            raise
        except Exception as exc:
            raise _translate_api_error(exc) from exc

    def get_profile(self) -> tuple[str | None, str | None]:
        """Return ``(history_id, email_address)`` from one ``users.getProfile`` call."""
        try:
            profile = self.service.users().getProfile(userId=self.user_id).execute()
        except GmailNotConnectedError:
            raise
        except Exception as exc:
            raise _translate_api_error(exc) from exc
        hid = profile.get("historyId")
        return (str(hid) if hid is not None else None), profile.get("emailAddress")

    def get_profile_email(self) -> str | None:
        """Return the connected account's email address, or ``None``."""
        try:
            _, email = self.get_profile()
            return email
        except Exception:
            return None

    # -- incremental sync (Phase 12) -----------------------------------

    def get_history_id(self) -> str | None:
        """Current mailbox ``historyId`` (from ``users.getProfile``).

        This is the sync baseline: process nothing before it, everything after.
        """
        history_id, _ = self.get_profile()
        return history_id

    def watch(
        self,
        topic_name: str,
        *,
        label_ids: list[str] | None = None,
        label_filter_behavior: str = "include",
    ) -> dict[str, Any]:
        """Register Gmail Pub/Sub push notifications via ``users.watch``.

        Returns ``{"historyId": str | None, "expiration": datetime | None}``.
        Gmail automatically pushes a Pub/Sub notification whenever a mailbox
        change occurs (typically within seconds of arrival). Watches expire
        after ~7 days and must be renewed periodically.
        """
        body: dict[str, Any] = {"topicName": topic_name}
        if label_ids:
            body["labelIds"] = list(label_ids)
            body["labelFilterBehavior"] = label_filter_behavior
        try:
            response = (
                self.service.users()
                .watch(userId=self.user_id, body=body)
                .execute()
            )
        except GmailNotConnectedError:
            raise
        except Exception as exc:
            raise _translate_api_error(exc) from exc

        hid = response.get("historyId")
        expiration = internal_date_to_datetime(response.get("expiration"), "UTC")
        return {
            "historyId": str(hid) if hid is not None else None,
            "expiration": expiration,
        }

    def stop_watch(self) -> None:
        """Stop Gmail Pub/Sub push notifications via ``users.stop``."""
        try:
            self.service.users().stop(userId=self.user_id).execute()
        except GmailNotConnectedError:
            raise
        except Exception as exc:
            raise _translate_api_error(exc) from exc

    def list_added_message_ids_since(
        self,
        start_history_id: str,
        *,
        label_id: str | None = _UNREAD_QUERY_LABEL,
        max_messages: int = 50,
        max_pages: int = 20,
    ) -> tuple[list[str], str | None]:
        """Message ids **added** since ``start_history_id`` + the latest historyId.

        Uses ``users.history.list`` with ``historyTypes=['messageAdded']``. When
        ``label_id`` is set, only messages still carrying that label are kept
        (default: ``UNREAD`` — newly arrived unread mail).

        Raises :class:`GmailHistoryExpiredError` when ``start_history_id`` is too
        old for Gmail to serve (HTTP 404) — the caller re-baselines.
        Newest-first is NOT guaranteed; ids are de-duplicated and capped at
        ``max_messages``.

        The returned historyId is a **safe resume point**: on a normal run it is
        the mailbox's current historyId; when the ``max_messages`` cap is hit
        mid-stream it is the id of the last history *record* fully consumed, so
        the next sync picks up the remaining new mail instead of skipping it. The
        pipeline is idempotent on ``email_id``, so the small overlap this can
        cause never duplicates or resets an email.
        """
        start = str(start_history_id)
        latest = start
        seen: set[str] = set()
        ids: list[str] = []
        page_token: str | None = None

        for _ in range(max(1, max_pages)):
            params: dict[str, Any] = {
                "userId": self.user_id,
                "startHistoryId": start,
                "historyTypes": ["messageAdded"],
            }
            if label_id:
                params["labelId"] = label_id
            if page_token:
                params["pageToken"] = page_token
            try:
                response = self.service.users().history().list(**params).execute()
            except GmailNotConnectedError:
                raise
            except Exception as exc:
                if _error_status(exc) == 404:
                    raise GmailHistoryExpiredError() from exc
                raise _translate_api_error(exc) from exc

            mailbox_history_id = (
                str(response["historyId"]) if response.get("historyId") is not None else latest
            )

            for record in response.get("history") or []:
                record_id = str(record.get("id") or latest)
                for added in record.get("messagesAdded") or []:
                    msg = added.get("message") or {}
                    mid = msg.get("id")
                    if not mid or mid in seen:
                        continue
                    labels = msg.get("labelIds") or []
                    if label_id and label_id not in labels:
                        continue
                    # Exclude Gmail-flagged spam as early as possible — straight
                    # from the history event's own label metadata, no fetch.
                    if is_spam_message(labels):
                        continue
                    seen.add(mid)
                    ids.append(mid)
                    if len(ids) >= max_messages:
                        # resume from this record next time — do NOT jump to the
                        # mailbox head or the rest of the batch is lost.
                        return ids, record_id
                # this whole record is consumed — safe to advance past it
                latest = record_id

            latest = mailbox_history_id
            page_token = response.get("nextPageToken")
            if not page_token:
                break

        return ids, latest

    def list_spam_label_changes_since(
        self,
        start_history_id: str,
        *,
        max_results: int = 500,
        max_pages: int = 20,
    ) -> tuple[set[str], set[str]]:
        """Message ids that gained / lost the ``SPAM`` label since ``start_history_id``.

        Uses ``users.history.list`` with ``historyTypes=['labelAdded',
        'labelRemoved']`` — the same call shape as
        :meth:`list_added_message_ids_since`, just requesting label-change
        records instead of new-message records, so an already-ingested email
        that the user (or Gmail) later marks as spam is still detected even
        though no new ``messageAdded`` event is emitted for it.

        Returns ``(newly_spammed_ids, unspammed_ids)``. A message appearing in
        both (flapped back and forth within the window) is resolved to its
        *last* observed state. Never raises :class:`GmailHistoryExpiredError`
        silently — same as the sibling method, the caller re-baselines.
        """
        start = str(start_history_id)
        newly_spammed: dict[str, int] = {}
        unspammed: dict[str, int] = {}
        order = 0
        page_token: str | None = None

        for _ in range(max(1, max_pages)):
            params: dict[str, Any] = {
                "userId": self.user_id,
                "startHistoryId": start,
                "historyTypes": ["labelAdded", "labelRemoved"],
            }
            if page_token:
                params["pageToken"] = page_token
            try:
                response = self.service.users().history().list(**params).execute()
            except GmailNotConnectedError:
                raise
            except Exception as exc:
                if _error_status(exc) == 404:
                    raise GmailHistoryExpiredError() from exc
                raise _translate_api_error(exc) from exc

            for record in response.get("history") or []:
                for added in record.get("labelsAdded") or []:
                    mid = (added.get("message") or {}).get("id")
                    if mid and SPAM_LABEL in (added.get("labelIds") or []):
                        order += 1
                        newly_spammed[mid] = order
                for removed in record.get("labelsRemoved") or []:
                    mid = (removed.get("message") or {}).get("id")
                    if mid and SPAM_LABEL in (removed.get("labelIds") or []):
                        order += 1
                        unspammed[mid] = order

            page_token = response.get("nextPageToken")
            if not page_token:
                break

        # resolve flapping by last-observed-order; cap the result size
        spammed_ids = {m for m, o in newly_spammed.items()
                       if o > unspammed.get(m, -1)}
        unspammed_ids = {m for m, o in unspammed.items()
                         if o > newly_spammed.get(m, -1)}
        return set(list(spammed_ids)[:max_results]), set(list(unspammed_ids)[:max_results])


# ---------------------------------------------------------------------------
# Reply MIME construction (threading-aware)
# ---------------------------------------------------------------------------


def _re_subject(subject: str | None) -> str:
    """``"Re: ..."`` without stacking a second ``Re:``."""
    base = (subject or "").strip()
    if not base:
        return "Re:"
    return base if base[:3].lower() == "re:" else f"Re: {base}"


def build_reply_mime(
    *,
    to_addresses: list[str],
    body_text: str,
    subject: str | None,
    in_reply_to: str | None = None,
    references: str | None = None,
    cc_addresses: list[str] | None = None,
) -> bytes:
    """Build an RFC 5322 reply as bytes, ready for ``users.messages.send``.

    ``From`` is deliberately NOT set — Gmail fills it with the authenticated
    account. ``In-Reply-To`` / ``References`` are the standard threading headers;
    combined with ``threadId`` on the send call they place the reply in the
    original conversation.
    """
    msg = EmailMessage()
    if to_addresses:
        msg["To"] = ", ".join(to_addresses)
    if cc_addresses:
        msg["Cc"] = ", ".join(cc_addresses)
    msg["Subject"] = _re_subject(subject)
    if in_reply_to:
        msg["In-Reply-To"] = in_reply_to
        # References = the parent's References chain + the parent Message-ID.
        chain = " ".join(part for part in [(references or "").strip(), in_reply_to.strip()] if part)
        if chain:
            msg["References"] = chain
    msg.set_content(body_text)
    return msg.as_bytes()


def _error_status(exc: Exception) -> int | None:
    """Best-effort HTTP status from a googleapiclient / httplib2 error."""
    status = getattr(getattr(exc, "resp", None), "status", None)
    if status is None:
        status = getattr(exc, "status_code", None)
    try:
        return int(status) if status is not None else None
    except (TypeError, ValueError):
        return None


def _translate_api_error(exc: Exception, *, message_id: str | None = None) -> Exception:
    """Map a googleapiclient error onto our typed errors (no payload leakage)."""
    status = _error_status(exc)
    if status in (401, 403):
        return GmailNotConnectedError("Gmail rejected the stored credentials.")
    if status == 404:
        return MessageNotFoundError(
            f"Message {message_id!r} not found." if message_id else "Message not found."
        )
    return GmailApiError(
        f"Gmail API error (HTTP {status})." if status else "Gmail API request failed."
    )
