from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from ..database import get_db

TAX_THRESHOLD = Decimal("5000")

TAX_BRACKETS = [
    (Decimal("36000"), Decimal("0.03"), Decimal("0")),
    (Decimal("144000"), Decimal("0.10"), Decimal("2520")),
    (Decimal("300000"), Decimal("0.20"), Decimal("16920")),
    (Decimal("420000"), Decimal("0.25"), Decimal("31920")),
    (Decimal("660000"), Decimal("0.30"), Decimal("52920")),
    (Decimal("960000"), Decimal("0.35"), Decimal("85920")),
    (None, Decimal("0.45"), Decimal("181920")),
]


@dataclass
class TaxCalculationResult:
    month: int
    monthly_taxable_income: Decimal
    cumulative_income: Decimal
    cumulative_tax_free: Decimal
    cumulative_insurance: Decimal
    cumulative_special_deduction: Decimal
    cumulative_taxable_income: Decimal
    applicable_rate: Decimal
    quick_deduction: Decimal
    cumulative_tax: Decimal
    previously_withheld: Decimal
    current_month_tax: Decimal


def _find_bracket(cumulative_taxable_income: Decimal) -> tuple[Decimal, Decimal]:
    for upper_bound, rate, quick_deduction in TAX_BRACKETS:
        if upper_bound is None or cumulative_taxable_income <= upper_bound:
            return rate, quick_deduction
    return TAX_BRACKETS[-1][1], TAX_BRACKETS[-1][2]


def _quantize(v: Decimal) -> Decimal:
    return v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def get_previous_cumulative(employee_id: int, year: int, month: int):
    if month < 1:
        return None
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM tax_cumulative WHERE employee_id=? AND tax_year=? AND tax_month=?",
            (employee_id, year, month),
        ).fetchone()
    return row


def save_cumulative_record(
    employee_id: int,
    year: int,
    month: int,
    result: TaxCalculationResult,
):
    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO tax_cumulative
            (employee_id, tax_year, tax_month, cumulative_income, cumulative_tax_free,
             cumulative_insurance, cumulative_special_deduction, cumulative_taxable_income,
             cumulative_tax, cumulative_withheld, current_month_tax)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                employee_id,
                year,
                month,
                str(result.cumulative_income),
                str(result.cumulative_tax_free),
                str(result.cumulative_insurance),
                str(result.cumulative_special_deduction),
                str(result.cumulative_taxable_income),
                str(result.cumulative_tax),
                str(result.previously_withheld + result.current_month_tax),
                str(result.current_month_tax),
            ),
        )


def calculate_monthly_tax(
    employee_id: int,
    year: int,
    month: int,
    monthly_taxable_income: Decimal,
    monthly_insurance_employee: Decimal,
    monthly_special_deductions: Decimal,
) -> TaxCalculationResult:
    prev = get_previous_cumulative(employee_id, year, month - 1)

    if prev is None:
        prev_cumulative_income = Decimal("0")
        prev_cumulative_insurance = Decimal("0")
        prev_cumulative_special = Decimal("0")
        prev_cumulative_withheld = Decimal("0")
    else:
        prev_cumulative_income = Decimal(prev["cumulative_income"])
        prev_cumulative_insurance = Decimal(prev["cumulative_insurance"])
        prev_cumulative_special = Decimal(prev["cumulative_special_deduction"])
        prev_cumulative_withheld = Decimal(prev["cumulative_withheld"])

    cumulative_income = prev_cumulative_income + monthly_taxable_income
    cumulative_tax_free = TAX_THRESHOLD * month
    cumulative_insurance = prev_cumulative_insurance + monthly_insurance_employee
    cumulative_special = prev_cumulative_special + monthly_special_deductions

    cumulative_taxable_income = max(
        cumulative_income - cumulative_tax_free - cumulative_insurance - cumulative_special,
        Decimal("0"),
    )

    rate, quick_deduction = _find_bracket(cumulative_taxable_income)
    cumulative_tax = _quantize(cumulative_taxable_income * rate - quick_deduction)
    cumulative_tax = max(cumulative_tax, Decimal("0"))

    current_month_tax = max(cumulative_tax - prev_cumulative_withheld, Decimal("0"))

    result = TaxCalculationResult(
        month=month,
        monthly_taxable_income=monthly_taxable_income,
        cumulative_income=cumulative_income,
        cumulative_tax_free=cumulative_tax_free,
        cumulative_insurance=cumulative_insurance,
        cumulative_special_deduction=cumulative_special,
        cumulative_taxable_income=cumulative_taxable_income,
        applicable_rate=rate,
        quick_deduction=quick_deduction,
        cumulative_tax=cumulative_tax,
        previously_withheld=prev_cumulative_withheld,
        current_month_tax=current_month_tax,
    )

    save_cumulative_record(employee_id, year, month, result)
    return result


def calculate_annual_tax(annual_taxable_income: Decimal) -> Decimal:
    if annual_taxable_income <= Decimal("0"):
        return Decimal("0")
    rate, qd = _find_bracket(annual_taxable_income)
    return _quantize(annual_taxable_income * rate - qd)
