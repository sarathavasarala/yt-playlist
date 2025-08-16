#!/usr/bin/env python3
"""
YouTube Playlist Manager - Web OAuth Version
This version uses a simple web server for OAuth flow, compatible with web client configuration.
"""

import os
import sys
import json
import logging
import webbrowser
from datetime import datetime
from typing import Optional, List, Dict, Any
from urllib.parse import urlparse, parse_qs
from http.server import HTTPServer, BaseHTTPRequestHandler
import threading
import time

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from googleapiclient.errors import HttpError


# Configuration
SCOPES = ["https://www.googleapis.com/auth/youtube.readonly"]
CLIENT_SECRET_FILE = "client_secret_321335715389-t5mg3ebpu1uermuvpaao18e7da9dvp72.apps.googleusercontent.com.json"
TOKEN_FILE = "token.json"
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"
REDIRECT_URI = "http://localhost:8080/oauth2callback"
LOCAL_HOST = "localhost"
LOCAL_PORT = 8080

# Global variables for OAuth flow
auth_code = None
auth_error = None


class OAuthCallbackHandler(BaseHTTPRequestHandler):
    """HTTP request handler for OAuth callback."""
    
    def do_GET(self):
        global auth_code, auth_error
        
        if self.path.startswith('/oauth2callback'):
            # Parse the authorization response
            parsed_url = urlparse(self.path)
            query_params = parse_qs(parsed_url.query)
            
            if 'code' in query_params:
                auth_code = query_params['code'][0]
                self.send_response(200)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(b'''
                    <html><body>
                    <h1>Authorization Successful!</h1>
                    <p>You have successfully authorized the YouTube Playlist Manager.</p>
                    <p>You may now close this window and return to the application.</p>
                    </body></html>
                ''')
            elif 'error' in query_params:
                auth_error = query_params['error'][0]
                self.send_response(400)
                self.send_header('Content-type', 'text/html')
                self.end_headers()
                self.wfile.write(f'''
                    <html><body>
                    <h1>Authorization Failed</h1>
                    <p>Error: {auth_error}</p>
                    <p>Please try again or contact support.</p>
                    </body></html>
                '''.encode())
        else:
            self.send_response(404)
            self.end_headers()
    
    def log_message(self, format, *args):
        """Override to suppress default logging."""
        pass


def setup_logging() -> logging.Logger:
    """Configure logging with both file and console output."""
    
    # Create logs directory if it doesn't exist
    log_dir = "logs"
    if not os.path.exists(log_dir):
        os.makedirs(log_dir)
    
    # Create logger
    logger = logging.getLogger("YouTubePlaylistManager")
    logger.setLevel(logging.DEBUG)
    
    # Remove existing handlers to avoid duplicates
    logger.handlers.clear()
    
    # Create formatters
    detailed_formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(funcName)s:%(lineno)d - %(message)s'
    )
    simple_formatter = logging.Formatter(
        '%(levelname)s: %(message)s'
    )
    
    # File handler for detailed logs
    log_filename = os.path.join(log_dir, f"youtube_manager_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log")
    file_handler = logging.FileHandler(log_filename)
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(detailed_formatter)
    
    # Console handler for user feedback
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(logging.INFO)
    console_handler.setFormatter(simple_formatter)
    
    # Add handlers to logger
    logger.addHandler(file_handler)
    logger.addHandler(console_handler)
    
    logger.info(f"Logging initialized. Detailed logs will be saved to: {log_filename}")
    return logger


