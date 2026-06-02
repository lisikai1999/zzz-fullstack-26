from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .database import init_db
from .routers import employees, salary_items, insurance, payroll, statistics


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="薪酬计算引擎", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(employees.router, prefix="/api/employees", tags=["employees"])
app.include_router(salary_items.router, prefix="/api/salary-items", tags=["salary-items"])
app.include_router(insurance.router, prefix="/api/insurance", tags=["insurance"])
app.include_router(payroll.router, prefix="/api/payroll", tags=["payroll"])
app.include_router(statistics.router, prefix="/api/statistics", tags=["statistics"])


@app.get("/api/health")
def health():
    return {"status": "ok"}
