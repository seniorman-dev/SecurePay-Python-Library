from core.client import SecurePayClient
from models import SecurePayApiResponse
from securepay.core.config import AuthType
from securepay.models.models import CustomerInfo





_BASE = "/api/v2/wallets"


class WalletService:

    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
    
    
    def create_wallet(
        self,
        customer_info: CustomerInfo,
        ) -> SecurePayApiResponse[dict]:
        
        raw = self._client.post( 
            f"{_BASE}/create",
            body=customer_info.to_api_dict(),
            auth=AuthType.API_KEY
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    
    def bulk_create_wallet(
        self,
        customer_info_array: list[CustomerInfo],
        ) -> SecurePayApiResponse[dict]:
            
        raw = self._client.postArray( 
            f"{_BASE}/bulk-create",
            body=[customer_info.to_api_dict() for customer_info in customer_info_array],
            auth=AuthType.API_KEY
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def get_wallets(
        self,
        status: str = "Active",
        )  -> SecurePayApiResponse[dict]:
        
        raw = self._client.get( 
            f"{_BASE}?status={status}",
            auth=AuthType.API_KEY
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    def get_wallet_by_id(
        self,
        id: str,
        )  -> SecurePayApiResponse[dict]:
            
        raw = self._client.get( 
            f"{_BASE}/{id}",
            auth=AuthType.API_KEY
        )
        return SecurePayApiResponse[dict].model_validate(raw)
        
    
    def get_wallet_transactions(
        self,
        id: str,
        )  -> SecurePayApiResponse[dict]:
            
        raw = self._client.get( 
            f"{_BASE}/{id}/transactions",
            auth=AuthType.API_KEY
        )
        return SecurePayApiResponse[dict].model_validate(raw)