class YouTubePlaylistManagerWeb:
    """Manages YouTube playlist operations with web-based OAuth 2.0 authentication."""
    
    def __init__(self, logger: logging.Logger):
        self.logger = logger
        self.youtube_service = None
        self.credentials = None
        
    def verify_client_secret_file(self) -> bool:
        """Verify that the client secret file exists and is valid JSON."""
        
        self.logger.info("Verifying client secret file...")
        
        if not os.path.exists(CLIENT_SECRET_FILE):
            self.logger.error(f"Client secret file not found: {CLIENT_SECRET_FILE}")
            self.logger.error("Please ensure you have downloaded the OAuth 2.0 client secret file from Google Cloud Console")
            return False
            
        try:
            with open(CLIENT_SECRET_FILE, 'r') as f:
                client_data = json.load(f)
                
            # Check for either 'installed' (desktop app) or 'web' (web app) configuration
            client_config = None
            config_type = None
            
            if 'installed' in client_data:
                client_config = client_data['installed']
                config_type = 'installed'
            elif 'web' in client_data:
                client_config = client_data['web']
                config_type = 'web'
            else:
                self.logger.error("Invalid client secret file format - missing 'installed' or 'web' section")
                return False
                
            required_fields = ['client_id', 'client_secret', 'auth_uri', 'token_uri']
            for field in required_fields:
                if field not in client_config:
                    self.logger.error(f"Invalid client secret file format - missing '{field}' in {config_type} section")
                    return False
                    
            self.logger.info(f"Client secret file verified successfully (type: {config_type})")
            self.logger.debug(f"Client ID: {client_config['client_id']}")
            return True
            
        except json.JSONDecodeError as e:
            self.logger.error(f"Client secret file is not valid JSON: {e}")
            return False
        except Exception as e:
            self.logger.error(f"Error reading client secret file: {e}")
            return False
    
    def authenticate(self) -> bool:
        """Handle web-based OAuth 2.0 authentication flow."""
        
        self.logger.info("Starting web-based OAuth 2.0 authentication...")
        
        try:
            # Load existing credentials if available
            if os.path.exists(TOKEN_FILE):
                self.logger.info("Found existing token file, attempting to load...")
                try:
                    self.credentials = Credentials.from_authorized_user_file(TOKEN_FILE, SCOPES)
                    self.logger.info("Successfully loaded existing credentials")
                except Exception as e:
                    self.logger.warning(f"Failed to load existing token: {e}")
                    self.credentials = None
            
            # Check if credentials are valid or need refresh
            if not self.credentials or not self.credentials.valid:
                if self.credentials and self.credentials.expired and self.credentials.refresh_token:
                    self.logger.info("Token expired, attempting to refresh...")
                    try:
                        self.credentials.refresh(Request())
                        self.logger.info("Successfully refreshed token")
                    except Exception as e:
                        self.logger.warning(f"Failed to refresh token: {e}")
                        self.credentials = None
                
                # If we still don't have valid credentials, start OAuth flow
                if not self.credentials or not self.credentials.valid:
                    self.logger.info("Starting new web-based OAuth 2.0 authorization flow...")
                    
                    if not self._run_web_oauth_flow():
                        return False
                
                # Save credentials for future use
                try:
                    with open(TOKEN_FILE, 'w') as token:
                        token.write(self.credentials.to_json())
                    self.logger.info(f"Credentials saved to {TOKEN_FILE}")
                except Exception as e:
                    self.logger.warning(f"Failed to save credentials: {e}")
            
            # Build the YouTube service
            try:
                self.youtube_service = build(API_SERVICE_NAME, API_VERSION, credentials=self.credentials)
                self.logger.info("Successfully built YouTube API service")
                return True
            except Exception as e:
                self.logger.error(f"Failed to build YouTube API service: {e}")
                return False
                
        except Exception as e:
            self.logger.error(f"Authentication failed with unexpected error: {e}")
            return False
    
    def _run_web_oauth_flow(self) -> bool:
        """Run the web-based OAuth flow using a local server."""
        
        global auth_code, auth_error
        auth_code = None
        auth_error = None
        
        try:
            # Create the flow
            flow = Flow.from_client_secrets_file(
                CLIENT_SECRET_FILE,
                scopes=SCOPES,
                redirect_uri=REDIRECT_URI
            )
            
            # Generate authorization URL
            auth_url, state = flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true'
            )
            
            self.logger.info("Starting local web server for OAuth callback...")
            
            # Start local server for callback
            server = HTTPServer((LOCAL_HOST, LOCAL_PORT), OAuthCallbackHandler)
            server_thread = threading.Thread(target=server.serve_forever)
            server_thread.daemon = True
            server_thread.start()
            
            # Open browser for authorization
            self.logger.info("Opening browser for authorization...")
            self.logger.info(f"If browser doesn't open automatically, visit: {auth_url}")
            
            webbrowser.open(auth_url)
            
            # Wait for callback
            self.logger.info("Waiting for authorization callback...")
            timeout = 300  # 5 minutes timeout
            start_time = time.time()
            
            while auth_code is None and auth_error is None:
                if time.time() - start_time > timeout:
                    self.logger.error("OAuth flow timed out")
                    server.shutdown()
                    return False
                time.sleep(1)
            
            # Stop the server
            server.shutdown()
            
            if auth_error:
                self.logger.error(f"OAuth authorization failed: {auth_error}")
                return False
            
            if not auth_code:
                self.logger.error("No authorization code received")
                return False
            
            # Exchange code for credentials
            self.logger.info("Exchanging authorization code for credentials...")
            flow.fetch_token(code=auth_code)
            self.credentials = flow.credentials
            
            self.logger.info("Successfully completed OAuth 2.0 flow")
            return True
            
        except Exception as e:
            self.logger.error(f"Web OAuth flow failed: {e}")
            return False
    
    def test_api_connection(self) -> bool:
        """Test the API connection by making a simple request."""
        
        self.logger.info("Testing API connection...")
        
        try:
            # Make a simple request to get channel info
            request = self.youtube_service.channels().list(
                part="snippet",
                mine=True
            )
            response = request.execute()
            
            if 'items' in response and len(response['items']) > 0:
                channel_name = response['items'][0]['snippet']['title']
                self.logger.info(f"API connection successful! Connected as: {channel_name}")
                return True
            else:
                self.logger.warning("API connection test returned no channel information")
                return False
                
        except HttpError as e:
            self.logger.error(f"API connection test failed with HTTP error: {e}")
            return False
        except Exception as e:
            self.logger.error(f"API connection test failed with unexpected error: {e}")
            return False
    
    def get_playlists(self) -> List[Dict[str, Any]]:
        """Retrieve all playlists for the authenticated user."""
        
        self.logger.info("Retrieving user playlists...")
        
        playlists = []
        next_page_token = None
        
        try:
            while True:
                request = self.youtube_service.playlists().list(
                    part="snippet,contentDetails",
                    mine=True,
                    maxResults=50,
                    pageToken=next_page_token
                )
                
                response = request.execute()
                
                if 'items' in response:
                    page_playlists = response['items']
                    playlists.extend(page_playlists)
                    self.logger.debug(f"Retrieved {len(page_playlists)} playlists in this page")
                
                # Check if there are more pages
                next_page_token = response.get('nextPageToken')
                if not next_page_token:
                    break
            
            self.logger.info(f"Successfully retrieved {len(playlists)} total playlists")
            return playlists
            
        except HttpError as e:
            self.logger.error(f"Failed to retrieve playlists with HTTP error: {e}")
            return []
        except Exception as e:
            self.logger.error(f"Failed to retrieve playlists with unexpected error: {e}")
            return []
    
    def display_playlists(self, playlists: List[Dict[str, Any]]) -> None:
        """Display playlist information in a formatted way."""
        
        if not playlists:
            self.logger.warning("No playlists found to display")
            return
        
        print("\n" + "="*80)
        print(f"YOUR YOUTUBE PLAYLISTS ({len(playlists)} total)")
        print("="*80)
        
        for i, playlist in enumerate(playlists, 1):
            title = playlist['snippet']['title']
            playlist_id = playlist['id']
            video_count = playlist['contentDetails']['itemCount']
            description = playlist['snippet'].get('description', 'No description')
            
            # Truncate description if too long
            if len(description) > 100:
                description = description[:97] + "..."
            
            print(f"\n{i}. {title}")
            print(f"   ID: {playlist_id}")
            print(f"   Videos: {video_count}")
            print(f"   Description: {description}")
        
        print("\n" + "="*80)
    
    def save_playlists_to_file(self, playlists: List[Dict[str, Any]], filename: str = "playlists.json") -> bool:
        """Save playlist data to a JSON file."""
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(playlists, f, indent=2, ensure_ascii=False)
            
            self.logger.info(f"Playlists saved to {filename}")
            return True
            
        except Exception as e:
            self.logger.error(f"Failed to save playlists to file: {e}")
            return False


