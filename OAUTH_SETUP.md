# OAuth 2.0 Setup Guide for Web Client

## Current Issue
Your OAuth client is configured as a "web" application, but the redirect URI `http://localhost:8080/oauth2callback` is not authorized.

## Fix: Add Redirect URI to Google Cloud Console

### Step 1: Go to Google Cloud Console
1. Visit [Google Cloud Console - Credentials](https://console.cloud.google.com/apis/credentials)
2. Make sure you're in the correct project (`gen-lang-client-0383185943`)

### Step 2: Edit Your OAuth 2.0 Client
1. Find your OAuth 2.0 Client ID (the one ending in `...da9dvp72.apps.googleusercontent.com`)
2. Click on it to edit

### Step 3: Add Authorized Redirect URI
1. In the "Authorized redirect URIs" section, click **"ADD URI"**
2. Add exactly: `http://localhost:8080/oauth2callback`
3. Click **"SAVE"**

### Step 4: Wait for Changes to Propagate
- Changes can take 5-10 minutes to take effect
- You might see a warning about using HTTP (localhost is allowed)

## Alternative: Create Desktop Application Client

If you prefer, you can create a new OAuth client:

1. In Google Cloud Console, click **"Create Credentials" > "OAuth client ID"**
2. Choose **"Desktop application"**
3. Name it something like "YouTube Playlist Desktop App"
4. Download the new client secret file
5. Replace your current client secret file with the new one
6. Update the filename in the Python script

## Which Script to Use

### Option 1: Web-based OAuth (Recommended)
- Use: `youtube_playlist_manager_web.py`
- Requires: Adding redirect URI to Google Cloud Console
- More reliable for web-configured clients

### Option 2: Desktop OAuth
- Use: `youtube_playlist_manager.py`
- Requires: Either fixing redirect URI or creating new desktop client
- Simpler but may have compatibility issues with web clients

## Test the Setup

After configuring the redirect URI, run:

```bash
python youtube_playlist_manager_web.py
```

The script will:
1. Start a local web server on port 8080
2. Open your browser for authorization
3. Handle the callback automatically
4. Display your playlists

## Security Notes

- The `http://localhost:8080/oauth2callback` URI is safe for development
- Never use HTTP redirect URIs for production (except localhost)
- Keep your client secret file secure
