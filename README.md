# Sorted

Sorted is a Gmail productivity assistant built in the AGENT AMAR repository. It
classifies incoming mail, extracts actions and deadlines, and puts messages that
need attention into a focused Flutter inbox.

![Sorted attention dashboard](docs/figures/fig7a_attention_dashboard.png)

## How it works

1. Connect a Gmail account through Google OAuth. Sorted records a mailbox
   baseline, then reads new messages through the Gmail History API. An optional
   Pub/Sub watch triggers sync on arrival, with scheduled sync as a fallback.
2. The FastAPI backend runs triage, action, deadline, and priority agents. Rules
   and the optional local classifier handle common cases. Configured AI
   providers can assist when the agents need more evidence.
3. The backend saves results per account. Flutter shows the inbox, upcoming
   deadlines, reminders, and processing activity. Firebase Cloud Messaging can
   deliver alerts when push is configured.
4. Review a message, correct its category, schedule a reminder, or draft a reply
   from the app. Sending a reply is a separate user action.

## Jev integration

Jev is an optional shared decision model in Sorted's processing pipeline.
Sorted sends a batch of decision questions to the configured provider and
checks returned judgments against confidence thresholds before applying them.
See [Jev integration](docs/JEV.md) for configuration, decision types, fallback
behavior, and the benchmark references.

## Run locally

Use Python, Flutter, and an Android emulator or device for the mobile flow.

From the repository root, start the backend:

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
.\.venv\Scripts\python.exe -m uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Run the copy command on first setup. Development uses SQLite by default and
initializes the schema at startup. Check the API at
`http://127.0.0.1:8000/health`. Add your own OAuth credentials and configure the
redirect before signing in. For Google sign-in on a physical device, use an
HTTPS backend origin as described in the [OAuth testing guide](docs/OAUTH_TUNNEL_TESTING.md).

In a separate terminal from the repository root, run Flutter:

```powershell
cd frontend
flutter pub get
flutter run --dart-define=API_BASE_URL=https://your-backend.example.com
```

Replace the example URL with your backend origin. From `backend/`, run
`python -m pytest -q` with the project dependencies installed. From
`frontend/`, run `flutter test`.

## Documentation

| Topic | Guide |
| --- | --- |
| Backend setup and API | [Backend README](backend/README.md) · [API contract](docs/API_CONTRACT.md) |
| Flutter setup and cached state | [Frontend README](frontend/README.md) · [Local-first architecture](docs/LOCAL_FIRST.md) |
| Mail sync and notifications | [Gmail sync](docs/GMAIL_SYNC.md) · [Push notifications](docs/PUSH_NOTIFICATIONS.md) |
| AI decision modes | [Jev integration](docs/JEV.md) · [Mode comparison](docs/benchmarks/AI_MODE_COMPARISON_2026-09-23.md) |
| Deployment and data handling | [Deployment](docs/DEPLOYMENT.md) · [Security and encryption](docs/SECURITY.md) |

## License

Sorted's source code is available under the [MIT License](LICENSE).