def main():
    """Main function to run the YouTube playlist manager."""
    
    # Setup logging
    logger = setup_logging()
    logger.info("="*60)
    logger.info("YouTube Playlist Manager (Web OAuth) Starting")
    logger.info("="*60)
    
    # Create manager instance
    manager = YouTubePlaylistManagerWeb(logger)
    
    try:
        # Step 1: Verify client secret file
        logger.info("Step 1: Verifying client secret file...")
        if not manager.verify_client_secret_file():
            logger.error("Client secret verification failed. Exiting.")
            return 1
        
        # Step 2: Authenticate
        logger.info("Step 2: Authenticating with YouTube API...")
        if not manager.authenticate():
            logger.error("Authentication failed. Exiting.")
            return 1
        
        # Step 3: Test API connection
        logger.info("Step 3: Testing API connection...")
        if not manager.test_api_connection():
            logger.error("API connection test failed. Exiting.")
            return 1
        
        # Step 4: Get playlists
        logger.info("Step 4: Retrieving playlists...")
        playlists = manager.get_playlists()
        
        if not playlists:
            logger.warning("No playlists found or failed to retrieve playlists")
            return 1
        
        # Step 5: Display results
        logger.info("Step 5: Displaying results...")
        manager.display_playlists(playlists)
        
        # Step 6: Save to file
        logger.info("Step 6: Saving playlists to file...")
        manager.save_playlists_to_file(playlists)
        
        logger.info("="*60)
        logger.info("YouTube Playlist Manager Completed Successfully!")
        logger.info("="*60)
        
        return 0
        
    except KeyboardInterrupt:
        logger.info("Process interrupted by user")
        return 1
    except Exception as e:
        logger.error(f"Unexpected error in main: {e}")
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
