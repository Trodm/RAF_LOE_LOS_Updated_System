from pydantic import BaseModel, Field
from typing import Optional, Dict, Any, List

class CaseCreate(BaseModel):
    reference: str
    claimant_name: str
    matter_type: str = "LOE"
    attorney: Optional[str] = None

class LOEInputs(BaseModel):
    case_id: int
    pre_morbid_annual_income: float = 0
    post_morbid_annual_income: float = 0
    past_years: float = 0
    future_years: float = 0
    annual_escalation: float = 0.06
    discount_rate: float = 0.045
    past_contingency: float = 0.05
    future_contingency: float = 0.15
    retirement_age: int = 65
    notes: Optional[str] = None

class Beneficiary(BaseModel):
    name: str
    relationship: str
    support_share: float = Field(0.0, description="Share as decimal, e.g. 0.25")
    dependency_years: float = 0

class LOSInputs(BaseModel):
    case_id: int
    deceased_annual_income: float = 0
    spouse_income: float = 0
    past_years: float = 0
    future_escalation: float = 0.06
    discount_rate: float = 0.045
    contingency: float = 0.10
    beneficiaries: List[Beneficiary] = []
    notes: Optional[str] = None

class ReportRequest(BaseModel):
    case_id: int
    calculation_id: int
    report_type: str = "LOE"
