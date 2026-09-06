from typing import Any

import httpx
from tenacity import (
    retry,
    retry_if_exception,
    stop_after_attempt,
    wait_exponential,
)

from .config import AuthType, SecurePayConfig          # NEW: import AuthType
from .exceptions import (
    SecurePayConflictError,
    SecurePayException,
    SecurePayNetworkError,
    SecurePayNotFoundError,
    SecurePayRateLimitError,
    SecurePayServerError,
    SecurePayUnauthorizedError,
    SecurePayValidationError,
)
from .logger import log_error, log_request, log_response, setup_logging


def _is_retryable(exc: BaseException) -> bool:
    if isinstance(exc, SecurePayNetworkError):
        return True
    if isinstance(exc, SecurePayServerError):
        return True
    return False


class SecurePayClient:
    """
    Args:
        api_key:      Your SecurePay public API key (used for X-Api-Key endpoints).
        config:       Optional SecurePayConfig instance. Defaults to staging.
        access_token: Optional bearer access token (used for Authorization: Bearer
                       endpoints, e.g. the V2 split-payment routes). Can also be
                       set/refreshed later via set_access_token().
    """

    def __init__(
        self,
        api_key: str,
        config: SecurePayConfig | None = None,
        access_token: str | None = None,          # NEW
    ) -> None:
        self._api_key = api_key
        self._access_token = access_token          # NEW
        self._config = config or SecurePayConfig()
        self._logging_enabled = self._config.enable_logging

        setup_logging(self._config.enable_logging)

        self._http = httpx.Client(
            base_url=self._config.base_url,
            timeout=self._config.timeout,
        )

    def set_access_token(self, access_token: str) -> None:   # NEW
        """Update/refresh the bearer token used for Authorization-based endpoints."""
        self._access_token = access_token

    # ── Public HTTP Methods ────────────────────────────────────────────────────
    # Each now accepts `auth: AuthType = AuthType.API_KEY` so callers opt into
    # bearer auth per-request without needing a second client instance.

    def get(
        self,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a GET request to the given path."""
        return self._request("GET", path, params=params, auth=auth)

    def post(
        self,
        path: str,
        *,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a POST request with an optional JSON body."""
        return self._request("POST", path, body=body, auth=auth)

    def postArray(
        self,
        path: str,
        *,
        body: list[Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a POST request with an optional ARRAY/LIST body."""
        return self._request("POST", path, body=body, auth=auth)

    def put(
        self,
        path: str,
        *,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a PUT request with an optional JSON body."""
        return self._request("PUT", path, body=body, auth=auth)

    def patch(
        self,
        path: str,
        *,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a PATCH request with an optional JSON body."""
        return self._request("PATCH", path, body=body, auth=auth)

    def delete(
        self,
        path: str,
        *,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        """Send a DELETE request with an optional JSON body."""
        return self._request("DELETE", path, body=body, auth=auth)

    def close(self) -> None:
        self._http.close()

    def __enter__(self) -> "SecurePayClient":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()

    # ── Internal ───────────────────────────────────────────────────────────────

    def _build_headers(self, auth: AuthType) -> dict[str, str]:   # CHANGED: takes auth
        """
        Builds the required headers for a SecurePay API request, dispatching
        to the correct SecurePayConfig builder based on the endpoint's auth
        scheme:
            - AuthType.API_KEY  -> X-Api-Key   (config.build_headers)
            - AuthType.BEARER   -> Authorization: Bearer (config.build_bearer_headers)
        """
        if auth is AuthType.BEARER:
            if not self._access_token:
                raise SecurePayException(
                    message=(
                        "This endpoint requires bearer auth but no access_token "
                        "was set on the client. Pass access_token= to the "
                        "constructor or call set_access_token()."
                    ),
                    status_code=0,
                )
            return self._config.build_bearer_headers(self._access_token)
        return self._config.build_headers(self._api_key)

    def _request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        if self._config.enable_retry:
            return self._request_with_retry(method, path, params=params, body=body, auth=auth)
        return self._execute_request(method, path, params=params, body=body, auth=auth)

    def _request_with_retry(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        @retry(
            retry=retry_if_exception(_is_retryable),
            stop=stop_after_attempt(self._config.max_retries),
            wait=wait_exponential(multiplier=1, min=1, max=8),
            reraise=True,
        )
        def _do() -> dict[str, Any]:
            return self._execute_request(method, path, params=params, body=body, auth=auth)

        return _do()

    def _execute_request(
        self,
        method: str,
        path: str,
        *,
        params: dict[str, Any] | None = None,
        body: dict[str, Any] | None = None,
        auth: AuthType = AuthType.API_KEY,        # NEW
    ) -> dict[str, Any]:
        headers = self._build_headers(auth)       # CHANGED: pass auth through

        if self._logging_enabled:
            log_request(method, path, headers, body)

        try:
            response = self._http.request(
                method=method,
                url=path,
                params=params,
                json=body,
                headers=headers,
            )
        except httpx.TimeoutException as exc:
            raise SecurePayNetworkError(
                "Request timed out. The SecurePay server did not respond in time."
            ) from exc
        except httpx.ConnectError as exc:
            raise SecurePayNetworkError(
                "Connection failed. Unable to reach the SecurePay server."
            ) from exc
        except httpx.RequestError as exc:
            raise SecurePayNetworkError(str(exc)) from exc

        if self._logging_enabled:
            log_response(response.status_code, path, response.text)

        return self._handle_response(response)

    # _handle_response unchanged
    