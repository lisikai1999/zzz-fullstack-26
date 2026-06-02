import sys
import os
from decimal import Decimal
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import init_db, get_db, DATABASE_PATH
from app.services.tax_service import calculate_monthly_tax, calculate_annual_tax, _find_bracket
from app.services.bonus_service import calculate_bonus_optimization
from app.services.insurance_service import calculate_insurance


def setup_module():
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()
    init_db()
    with get_db() as conn:
        conn.execute(
            "INSERT INTO employees (employee_no, name, department, hire_date) VALUES (?, ?, ?, ?)",
            ("EMP001", "张三", "技术部", "2024-01-01"),
        )
        conn.execute(
            "INSERT INTO employee_insurance_base (employee_id, insurance_base, housing_fund_base, effective_month) VALUES (?, ?, ?, ?)",
            (1, "10000", "10000", "2024-01"),
        )


def teardown_module():
    if DATABASE_PATH.exists():
        DATABASE_PATH.unlink()


def test_find_bracket():
    rate, qd = _find_bracket(Decimal("30000"))
    assert rate == Decimal("0.03")
    assert qd == Decimal("0")

    rate, qd = _find_bracket(Decimal("36000"))
    assert rate == Decimal("0.03")

    rate, qd = _find_bracket(Decimal("36001"))
    assert rate == Decimal("0.10")
    assert qd == Decimal("2520")

    rate, qd = _find_bracket(Decimal("1000000"))
    assert rate == Decimal("0.45")


def test_simple_monthly_tax():
    """Employee earns 10000/month, insurance 2280 (pension 800 + medical 200 + unemploy 50 + housing 1200 + maternity 0 + injury 0 = 2250 approximately)."""
    result = calculate_monthly_tax(
        employee_id=1,
        year=2024,
        month=1,
        monthly_taxable_income=Decimal("10000"),
        monthly_insurance_employee=Decimal("2250"),
        monthly_special_deductions=Decimal("0"),
    )
    # Cumulative taxable = 10000 - 5000 - 2250 = 2750
    assert result.cumulative_taxable_income == Decimal("2750")
    # Tax = 2750 * 3% = 82.50
    assert result.current_month_tax == Decimal("82.50")
    assert result.applicable_rate == Decimal("0.03")


def test_cumulative_tax_month2():
    """Second month should accumulate correctly."""
    with get_db() as conn:
        conn.execute("DELETE FROM tax_cumulative WHERE employee_id=1 AND tax_year=2025")

    calculate_monthly_tax(
        employee_id=1, year=2025, month=1,
        monthly_taxable_income=Decimal("15000"),
        monthly_insurance_employee=Decimal("2250"),
        monthly_special_deductions=Decimal("1000"),
    )
    result2 = calculate_monthly_tax(
        employee_id=1, year=2025, month=2,
        monthly_taxable_income=Decimal("15000"),
        monthly_insurance_employee=Decimal("2250"),
        monthly_special_deductions=Decimal("1000"),
    )
    # Cumulative income = 30000, tax_free = 10000, insurance = 4500, special = 2000
    # Cumulative taxable = 30000 - 10000 - 4500 - 2000 = 13500
    assert result2.cumulative_taxable_income == Decimal("13500")
    assert result2.applicable_rate == Decimal("0.03")
    # Cumulative tax = 13500 * 3% = 405
    assert result2.cumulative_tax == Decimal("405.00")
    # Month 1 tax = 6750 * 3% = 202.50
    # Month 2 tax = 405 - 202.50 = 202.50
    assert result2.current_month_tax == Decimal("202.50")


