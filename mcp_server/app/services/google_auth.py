from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow
from googleapiclient.discovery import build
from app.core.config import settings
import json
import os
from typing import Optional

class GoogleAuthService:
    def __init__(self):
        self.scopes = settings.google_scopes
        self.credentials_file = "credentials.json"
        self.token_file = "token.json"
        
    def get_authorization_url(self) -> str:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [settings.google_redirect_uri]
                }
            },
            scopes=self.scopes
        )
        flow.redirect_uri = settings.google_redirect_uri
        
        authorization_url, _ = flow.authorization_url(
            access_type='offline',
            include_granted_scopes='true'
        )
        return authorization_url
    
    def exchange_code_for_token(self, authorization_code: str) -> dict:
        flow = Flow.from_client_config(
            {
                "web": {
                    "client_id": settings.google_client_id,
                    "client_secret": settings.google_client_secret,
                    "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                    "token_uri": "https://oauth2.googleapis.com/token",
                    "redirect_uris": [settings.google_redirect_uri]
                }
            },
            scopes=self.scopes
        )
        flow.redirect_uri = settings.google_redirect_uri
        
        flow.fetch_token(code=authorization_code)
        credentials = flow.credentials
        
        token_data = {
            'token': credentials.token,
            'refresh_token': credentials.refresh_token,
            'token_uri': credentials.token_uri,
            'client_id': credentials.client_id,
            'client_secret': credentials.client_secret,
            'scopes': credentials.scopes
        }
        
        with open(self.token_file, 'w') as token:
            json.dump(token_data, token)
            
        return token_data
    
    def get_credentials(self) -> Optional[Credentials]:
        creds = None
        
        if os.path.exists(self.token_file):
            creds = Credentials.from_authorized_user_file(self.token_file, self.scopes)
        
        if not creds or not creds.valid:
            if creds and creds.expired and creds.refresh_token:
                creds.refresh(Request())
                with open(self.token_file, 'w') as token:
                    token.write(creds.to_json())
            else:
                return None
                
        return creds
    
    def get_calendar_service(self):
        creds = self.get_credentials()
        if not creds:
            raise Exception("No valid credentials found. Please authenticate first.")
        
        service = build('calendar', 'v3', credentials=creds)
        return service