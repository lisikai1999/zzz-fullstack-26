from decimal import Decimal
from fastapi import APIRouter
from ..database import get_db

router = APIRouter()


@router.get("/cost-summary")
def cost_summary(month: str):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM payslips WHERE pay_month=?", (month,)
        ).fetchall()

    if not rows:
        return {
            "month": month,
            "total_gross": "0",
            "total_insurance_employee": "0",
            "total_insurance_employer": "0",
            "total_tax": "0",
            "total_net_salary": "0",
            "total_employer_cost": "0",
            "employee_count": 0,
        }

    total_gross = Decimal("0")
    total_ins_emp = Decimal("0")
    total_ins_er = Decimal("0")
    total_tax = Decimal("0")
    total_net = Decimal("0")
    total_cost = Decimal("0")

    for r in rows:
        total_gross += Decimal(r["gross_income"])
        total_ins_emp += Decimal(r["total_insurance_employee"])
        total_ins_er += Decimal(r["total_insurance_employer"])
        total_tax += Decimal(r["tax"])
        total_net += Decimal(r["net_salary"])
        total_cost += Decimal(r["employer_cost"])

    return {
        "month": month,
        "total_gross": str(total_gross),
        "total_insurance_employee": str(total_ins_emp),
        "total_insurance_employer": str(total_ins_er),
        "total_tax": str(total_tax),
        "total_net_salary": str(total_net),
        "total_employer_cost": str(total_cost),
        "employee_count": len(rows),
    }


@router.get("/department-cost")
def department_cost(month: str):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT e.department, p.gross_income, p.employer_cost
            FROM payslips p JOIN employees e ON p.employee_id = e.id
            WHERE p.pay_month=?""",
            (month,),
        ).fetchall()

    dept_map: dict[str, dict] = {}
    for r in rows:
        dept = r["department"] or "未分组"
        if dept not in dept_map:
            dept_map[dept] = {"count": 0, "gross": Decimal("0"), "cost": Decimal("0")}
        dept_map[dept]["count"] += 1
        dept_map[dept]["gross"] += Decimal(r["gross_income"])
        dept_map[dept]["cost"] += Decimal(r["employer_cost"])

    results = []
    for dept, data in dept_map.items():
        avg = (data["gross"] / data["count"]).quantize(Decimal("0.01"))
        results.append({
            "department": dept,
            "employee_count": data["count"],
            "total_gross": str(data["gross"]),
            "total_employer_cost": str(data["cost"]),
            "avg_salary": str(avg),
        })
    return results


@router.get("/trends")
def trends(start: str, end: str):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT pay_month, gross_income, net_salary, employer_cost
            FROM payslips WHERE pay_month>=? AND pay_month<=? ORDER BY pay_month""",
            (start, end),
        ).fetchall()

    month_map: dict[str, dict] = {}
    for r in rows:
        m = r["pay_month"]
        if m not in month_map:
            month_map[m] = {"gross": Decimal("0"), "net": Decimal("0"), "cost": Decimal("0")}
        month_map[m]["gross"] += Decimal(r["gross_income"])
        month_map[m]["net"] += Decimal(r["net_salary"])
        month_map[m]["cost"] += Decimal(r["employer_cost"])

    return [
        {
            "month": m,
            "total_gross": str(d["gross"]),
            "total_net": str(d["net"]),
            "total_employer_cost": str(d["cost"]),
        }
        for m, d in sorted(month_map.items())
    ]
