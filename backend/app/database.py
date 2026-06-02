import sqlite3
from contextlib import contextmanager
from pathlib import Path

DATABASE_PATH = Path(__file__).parent.parent / "payroll.db"

SCHEMA = """
CREATE TABLE IF NOT EXISTS employees (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_no TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    id_card TEXT,
    department TEXT,
    hire_date TEXT,
    status TEXT DEFAULT 'active',
    created_at TEXT DEFAULT (datetime('now')),
    updated_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS salary_items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    code TEXT UNIQUE NOT NULL,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    is_taxable INTEGER DEFAULT 1,
    is_insurance_base INTEGER DEFAULT 0,
    sort_order INTEGER DEFAULT 0,
    description TEXT,
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS employee_salary_values (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    salary_item_id INTEGER NOT NULL,
    amount TEXT NOT NULL,
    effective_month TEXT NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    FOREIGN KEY (salary_item_id) REFERENCES salary_items(id),
    UNIQUE(employee_id, salary_item_id, effective_month)
);

CREATE TABLE IF NOT EXISTS insurance_config (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT NOT NULL,
    code TEXT UNIQUE NOT NULL,
    employee_rate TEXT NOT NULL,
    employer_rate TEXT NOT NULL,
    base_min TEXT,
    base_max TEXT,
    effective_date TEXT NOT NULL,
    city TEXT DEFAULT '全国',
    created_at TEXT DEFAULT (datetime('now'))
);

CREATE TABLE IF NOT EXISTS employee_insurance_base (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    insurance_base TEXT NOT NULL,
    housing_fund_base TEXT NOT NULL,
    effective_month TEXT NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    UNIQUE(employee_id, effective_month)
);

CREATE TABLE IF NOT EXISTS special_deductions (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    deduction_type TEXT NOT NULL,
    monthly_amount TEXT NOT NULL,
    start_month TEXT NOT NULL,
    end_month TEXT,
    description TEXT,
    FOREIGN KEY (employee_id) REFERENCES employees(id)
);

CREATE TABLE IF NOT EXISTS tax_cumulative (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    tax_year INTEGER NOT NULL,
    tax_month INTEGER NOT NULL,
    cumulative_income TEXT NOT NULL,
    cumulative_tax_free TEXT NOT NULL,
    cumulative_insurance TEXT NOT NULL,
    cumulative_special_deduction TEXT NOT NULL,
    cumulative_taxable_income TEXT NOT NULL,
    cumulative_tax TEXT NOT NULL,
    cumulative_withheld TEXT NOT NULL,
    current_month_tax TEXT NOT NULL,
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    UNIQUE(employee_id, tax_year, tax_month)
);

CREATE TABLE IF NOT EXISTS annual_bonus (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    bonus_year INTEGER NOT NULL,
    bonus_amount TEXT NOT NULL,
    separate_tax TEXT,
    consolidated_tax TEXT,
    chosen_method TEXT,
    final_tax TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    UNIQUE(employee_id, bonus_year)
);

CREATE TABLE IF NOT EXISTS payslips (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    employee_id INTEGER NOT NULL,
    pay_month TEXT NOT NULL,
    gross_income TEXT NOT NULL,
    total_insurance_employee TEXT NOT NULL,
    total_insurance_employer TEXT NOT NULL,
    taxable_income TEXT NOT NULL,
    tax TEXT NOT NULL,
    other_deductions TEXT NOT NULL,
    net_salary TEXT NOT NULL,
    detail_json TEXT NOT NULL,
    employer_cost TEXT NOT NULL,
    created_at TEXT DEFAULT (datetime('now')),
    FOREIGN KEY (employee_id) REFERENCES employees(id),
    UNIQUE(employee_id, pay_month)
);
"""

DEFAULT_SALARY_ITEMS = [
    ("base_salary", "基本工资", "income", 1, 1, 1),
    ("performance", "绩效工资", "income", 1, 1, 2),
    ("position_allowance", "岗位津贴", "income", 1, 0, 3),
    ("meal_allowance", "餐补", "income", 0, 0, 4),
    ("transport_allowance", "交通补贴", "income", 1, 0, 5),
    ("overtime_pay", "加班费", "income", 1, 0, 6),
    ("attendance_deduct", "考勤扣款", "deduction", 0, 0, 10),
]

DEFAULT_INSURANCE_CONFIG = [
    ("养老保险", "pension", "0.08", "0.16", "3613", "33891", "2024-01-01"),
    ("医疗保险", "medical", "0.02", "0.098", "3613", "33891", "2024-01-01"),
    ("失业保险", "unemployment", "0.005", "0.005", "3613", "33891", "2024-01-01"),
    ("工伤保险", "injury", "0", "0.004", "3613", "33891", "2024-01-01"),
    ("生育保险", "maternity", "0", "0.008", "3613", "33891", "2024-01-01"),
    ("住房公积金", "housing_fund", "0.12", "0.12", "2500", "34188", "2024-01-01"),
]


def get_connection() -> sqlite3.Connection:
    conn = sqlite3.connect(str(DATABASE_PATH))
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL")
    conn.execute("PRAGMA foreign_keys=ON")
    return conn


@contextmanager
def get_db():
    conn = get_connection()
    try:
        yield conn
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()


def init_db():
    with get_db() as conn:
        conn.executescript(SCHEMA)
        cursor = conn.execute("SELECT COUNT(*) FROM salary_items")
        if cursor.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO salary_items (code, name, category, is_taxable, is_insurance_base, sort_order) VALUES (?, ?, ?, ?, ?, ?)",
                DEFAULT_SALARY_ITEMS,
            )
        cursor = conn.execute("SELECT COUNT(*) FROM insurance_config")
        if cursor.fetchone()[0] == 0:
            conn.executemany(
                "INSERT INTO insurance_config (name, code, employee_rate, employer_rate, base_min, base_max, effective_date) VALUES (?, ?, ?, ?, ?, ?, ?)",
                DEFAULT_INSURANCE_CONFIG,
            )
