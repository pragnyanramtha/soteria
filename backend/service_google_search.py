"""
Google Custom Search API Integration for Privacy Policy Discovery.

Provides semantic search capabilities for finding and analyzing privacy policies.
"""

import os
import logging
import httpx
import re
from typing import Optional, List, Dict, Any
from urllib.parse import urljoin, urlparse

logger = logging.getLogger("hercule-api.google-search")

# Search result constants
MAX_RESULTS_PER_QUERY = 5
SEARCH_TIMEOUT_SECONDS = 10.0


class GoogleSearchService:
    """Search for privacy policies using Google Custom Search API."""

    def __init__(self) -> None:
        """Initialize Google Search service from environment variables."""
        self.api_key = os.getenv("GOOGLE_SEARCH_API_KEY")
        self.search_engine_id = os.getenv("GOOGLE_SEARCH_ENGINE_ID")
        self.enabled = bool(self.api_key and self.search_engine_id)

        if self.enabled:
            logger.debug("✅ Google Custom Search API enabled")
        else:
            logger.debug("ℹ️  Google Custom Search API not configured")

    async def search_site_privacy_policy(self, url: str) -> Optional[Dict[str, Any]]:
        """
        Search for privacy policy on a specific domain.

        Args:
            url: Website URL to search

        Returns:
            Search result with title, url, and snippet, or None if not found
        """
        if not self.enabled:
            return None

        try:
            domain = urlparse(url).netloc
            query = f"site:{domain} privacy policy"

            result = await self._perform_search(query)
            if result and result.get("items"):
                first_result = result["items"][0]
                return {
                    "title": first_result.get("title"),
                    "url": first_result.get("link"),
                    "snippet": first_result.get("snippet"),
                    "source": "google_custom_search",
                }

            logger.debug(f"❌ No privacy policy found for {domain}")
            return None
        except Exception as e:
            logger.error(f"❌ Search failed for {url}: {e}")
            return None

    async def search_privacy_policy(self, query: str, domain: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        Perform a privacy policy search with optional domain restriction.

        Args:
            query: Search query
            domain: Optional domain to restrict search to

        Returns:
            List of search results (max 5)
        """
        if not self.enabled:
            return []

        try:
            search_query = f"{query} site:{domain}" if domain else query
            result = await self._perform_search(search_query)

            if result and result.get("items"):
                results = []
                for item in result["items"][:MAX_RESULTS_PER_QUERY]:
                    results.append({
                        "title": item.get("title"),
                        "url": item.get("link"),
                        "snippet": item.get("snippet"),
                        "source": "google_custom_search",
                    })
                return results

            logger.debug(f"🔍 No results for query: {search_query}")
            return []
        except Exception as e:
            logger.error(f"❌ Search failed: {e}")
            return []

    async def search_company_privacy_email(self, company_name: str) -> Optional[str]:
        """
        Find privacy contact email for a company.

        Args:
            company_name: Name of the company

        Returns:
            Privacy contact email or None if not found
        """
        if not self.enabled:
            return None

        try:
            query = f"{company_name} privacy@ OR dpo@ OR -privacy@"
            results = await self.search_privacy_policy(query)

            for result in results:
                snippet = result.get("snippet", "")
                emails = re.findall(r"(?:privacy|dpo|contact)@[\w.\-]+", snippet, re.IGNORECASE)
                if emails:
                    return emails[0].lower()

            logger.debug(f"🔍 No privacy email found for {company_name}")
            return None
        except Exception as e:
            logger.error(f"❌ Failed to find privacy email: {e}")
            return None

    async def _perform_search(self, query: str) -> Optional[Dict[str, Any]]:
        """
        Perform actual Google Custom Search API request.

        Args:
            query: Search query

        Returns:
            API response dictionary or None if failed
        """
        try:
            url = "https://www.googleapis.com/customsearch/v1"
            params = {
                "q": query,
                "key": self.api_key,
                "cx": self.search_engine_id,
            }

            async with httpx.AsyncClient() as client:
                response = await client.get(
                    url,
                    params=params,
                    timeout=SEARCH_TIMEOUT_SECONDS,
                )
                response.raise_for_status()
                return response.json()
        except httpx.TimeoutException:
            logger.error(f"⏱️  Search request timeout for query: {query}")
            return None
        except httpx.HTTPError as e:
            logger.error(f"❌ API request failed: {e}")
            return None
        except Exception as e:
            logger.error(f"❌ Unexpected error during search: {e}")
            return None


# Global instance
google_search_service = GoogleSearchService()
