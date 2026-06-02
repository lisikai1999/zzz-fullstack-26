from fastapi import APIRouter, HTTPException
from ..database import get_db
from ..models import SalaryItemCreate, SalaryItemUpdate

router = APIRouter()


@router.get("")
def list_salary_items():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM salary_items ORDER BY sort_order").fetchall()
    return [dict(r) for r in rows]


@router.post("", status_code=201)
def create_salary_item(data: SalaryItemCreate):
    with get_db() as conn:
        try:
            conn.execute(
                """INSERT INTO salary_items (code, name, category, is_taxable, is_insurance_base, sort_order, description)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (data.code, data.name, data.category, int(data.is_taxable),
                 int(data.is_insurance_base), data.sort_order, data.description),
            )
            row = conn.execute("SELECT * FROM salary_items WHERE code=?", (data.code,)).fetchone()
        except Exception as e:
            raise HTTPException(status_code=400, detail=str(e))
    return dict(row)


@router.put("/{item_id}")
def update_salary_item(item_id: int, data: SalaryItemUpdate):
    updates = {}
    for k, v in data.model_dump().items():
        if v is not None:
            if k in ("is_taxable", "is_insurance_base"):
                updates[k] = int(v)
            else:
                updates[k] = v
    if not updates:
        raise HTTPException(status_code=400, detail="No fields to update")
    set_clause = ", ".join(f"{k}=?" for k in updates.keys())
    values = list(updates.values()) + [item_id]
    with get_db() as conn:
        conn.execute(f"UPDATE salary_items SET {set_clause} WHERE id=?", values)
        row = conn.execute("SELECT * FROM salary_items WHERE id=?", (item_id,)).fetchone()
    return dict(row)


@router.delete("/{item_id}")
def delete_salary_item(item_id: int):
    with get_db() as conn:
        conn.execute("DELETE FROM salary_items WHERE id=?", (item_id,))
    return {"ok": True}
