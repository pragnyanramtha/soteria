"""
Google Firebase Integration for Soteria.

Provides real-time database storage, analytics, and authentication.
"""

import os
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone

try:
    import firebase_admin
    from firebase_admin import credentials, db, analytics, auth
    HAS_FIREBASE = True
except ImportError:
    HAS_FIREBASE = False

logger = logging.getLogger("hercule-api.firebase")


class FirebaseConfig:
    """Firebase configuration from environment variables."""

    def __init__(self) -> None:
        """Initialize Firebase configuration."""
        self.credentials_path = os.getenv("FIREBASE_CREDENTIALS_PATH")
        self.database_url = os.getenv("FIREBASE_DATABASE_URL")
        self.project_id = os.getenv("FIREBASE_PROJECT_ID")
        self.enabled = HAS_FIREBASE and bool(self.credentials_path and self.database_url)

        if self.enabled:
            logger.debug(f"✅ Firebase configured (project: {self.project_id})")
        else:
            logger.debug("ℹ️  Firebase not configured")


class FirebaseRealtimeDB:
    """Firebase Realtime Database integration for storage."""

    def __init__(self, config: FirebaseConfig) -> None:
        """Initialize Firebase Realtime Database client."""
        self.config = config
        self.initialized = False

        if config.enabled:
            try:
                if not firebase_admin._apps:
                    firebase_admin.initialize_app(
                        credentials.Certificate(config.credentials_path),
                        {"databaseURL": config.database_url},
                    )
                self.initialized = True
                logger.debug("✅ Firebase Realtime DB initialized")
            except Exception as e:
                logger.error(f"❌ Firebase initialization failed: {e}")

    async def store_analysis_result(self, policy_url: str, result: Dict[str, Any]) -> bool:
        """
        Store analysis result in Firebase Realtime DB.

        Args:
            policy_url: URL of the privacy policy
            result: Analysis result dictionary

        Returns:
            True if stored successfully
        """
        if not self.initialized:
            return False

        try:
            ref = db.reference(f"analyses/{policy_url.replace('/', '_')}")
            ref.set({
                "timestamp": datetime.now(timezone.utc).isoformat(),
                "score": result.get("score"),
                "summary": result.get("summary"),
                "red_flags_count": len(result.get("red_flags", [])),
                "action_items_count": len(result.get("user_action_items", [])),
                "url": policy_url,
            })
            logger.debug(f"📱 Stored analysis: {policy_url}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to store analysis: {e}")
            return False

    async def retrieve_analysis(self, policy_url: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve analysis result from Firebase.

        Args:
            policy_url: URL of the privacy policy

        Returns:
            Analysis data or None if not found
        """
        if not self.initialized:
            return None

        try:
            ref = db.reference(f"analyses/{policy_url.replace('/', '_')}")
            data = ref.get()
            if data:
                logger.debug(f"📱 Retrieved analysis: {policy_url}")
                return data
        except Exception as e:
            logger.error(f"❌ Failed to retrieve analysis: {e}")

        return None

    async def store_user_settings(self, user_id: str, settings: Dict[str, Any]) -> bool:
        """
        Store user settings in Firebase.

        Args:
            user_id: User identifier
            settings: User settings dictionary

        Returns:
            True if stored successfully
        """
        if not self.initialized:
            return False

        try:
            ref = db.reference(f"user_settings/{user_id}")
            ref.set({
                **settings,
                "updated_at": datetime.now(timezone.utc).isoformat(),
            })
            logger.debug(f"👤 Stored user settings: {user_id}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to store user settings: {e}")
            return False

    async def get_user_settings(self, user_id: str) -> Optional[Dict[str, Any]]:
        """
        Retrieve user settings from Firebase.

        Args:
            user_id: User identifier

        Returns:
            User settings or None
        """
        if not self.initialized:
            return None

        try:
            ref = db.reference(f"user_settings/{user_id}")
            return ref.get()
        except Exception as e:
            logger.error(f"❌ Failed to get user settings: {e}")
            return None

    async def log_event(self, event_name: str, data: Dict[str, Any]) -> bool:
        """
        Log event to Firebase.

        Args:
            event_name: Event name/type
            data: Event data

        Returns:
            True if logged successfully
        """
        if not self.initialized:
            return False

        try:
            ref = db.reference(f"events/{event_name}")
            ref.push().set({
                **data,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            })
            logger.debug(f"📊 Logged event: {event_name}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log event: {e}")
            return False


class FirebaseAnalytics:
    """Firebase Analytics for tracking usage patterns."""

    def __init__(self, config: FirebaseConfig) -> None:
        """Initialize Firebase Analytics."""
        self.config = config
        self.initialized = HAS_FIREBASE and config.enabled

    async def log_analysis_event(
        self,
        policy_url: str,
        score: int,
        red_flags_count: int,
        duration_ms: float,
    ) -> bool:
        """
        Log privacy policy analysis event to Firebase Analytics.

        Args:
            policy_url: URL analyzed (truncated for privacy)
            score: Privacy score
            red_flags_count: Number of red flags found
            duration_ms: Analysis duration

        Returns:
            True if logged successfully
        """
        if not self.initialized:
            return False

        try:
            analytics.custom_log_event(
                "policy_analyzed",
                {
                    "url": policy_url[:50],  # Truncate for privacy
                    "score": score,
                    "red_flags": red_flags_count,
                    "duration_ms": int(duration_ms),
                },
            )
            logger.debug("📊 Logged policy_analyzed event")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log analytics event: {e}")
            return False

    async def log_discovery_event(self, method: str, success: bool) -> bool:
        """
        Log policy discovery event.

        Args:
            method: Discovery method used
            success: Whether discovery succeeded

        Returns:
            True if logged successfully
        """
        if not self.initialized:
            return False

        try:
            analytics.custom_log_event(
                "policy_discovery",
                {
                    "method": method,
                    "success": success,
                },
            )
            logger.debug("📊 Logged policy_discovery event")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log discovery event: {e}")
            return False

    async def log_error_event(self, error_type: str, error_message: str) -> bool:
        """
        Log error event to Firebase Analytics.

        Args:
            error_type: Type of error
            error_message: Error description

        Returns:
            True if logged successfully
        """
        if not self.initialized:
            return False

        try:
            analytics.custom_log_event(
                "error_occurred",
                {
                    "error_type": error_type,
                    "error_message": error_message[:100],
                },
            )
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log error event: {e}")
            return False


class FirebaseAuthentication:
    """Firebase Authentication for user management."""

    def __init__(self, config: FirebaseConfig) -> None:
        """Initialize Firebase Authentication."""
        self.config = config
        self.initialized = HAS_FIREBASE and config.enabled

    async def verify_id_token(self, token: str) -> Optional[Dict[str, Any]]:
        """
        Verify Firebase ID token.

        Args:
            token: Firebase ID token

        Returns:
            Decoded token data or None if invalid
        """
        if not self.initialized:
            return None

        try:
            decoded_token = auth.verify_id_token(token)
            logger.debug(f"✅ Verified token for user: {decoded_token.get('uid')}")
            return decoded_token
        except Exception as e:
            logger.error(f"❌ Token verification failed: {e}")
            return None

    async def get_user(self, uid: str) -> Optional[Dict[str, Any]]:
        """
        Get user information from Firebase.

        Args:
            uid: User unique identifier

        Returns:
            User information or None if not found
        """
        if not self.initialized:
            return None

        try:
            user = auth.get_user(uid)
            return {
                "uid": user.uid,
                "email": user.email,
                "display_name": user.display_name,
                "created_at": user.user_metadata.creation_timestamp,
            }
        except Exception as e:
            logger.error(f"❌ Failed to get user: {e}")
            return None


class FirebaseManager:
    """Unified manager for all Firebase services."""

    def __init__(self) -> None:
        """Initialize all Firebase services."""
        self.config = FirebaseConfig()
        self.realtime_db = FirebaseRealtimeDB(self.config)
        self.analytics = FirebaseAnalytics(self.config)
        self.auth = FirebaseAuthentication(self.config)

        logger.info(f"🔥 Firebase Manager initialized (enabled: {self.config.enabled})")

    def is_enabled(self) -> bool:
        """Check if Firebase is enabled."""
        return self.config.enabled

    async def health_check(self) -> Dict[str, Any]:
        """
        Check Firebase health status.

        Returns:
            Health status dictionary
        """
        return {
            "firebase_enabled": self.config.enabled,
            "firebase_project": self.config.project_id,
            "realtime_db_ready": self.realtime_db.initialized,
        }


# Global instance
firebase_manager = FirebaseManager()
