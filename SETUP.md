# 🔧 Setup Instructions for YouTube Playlist Manager

This guide will walk you through setting up the YouTube Playlist Manager from scratch.

## 📋 Prerequisites

- Python 3.7 or higher
- A Google account with access to YouTube
- Basic familiarity with command line/terminal

## 🚀 Step-by-Step Setup

### Step 1: Clone the Repository

```bash
git clone https://github.com/sarathavasarala/yt-playlist.git
cd yt-playlist
```

### Step 2: Set Up Python Environment

**Create and activate virtual environment:**
```bash
# Create virtual environment
python -m venv .venv

# Activate it (macOS/Linux)
source .venv/bin/activate

# Activate it (Windows)
.venv\Scripts\activate
```

**Install dependencies:**
```bash
pip install -r requirements.txt
```

### Step 3: Google Cloud Console Setup

#### 3.1 Create Google Cloud Project
1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Select a project" → "New Project"
3. Enter project name (e.g., "YouTube Playlist Manager")
4. Click "Create"

#### 3.2 Enable YouTube Data API
1. In your project, go to "APIs & Services" → "Library"
2. Search for "YouTube Data API v3"
3. Click on it and press "Enable"

#### 3.3 Configure OAuth Consent Screen
1. Go to "APIs & Services" → "OAuth consent screen"
2. Choose "External" user type
3. Fill in required fields:
   - **App name**: YouTube Playlist Manager
   - **User support email**: Your email
   - **Developer contact information**: Your email
4. Click "Save and Continue"
5. Skip "Scopes" (click "Save and Continue")
6. In "Test users", add your email address
7. Click "Save and Continue"

#### 3.4 Create OAuth 2.0 Credentials
1. Go to "APIs & Services" → "Credentials"
2. Click "Create Credentials" → "OAuth client ID"
3. Choose "Web application"
4. Set name: "YouTube Playlist Manager Web Client"
5. In "Authorized redirect URIs", add:
   ```
   http://localhost:8080/oauth2callback
   ```
6. Click "Create"
7. **Download the client secret JSON file**
8. Save it in your project directory (keep the original filename)

### Step 4: Configure the Application

**Place your client secret file:**
- The downloaded file should be in the project root directory
- It will have a name like `client_secret_123456789-abcdef.apps.googleusercontent.com.json`
- **Do NOT rename it** - the app will find it automatically

### Step 5: Run the Application

```bash
python youtube_web_app.py
```

**Expected output:**
```
🚀 Starting YouTube Playlist Manager Web App
📍 Open your browser and go to: http://localhost:8080
🔐 You'll be prompted to authorize access to your YouTube account
📋 After authorization, you'll see your playlists

⏹️  Press Ctrl+C to stop the server
```

### Step 6: First Time Authorization

1. **Open your browser** and go to `http://localhost:8080`
2. **Click "📋 View My Playlists"**
3. **You'll be redirected to Google** for authorization
4. **Sign in** with your Google account
5. **Review permissions** and click "Allow"
6. **You'll be redirected back** to see your playlists

## ✅ Verification

After setup, you should be able to:
- ✅ See all your YouTube playlists
- ✅ View detailed playlist information
- ✅ Export individual playlists as JSON
- ✅ Navigate the web interface smoothly

## 🔧 Troubleshooting

### Common Issues

**❌ "Client secret file not found"**
- Make sure the JSON file is in the project root directory
- Don't rename the file - keep the original name from Google

**❌ "redirect_uri_mismatch"**
- Ensure you added `http://localhost:8080/oauth2callback` to authorized redirect URIs
- Check for typos in the URL

**❌ "access_denied" error**
- Make sure you added your email to the "Test users" list in OAuth consent screen
- Try using the same Google account that you used to create the project

**❌ "API not enabled"**
- Go back to Google Cloud Console and ensure YouTube Data API v3 is enabled

**❌ Port already in use**
- Another application might be using port 8080
- Stop other applications or change the port in the code

### Debug Mode

For detailed error information, run:
```bash
FLASK_DEBUG=1 python youtube_web_app.py
```

### Log Files

Check the `logs/` directory for detailed application logs if you encounter issues.

## 🔒 Security Notes

- **Never commit** your `client_secret_*.json` file to version control
- **Never share** your client secret or token files
- The `.gitignore` file is configured to prevent accidental commits
- Your token is stored locally and never transmitted except to Google

## 🎯 Next Steps

Once everything is working:
1. Explore your playlists in the web interface
2. Try exporting a playlist to JSON
3. Check out the detailed playlist statistics
4. Consider contributing to the project!

## 📞 Need Help?

If you run into issues:
1. Check this troubleshooting section
2. Review the main [README.md](README.md)
3. Check the application logs in `logs/`
4. Open an issue on GitHub with details about your problem

---

**Happy playlist managing! 🎵**
