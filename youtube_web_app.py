#!/usr/bin/env python3
"""
YouTube Playlist Manager - Web Application
OAuth 2.0 web application to authenticate and retrieve YouTube playlists.
"""

import os
import json
import logging
from datetime import datetime
from typing import Dict, Any, List

import flask
import google.oauth2.credentials
import google_auth_oauthlib.flow
import googleapiclient.discovery
from googleapiclient.errors import HttpError

# Configuration
CLIENT_SECRETS_FILE = "client_secret_321335715389-t5mg3ebpu1uermuvpaao18e7da9dvp72.apps.googleusercontent.com.json"
SCOPES = ['https://www.googleapis.com/auth/youtube.readonly']
API_SERVICE_NAME = 'youtube'
API_VERSION = 'v3'

app = flask.Flask(__name__)
app.secret_key = 'youtube-playlist-manager-secret-key-replace-in-production'

# Setup logging
def setup_logging() -> logging.Logger:
    """Configure logging with both file and console output."""
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Create logger
    logger = logging.getLogger("YouTubeWebApp")
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    
    # File handler for detailed logs
    log_filename = os.path.join(log_dir, f"youtube_web_app_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    
    app.logger.addHandler(file_handler)
    app.logger.setLevel(logging.INFO)
    
    logger.info(f"Logging initialized. Detailed logs will be saved to: {log_filename}")
    return logger

# Initialize logger
logger = setup_logging()

def verify_client_secret_file() -> bool:
    """Verify that the client secret file exists and is valid."""
    
    logger.info("Verifying client secret file...")
    
    if not os.path.exists(CLIENT_SECRETS_FILE):
        logger.error(f"Client secret file not found: {CLIENT_SECRETS_FILE}")
        return False
        
    try:
        with open(CLIENT_SECRETS_FILE, 'r') as f:
            client_data = json.load(f)
            
        # Check for web configuration
        if 'web' not in client_data:
            logger.error("Invalid client secret file format - missing 'web' section")
            return False
            
        client_config = client_data['web']
        required_fields = ['client_id', 'client_secret', 'auth_uri', 'token_uri']
        for field in required_fields:
            if field not in client_config:
                logger.error(f"Invalid client secret file format - missing '{field}' in web section")
                return False
                
        logger.info("Client secret file verified successfully (type: web)")
        logger.debug(f"Client ID: {client_config['client_id']}")
        return True
        
    except json.JSONDecodeError as e:
        logger.error(f"Client secret file is not valid JSON: {e}")
        return False
    except Exception as e:
        logger.error(f"Error reading client secret file: {e}")
        return False

def credentials_to_dict(credentials):
    """Convert credentials object to dictionary for session storage."""
    return {
        'token': credentials.token,
        'refresh_token': credentials.refresh_token,
        'token_uri': credentials.token_uri,
        'client_id': credentials.client_id,
        'client_secret': credentials.client_secret,
        'scopes': credentials.scopes
    }

def get_youtube_service(credentials):
    """Build YouTube API service object."""
    try:
        return googleapiclient.discovery.build(
            API_SERVICE_NAME, API_VERSION, credentials=credentials)
    except Exception as e:
        logger.error(f"Failed to build YouTube service: {e}")
        return None

def get_user_playlists(youtube_service) -> List[Dict[str, Any]]:
    """Retrieve all playlists for the authenticated user."""
    
    logger.info("Retrieving user playlists...")
    playlists = []
    next_page_token = None
    
    try:
        while True:
            request = youtube_service.playlists().list(
                part="snippet,contentDetails",
                mine=True,
                maxResults=50,
                pageToken=next_page_token
            )
            
            response = request.execute()
            
            if 'items' in response:
                page_playlists = response['items']
                playlists.extend(page_playlists)
                logger.debug(f"Retrieved {len(page_playlists)} playlists in this page")
            
            # Check if there are more pages
            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break
        
        logger.info(f"Successfully retrieved {len(playlists)} total playlists")
        return playlists
        
    except HttpError as e:
        logger.error(f"Failed to retrieve playlists with HTTP error: {e}")
        return []
    except Exception as e:
        logger.error(f"Failed to retrieve playlists with unexpected error: {e}")
        return []

def get_detailed_playlists(youtube_service) -> List[Dict[str, Any]]:
    """Retrieve detailed playlist information including videos."""
    
    logger.info("Retrieving detailed playlist information...")
    
    # First get all playlists
    playlists = get_user_playlists(youtube_service)
    
    detailed_playlists = []
    
    for playlist in playlists:
        playlist_id = playlist['id']
        
        # Get playlist videos
        videos = get_playlist_videos(youtube_service, playlist_id)
        
        # Extract detailed video information
        detailed_videos = []
        total_duration_seconds = 0
        
        for video in videos:
            video_snippet = video.get('snippet', {})
            video_id = video_snippet.get('resourceId', {}).get('videoId', '')
            
            video_info = {
                'video_id': video_id,
                'title': video_snippet.get('title', 'Unknown'),
                'description': video_snippet.get('description', ''),
                'channel_title': video_snippet.get('videoOwnerChannelTitle', video_snippet.get('channelTitle', 'Unknown')),
                'published_at': video_snippet.get('publishedAt', ''),
                'thumbnail_url': video_snippet.get('thumbnails', {}).get('medium', {}).get('url', ''),
                'position': video_snippet.get('position', 0)
            }
            
            detailed_videos.append(video_info)
        
        # Calculate playlist statistics
        snippet = playlist.get('snippet', {})
        content_details = playlist.get('contentDetails', {})
        
        detailed_playlist = {
            'id': playlist_id,
            'title': snippet.get('title', 'Unknown'),
            'description': snippet.get('description', ''),
            'channel_title': snippet.get('channelTitle', 'Unknown'),
            'published_at': snippet.get('publishedAt', ''),
            'privacy_status': snippet.get('privacyStatus', 'unknown'),
            'thumbnail_url': snippet.get('thumbnails', {}).get('medium', {}).get('url', ''),
            'video_count': content_details.get('itemCount', 0),
            'videos': detailed_videos,
            'tags': snippet.get('tags', []),
            'default_language': snippet.get('defaultLanguage', ''),
            'localized': snippet.get('localized', {}),
            'statistics': {
                'total_videos': len(detailed_videos),
                'unique_channels': len(set(v['channel_title'] for v in detailed_videos)),
                'earliest_video': min([v['published_at'] for v in detailed_videos if v['published_at']], default=''),
                'latest_video': max([v['published_at'] for v in detailed_videos if v['published_at']], default='')
            }
        }
        
        detailed_playlists.append(detailed_playlist)
        logger.info(f"Processed playlist '{detailed_playlist['title']}' with {len(detailed_videos)} videos")
    
    logger.info(f"Successfully processed {len(detailed_playlists)} playlists")
    return detailed_playlists
    """Retrieve all playlists for the authenticated user."""
    
    logger.info("Retrieving user playlists...")
    playlists = []
    next_page_token = None
    
    try:
        while True:
            request = youtube_service.playlists().list(
                part="snippet,contentDetails",
                mine=True,
                maxResults=50,
                pageToken=next_page_token
            )
            
            response = request.execute()
            
            if 'items' in response:
                page_playlists = response['items']
                playlists.extend(page_playlists)
                logger.debug(f"Retrieved {len(page_playlists)} playlists in this page")
            
            # Check if there are more pages
            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break
        
        logger.info(f"Successfully retrieved {len(playlists)} total playlists")
        return playlists
        
    except HttpError as e:
        logger.error(f"Failed to retrieve playlists with HTTP error: {e}")
        return []
    except Exception as e:
        logger.error(f"Failed to retrieve playlists with unexpected error: {e}")
        return []

def get_playlist_videos(youtube_service, playlist_id: str) -> List[Dict[str, Any]]:
    """Retrieve all videos from a specific playlist."""
    
    logger.info(f"Retrieving videos from playlist: {playlist_id}")
    videos = []
    next_page_token = None
    
    try:
        while True:
            request = youtube_service.playlistItems().list(
                part="snippet,contentDetails",
                playlistId=playlist_id,
                maxResults=50,
                pageToken=next_page_token
            )
            
            response = request.execute()
            
            if 'items' in response:
                page_videos = response['items']
                videos.extend(page_videos)
                logger.debug(f"Retrieved {len(page_videos)} videos in this page")
            
            # Check if there are more pages
            next_page_token = response.get('nextPageToken')
            if not next_page_token:
                break
        
        logger.info(f"Successfully retrieved {len(videos)} videos from playlist {playlist_id}")
        return videos
        
    except HttpError as e:
        logger.error(f"Failed to retrieve playlist videos with HTTP error: {e}")
        return []
    except Exception as e:
        logger.error(f"Failed to retrieve playlist videos with unexpected error: {e}")
        return []

def save_playlists_to_file(playlists: List[Dict[str, Any]], filename: str = "playlists.json") -> bool:
    """Save playlist data to a JSON file."""
    try:
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(playlists, f, indent=2, ensure_ascii=False)
        logger.info(f"Playlists saved to {filename}")
        return True
    except Exception as e:
        logger.error(f"Failed to save playlists to file: {e}")
        return False

# Web Routes

@app.route('/')
def index():
    """Main page showing available actions."""
    
    logger.info("Index page accessed")
    
    # Check if client secret file exists
    if not verify_client_secret_file():
        return flask.render_template_string("""
        <!DOCTYPE html>
        <html>
        <head>
            <title>YouTube Playlist Manager - Error</title>
            <style>
                body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
                .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
                .error { color: #d73027; background-color: #fee; padding: 15px; border-radius: 4px; border-left: 4px solid #d73027; }
                h1 { color: #333; }
                .instructions { background-color: #e8f4fd; padding: 15px; border-radius: 4px; border-left: 4px solid #1976d2; margin: 20px 0; }
            </style>
        </head>
        <body>
            <div class="container">
                <h1>YouTube Playlist Manager - Setup Error</h1>
                <div class="error">
                    <strong>Client Secret File Not Found</strong><br>
                    The OAuth 2.0 client secret file is missing or invalid.
                </div>
                <div class="instructions">
                    <h3>Setup Instructions:</h3>
                    <ol>
                        <li>Go to <a href="https://console.cloud.google.com/apis/credentials" target="_blank">Google Cloud Console - Credentials</a></li>
                        <li>Create or select your OAuth 2.0 Client ID</li>
                        <li>Make sure it's configured as a <strong>Web Application</strong></li>
                        <li>Add <code>http://localhost:8080/oauth2callback</code> to Authorized redirect URIs</li>
                        <li>Download the client secret JSON file</li>
                        <li>Place it in the same directory as this application</li>
                        <li>Rename it to: <code>{{ client_file }}</code></li>
                    </ol>
                </div>
                <p><a href="/">Refresh this page</a> after completing the setup.</p>
            </div>
        </body>
        </html>
        """, client_file=CLIENT_SECRETS_FILE)
    
    return flask.render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>YouTube Playlist Manager</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .container { max-width: 800px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); }
            .btn { display: inline-block; padding: 12px 24px; margin: 10px 5px; text-decoration: none; border-radius: 4px; font-weight: bold; text-align: center; }
            .btn-primary { background-color: #1976d2; color: white; }
            .btn-secondary { background-color: #666; color: white; }
            .btn-danger { background-color: #d73027; color: white; }
            .btn:hover { opacity: 0.9; }
            h1 { color: #333; text-align: center; }
            .status { padding: 15px; border-radius: 4px; margin: 20px 0; }
            .status.info { background-color: #e8f4fd; border-left: 4px solid #1976d2; }
            .actions { text-align: center; margin: 30px 0; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>🎵 YouTube Playlist Manager</h1>
            
            <div class="status info">
                <strong>Ready to authenticate!</strong><br>
                This application will help you view and manage your YouTube playlists using OAuth 2.0 authentication.
            </div>
            
            <div class="actions">
                <a href="/playlists" class="btn btn-primary">📋 View My Playlists</a>
                <a href="/authorize" class="btn btn-secondary">🔐 Test Authorization</a>
                {% if 'credentials' in session %}
                <a href="/clear" class="btn btn-danger">🗑️ Clear Session</a>
                {% endif %}
            </div>
            
            <h3>Features:</h3>
            <ul>
                <li>🔐 Secure OAuth 2.0 authentication with Google</li>
                <li>📋 View all your YouTube playlists</li>
                <li>🎵 See video counts and descriptions</li>
                <li>💾 Export playlist data to JSON</li>
                <li>📊 Comprehensive logging for debugging</li>
            </ul>
        </div>
    </body>
    </html>
    """)

@app.route('/playlists')
def playlists():
    """Display user's YouTube playlists with detailed information."""
    
    logger.info("Playlists page accessed")
    
    if 'credentials' not in flask.session:
        logger.info("No credentials found, redirecting to authorization")
        return flask.redirect(flask.url_for('authorize'))
    
    try:
        # Load credentials from session
        credentials = google.oauth2.credentials.Credentials(**flask.session['credentials'])
        
        # Build YouTube service
        youtube = get_youtube_service(credentials)
        if not youtube:
            return flask.render_template_string("""
            <h1>Error</h1>
            <p>Failed to build YouTube service. Please try authorizing again.</p>
            <a href="/authorize">Authorize</a>
            """)
        
        # Get detailed playlist information
        detailed_playlists = get_detailed_playlists(youtube)
        
        # Save credentials back to session (in case of refresh)
        flask.session['credentials'] = credentials_to_dict(credentials)
        
        # Don't store in session (too large for cookies)
        # Instead save to temporary file for potential export
        save_playlists_to_file(detailed_playlists, "detailed_playlists.json")
        
        # Render detailed playlists page
        return render_detailed_playlists_html(detailed_playlists)
        
    except Exception as e:
        logger.error(f"Error in playlists route: {e}")
        return flask.render_template_string("""
        <h1>Error</h1>
        <p>An error occurred: {{ error }}</p>
        <a href="/">Home</a>
        """, error=str(e))

@app.route('/export/playlist/<playlist_id>')
def export_playlist_json(playlist_id):
    """Export individual playlist data as JSON."""
    
    logger.info(f"JSON export requested for playlist: {playlist_id}")
    
    if 'credentials' not in flask.session:
        return flask.redirect(flask.url_for('authorize'))
    
    try:
        # Load credentials from session
        credentials = google.oauth2.credentials.Credentials(**flask.session['credentials'])
        
        # Build YouTube service
        youtube = get_youtube_service(credentials)
        if not youtube:
            return "Failed to build YouTube service"
        
        # Get detailed info for this specific playlist
        playlist_info = get_single_playlist_details(youtube, playlist_id)
        
        if not playlist_info:
            return "Playlist not found", 404
        
        # Create response with JSON data
        response = flask.make_response(json.dumps(playlist_info, indent=2, ensure_ascii=False))
        response.headers['Content-Type'] = 'application/json'
        
        # Safe filename (remove special characters)
        safe_title = "".join(c for c in playlist_info['title'] if c.isalnum() or c in (' ', '-', '_')).rstrip()
        filename = f"playlist_{safe_title}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
        response.headers['Content-Disposition'] = f'attachment; filename={filename}'
        
        logger.info(f"Exported playlist '{playlist_info['title']}' to JSON")
        return response
        
    except Exception as e:
        logger.error(f"Error exporting playlist {playlist_id}: {e}")
        return f"Export error: {str(e)}", 500

def get_single_playlist_details(youtube_service, playlist_id: str) -> Dict[str, Any]:
    """Get detailed information for a single playlist."""
    
    logger.info(f"Getting detailed info for playlist: {playlist_id}")
    
    try:
        # Get playlist metadata
        playlist_request = youtube_service.playlists().list(
            part="snippet,contentDetails",
            id=playlist_id
        )
        playlist_response = playlist_request.execute()
        
        if not playlist_response.get('items'):
            logger.warning(f"Playlist {playlist_id} not found")
            return None
        
        playlist = playlist_response['items'][0]
        
        # Get playlist videos
        videos = get_playlist_videos(youtube_service, playlist_id)
        
        # Extract detailed video information
        detailed_videos = []
        
        for video in videos:
            video_snippet = video.get('snippet', {})
            video_id = video_snippet.get('resourceId', {}).get('videoId', '')
            
            video_info = {
                'video_id': video_id,
                'title': video_snippet.get('title', 'Unknown'),
                'description': video_snippet.get('description', ''),
                'channel_title': video_snippet.get('videoOwnerChannelTitle', video_snippet.get('channelTitle', 'Unknown')),
                'published_at': video_snippet.get('publishedAt', ''),
                'thumbnail_url': video_snippet.get('thumbnails', {}).get('medium', {}).get('url', ''),
                'position': video_snippet.get('position', 0)
            }
            
            detailed_videos.append(video_info)
        
        # Calculate playlist statistics
        snippet = playlist.get('snippet', {})
        content_details = playlist.get('contentDetails', {})
        
        detailed_playlist = {
            'id': playlist_id,
            'title': snippet.get('title', 'Unknown'),
            'description': snippet.get('description', ''),
            'channel_title': snippet.get('channelTitle', 'Unknown'),
            'published_at': snippet.get('publishedAt', ''),
            'privacy_status': snippet.get('privacyStatus', 'unknown'),
            'thumbnail_url': snippet.get('thumbnails', {}).get('medium', {}).get('url', ''),
            'video_count': content_details.get('itemCount', 0),
            'videos': detailed_videos,
            'tags': snippet.get('tags', []),
            'default_language': snippet.get('defaultLanguage', ''),
            'localized': snippet.get('localized', {}),
            'export_timestamp': datetime.now().isoformat(),
            'statistics': {
                'total_videos': len(detailed_videos),
                'unique_channels': len(set(v['channel_title'] for v in detailed_videos)),
                'earliest_video': min([v['published_at'] for v in detailed_videos if v['published_at']], default=''),
                'latest_video': max([v['published_at'] for v in detailed_videos if v['published_at']], default='')
            }
        }
        
        logger.info(f"Successfully processed playlist '{detailed_playlist['title']}' with {len(detailed_videos)} videos")
        return detailed_playlist
        
    except Exception as e:
        logger.error(f"Error getting playlist details for {playlist_id}: {e}")
        return None

def render_detailed_playlists_html(playlists: List[Dict[str, Any]]) -> str:
    """Render detailed playlists as HTML."""
    
    total_playlists = len(playlists)
    total_videos = sum(p.get('statistics', {}).get('total_videos', 0) for p in playlists)
    total_channels = len(set(p.get('channel_title', '') for p in playlists))
    
    return flask.render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>My YouTube Playlists - Detailed View</title>
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, Arial, sans-serif; margin: 0; background-color: #f8f9fa; }
            .header { background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); color: white; padding: 30px 0; text-align: center; }
            .container { max-width: 1200px; margin: 0 auto; padding: 30px 20px; }
            .stats-bar { display: flex; justify-content: space-around; background: white; padding: 20px; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); margin-bottom: 30px; }
            .stat { text-align: center; }
            .stat-number { font-size: 28px; font-weight: bold; color: #667eea; }
            .stat-label { color: #666; font-size: 14px; margin-top: 5px; }
            .export-bar { text-align: center; margin: 20px 0; }
            .btn { display: inline-block; padding: 12px 24px; margin: 5px; text-decoration: none; border-radius: 8px; font-weight: 600; transition: all 0.3s; }
            .btn-primary { background: #667eea; color: white; }
            .btn-success { background: #51cf66; color: white; }
            .btn-secondary { background: #868e96; color: white; }
            .btn:hover { transform: translateY(-2px); box-shadow: 0 4px 12px rgba(0,0,0,0.2); }
            .playlist { background: white; margin: 20px 0; border-radius: 12px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); overflow: hidden; }
            .playlist-header { padding: 25px; border-bottom: 1px solid #eee; position: relative; }
            .playlist-title { font-size: 24px; font-weight: bold; color: #333; margin: 0 0 10px 0; }
            .playlist-meta { color: #666; font-size: 14px; margin: 5px 0; }
            .playlist-stats { display: flex; gap: 20px; margin: 15px 0; }
            .playlist-stat { background: #f8f9fa; padding: 8px 16px; border-radius: 20px; font-size: 12px; }
            .thumbnail { width: 80px; height: 60px; border-radius: 8px; object-fit: cover; position: absolute; top: 25px; right: 25px; }
            .videos-section { padding: 20px 25px; }
            .videos-header { display: flex; justify-content: space-between; align-items: center; margin-bottom: 15px; }
            .video-count { font-weight: bold; color: #667eea; }
            .header-controls { display: flex; align-items: center; gap: 10px; }
            .videos-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 15px; }
            .video-item { background: #f8f9fa; padding: 15px; border-radius: 8px; border-left: 4px solid #667eea; }
            .video-title { font-weight: 600; color: #333; margin-bottom: 8px; font-size: 14px; }
            .video-channel { color: #666; font-size: 12px; margin-bottom: 5px; }
            .video-date { color: #999; font-size: 11px; }
            .toggle-videos { cursor: pointer; color: #667eea; font-size: 14px; text-decoration: underline; }
            .videos-collapsed { display: none; }
            .description { background: #f8f9fa; padding: 15px; margin: 10px 0; border-radius: 6px; font-size: 14px; color: #555; }
            .privacy-badge { display: inline-block; padding: 4px 8px; border-radius: 12px; font-size: 11px; font-weight: bold; text-transform: uppercase; }
            .privacy-public { background: #d4edda; color: #155724; }
            .privacy-unlisted { background: #fff3cd; color: #856404; }
            .privacy-private { background: #f8d7da; color: #721c24; }
        </style>
        <script>
            function toggleVideos(playlistId) {
                const videosSection = document.getElementById('videos-' + playlistId);
                const toggleText = document.getElementById('toggle-' + playlistId);
                
                if (videosSection.classList.contains('videos-collapsed')) {
                    videosSection.classList.remove('videos-collapsed');
                    toggleText.textContent = 'Hide Videos';
                } else {
                    videosSection.classList.add('videos-collapsed');
                    toggleText.textContent = 'Show Videos';
                }
            }
        </script>
    </head>
    <body>
        <div class="header">
            <h1>🎵 YouTube Playlist Manager</h1>
            <p>Detailed view of your playlists and videos</p>
        </div>
        
        <div class="container">
            <div class="stats-bar">
                <div class="stat">
                    <div class="stat-number">{{ total_playlists }}</div>
                    <div class="stat-label">Total Playlists</div>
                </div>
                <div class="stat">
                    <div class="stat-number">{{ total_videos }}</div>
                    <div class="stat-label">Total Videos</div>
                </div>
                <div class="stat">
                    <div class="stat-number">{{ total_channels }}</div>
                    <div class="stat-label">Unique Channels</div>
                </div>
            </div>
            
            <div class="export-bar">
                <a href="/" class="btn btn-secondary">🏠 Home</a>
                <a href="/clear" class="btn btn-secondary">🗑️ Clear Session</a>
            </div>
            
            {% for playlist in playlists %}
            <div class="playlist">
                <div class="playlist-header">
                    {% if playlist.thumbnail_url %}
                    <img src="{{ playlist.thumbnail_url }}" alt="Thumbnail" class="thumbnail">
                    {% endif %}
                    
                    <div class="playlist-title">{{ playlist.title }}</div>
                    
                    <div class="playlist-meta">
                        <strong>Channel:</strong> {{ playlist.channel_title }}<br>
                        <strong>Created:</strong> {{ playlist.published_at[:10] if playlist.published_at else 'Unknown' }}<br>
                        <strong>Privacy:</strong> 
                        <span class="privacy-badge privacy-{{ playlist.privacy_status }}">{{ playlist.privacy_status.title() }}</span>
                    </div>
                    
                    <div class="playlist-stats">
                        <span class="playlist-stat">📹 {{ playlist.statistics.total_videos }} videos</span>
                        <span class="playlist-stat">👥 {{ playlist.statistics.unique_channels }} channels</span>
                        {% if playlist.tags %}
                        <span class="playlist-stat">🏷️ {{ playlist.tags|length }} tags</span>
                        {% endif %}
                    </div>
                    
                    {% if playlist.description %}
                    <div class="description">{{ playlist.description[:200] }}{% if playlist.description|length > 200 %}...{% endif %}</div>
                    {% endif %}
                </div>
                
                <div class="videos-section">
                    <div class="videos-header">
                        <span class="video-count">Videos ({{ playlist.statistics.total_videos }})</span>
                        <div class="header-controls">
                            <a href="/export/playlist/{{ playlist.id }}" class="btn btn-success" style="padding: 6px 12px; font-size: 12px;">📁 Export JSON</a>
                            <span class="toggle-videos" id="toggle-{{ playlist.id }}" onclick="toggleVideos('{{ playlist.id }}')">Show Videos</span>
                        </div>
                    </div>
                    
                    <div id="videos-{{ playlist.id }}" class="videos-collapsed">
                        <div class="videos-grid">
                            {% for video in playlist.videos[:20] %}
                            <div class="video-item">
                                <div class="video-title">{{ video.title }}</div>
                                <div class="video-channel">{{ video.channel_title }}</div>
                                <div class="video-date">{{ video.published_at[:10] if video.published_at else 'Unknown date' }}</div>
                            </div>
                            {% endfor %}
                            {% if playlist.videos|length > 20 %}
                            <div class="video-item" style="text-align: center; color: #666;">
                                ... and {{ playlist.videos|length - 20 }} more videos
                            </div>
                            {% endif %}
                        </div>
                    </div>
                </div>
            </div>
            {% endfor %}
        </div>
    </body>
    </html>
    """, 
    playlists=playlists, 
    total_playlists=total_playlists, 
    total_videos=total_videos, 
    total_channels=total_channels)

@app.route('/authorize')
def authorize():
    """Start OAuth 2.0 authorization flow."""
    
    logger.info("Authorization flow started")
    
    try:
        # Create flow instance
        flow = google_auth_oauthlib.flow.Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE, scopes=SCOPES)
        
        # Set redirect URI
        flow.redirect_uri = flask.url_for('oauth2callback', _external=True)
        
        authorization_url, state = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true')
        
        # Store state for verification
        flask.session['state'] = state
        
        logger.info("Redirecting to Google for authorization")
        return flask.redirect(authorization_url)
        
    except Exception as e:
        logger.error(f"Error in authorize route: {e}")
        return f"Authorization error: {str(e)}"

@app.route('/oauth2callback')
def oauth2callback():
    """Handle OAuth 2.0 authorization callback."""
    
    logger.info("OAuth 2.0 callback received")
    
    try:
        # Verify state
        state = flask.session['state']
        
        flow = google_auth_oauthlib.flow.Flow.from_client_secrets_file(
            CLIENT_SECRETS_FILE, scopes=SCOPES, state=state)
        flow.redirect_uri = flask.url_for('oauth2callback', _external=True)
        
        # Exchange authorization code for access token
        authorization_response = flask.request.url
        flow.fetch_token(authorization_response=authorization_response)
        
        # Store credentials in session
        credentials = flow.credentials
        flask.session['credentials'] = credentials_to_dict(credentials)
        
        logger.info("Authorization successful, credentials stored")
        return flask.redirect(flask.url_for('playlists'))
        
    except Exception as e:
        logger.error(f"Error in OAuth callback: {e}")
        return f"Callback error: {str(e)}"

@app.route('/clear')
def clear_credentials():
    """Clear stored credentials."""
    
    logger.info("Clearing stored credentials")
    
    if 'credentials' in flask.session:
        del flask.session['credentials']
    if 'state' in flask.session:
        del flask.session['state']
    
    return flask.render_template_string("""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Credentials Cleared</title>
        <style>
            body { font-family: Arial, sans-serif; margin: 40px; background-color: #f5f5f5; }
            .container { max-width: 600px; margin: 0 auto; background: white; padding: 30px; border-radius: 8px; box-shadow: 0 2px 10px rgba(0,0,0,0.1); text-align: center; }
            .btn { display: inline-block; padding: 12px 24px; margin: 10px; text-decoration: none; border-radius: 4px; background-color: #1976d2; color: white; }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>✅ Credentials Cleared</h1>
            <p>Your stored authentication credentials have been cleared from the session.</p>
            <a href="/" class="btn">🏠 Return Home</a>
        </div>
    </body>
    </html>
    """)

if __name__ == '__main__':
    logger.info("="*60)
    logger.info("YouTube Playlist Manager Web App Starting")
    logger.info("="*60)
    
    # Verify client secret file on startup
    if not verify_client_secret_file():
        logger.error("Client secret file verification failed")
        print("\n❌ Setup Error: Client secret file is missing or invalid")
        print("Please follow the setup instructions in the web interface")
        print("Starting server anyway to show setup instructions...")
    
    # Enable insecure transport for localhost development
    os.environ['OAUTHLIB_INSECURE_TRANSPORT'] = '1'
    
    print("\n🚀 Starting YouTube Playlist Manager Web App")
    print("📍 Open your browser and go to: http://localhost:8080")
    print("🔐 You'll be prompted to authorize access to your YouTube account")
    print("📋 After authorization, you'll see your playlists")
    print("\n⏹️  Press Ctrl+C to stop the server")
    
    # Run the Flask app
    app.run('localhost', 8080, debug=True)
