"""
Google Cloud Platform (GCP) Services Integration for Soteria.

Provides unified access to:
- Cloud Storage (distributed caching)
- Secret Manager (credential management)
- Cloud Logging (production monitoring)
- Pub/Sub (async task processing)
- Vertex AI (semantic embeddings)
"""

import os
import json
import logging
from typing import Optional, Dict, Any, List
from datetime import datetime, timezone

# GCP imports with graceful fallback
try:
    from google.cloud import storage as gcs
    from google.cloud import logging as cloud_logging
    from google.cloud import pubsub_v1
    from google.cloud import secretmanager
    from google.generativeai import embedding_models
    HAS_GCP = True
except ImportError:
    HAS_GCP = False

logger = logging.getLogger("hercule-api.gcp")

# GCP configuration constants
DEFAULT_REGION = "us-central1"
DEFAULT_CACHE_BUCKET = "soteria-cache"
DEFAULT_CACHE_TTL_DAYS = 30
SECRET_VERSION_LATEST = "latest"


class GCPConfig:
    """Configuration for GCP services with validation."""

    def __init__(self) -> None:
        """Initialize GCP configuration from environment variables."""
        self.project_id: Optional[str] = os.getenv("GCP_PROJECT_ID")
        self.region: str = os.getenv("GCP_REGION", DEFAULT_REGION)
        self.cache_bucket: str = os.getenv("GCP_CACHE_BUCKET", DEFAULT_CACHE_BUCKET)
        self.cache_ttl_days: int = int(os.getenv("GCP_CACHE_TTL_DAYS", DEFAULT_CACHE_TTL_DAYS))
        self.enabled: bool = HAS_GCP and bool(self.project_id)

        if self.enabled:
            logger.info(f"✅ GCP Services enabled (project: {self.project_id}, region: {self.region})")
        else:
            logger.debug("ℹ️  GCP Services not configured (will use local fallbacks)")


class GCPSecretsManager:
    """Manage secrets securely using Google Secret Manager."""

    def __init__(self, config: GCPConfig) -> None:
        """Initialize Secret Manager client."""
        self.config = config
        self.client = None

        if config.enabled:
            try:
                self.client = secretmanager.SecretManagerServiceClient()
                logger.debug("✅ Google Secret Manager client initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Secret Manager: {e}")

    async def get_secret(self, secret_name: str, version: str = SECRET_VERSION_LATEST) -> Optional[str]:
        """
        Retrieve a secret from Google Secret Manager.

        Args:
            secret_name: Name of the secret
            version: Version of the secret (default: latest)

        Returns:
            Secret value or None if not found/disabled
        """
        if not self.client or not self.config.enabled:
            return None

        try:
            name = f"projects/{self.config.project_id}/secrets/{secret_name}/versions/{version}"
            response = self.client.access_secret_version(request={"name": name})
            secret_value = response.payload.data.decode("UTF-8")
            logger.debug(f"📋 Retrieved secret: {secret_name}")
            return secret_value
        except Exception as e:
            logger.error(f"❌ Failed to retrieve secret '{secret_name}': {e}")
            return None

    async def set_secret(self, secret_name: str, secret_value: str) -> bool:
        """
        Create or update a secret in Google Secret Manager.

        Args:
            secret_name: Name of the secret
            secret_value: Secret value to store

        Returns:
            True if successful, False otherwise
        """
        if not self.client or not self.config.enabled:
            return False

        try:
            parent = f"projects/{self.config.project_id}"
            payload = {"data": secret_value.encode("UTF-8")}

            try:
                # Secret exists - add new version
                self.client.get_secret(request={"name": f"{parent}/secrets/{secret_name}"})
                self.client.add_secret_version(
                    request={"parent": f"{parent}/secrets/{secret_name}", "payload": payload}
                )
            except Exception:
                # Secret doesn't exist - create it
                self.client.create_secret(
                    request={
                        "parent": parent,
                        "secret_id": secret_name,
                        "secret": {"replication": {"automatic": {}}},
                    }
                )
                self.client.add_secret_version(
                    request={"parent": f"{parent}/secrets/{secret_name}", "payload": payload}
                )

            logger.info(f"📋 Secret stored: {secret_name}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to store secret '{secret_name}': {e}")
            return False


