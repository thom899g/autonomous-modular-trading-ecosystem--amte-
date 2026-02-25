"""
Firebase State Manager
Handles all Firestore operations with retry logic and connection pooling.
"""
import logging
from typing import Any, Dict, Optional, List
from datetime import datetime
import time
from functools import wraps

try:
    import firebase_admin
    from firebase_admin import firestore, credentials
    from google.cloud.firestore_v1 import Client as FirestoreClient
    from google.api_core.exceptions import GoogleAPIError, DeadlineExceeded
except ImportError:
    logging.error("firebase-admin not installed. Install with: pip install firebase-admin")
    raise

from config import Config

class FirebaseManager:
    """Manages Firebase Firestore connections and operations"""
    
    _instance = None
    _client = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if not hasattr(self, '_initialized'):
            self._initialized = True
            self.config = Config()
            self._initialize_client()
            self.collections = self.config.firebase.collections
    
    def _initialize_client(self) -> None:
        """Initialize Firestore client with error handling"""
        try:
            if not firebase_admin._apps:
                if self.config.firebase.credential_path:
                    cred = credentials.Certificate(self.config.firebase.credential_path)
                    firebase_admin.initialize_app(cred)
                else:
                    # Use default credentials (GOOGLE_APPLICATION_CREDENTIALS env var)
                    firebase_admin.initialize_app()
            
            self._client = firestore.client()
            logging.info(f"Firestore client initialized for project: {self.config.firebase.project_id}")
            
            # Test connection
            self._test_connection()
            
        except Exception as e:
            logging.error(f"Failed to initialize Firestore: {str