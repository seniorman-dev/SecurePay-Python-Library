from core.client import SecurePayClient
from models import SecurePayApiResponse
from securepay.core.config import AuthType





_BASE = "/api/v2/split-rules"




class SplitRulesService:
    
    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
    
    
    def preview_split_rule(
        self,
        value: float,
        type: str = "Percentage",
        sample_amounts: list[int] = [10000, 25000],
        basis: str = "gross"
        ) -> SecurePayApiResponse[dict]:
        raw = self._client.post(
            path=f"{_BASE}/preview",
            body={
               "rule": { 
                   "type": type, 
                   "value": value 
                },
               "basis": basis,
               "sampleAmounts": sample_amounts
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
        
        
        
    def create_or_update_split_override(
        self,
        sub_account_id: str,
        scope: int,
        splitType: int,
        value: float,
        valid_from: str = "2024-01-01T00:00:00Z",
        valid_until: str = "2024-12-31T23:59:59Z"
        ) -> SecurePayApiResponse[dict]:
                
        raw = self._client.post(
            f"{_BASE}/overrides",
            body={
               "subAccountId": sub_account_id,
               "scope": scope,
               "splitType": splitType,
               "value": value,
               "validFrom": valid_from,
               "validUntil": valid_until
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def get_split_override(
        self,
        sub_account_ref: str,
        ) -> SecurePayApiResponse[list]:
                
        raw = self._client.get(
            f"{_BASE}/overrides/{sub_account_ref}",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[list].model_validate(raw)
        