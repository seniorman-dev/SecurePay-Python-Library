from core.client import SecurePayClient
from models import SecurePayApiResponse
from securepay.core.config import AuthType




_BASE = "/api/v2/subaccounts"



class SubAccountService:
    
    
    
    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
        
        
    def verify_account(
        self,
        account_number: str,
        bank_code: str,
    ) -> SecurePayApiResponse[dict]:
            
        raw = self._client.post(
            f"{_BASE}/verify-account",
            body={
              "accountNumber": account_number,
              "bankCode": bank_code
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def create_subaccount(
        self,
        business_name: str,
        business_mobile: str,
        account_type: str,
        country: str,
        account_number: str,
        bank_code: str,
        default_split: dict,
    ) -> SecurePayApiResponse[dict]:
        raw = self._client.post(
            f"{_BASE}",
            body={
               "businessName": business_name,
               "businessMobile": business_mobile,
               "accountType": account_type,
               "country": country,
               "accountNumber": account_number,
               "bankCode": bank_code,
               "defaultSplit": default_split
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def list_merchant_subaccounts(self,) -> SecurePayApiResponse[list]:
        raw = self._client.get(
            path=f"{_BASE}",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[list].model_validate(raw)
            
    def get_subaccounts_by_ref(self, ref: str) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            path=f"{_BASE}/{ref}",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def deactivate_subaccount(self, ref: str) -> SecurePayApiResponse[dict]:
        raw = self._client.patch(
            f"{_BASE}/{ref}/deactivate",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)