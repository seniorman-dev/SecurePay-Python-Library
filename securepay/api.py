"""
Main entry point for the SecurePay Python library.

Instantiate SecurePayApi once and access all service modules
through its named properties.

Example::

    from securepay import SecurePayApi, SecurePayConfig

    # Staging (development)
    client = SecurePayApi(
        api_key="SP-PK-xxxx",
        config=SecurePayConfig.staging(enable_logging=True),
    )

    # Production
    client = SecurePayApi(
        api_key="SP-PK-xxxx",
        config=SecurePayConfig.production(),
    )

    # With bearer-token auth (needed for endpoints like the V2
    # split-payment routes that use Authorization: Bearer instead
    # of X-Api-Key)
    client = SecurePayApi(
        api_key="SP-PK-xxxx",
        access_token="eyJhbGciOi...",
        config=SecurePayConfig.staging(),
    )
    # Token can also be set/refreshed later:
    client.set_access_token("new_access_token_here")

    # Use as a context manager (auto-closes connection pool)
    with SecurePayApi(api_key="SP-PK-xxxx") as client:
        mandate = client.direct_debit.get_mandate("mnd_abc123")
"""

from typing import Any

from securepay.services.checkout import CheckoutService
from securepay.services.direct_debit_v2 import DirectDebitServiceV2
from securepay.services.key_management import KeyManagementService
from securepay.services.payment_service import PaymentService
from securepay.services.split_profiles import SplitProfileService
from securepay.services.split_rules import SplitRulesService
from securepay.services.sub_accounts import SubAccountService
from securepay.services.transfer import TransferService
from securepay.services.wallet_v2 import WalletService

from .core.client import SecurePayClient
from .core.config import SecurePayConfig
from .services.direct_debit import DirectDebitService


class SecurePayApi:
    """
    The main facade for the SecurePay API Python library.

    Provides access to all SecurePay service modules through
    clearly named properties. Manages the underlying HTTP client
    lifecycle.

    Args:
        api_key:      Your SecurePay public API key (from the Developer Console).
        config:       Optional :class:`SecurePayConfig`. Defaults to staging.
        access_token: Optional bearer access token for endpoints that require
            Authorization: Bearer auth (e.g. the V2 split-payment endpoints).
            Not required if you only call X-Api-Key-authenticated endpoints.
            Can also be set/refreshed later via :meth:`set_access_token`.

    Available services:
        - :attr:`direct_debit` — mandate creation, updates, status patching,
          cancellation, and collection initiation.
        - :attr:`checkout` — Checkout endpoints.
        - :attr:`key_management` — Key Management endpoints.
        - :attr:`transfers` — Transfer Service endpoints.
        - :attr:`wallet` — Wallet API endpoints.
        - :attr:`payment` — Payment API endpoints.
        - :attr:`split_profile` — Split Profile API endpoints.
        - :attr:`split_rules` — Split Rules API endpoints.
        - :attr:`sub_accounts` — Sub-Accounts API endpoints.
        - :attr:`direct_debit_v2` — Direct Debit V2 mandate and collection endpoints.
    """

    def __init__(
        self,
        api_key: str,
        config: SecurePayConfig | None = None,
        access_token: str | None = None,
    ) -> None:
        self._client = SecurePayClient(
            api_key=api_key,
            config=config or SecurePayConfig(),
            access_token=access_token,
        )
        self._initialise_services()

    def _initialise_services(self) -> None:
        # Future services wired in here:
        self._key_management = KeyManagementService(self._client)
        self._transfers = TransferService(self._client)
        self._direct_debit = DirectDebitService(self._client)
        self._checkout = CheckoutService(self._client)
        self._wallet = WalletService(self._client)
        self._payment = PaymentService(self._client)
        self._split_profile = SplitProfileService(self._client)
        self._split_rules = SplitRulesService(self._client)
        self._sub_accounts = SubAccountService(self._client)
        self._direct_debit_v2 = DirectDebitServiceV2(self._client)

    # Service Properties

    @property
    def direct_debit(self) -> DirectDebitService:
        """Access all Direct Debit mandate and collection endpoints."""
        return self._direct_debit

    @property
    def checkout(self) -> CheckoutService:
        """Access all Checkout endpoints."""
        return self._checkout

    @property
    def key_management(self) -> KeyManagementService:
        """Access all Key Management endpoints."""
        return self._key_management

    @property
    def transfers(self) -> TransferService:
        """Access all Transfer Service endpoints."""
        return self._transfers
    
    @property
    def wallet(self) -> WalletService:
        """Access all Wallet API endpoints."""
        return self._wallet
    
    @property
    def payment(self) -> PaymentService:
        """Access all Payment API endpoints."""
        return self._payment
    
    @property
    def split_profile(self) -> SplitProfileService:
        """Access all Split Profile API endpoints."""
        return self._split_profile
    
    @property
    def split_rules(self) -> SplitRulesService:
        """Access all Split Rules API endpoints."""
        return self._split_rules
    
    @property
    def sub_accounts(self) -> SubAccountService:
        """Access all Sub-Accounts API endpoints."""
        return self._sub_accounts
    
    @property
    def direct_debit_v2(self) -> DirectDebitServiceV2:
        """Access all Direct Debit V2 mandate and collection endpoints."""
        return self._direct_debit_v2
    
    

    # Auth

    def set_access_token(self, access_token: str) -> None:
        """
        Update/refresh the bearer access token used for
        Authorization-based endpoints (e.g. V2 split-payment routes).
        """
        self._client.set_access_token(access_token)

    # Context Manager Support

    def close(self) -> None:
        """Close the underlying HTTP connection pool."""
        self._client.close()

    def __enter__(self) -> "SecurePayApi":
        return self

    def __exit__(self, *args: Any) -> None:
        self.close()