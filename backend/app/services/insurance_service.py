from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from ..database import get_db


@dataclass
class InsuranceItem:
    code: str
    name: str
    base: Decimal
    employee_rate: Decimal
    employee_amount: Decimal
    employer_rate: Decimal
    employer_amount: Decimal


@dataclass
class InsuranceResult:
    items: list[InsuranceItem]
    total_employee: Decimal
    total_employer: Decimal


def _quantize(v: Decimal) -> Decimal:
    return v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def calculate_insurance(employee_id: int, month: str) -> InsuranceResult:
    with get_db() as conn:
        base_row = conn.execute(
            "SELECT * FROM employee_insurance_base WHERE employee_id=? AND effective_month<=? ORDER BY effective_month DESC LIMIT 1",
            (employee_id, month),
        ).fetchone()

        configs = conn.execute(
            "SELECT * FROM insurance_config ORDER BY id"
        ).fetchall()

    if not base_row:
        return InsuranceResult(items=[], total_employee=Decimal("0"), total_employer=Decimal("0"))

    insurance_base = Decimal(base_row["insurance_base"])
    housing_fund_base = Decimal(base_row["housing_fund_base"])

    items = []
    total_employee = Decimal("0")
    total_employer = Decimal("0")

    for cfg in configs:
        if cfg["code"] == "housing_fund":
            raw_base = housing_fund_base
        else:
            raw_base = insurance_base

        base_min = Decimal(cfg["base_min"]) if cfg["base_min"] else Decimal("0")
        base_max = Decimal(cfg["base_max"]) if cfg["base_max"] else Decimal("9999999")
        effective_base = max(min(raw_base, base_max), base_min)

        emp_rate = Decimal(cfg["employee_rate"])
        er_rate = Decimal(cfg["employer_rate"])
        emp_amount = _quantize(effective_base * emp_rate)
        er_amount = _quantize(effective_base * er_rate)

        items.append(InsuranceItem(
            code=cfg["code"],
            name=cfg["name"],
            base=effective_base,
            employee_rate=emp_rate,
            employee_amount=emp_amount,
            employer_rate=er_rate,
            employer_amount=er_amount,
        ))

        total_employee += emp_amount
        total_employer += er_amount

    return InsuranceResult(items=items, total_employee=total_employee, total_employer=total_employer)
