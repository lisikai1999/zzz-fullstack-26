from fastapi import APIRouter
from ..database import get_db
from ..models import InsuranceConfigUpdate

router = APIRouter()


@router.get("/config")
def list_insurance_config():
    with get_db() as conn:
        rows = conn.execute("SELECT * FROM insurance_config ORDER BY id").fetchall()
    return [dict(r) for r in rows]


@router.put("/config/{config_id}")
def update_insurance_config(config_id: int, data: InsuranceConfigUpdate):
    updates = {k: v for k, v in data.model_dump().items() if v is not None}
    if not updates:
        return {"ok": True}
    set_clause = ", ".join(f"{k}=?" for k in updates.keys())
    values = list(updates.values()) + [config_id]
    with get_db() as conn:
        conn.execute(f"UPDATE insurance_config SET {set_clause} WHERE id=?", values)
        row = conn.execute("SELECT * FROM insurance_config WHERE id=?", (config_id,)).fetchone()
    return dict(row)
