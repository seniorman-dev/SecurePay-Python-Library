from core.client import SecurePayClient
from models import SecurePayApiResponse
from models.models import CreateDirectBillerRequest, CreateElectronicMandateRequest, CreateProductRequest, CustomerDetail, FundTransferRequest, NameInquiryRequest
from securepay.core.config import AuthType




_BASE = "/api/v2/direct-debit"


class DirectDebitServiceV2:
    """
    Provides access to the Direct Debit API endpoints.

    Instantiated automatically by SecurePayApi — do not create directly.
    Access via ``client.direct_debit_v2.<method>()``.
    """

    def __init__(self, client: SecurePayClient) -> None:
        self._client = client
        
        
    def create_mandate(
        self,
        account_number: str,
        bank_code: str,
        amount: float,
        payer_name: str,
        email: str,
        phone_number: str,
        address: str,
        start_date: str,
        end_date: str,
        narration: str,
        reference: str
        ) -> SecurePayApiResponse[dict]:

        raw = self._client.post(
            f"{_BASE}/create-mandate", 
            body={
                "accountNumber": account_number,
                "bankCode": bank_code,
                "amount": amount,
                "payerName": payer_name,
                "email": email,
                "phoneNumber": phone_number,
                "address": address,
                "startDate": start_date,
                "endDate": end_date,
                "narration": narration,
                "reference": reference
            },
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def get_manadate_status(self, mandate_code: str) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            f"{_BASE}/mandate-status/{mandate_code}",
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def list_mandates(self, status: str = "Active", page: int = 1, page_size: int = 10) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            f"{_BASE}/mandates?status={status}",
            params={
                "page": page,
                "pageSize": page_size
            },
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def list_manadate_debits(self, mandate_code: str, page: int = 1, page_size: int = 10) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            f"{_BASE}/mandate/{mandate_code}/debits",
            params={
                "page": page,
                "pageSize": page_size
            },
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def update_mandate_status(self, mandate_code: str, status: str = "PAUSED",) -> SecurePayApiResponse[dict]:
    
        raw = self._client.put(
            f"{_BASE}/mandate/{mandate_code}/status",
            body={
                "status": status
            },
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def check_balance_and_debit_eligibility(self, mandate_code: str, amount: float) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            f"{_BASE}/mandate/{mandate_code}/balance?amount={amount}",
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)


    def debit_active_mandate(
        self, mandate_code: str, 
        amount: float, 
        narration: str, 
        reference: str,
        beneficiary_nuban: str,
        beneficiary_nip_code: str,
        fee_bearer: str = "business",
        meta: dict = None
        ) -> SecurePayApiResponse[dict]:
        raw = self._client.post(
            f"{_BASE}/mandate/{mandate_code}/debit",
            body={
                "amount": amount,
                "narration": narration,
                "reference": reference,
                "beneficiary": {
                    "nuban": beneficiary_nuban,
                    "nipCode": beneficiary_nip_code
                },
                "feeBearer": fee_bearer,
                "meta": meta
            },
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
    
    
    def get_debit_status(self, reference: str) -> SecurePayApiResponse[dict]:
        raw = self._client.get(
            f"{_BASE}/debit/{reference}/status",
            auth=AuthType.API_KEY,
        )
        return SecurePayApiResponse[dict].model_validate(raw)
        
    
    
    