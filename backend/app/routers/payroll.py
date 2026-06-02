import json
from decimal import Decimal
from fastapi import APIRouter, HTTPException
from ..database import get_db
from ..models import PayrollCalculateRequest, BatchCalculateRequest, BonusCalculateRequest
from ..services.payroll_service import generate_payslip, batch_calculate
from ..services.bonus_service import calculate_bonus_optimization

router = APIRouter()


@router.post("/calculate")
def calculate_single(req: PayrollCalculateRequest):
    try:
        result = generate_payslip(req.employee_id, req.month)
        return result
    except ValueError as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/batch-calculate")
def calculate_batch(req: BatchCalculateRequest):
    results = batch_calculate(req.month)
    return {"month": req.month, "results": results, "count": len(results)}


@router.get("/payslips")
def list_payslips(month: str):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT p.*, e.name as employee_name, e.employee_no, e.department
            FROM payslips p JOIN employees e ON p.employee_id = e.id
            WHERE p.pay_month=? ORDER BY e.employee_no""",
            (month,),
        ).fetchall()
    results = []
    for r in rows:
        d = dict(r)
        d["detail"] = json.loads(d.pop("detail_json"))
        results.append(d)
    return results


@router.get("/payslips/{employee_id}")
def get_payslip(employee_id: int, month: str):
    with get_db() as conn:
        row = conn.execute(
            """SELECT p.*, e.name as employee_name, e.employee_no, e.department
            FROM payslips p JOIN employees e ON p.employee_id = e.id
            WHERE p.employee_id=? AND p.pay_month=?""",
            (employee_id, month),
        ).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Payslip not found")
    d = dict(row)
    d["detail"] = json.loads(d.pop("detail_json"))
    return d


@router.post("/bonus/calculate")
def calculate_bonus(req: BonusCalculateRequest):
    result = calculate_bonus_optimization(
        employee_id=req.employee_id,
        bonus_year=req.bonus_year,
        bonus_amount=Decimal(req.bonus_amount),
    )
    return {
        "employee_id": req.employee_id,
        "bonus_year": req.bonus_year,
        "bonus_amount": str(result.bonus_amount),
        "separate_tax": str(result.separate_tax),
        "consolidated_tax": str(result.consolidated_tax),
        "chosen_method": result.chosen_method,
        "final_tax": str(result.final_tax),
        "tax_saved": str(result.tax_saved),
    }
