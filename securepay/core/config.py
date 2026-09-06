"""
Configuration for the SecurePay API client.

Controls the environment (staging vs production), timeouts,
retry behaviour, logging, and the standard request headers
required by every SecurePay API call.

SecurePay uses two distinct auth schemes depending on the endpoint:
    1. Public API key  — most Key Management / Sub-account endpoints
           X-Api-Key       — your SecurePay public API key
           Content-Type    — always application/json
           X-Request-ID    — a unique UUID v4 per request for server-side tracing
    2. Bearer token     — V2 split-payment endpoints (/api/v2/payments/...)
           Authorization  — "Bearer <access_token>"
           Content-Type   — always application/json
           X-Request-ID   — a unique UUID v4 per request for server-side tracing
"""

import uuid
from dataclasses import dataclass
from enum import Enum


# ── Environment Base URLs ──────────────────────────────────────────────────────

STAGING_BASE_URL = "https://securepay-staging-api.getsecurepay.ai"
PRODUCTION_BASE_URL = "https://api.getsecurepay.ai"


# ── Required Request Header Keys ───────────────────────────────────────────────
# These are the exact header names the SecurePay API expects on every request.

HEADER_API_KEY = "X-Api-Key"
HEADER_AUTHORIZATION = "Authorization"
HEADER_CONTENT_TYPE = "Content-Type"
HEADER_REQUEST_ID = "X-Request-ID"
HEADER_ACCEPT = "Accept"

# ── Fixed Header Values ────────────────────────────────────────────────────────

CONTENT_TYPE_JSON = "application/json"
ACCEPT_JSON = "application/json"
BEARER_PREFIX = "Bearer"


class AuthType(str, Enum):
    """Which auth scheme a given SecurePay endpoint expects."""
    API_KEY = "api_key"
    BEARER = "bearer"


@dataclass
class SecurePayConfig:
    """
    Configuration options for the SecurePay API client.

    Holds all settings needed to initialise the HTTP client, including
    the API base URL, timeouts, retry/logging toggles, and the methods
    for building the required request headers for every API call.

    Attributes:
        base_url:       The API base URL. Defaults to staging.
        timeout:        Request timeout in seconds. Defaults to 30.
        max_retries:    Maximum retry attempts on transient errors. Defaults to 3.
        enable_logging: Whether to log requests and responses. Always False in production.
        enable_retry:   Whether to automatically retry failed requests.
    """

    base_url: str = STAGING_BASE_URL
    timeout: float = 30.0
    max_retries: int = 3
    enable_logging: bool = False
    enable_retry: bool = True

    def _base_headers(self) -> dict[str, str]:
        """Headers common to every request, regardless of auth scheme."""
        return {
            HEADER_CONTENT_TYPE: CONTENT_TYPE_JSON,
            HEADER_REQUEST_ID: str(uuid.uuid4()),
            HEADER_ACCEPT: ACCEPT_JSON,
        }

    def build_headers(self, api_key: str) -> dict[str, str]:
        """
        Builds headers for endpoints that authenticate via public API key.

        As per the SecurePay API documentation, every such request must include:
            - X-Api-Key     : the developer's SecurePay public API key
            - Content-Type  : application/json
            - X-Request-ID  : a freshly generated UUID v4 for request tracing

        Args:
            api_key: The SecurePay public API key to inject into X-Api-Key.

        Returns:
            A dict of headers ready to attach to any outgoing HTTP request.

        Example::

            config = SecurePayConfig.staging()
            headers = config.build_headers("SP-PK-xxxx")
            # {
            #     "X-Api-Key": "SP-PK-xxxx",
            #     "Content-Type": "application/json",
            #     "X-Request-ID": "a3f1c2d4-...",
            #     "Accept": "application/json",
            # }
        """
        return {
            HEADER_API_KEY: api_key,
            **self._base_headers(),
        }

    def build_bearer_headers(self, access_token: str) -> dict[str, str]:
        """
        Builds headers for endpoints that authenticate via bearer token,
        e.g. the V2 split-payment endpoints (/api/v2/payments/...).

        Args:
            access_token: The (short-lived) OAuth-style access token —
                NOT the public API key.

        Returns:
            A dict of headers ready to attach to any outgoing HTTP request.

        Example::

            config = SecurePayConfig.staging()
            headers = config.build_bearer_headers("eyJhbGciOi...")
            # {
            #     "Authorization": "Bearer eyJhbGciOi...",
            #     "Content-Type": "application/json",
            #     "X-Request-ID": "a3f1c2d4-...",
            #     "Accept": "application/json",
            # }
        """
        return {
            HEADER_AUTHORIZATION: f"{BEARER_PREFIX} {access_token}",
            **self._base_headers(),
        }

    # ── Environment Presets ────────────────────────────────────────────────────

    @classmethod
    def staging(
        cls,
        enable_logging: bool = True,
        enable_retry: bool = True,
    ) -> "SecurePayConfig":
        """
        Returns a config preset for the staging (sandbox) environment.

        Logging is enabled by default in staging so developers can
        inspect requests and responses during development.
        """
        return cls(
            base_url=STAGING_BASE_URL,
            enable_logging=enable_logging,
            enable_retry=enable_retry,
        )

    @classmethod
    def production(cls, enable_retry: bool = True) -> "SecurePayConfig":
        """
        Returns a config preset for the production environment.

        Logging is always disabled in production to prevent leaking
        sensitive payment data into application logs.
        """
        return cls(
            base_url=PRODUCTION_BASE_URL,
            enable_logging=False,  # Never log in production
            enable_retry=enable_retry,
        )