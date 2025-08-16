# 🎵 YouTube Playlist Manager

A comprehensive web application for managing and analyzing your YouTube playlists using OAuth 2.0 authentication and the YouTube Data API v3.

![Python](https://img.shields.io/badge/python-v3.7+-blue.svg)
![Flask](https://img.shields.io/badge/flask-v2.0+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## ✨ Features

### 🔐 Secure Authentication
- **OAuth 2.0 Integration**: Secure authentication with Google
- **Token Management**: Automatic token refresh and secure storage
- **Session Handling**: Persistent login across browser sessions

### 📊 Detailed Playlist Analytics
- **Comprehensive Metadata**: View titles, descriptions, creation dates, privacy settings
- **Rich Statistics**: Track video counts, unique channels, playlist insights
- **Visual Interface**: Modern, responsive design with thumbnails and icons
- **Interactive Elements**: Collapsible video lists for better organization

### 📁 Individual Playlist Export
- **JSON Export**: Export each playlist individually with complete metadata
- **Detailed Video Information**: Includes video titles, channels, publish dates, descriptions
- **Structured Data**: Well-formatted JSON for easy integration with other tools
- **Timestamped Downloads**: Automatic filename generation with timestamps

### 🎯 Advanced Features
- **Batch Processing**: Handle large playlists efficiently with pagination
- **Error Handling**: Robust error handling with detailed logging
- **Privacy Indicators**: Visual badges for public/private/unlisted playlists
- **Mobile Responsive**: Works seamlessly on desktop and mobile devices

## 🚀 Quick Start

### Prerequisites

1. **Python 3.7+** installed on your system
2. **Google Cloud Project** with YouTube Data API v3 enabled
3. **OAuth 2.0 Credentials** configured for web application

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/sarathavasarala/yt-playlist.git
   cd yt-playlist
   ```

2. **Create virtual environment**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up Google OAuth 2.0**
   - Go to [Google Cloud Console](https://console.cloud.google.com/apis/credentials)
   - Create a new project or select existing one
   - Enable **YouTube Data API v3**
   - Create **OAuth 2.0 Client ID** credentials
   - Set application type to **Web Application**
   - Add `http://localhost:8080/oauth2callback` to authorized redirect URIs
   - Download the client secret JSON file
   - Place it in the project directory (it will be named something like `client_secret_*.json`)

5. **Run the application**
   ```bash
   python youtube_web_app.py
   ```

6. **Access the application**
   - Open your browser and go to `http://localhost:8080`
   - Click "📋 View My Playlists"
   - Authorize the application when prompted
   - Enjoy managing your playlists!

## 📖 Usage Guide

### First Time Setup
1. **Authorization**: On first run, you'll be redirected to Google for authorization
2. **Grant Permissions**: Allow the app to read your YouTube data
3. **Automatic Redirect**: You'll be redirected back to view your playlists

### Managing Playlists
- **View All Playlists**: See comprehensive metadata and statistics
- **Expand Video Lists**: Click "Show Videos" to see all videos in a playlist
- **Export Individual Playlists**: Click "📁 Export JSON" for any playlist
- **Navigate**: Use the home and clear session buttons as needed

### Understanding the Interface
- **Privacy Badges**: Color-coded indicators for playlist privacy levels
- **Statistics Bar**: Quick overview of total playlists, videos, and channels
- **Thumbnail Display**: Visual representation of playlist content
- **Interactive Controls**: Expand/collapse video lists for better organization

## 🏗️ Project Structure

```
yt-playlist/
├── youtube_web_app.py          # Main Flask web application
├── youtube_playlist_manager.py # Desktop version (legacy)
├── requirements.txt            # Python dependencies
├── README.md                  # This file
├── .gitignore                 # Git ignore rules
├── logs/                      # Application logs (auto-generated)
└── .venv/                     # Virtual environment (local)
```

## 🔧 Configuration

### Required Files
- **Client Secret**: `client_secret_*.json` (from Google Cloud Console)
- **Token Storage**: `token.json` (auto-generated after first auth)

### Environment Variables
The application uses secure defaults but you can customize:
- `FLASK_ENV=development` for debug mode
- `FLASK_DEBUG=1` for detailed error messages

### Security Notes
- Client secret files are automatically excluded from git
- Token files are never committed to version control
- Session data is handled securely with Flask sessions
- All OAuth flows use HTTPS in production (HTTP allowed for localhost)

## 🛠️ API Reference

### Main Routes
- `GET /` - Home page with navigation
- `GET /playlists` - View all playlists with detailed metadata
- `GET /export/playlist/<playlist_id>` - Export individual playlist as JSON
- `GET /authorize` - Start OAuth 2.0 flow
- `GET /oauth2callback` - Handle OAuth callback
- `GET /clear` - Clear stored credentials

### Data Structures
The application exports rich JSON data including:
```json
{
  "id": "playlist_id",
  "title": "Playlist Name",
  "description": "Playlist description",
  "privacy_status": "public",
  "video_count": 25,
  "videos": [
    {
      "video_id": "video_id",
      "title": "Video Title",
      "channel_title": "Channel Name",
      "published_at": "2025-01-01T00:00:00Z"
    }
  ],
  "statistics": {
    "total_videos": 25,
    "unique_channels": 10,
    "earliest_video": "2020-01-01",
    "latest_video": "2025-01-01"
  }
}
```

## 🔍 Troubleshooting

### Common Issues

**"Client secret file not found"**
- Ensure you've downloaded the OAuth 2.0 client secret from Google Cloud Console
- Place the file in the same directory as the application
- The filename should match the pattern `client_secret_*.json`

**"redirect_uri_mismatch"**
- Check that `http://localhost:8080/oauth2callback` is added to authorized redirect URIs
- Ensure you're using the correct OAuth 2.0 client type (Web Application)

**"Authentication failed"**
- Verify YouTube Data API v3 is enabled in your Google Cloud project
- Check that your OAuth 2.0 credentials are configured correctly
- Try clearing your session and re-authorizing

**"Session cookie too large"**
- This is normal for large playlists and doesn't affect functionality
- The app automatically handles this by not storing large data in sessions

### Debug Mode
Run with debug logging for troubleshooting:
```bash
FLASK_DEBUG=1 python youtube_web_app.py
```

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. **Fork the repository**
2. **Create a feature branch** (`git checkout -b feature/amazing-feature`)
3. **Make your changes** with proper testing
4. **Commit your changes** (`git commit -m 'Add amazing feature'`)
5. **Push to the branch** (`git push origin feature/amazing-feature`)
6. **Open a Pull Request**

### Development Guidelines
- Follow PEP 8 style guidelines
- Add comprehensive logging for new features
- Include error handling for all API calls
- Update documentation for new functionality

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🔮 Future Enhancements

- [ ] **Playlist Editing Capabilities** (add/remove videos)
- [ ] **Cross-Platform Export** (Spotify, Apple Music)
- [ ] **Advanced Analytics** and insights
- [ ] **Collaborative Playlist Management**

