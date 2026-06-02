from decimal import Decimal, ROUND_HALF_UP
from dataclasses import dataclass
from .tax_service import calculate_annual_tax
from ..database import get_db

BONUS_BRACKETS = [
    (Decimal("3000"), Decimal("0.03"), Decimal("0")),
    (Decimal("12000"), Decimal("0.10"), Decimal("210")),
    (Decimal("25000"), Decimal("0.20"), Decimal("1410")),
    (Decimal("35000"), Decimal("0.25"), Decimal("2660")),
    (Decimal("55000"), Decimal("0.30"), Decimal("4410")),
    (Decimal("80000"), Decimal("0.35"), Decimal("7160")),
    (None, Decimal("0.45"), Decimal("15160")),
]


@dataclass
class BonusOptimizationResult:
    bonus_amount: Decimal
    separate_tax: Decimal
    consolidated_tax: Decimal
    chosen_method: str
    final_tax: Decimal
    tax_saved: Decimal


def _quantize(v: Decimal) -> Decimal:
    return v.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)


def _find_bonus_bracket(monthly_equiv: Decimal) -> tuple[Decimal, Decimal]:
    for upper_bound, rate, quick_deduction in BONUS_BRACKETS:
        if upper_bound is None or monthly_equiv <= upper_bound:
            return rate, quick_deduction
    return BONUS_BRACKETS[-1][1], BONUS_BRACKETS[-1][2]


def _get_annual_taxable_income(employee_id: int, year: int) -> Decimal:
    """Get the annual cumulative taxable income without bonus from tax_cumulative records."""
    with get_db() as conn:
        row = conn.execute(
            "SELECT cumulative_taxable_income FROM tax_cumulative WHERE employee_id=? AND tax_year=? AND tax_month=12",
            (employee_id, year),
        ).fetchone()
        if row:
            return Decimal(row["cumulative_taxable_income"])
        row = conn.execute(
            "SELECT cumulative_taxable_income, tax_month FROM tax_cumulative WHERE employee_id=? AND tax_year=? ORDER BY tax_month DESC LIMIT 1",
            (employee_id, year),
        ).fetchone()
        if row:
            return Decimal(row["cumulative_taxable_income"])
    return Decimal("0")


def calculate_bonus_optimization(
    employee_id: int,
    bonus_year: int,
    bonus_amount: Decimal,
) -> BonusOptimizationResult:
    monthly_equiv = _quantize(bonus_amount / Decimal("12"))
    rate_a, qd_a = _find_bonus_bracket(monthly_equiv)
    tax_separate = max(_quantize(bonus_amount * rate_a - qd_a), Decimal("0"))

    annual_taxable = _get_annual_taxable_income(employee_id, bonus_year)
    tax_without_bonus = calculate_annual_tax(annual_taxable)
    tax_with_bonus = calculate_annual_tax(annual_taxable + bonus_amount)
    tax_consolidated = max(tax_with_bonus - tax_without_bonus, Decimal("0"))

    if tax_separate <= tax_consolidated:
        chosen = "separate"
        final_tax = tax_separate
    else:
        chosen = "consolidated"
        final_tax = tax_consolidated

    tax_saved = abs(tax_separate - tax_consolidated)

    result = BonusOptimizationResult(
        bonus_amount=bonus_amount,
        separate_tax=tax_separate,
        consolidated_tax=tax_consolidated,
        chosen_method=chosen,
        final_tax=final_tax,
        tax_saved=tax_saved,
    )

    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO annual_bonus
            (employee_id, bonus_year, bonus_amount, separate_tax, consolidated_tax, chosen_method, final_tax)
            VALUES (?, ?, ?, ?, ?, ?, ?)""",
            (employee_id, bonus_year, str(bonus_amount), str(tax_separate),
             str(tax_consolidated), chosen, str(final_tax)),
        )

    return result