class GCPStorageManager:
    """Manage distributed cache using Google Cloud Storage."""

    CACHE_PREFIX = "cache"
    CACHE_SUFFIX = ".json"

    def __init__(self, config: GCPConfig) -> None:
        """Initialize Cloud Storage client."""
        self.config = config
        self.client = None
        self.bucket = None

        if config.enabled:
            try:
                self.client = gcs.Client(project=config.project_id)
                self.bucket = self.client.bucket(config.cache_bucket)
                logger.debug(f"✅ Cloud Storage client initialized (bucket: {config.cache_bucket})")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Cloud Storage: {e}")

    def _make_blob_key(self, key: str) -> str:
        """Create a blob key from cache key."""
        return f"{self.CACHE_PREFIX}/{key}{self.CACHE_SUFFIX}"

    async def get(self, key: str) -> Optional[Dict[str, Any]]:
        """Retrieve cached data from Cloud Storage."""
        if not self.bucket:
            return None

        try:
            blob = self.bucket.blob(self._make_blob_key(key))
            if blob.exists():
                content = blob.download_as_string()
                data = json.loads(content)
                logger.debug(f"☁️  Cache HIT: {key}")
                return data
        except json.JSONDecodeError as e:
            logger.error(f"❌ Invalid JSON in cache: {e}")
        except Exception as e:
            logger.debug(f"☁️  Cache miss: {e}")

        return None

    async def set(self, key: str, data: Dict[str, Any], ttl_days: Optional[int] = None) -> bool:
        """Store data in Cloud Storage with TTL metadata."""
        if not self.bucket:
            return False

        try:
            blob = self.bucket.blob(self._make_blob_key(key))
            ttl_days = ttl_days or self.config.cache_ttl_days

            blob.metadata = {
                "created": datetime.now(timezone.utc).isoformat(),
                "ttl_days": str(ttl_days),
            }

            blob.upload_from_string(
                json.dumps(data),
                content_type="application/json",
            )
            logger.debug(f"☁️  Cache SET: {key} (TTL: {ttl_days}d)")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to cache in Cloud Storage: {e}")
            return False

    async def delete(self, key: str) -> bool:
        """Delete a cached entry from Cloud Storage."""
        if not self.bucket:
            return False

        try:
            blob = self.bucket.blob(self._make_blob_key(key))
            blob.delete()
            logger.debug(f"☁️  Cache DELETE: {key}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to delete from Cloud Storage: {e}")
            return False

    async def list_cache(self, prefix: Optional[str] = None) -> List[str]:
        """List all cached keys."""
        if not self.bucket:
            return []

        try:
            search_prefix = prefix or self.CACHE_PREFIX
            blobs = self.bucket.list_blobs(prefix=search_prefix)
            return [
                blob.name.replace(self.CACHE_PREFIX + "/", "").replace(self.CACHE_SUFFIX, "")
                for blob in blobs
            ]
        except Exception as e:
            logger.error(f"❌ Failed to list cache: {e}")
            return []

    async def clear_cache(self) -> int:
        """Clear all cached entries."""
        if not self.bucket:
            return 0

        try:
            blobs = self.bucket.list_blobs(prefix=self.CACHE_PREFIX)
            count = 0
            for blob in blobs:
                blob.delete()
                count += 1
            logger.info(f"☁️  Cleared {count} items from Cloud Storage")
            return count
        except Exception as e:
            logger.error(f"❌ Failed to clear cache: {e}")
            return 0


class GCPVertexAIEmbeddings:
    """Generate semantic embeddings using Vertex AI."""

    def __init__(self, config: GCPConfig) -> None:
        """Initialize Vertex AI embeddings."""
        self.config = config
        self.enabled = config.enabled

    async def embed_text(self, text: str, model: str = "text-embedding-004") -> Optional[List[float]]:
        """
        Generate embedding for text using Vertex AI.

        Args:
            text: Text to embed
            model: Embedding model (default: text-embedding-004)

        Returns:
            Embedding vector or None if disabled/failed
        """
        if not self.enabled:
            return None

        try:
            embedding_response = embedding_models.get_embeddings(
                [text],
                model=model,
            )
            logger.debug(f"✨ Generated embedding (model: {model})")
            return embedding_response[0]
        except Exception as e:
            logger.error(f"❌ Failed to generate embedding: {e}")
            return None

    async def find_similar_policies(self, embedding: List[float], threshold: float = 0.8) -> List[str]:
        """
        Find similar policies using embeddings.

        Args:
            embedding: Query embedding
            threshold: Similarity threshold (0-1)

        Returns:
            List of similar policy identifiers
        """
        logger.debug(f"🔍 Searching for similar policies (threshold: {threshold})")
        # This would integrate with a vector database (Firestore, AlloyDB)
        return []


