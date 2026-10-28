@echo off
setlocal

echo ===================================================
echo   AGENT AMAR - Deploy Firebase OAuth Landing Site
echo ===================================================
echo.

cd /d "%~dp0\.."

if not exist "firebase.json" (
  echo Error: firebase.json not found in project root.
  exit /b 1
)

echo Checking Firebase CLI...
call npx --yes firebase-tools --version >nul 2>&1
if errorlevel 1 (
  echo Error: Could not execute firebase-tools via npx.
  echo Please make sure Node.js and npm are installed.
  exit /b 1
)

echo.
echo Running Firebase deploy...
echo (If you are not logged in, run: npx firebase-tools login)
echo.

call npx --yes firebase-tools deploy --only hosting

if errorlevel 1 (
  echo.
  echo Deployment encountered an error.
  echo If you haven't linked a project yet, run:
  echo   npx firebase-tools use --add
  exit /b 1
)

echo.
echo ===================================================
echo   Firebase Hosting Deployed Successfully!
echo ===================================================
echo.
echo Next steps:
echo 1. Check your hosting URL (e.g., https://<project-id>.web.app)
echo 2. Add https://<project-id>.web.app/auth/callback to Google Cloud Console
echo    under 'Authorized redirect URIs'
echo 3. Update backend\.env with:
echo    FIREBASE_AUTH_DOMAIN=<project-id>.web.app
echo ===================================================

endlocal
