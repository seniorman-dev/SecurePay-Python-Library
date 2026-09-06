from core.client import SecurePayClient
from models import SecurePayApiResponse
from securepay.core.config import AuthType




_BASE = "/api/v2/split-profile"



class SplitProfileService:
    
    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
    
    
    def get_merchant_split_profile(self,) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            path=f"{_BASE}",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
        
        
        
    def configure_failover_and_settlement_settings(
        self,
        account_number: str,
        bank_code: str,
        tPlusN: int,
        ) -> SecurePayApiResponse[dict]:
                
        raw = self._client.put(
            f"{_BASE}",
            body={
                "failover": { 
                    "accountNumber": account_number, 
                    "bankCode": bank_code
                },
                "tPlusN": tPlusN,
                "currency": "NGN"
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
        