class GCPPubSubMessaging:
    """Handle async messaging using Google Pub/Sub."""

    def __init__(self, config: GCPConfig) -> None:
        """Initialize Pub/Sub clients."""
        self.config = config
        self.publisher = None
        self.subscriber = None

        if config.enabled:
            try:
                self.publisher = pubsub_v1.PublisherClient()
                self.subscriber = pubsub_v1.SubscriberClient()
                logger.debug("✅ Pub/Sub client initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Pub/Sub: {e}")

    async def publish_analysis_task(self, url: str, task_id: str) -> bool:
        """Publish analysis task to Pub/Sub topic."""
        if not self.publisher or not self.config.enabled:
            return False

        try:
            topic_path = self.publisher.topic_path(
                self.config.project_id,
                "soteria-analysis-tasks",
            )

            message_data = json.dumps({
                "url": url,
                "task_id": task_id,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }).encode("utf-8")

            future = self.publisher.publish(topic_path, message_data)
            message_id = future.result()
            logger.debug(f"📤 Published task: {task_id} (msg: {message_id})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to publish task: {e}")
            return False

    async def publish_analysis_result(self, task_id: str, result: Dict[str, Any]) -> bool:
        """Publish completed analysis result to Pub/Sub."""
        if not self.publisher or not self.config.enabled:
            return False

        try:
            topic_path = self.publisher.topic_path(
                self.config.project_id,
                "soteria-analysis-results",
            )

            message_data = json.dumps({
                "task_id": task_id,
                "score": result.get("score"),
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }).encode("utf-8")

            future = self.publisher.publish(topic_path, message_data)
            message_id = future.result()
            logger.debug(f"📤 Published result: {task_id} (msg: {message_id})")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to publish result: {e}")
            return False


class GCPCloudLogging:
    """Handle production logging using Google Cloud Logging."""

    def __init__(self, config: GCPConfig) -> None:
        """Initialize Cloud Logging client."""
        self.config = config
        self.client = None

        if config.enabled:
            try:
                self.client = cloud_logging.Client(project=config.project_id)
                logger.debug("✅ Cloud Logging client initialized")
            except Exception as e:
                logger.error(f"❌ Failed to initialize Cloud Logging: {e}")

    async def log_analysis(self, url: str, score: int, duration_ms: float) -> bool:
        """
        Log policy analysis to Cloud Logging.

        Args:
            url: Policy URL analyzed
            score: Privacy score (0-100)
            duration_ms: Analysis duration in milliseconds

        Returns:
            True if logged successfully
        """
        if not self.client or not self.config.enabled:
            return False

        try:
            logger_obj = self.client.logger("soteria-analysis")
            logger_obj.log_struct({
                "event": "policy_analyzed",
                "url": url,
                "score": score,
                "duration_ms": duration_ms,
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }, severity="INFO")
            logger.debug(f"📊 Logged analysis: {url}")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log analysis: {e}")
            return False

    async def log_error(self, error_message: str, context: Optional[Dict[str, Any]] = None) -> bool:
        """
        Log errors to Cloud Logging.

        Args:
            error_message: Error description
            context: Additional context data

        Returns:
            True if logged successfully
        """
        if not self.client or not self.config.enabled:
            return False

        try:
            logger_obj = self.client.logger("soteria-errors")
            logger_obj.log_struct({
                "error": error_message,
                "context": context or {},
                "timestamp": datetime.now(timezone.utc).isoformat(),
            }, severity="ERROR")
            return True
        except Exception as e:
            logger.error(f"❌ Failed to log error: {e}")
            return False


class GCPServicesManager:
    """Unified manager for all GCP services."""

    def __init__(self) -> None:
        """Initialize all GCP services."""
        self.config = GCPConfig()
        self.secrets = GCPSecretsManager(self.config)
        self.storage = GCPStorageManager(self.config)
        self.embeddings = GCPVertexAIEmbeddings(self.config)
        self.pubsub = GCPPubSubMessaging(self.config)
        self.logging = GCPCloudLogging(self.config)

        logger.info(
            f"🌐 GCP Services Manager initialized "
            f"(enabled: {self.config.enabled}, project: {self.config.project_id})"
        )

    def is_enabled(self) -> bool:
        """Check if GCP services are fully enabled."""
        return self.config.enabled

    async def health_check(self) -> Dict[str, Any]:
        """
        Check health of all GCP services.

        Returns:
            Health status dictionary
        """
        return {
            "gcp_enabled": self.config.enabled,
            "gcp_project": self.config.project_id,
            "gcp_region": self.config.region,
            "storage_available": self.storage.bucket is not None,
            "secrets_available": self.secrets.client is not None,
            "pubsub_available": self.pubsub.publisher is not None,
            "logging_available": self.logging.client is not None,
        }


# Global instance
gcp_manager = GCPServicesManager()
