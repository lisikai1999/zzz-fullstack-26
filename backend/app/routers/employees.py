from fastapi import APIRouter, HTTPException
from ..database import get_db
from ..models import EmployeeCreate, EmployeeUpdate, EmployeeOut, EmployeeInsuranceBaseSet, SpecialDeductionCreate, SpecialDeductionOut

router = APIRouter()


@router.get("")
def list_employees(status: str = "active"):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM employees WHERE status=? ORDER BY employee_no", (status,)
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("", status_code=201)
def create_employee(data: EmployeeCreate):
    with get_db() as conn:
        try:
            conn.execute(
                "INSERT INTO employees (employee_no, name, id_card, department, hire_date) VALUES (?, ?, ?, ?, ?)",
                (data.employee_no, data.name, data.id_card, data.department, data.hire_date),
            )
            row = conn.execute("SELECT * FROM employees WHERE employee_no=?", (data.employee_no,)).fetchone()
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    return dict(row)


@router.get("/{employee_id}")
def get_employee(employee_id: int):
    with get_db() as conn:
        row = conn.execute("SELECT * FROM employees WHERE id=?", (employee_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Employee not found")
    return dict(row)


@router.put("/{employee_id}")
def update_employee(employee_id: int, data: EmployeeUpdate):
    updates = {k: v for k, v in data.model_dump().items() if v is not None}
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    set_clause = ", ".join(f"{k}=?" for k in updates.keys())
    values = list(updates.values()) + [employee_id]
    with get_db() as conn:
        conn.execute(f"UPDATE employees SET {set_clause}, updated_at=datetime('now') WHERE id=?", values)
        row = conn.execute("SELECT * FROM employees WHERE id=?", (employee_id,)).fetchone()
    return dict(row)


@router.delete("/{employee_id}")
def delete_employee(employee_id: int):
    with get_db() as conn:
        conn.execute("UPDATE employees SET status='inactive' WHERE id=?", (employee_id,))
    return {"ok": True}


# --- Salary Values ---

@router.get("/{employee_id}/salary-values")
def get_salary_values(employee_id: int, month: str):
    with get_db() as conn:
        rows = conn.execute(
            """SELECT esv.*, si.name, si.code, si.category
            FROM employee_salary_values esv
            JOIN salary_items si ON esv.salary_item_id = si.id
            WHERE esv.employee_id=? AND esv.effective_month=?""",
            (employee_id, month),
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/{employee_id}/salary-values")
def set_salary_values(employee_id: int, values: list[dict]):
    with get_db() as conn:
        for v in values:
            conn.execute(
                """INSERT OR REPLACE INTO employee_salary_values
                (employee_id, salary_item_id, amount, effective_month)
                VALUES (?, ?, ?, ?)""",
                (employee_id, v["salary_item_id"], v["amount"], v["effective_month"]),
            )
    return {"ok": True}


# --- Insurance Base ---

@router.get("/{employee_id}/insurance-base")
def get_insurance_base(employee_id: int, month: str):
    with get_db() as conn:
        row = conn.execute(
            "SELECT * FROM employee_insurance_base WHERE employee_id=? AND effective_month<=? ORDER BY effective_month DESC LIMIT 1",
            (employee_id, month),
        ).fetchone()
    if not row:
        return None
    return dict(row)


@router.post("/{employee_id}/insurance-base")
def set_insurance_base(employee_id: int, data: EmployeeInsuranceBaseSet):
    with get_db() as conn:
        conn.execute(
            """INSERT OR REPLACE INTO employee_insurance_base
            (employee_id, insurance_base, housing_fund_base, effective_month)
            VALUES (?, ?, ?, ?)""",
            (employee_id, data.insurance_base, data.housing_fund_base, data.effective_month),
        )
    return {"ok": True}


# --- Special Deductions ---

@router.get("/{employee_id}/special-deductions")
def get_special_deductions(employee_id: int):
    with get_db() as conn:
        rows = conn.execute(
            "SELECT * FROM special_deductions WHERE employee_id=? ORDER BY id",
            (employee_id,),
        ).fetchall()
    return [dict(r) for r in rows]


@router.post("/{employee_id}/special-deductions", status_code=201)
def create_special_deduction(employee_id: int, data: SpecialDeductionCreate):
    with get_db() as conn:
        conn.execute(
            """INSERT INTO special_deductions
            (employee_id, deduction_type, monthly_amount, start_month, end_month, description)
            VALUES (?, ?, ?, ?, ?, ?)""",
            (employee_id, data.deduction_type, data.monthly_amount,
             data.start_month, data.end_month, data.description),
        )
        row = conn.execute("SELECT * FROM special_deductions WHERE employee_id=? ORDER BY id DESC LIMIT 1", (employee_id,)).fetchone()
    return dict(row)


@router.delete("/{employee_id}/special-deductions/{deduction_id}")
def delete_special_deduction(employee_id: int, deduction_id: int):
    with get_db() as conn:
        conn.execute("DELETE FROM special_deductions WHERE id=? AND employee_id=?", (deduction_id, employee_id))
    return {"ok": True}
