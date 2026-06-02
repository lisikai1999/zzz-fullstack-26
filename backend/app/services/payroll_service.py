import json
from decimal import Decimal
from ..database import get_db
from .tax_service import calculate_monthly_tax, _quantize
from .insurance_service import calculate_insurance


def get_monthly_special_deductions(employee_id: int, month: str) -> Decimal:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT monthly_amount FROM special_deductions
            WHERE employee_id=? AND start_month<=? AND (end_month IS NULL OR end_month>=?)""",
            (employee_id, month, month),
        ).fetchall()
    total = Decimal("0")
    for row in rows:
        total += Decimal(row["monthly_amount"])
    return total


def get_special_deduction_details(employee_id: int, month: str) -> list[dict]:
    with get_db() as conn:
        rows = conn.execute(
            """SELECT deduction_type, monthly_amount, description FROM special_deductions
            WHERE employee_id=? AND start_month<=? AND (end_month IS NULL OR end_month>=?)""",
            (employee_id, month, month),
        ).fetchall()
    return [{"type": r["deduction_type"], "amount": r["monthly_amount"], "description": r["description"]} for r in rows]


def generate_payslip(employee_id: int, month: str) -> dict:
    year = int(month[:4])
    month_num = int(month[5:7])

    with get_db() as conn:
        employee = conn.execute("SELECT * FROM employees WHERE id=?", (employee_id,)).fetchone()
        if not employee:
            raise ValueError(f"Employee {employee_id} not found")

        salary_values = conn.execute(
            """SELECT esv.amount, si.name, si.category, si.is_taxable, si.code
            FROM employee_salary_values esv
            JOIN salary_items si ON esv.salary_item_id = si.id
            WHERE esv.employee_id=? AND esv.effective_month=?
            ORDER BY si.sort_order""",
            (employee_id, month),
        ).fetchall()

    gross_income = Decimal("0")
    taxable_income_total = Decimal("0")
    income_items = []
    other_deductions_items = []
    other_deductions_total = Decimal("0")

    for sv in salary_values:
        amount = Decimal(sv["amount"])
        if sv["category"] == "income":
            gross_income += amount
            if sv["is_taxable"]:
                taxable_income_total += amount
            income_items.append({
                "name": sv["name"],
                "code": sv["code"],
                "amount": str(amount),
                "taxable": bool(sv["is_taxable"]),
            })
        else:
            other_deductions_total += amount
            other_deductions_items.append({
                "name": sv["name"],
                "code": sv["code"],
                "amount": str(amount),
            })

    insurance_result = calculate_insurance(employee_id, month)
    special_deduction_total = get_monthly_special_deductions(employee_id, month)
    special_deduction_details = get_special_deduction_details(employee_id, month)

    tax_result = calculate_monthly_tax(
        employee_id=employee_id,
        year=year,
        month=month_num,
        monthly_taxable_income=taxable_income_total,
        monthly_insurance_employee=insurance_result.total_employee,
        monthly_special_deductions=special_deduction_total,
    )

    net_salary = _quantize(
        gross_income - insurance_result.total_employee - tax_result.current_month_tax - other_deductions_total
    )
    employer_cost = _quantize(gross_income + insurance_result.total_employer)

    insurance_items = [
        {
            "code": item.code,
            "name": item.name,
            "base": str(item.base),
            "employee_rate": str(item.employee_rate),
            "employee_amount": str(item.employee_amount),
            "employer_rate": str(item.employer_rate),
            "employer_amount": str(item.employer_amount),
        }
        for item in insurance_result.items
    ]

    tax_breakdown = {
        "month": month_num,
        "steps": [
            {"label": "本月应税收入", "value": str(tax_result.monthly_taxable_income)},
            {"label": f"累计收入 (1-{month_num}月)", "value": str(tax_result.cumulative_income)},
            {"label": f"累计免税额 (5000×{month_num})", "value": str(tax_result.cumulative_tax_free)},
            {"label": "累计三险一金(个人)", "value": str(tax_result.cumulative_insurance)},
            {"label": "累计专项附加扣除", "value": str(tax_result.cumulative_special_deduction)},
            {"label": "累计应纳税所得额", "value": str(tax_result.cumulative_taxable_income)},
            {"label": "适用税率", "value": str(tax_result.applicable_rate)},
            {"label": "速算扣除数", "value": str(tax_result.quick_deduction)},
            {"label": "累计应纳税额", "value": str(tax_result.cumulative_tax)},
            {"label": "累计已预扣税额", "value": str(tax_result.previously_withheld)},
            {"label": "本月应扣税额", "value": str(tax_result.current_month_tax)},
        ],
        "applicable_rate": str(tax_result.applicable_rate),
        "quick_deduction": str(tax_result.quick_deduction),
        "current_month_tax": str(tax_result.current_month_tax),
    }

    detail = {
        "income_items": income_items,
        "insurance_items": insurance_items,
        "insurance_total_employee": str(insurance_result.total_employee),
        "insurance_total_employer": str(insurance_result.total_employer),
        "special_deductions": special_deduction_details,
        "tax_breakdown": tax_breakdown,
        "other_deductions": other_deductions_items,
    }

    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO payslips
            (employee_id, pay_month, gross_income, total_insurance_employee, total_insurance_employer,
             taxable_income, tax, other_deductions, net_salary, detail_json, employer_cost)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)""",
            (
                employee_id, month,
                str(gross_income),
                str(insurance_result.total_employee),
                str(insurance_result.total_employer),
                str(taxable_income_total),
                str(tax_result.current_month_tax),
                str(other_deductions_total),
                str(net_salary),
                json.dumps(detail, ensure_ascii=False),
                str(employer_cost),
            ),
        )

    return {
        "employee_id": employee_id,
        "employee_name": employee["name"],
        "employee_no": employee["employee_no"],
        "department": employee["department"],
        "pay_month": month,
        "gross_income": str(gross_income),
        "total_insurance_employee": str(insurance_result.total_employee),
        "total_insurance_employer": str(insurance_result.total_employer),
        "taxable_income": str(taxable_income_total),
        "tax": str(tax_result.current_month_tax),
        "other_deductions": str(other_deductions_total),
        "net_salary": str(net_salary),
        "employer_cost": str(employer_cost),
        "detail": detail,
    }


def batch_calculate(month: str) -> list[dict]:
    with get_db() as conn:
        employees = conn.execute(
            "SELECT id FROM employees WHERE status='active'"
        ).fetchall()

    results = []
    for emp in employees:
        try:
            result = generate_payslip(emp["id"], month)
            results.append(result)
        except Exception as e:
            results.append({"employee_id": emp["id"], "error": str(e)})
    return results
