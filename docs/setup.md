# 🛠 Comprehensive Google Cloud Setup Guide

This guide covers everything you need to know to get your **Intelligent Google Drive MCP** connected to your Google account safely and securely.

---

## 🏗 Phase 1: Create Your Google Cloud Environment

### 1. Create a Dedicated Project
1.  Navigate to the [Google Cloud Console](https://console.cloud.google.com/).
2.  In the top toolbar, click the project dropdown and select **"New Project"**.
3.  **Project Name**: We recommend `Intelligent-Drive-Agent`.
4.  Click **Create** and wait for the notification that the project is ready.

### 2. Enable the Drive Engine
1.  In the left sidebar, go to **APIs & Services > Library**.
2.  Search for `Google Drive API`.
3.  Click the result and hit the blue **Enable** button.
4.  *(Optional but recommended)*: Enable the `Google Sheets API` if you plan to use advanced spreadsheet-forged skills later.

---

## 🔐 Phase 2: Define Permissions (OAuth)

### 3. Configure the Consent Screen
1.  Go to **APIs & Services > OAuth consent screen**.
2.  Select **User Type**:
    *   **External**: Use this if you are an individual user.
    *   **Internal**: Use this if you are part of a Google Workspace organization.
3.  Fill in the **App Information** (Name, Support Email).
4.  **Scopes**: This is critical. Click **Add or Remove Scopes** and search for:
    *   `https://www.googleapis.com/auth/drive`
    *   *Note: This scope allows the agent to move and organize files, which is required for the "Auto-Archive" and self-healing features.*

---

## 🔑 Phase 3: Generate Your Keys

### 4. Create the Client ID
1.  Go to **APIs & Services > Credentials**.
2.  Click **Create Credentials** at the top and select **OAuth client ID**.
3.  **Application Type**: Select **Desktop App**.
4.  **Name**: `MCP Desktop Client`.
5.  Click **Create**. You will see a confirmation popup.

### 5. Download & Install the Secret
1.  In the Credentials list, find your new client under "OAuth 2.0 Client IDs".
2.  Click the **Download (⬇️)** icon on the right side.
3.  **CRITICAL**: Save this file exactly as `credentials.json` and place it in the root of your installation directory.

---

## 🚀 Phase 4: Activation

### 6. The First Handshake
Run the server for the first time:
```bash
mcp-drive
```
1.  A browser window will open automatically.
2.  Log in with your Google account.
3.  You may see a "Google hasn't verified this app" warning (since you just created it). Click **Advanced > Go to [App Name] (unsafe)**.
4.  Confirm the permissions.
5.  **Result**: The server will generate a file called `token.json` in your directory. This file is your "Passport"—keep it safe and never share it.

---

## ❓ Troubleshooting & Security

### Why am I getting a 403 "Restricted" error?
- Ensure you added your email as a **Test User** in the OAuth Consent Screen (under the "Test users" section) if your app is in "Testing" mode.

### Secure Your Secrets
- `credentials.json` is your **app identity**.
- `token.json` is your **user identity**.
- Both are automatically ignored by our `.gitignore`. **NEVER** commit these to GitHub.

### How to Reset
If you want to switch Google accounts, simply delete `token.json` and run the server again.
