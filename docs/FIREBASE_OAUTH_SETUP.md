# Free-Hosted Firebase Domain Google OAuth Setup

This guide details how to resolve the mobile Google OAuth `localhost` redirect error using a **free-hosted, deployment-ready Firebase Hosting domain**.

---

## 1. Why the Mobile OAuth Flow Failed on Localhost

When Google OAuth runs on a physical Android phone or tablet:
1. AGENT AMAR opens Google consent in a secure system browser (Chrome Custom Tab).
2. The user signs in and grants permissions.
3. Google redirects the browser to the registered `redirect_uri`.
4. When `redirect_uri` is `http://localhost:8000/...`, the mobile phone tries to connect to `127.0.0.1` **on the phone itself**, where no backend exists.
5. Result: The browser displays `ERR_CONNECTION_REFUSED` and the authentication flow breaks.

---

## 2. The Solution: Free Firebase Hosting OAuth Relay

Firebase Hosting gives you a **free, permanent HTTPS domain** (`https://<project-id>.web.app` and `https://<project-id>.firebaseapp.com`) backed by Google CDN and managed SSL.

```
┌─────────────────┐       ┌────────────────────┐       ┌──────────────────┐
│  Mobile Browser │ ────▶ │  Firebase Hosting  │ ────▶ │ AGENT AMAR App   │
│  (Google Login) │       │   (*.web.app)      │       │ (Custom Scheme)  │
└─────────────────┘       └────────────────────┘       └──────────────────┘
                            Renders bounce page          agentamar://auth/
                            extracts code & state        callback?code=...
```

1. **Google redirects to Firebase**: `https://<project-id>.web.app/auth/callback?code=...&state=...`
2. **Firebase serves the bounce landing page**: Instantly loads anywhere in the world on any device (no tunnels, no port forwarding).
3. **Landing page invokes the deep link**: `agentamar://auth/callback?code=...&state=...`
4. **App receives code & state**: Calls backend `POST /api/v1/auth/session/exchange`.
5. **Backend completes exchange**: Talks to Google's token endpoint with `client_secret` and your Firebase `redirect_uri`, sets up the user, and mints an application session.

---

## 3. Step-by-Step Setup

### Step A: Create or Link Your Firebase Project
If you already have a Firebase project (for example, the project tied to OAuth Client ID `644192577480`), you can use its existing Project ID.

Otherwise, create a free project in under 1 minute:
1. Go to [Firebase Console](https://console.firebase.google.com/).
2. Click **Add project** (e.g. `agent-amar-auth`).
3. Select the free **Spark plan** (defaults to free).

### Step B: Log into Firebase CLI & Link Project
In your terminal / PowerShell:
```cmd
npx firebase-tools login
```
*A browser window opens to log in with your Google account.*

Then link your project:
```cmd
npx firebase-tools use --add
```
*Select your Firebase project and give it an alias (or select `default`).*

### Step C: Deploy the OAuth Landing Site
Run the included deployment script:
```cmd
scripts\deploy_firebase_hosting.cmd
```
*(or run `npx firebase-tools deploy --only hosting` directly).*

Upon completion, Firebase CLI prints your public hosting URL, for example:
`Hosting URL: https://agent-amar-auth.web.app`

### Step D: Register the Redirect URI in Google Cloud Console
1. Go to [Google Cloud Console → APIs & Services → Credentials](https://console.cloud.google.com/apis/credentials).
2. Select your **OAuth 2.0 Client ID** (Web application).
3. Under **Authorized redirect URIs**, click **+ ADD URI**.
4. Enter your exact Firebase callback URL:
   ```
   https://<your-project-id>.web.app/auth/callback
   ```
   *(Optional: Also add `https://<your-project-id>.firebaseapp.com/auth/callback`)*
5. Click **Save**.

### Step E: Configure Backend `.env`
Open `backend/.env` and set:
```env
# Point to your free Firebase Hosting domain
FIREBASE_AUTH_DOMAIN=https://<your-project-id>.web.app
```
*(You can provide either `https://<project-id>.web.app` or `<project-id>.web.app`).*

Leave `GOOGLE_REDIRECT_URI=` blank so it automatically derives:
`https://<your-project-id>.web.app/auth/callback`

### Step F: Restart FastAPI
Restart the FastAPI server so the `@lru_cache` settings reload:
```cmd
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

---

## 4. Testing End-to-End

1. Launch the Flutter app on your phone or tablet:
   ```cmd
   flutter run --dart-define=API_BASE_URL=http://<PC_LAN_IP>:8000
   ```
2. Tap **Continue with Google**.
3. Chrome Custom Tab opens the Google sign-in consent screen.
4. Select your Google account and grant consent.
5. Google redirects to `https://<your-project-id>.web.app/auth/callback`.
6. The branded AGENT AMAR landing page appears briefly with a spinner and automatically bounces back to AGENT AMAR.
7. AGENT AMAR receives the deep link, completes the session exchange, and opens the **Home Inbox**!

---

## 5. Security Architecture Notes

- **Zero Secret Leakage**: The Google Client Secret and Refresh Tokens never touch the browser, CDN, or client files. They remain exclusively on the FastAPI backend server.
- **CSRF Protection**: The OAuth `state` nonce is generated on `/auth/google/start` and validated on `/auth/session/exchange`. Requests with missing, expired, or mismatched `state` are rejected.
- **Single-Use Authorization Codes**: Google authorization codes are single-use by design and expire within minutes. Once exchanged by the backend, any replay attempt is rejected.
