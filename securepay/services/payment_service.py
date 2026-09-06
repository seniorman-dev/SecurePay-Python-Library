from core.client import SecurePayClient
from models import SecurePayApiResponse
from securepay.core.config import AuthType





_BASE = "/api/v2/payments"




class PaymentService:
    
    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
        
    
    def initiate_split_payment(
        self,
        amount: float,
        reference: str = "trx-ref",
        splits: list[dict] = [
            {
               "subAccountId": "SUB-ACCOUNT-001",
               "type": 0,
               "value": 0.4
            }
        ],
        
        ) -> SecurePayApiResponse[str]:
        raw = self._client.post(
            path=f"{_BASE}/initiate",
            body={
                "amount": amount,
                "currency": "NGN",
                "reference": reference,
                "splits": splits
            },
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[str].model_validate(raw)
    
    
    def confirm_collection_payment(
        self,
        collectionReference: str = "collection-ref",
        ) -> SecurePayApiResponse[dict]:
        raw = self._client.post(
            path=f"{_BASE}/{collectionReference}/confirm",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def get_collection_payment(
        self,
        collectionReference: str = "collection-ref",
        ) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            path=f"{_BASE}/{collectionReference}",
            auth=AuthType.BEARER,
        )
        return SecurePayApiResponse[dict].model_validate(raw)