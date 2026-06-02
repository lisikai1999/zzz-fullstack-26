from decimal import Decimal
from typing import Optional
from pydantic import BaseModel, field_validator, field_serializer


class DecimalModel(BaseModel):
    class Config:
        json_encoders = {Decimal: lambda v: str(v)}


# --- Employee ---

class EmployeeCreate(BaseModel):
    employee_no: str
    name: str
    id_card: Optional[str] = None
    department: Optional[str] = None
    hire_date: Optional[str] = None


class EmployeeUpdate(BaseModel):
    name: Optional[str] = None
    id_card: Optional[str] = None
    department: Optional[str] = None
    hire_date: Optional[str] = None
    status: Optional[str] = None


class EmployeeOut(BaseModel):
    id: int
    employee_no: str
    name: str
    id_card: Optional[str] = None
    department: Optional[str] = None
    hire_date: Optional[str] = None
    status: str


# --- Salary Items ---

class SalaryItemCreate(BaseModel):
    code: str
    name: str
    category: str
    is_taxable: bool = True
    is_insurance_base: bool = False
    sort_order: int = 0
    description: Optional[str] = None


class SalaryItemUpdate(BaseModel):
    name: Optional[str] = None
    category: Optional[str] = None
    is_taxable: Optional[bool] = None
    is_insurance_base: Optional[bool] = None
    sort_order: Optional[int] = None
    description: Optional[str] = None


class SalaryItemOut(BaseModel):
    id: int
    code: str
    name: str
    category: str
    is_taxable: bool
    is_insurance_base: bool
    sort_order: int
    description: Optional[str] = None


# --- Employee Salary Values ---

class SalaryValueSet(BaseModel):
    salary_item_id: int
    amount: str
    effective_month: str

    @field_validator("amount")
    @classmethod
    def validate_amount(cls, v: str) -> str:
        Decimal(v)
        return v


class SalaryValueBatch(BaseModel):
    employee_id: int
    values: list[SalaryValueSet]


# --- Insurance Config ---

class InsuranceConfigOut(BaseModel):
    id: int
    name: str
    code: str
    employee_rate: str
    employer_rate: str
    base_min: Optional[str] = None
    base_max: Optional[str] = None
    effective_date: str
    city: str


class InsuranceConfigUpdate(BaseModel):
    employee_rate: Optional[str] = None
    employer_rate: Optional[str] = None
    base_min: Optional[str] = None
    base_max: Optional[str] = None


class EmployeeInsuranceBaseSet(BaseModel):
    insurance_base: str
    housing_fund_base: str
    effective_month: str

    @field_validator("insurance_base", "housing_fund_base")
    @classmethod
    def validate_base(cls, v: str) -> str:
        Decimal(v)
        return v


# --- Special Deductions ---

class SpecialDeductionCreate(BaseModel):
    deduction_type: str
    monthly_amount: str
    start_month: str
    end_month: Optional[str] = None
    description: Optional[str] = None

    @field_validator("monthly_amount")
    @classmethod
    def validate_amount(cls, v: str) -> str:
        Decimal(v)
        return v


class SpecialDeductionOut(BaseModel):
    id: int
    employee_id: int
    deduction_type: str
    monthly_amount: str
    start_month: str
    end_month: Optional[str] = None
    description: Optional[str] = None


# --- Payroll ---

class PayrollCalculateRequest(BaseModel):
    employee_id: int
    month: str


class BatchCalculateRequest(BaseModel):
    month: str


class TaxStep(BaseModel):
    label: str
    value: str


class TaxBreakdown(BaseModel):
    month: int
    steps: list[TaxStep]
    applicable_rate: str
    quick_deduction: str
    current_month_tax: str


class InsuranceDetail(BaseModel):
    code: str
    name: str
    base: str
    employee_rate: str
    employee_amount: str
    employer_rate: str
    employer_amount: str


class PayslipDetail(BaseModel):
    income_items: list[dict]
    insurance_items: list[InsuranceDetail]
    insurance_total_employee: str
    insurance_total_employer: str
    special_deductions: list[dict]
    tax_breakdown: TaxBreakdown
    other_deductions: list[dict]


class PayslipOut(BaseModel):
    id: int
    employee_id: int
    employee_name: Optional[str] = None
    employee_no: Optional[str] = None
    department: Optional[str] = None
    pay_month: str
    gross_income: str
    total_insurance_employee: str
    total_insurance_employer: str
    taxable_income: str
    tax: str
    other_deductions: str
    net_salary: str
    employer_cost: str
    detail: Optional[PayslipDetail] = None


# --- Bonus ---

class BonusCalculateRequest(BaseModel):
    employee_id: int
    bonus_year: int
    bonus_amount: str

    @field_validator("bonus_amount")
    @classmethod
    def validate_amount(cls, v: str) -> str:
        Decimal(v)
        return v


class BonusResult(BaseModel):
    employee_id: int
    bonus_year: int
    bonus_amount: str
    separate_tax: str
    consolidated_tax: str
    chosen_method: str
    final_tax: str
    tax_saved: str


# --- Statistics ---

class CostSummary(BaseModel):
    month: str
    total_gross: str
    total_insurance_employee: str
    total_insurance_employer: str
    total_tax: str
    total_net_salary: str
    total_employer_cost: str
    employee_count: int


class DepartmentCost(BaseModel):
    department: str
    employee_count: int
    total_gross: str
    total_employer_cost: str
    avg_salary: str


class MonthlyTrend(BaseModel):
    month: str
    total_gross: str
    total_net: str
    total_employer_cost: str