def test_bracket_crossing():
    """High income crosses from 3% to 10% bracket mid-year."""
    with get_db() as conn:
        conn.execute("DELETE FROM tax_cumulative WHERE employee_id=1 AND tax_year=2026")

    results = []
    for m in range(1, 7):
        r = calculate_monthly_tax(
            employee_id=1, year=2026, month=m,
            monthly_taxable_income=Decimal("30000"),
            monthly_insurance_employee=Decimal("2250"),
            monthly_special_deductions=Decimal("0"),
        )
        results.append(r)

    # Month 1: cumulative taxable = 30000-5000-2250 = 22750, rate 3%, tax=682.50
    assert results[0].current_month_tax == Decimal("682.50")

    # By month 2: cumulative taxable = 45500, crosses 36000 into 10% bracket
    assert results[1].cumulative_taxable_income == Decimal("45500")
    assert results[1].applicable_rate == Decimal("0.10")
    # Cumulative tax = 45500*10% - 2520 = 2030
    # Previously withheld = 682.50
    # Month 2 tax = 2030 - 682.50 = 1347.50
    assert results[1].current_month_tax == Decimal("1347.50")


def test_negative_taxable_income():
    """When deductions exceed income, taxable income floors at 0."""
    with get_db() as conn:
        conn.execute("DELETE FROM tax_cumulative WHERE employee_id=1 AND tax_year=2027")

    result = calculate_monthly_tax(
        employee_id=1, year=2027, month=1,
        monthly_taxable_income=Decimal("4000"),
        monthly_insurance_employee=Decimal("2000"),
        monthly_special_deductions=Decimal("3000"),
    )
    # 4000 - 5000 - 2000 - 3000 = -6000 -> floor to 0
    assert result.cumulative_taxable_income == Decimal("0")
    assert result.current_month_tax == Decimal("0")


def test_annual_tax():
    tax = calculate_annual_tax(Decimal("100000"))
    # 100000 * 10% - 2520 = 7480
    assert tax == Decimal("7480.00")

    tax = calculate_annual_tax(Decimal("0"))
    assert tax == Decimal("0")


def test_bonus_separate_better():
    """When income is low, separate taxation for bonus is usually better."""
    with get_db() as conn:
        conn.execute("DELETE FROM tax_cumulative WHERE employee_id=1 AND tax_year=2028")
        # Simulate a year with low income (small cumulative taxable)
        conn.execute(
            """INSERT INTO tax_cumulative
            (employee_id, tax_year, tax_month, cumulative_income, cumulative_tax_free,
             cumulative_insurance, cumulative_special_deduction, cumulative_taxable_income,
             cumulative_tax, cumulative_withheld, current_month_tax)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (1, 2028, 12, "120000", "60000", "27000", "0", "33000", "990", "990", "82.50"),
        )

    result = calculate_bonus_optimization(
        employee_id=1, bonus_year=2028, bonus_amount=Decimal("36000"),
    )
    # Separate: 36000/12=3000, bracket 3%, tax = 36000*3% = 1080
    assert result.separate_tax == Decimal("1080.00")
    # Consolidated: annual_taxable = 33000, with bonus = 69000
    # tax_without = 33000*3% = 990
    # tax_with = 69000*10% - 2520 = 4380
    # consolidated tax = 4380 - 990 = 3390
    assert result.consolidated_tax == Decimal("3390.00")
    assert result.chosen_method == "separate"
    assert result.final_tax == Decimal("1080.00")


def test_insurance_calculation():
    result = calculate_insurance(1, "2024-01")
    # Employee has base 10000
    # pension: 10000*8% = 800, medical: 10000*2%=200, unemployment: 10000*0.5%=50
    # injury: 0, maternity: 0, housing_fund: 10000*12%=1200
    # Total employee: 800+200+50+0+0+1200 = 2250
    assert result.total_employee == Decimal("2250.00")
    assert len(result.items) == 6


if __name__ == "__main__":
    setup_module()
    try:
        test_find_bracket()
        print("PASS: test_find_bracket")
        test_simple_monthly_tax()
        print("PASS: test_simple_monthly_tax")
        test_cumulative_tax_month2()
        print("PASS: test_cumulative_tax_month2")
        test_bracket_crossing()
        print("PASS: test_bracket_crossing")
        test_negative_taxable_income()
        print("PASS: test_negative_taxable_income")
        test_annual_tax()
        print("PASS: test_annual_tax")
        test_bonus_separate_better()
        print("PASS: test_bonus_separate_better")
        test_insurance_calculation()
        print("PASS: test_insurance_calculation")
        print("\nAll tests passed!")
    finally:
        teardown_module()
