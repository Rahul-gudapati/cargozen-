from fastapi import APIRouter, Depends, HTTPException, Query
from typing import Optional
from app.api.deps import get_current_active_user
from app.core.database import execute_query, execute_one, execute_write
from app.models.schemas import (
    PaginatedResponse, MessageResponse, UserResponse,
    EmployeeCreate, EmployeeUpdate,
    AssetCreate, AssetUpdate,
    AbsenceCreate, AbsenceUpdate,
    ExpenseCreate, ExpenseUpdate,
    TimeSheetCreate, TimeSheetUpdate,
)
from app.api.security import require_permission
import math

router = APIRouter(prefix="/hr", tags=["HRM"])


def build_search_filter(search: Optional[str], fields: list[str]):
    conditions = ["1=1"]
    params = []
    if search:
        terms = ["%" + search + "%"] * len(fields)
        conditions.append("(" + " OR ".join([f"{field} ILIKE %s" for field in fields]) + ")")
        params.extend(terms)
    return " AND ".join(conditions), params


# ---------------------- Employees ----------------------
@router.get("/employees", response_model=PaginatedResponse)
async def list_employees(
    page: int = Query(1, ge=1),
    limit: int = Query(20, ge=1, le=100),
    search: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_active_user)
):
    where_clause, params = build_search_filter(search, [
        "employee_code", "first_name", "last_name", "email", "department", "role"
    ])
    offset = (page - 1) * limit

    count_row = execute_one(
        f"SELECT COUNT(*) AS cnt FROM employees WHERE {where_clause}",
        tuple(params)
    )
    total = count_row["cnt"] if count_row else 0

    rows = execute_query(
        f"""
        SELECT e.*, CONCAT(m.first_name, ' ', m.last_name) AS manager_name
        FROM employees e
        LEFT JOIN employees m ON m.employee_id = e.manager_id
        WHERE {where_clause}
        ORDER BY e.employee_id DESC
        LIMIT %s OFFSET %s""",
        tuple(params + [limit, offset])
    )

    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=math.ceil(total / limit) if total > 0 else 1
    )


@router.get("/employees/{employee_id}")
async def get_employee(employee_id: int, current_user: UserResponse = Depends(get_current_active_user)):
    row = execute_one(
        "SELECT * FROM employees WHERE employee_id = %s",
        (employee_id,)
    )
    if not row:
        raise HTTPException(status_code=404, detail="Employee not found")
    return row


@router.post("/employees", response_model=MessageResponse, status_code=201)
async def create_employee(payload: EmployeeCreate, current_user: UserResponse = Depends(get_current_active_user)):
    execute_one(
        """
        INSERT INTO employees (employee_code, first_name, last_name, email, phone,
            department, role, manager_id, date_of_joining, status, is_active, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        RETURNING employee_id""",
        (payload.employee_code, payload.first_name, payload.last_name, payload.email,
         payload.phone, payload.department, payload.role, payload.manager_id,
         payload.date_of_joining, payload.status, payload.is_active, current_user.user_id)
    )
    return MessageResponse(message="Employee created successfully")


@router.put("/employees/{employee_id}", response_model=MessageResponse)
async def update_employee(employee_id: int, payload: EmployeeUpdate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("employees", "update"))):
    execute_write(
        """
        UPDATE employees SET employee_code=%s, first_name=%s, last_name=%s, email=%s,
            phone=%s, department=%s, role=%s, manager_id=%s, date_of_joining=%s,
            status=%s, is_active=%s, updated_at=NOW()
        WHERE employee_id=%s""",
        (payload.employee_code, payload.first_name, payload.last_name, payload.email,
         payload.phone, payload.department, payload.role, payload.manager_id,
         payload.date_of_joining, payload.status, payload.is_active, employee_id)
    )
    return MessageResponse(message="Employee updated successfully")


@router.delete("/employees/{employee_id}", response_model=MessageResponse)
async def delete_employee(employee_id: int, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("employees", "delete"))):
    execute_write(
        "UPDATE employees SET is_active = FALSE, updated_at = NOW() WHERE employee_id = %s",
        (employee_id,)
    )
    return MessageResponse(message="Employee deactivated successfully")


# ---------------------- Assets ----------------------
@router.get("/assets/{asset_id}")
async def get_asset(asset_id: int, current_user: UserResponse = Depends(get_current_active_user)):
    row = execute_one("SELECT * FROM assets WHERE asset_id = %s", (asset_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Asset not found")
    return row


@router.post("/assets", response_model=MessageResponse, status_code=201)
async def create_asset(payload: AssetCreate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("assets", "create"))):
    execute_one(
        """
        INSERT INTO assets (asset_code, asset_name, asset_type, serial_number,
            assigned_to, status, purchase_date, is_active, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
        RETURNING asset_id""",
        (payload.asset_code, payload.asset_name, payload.asset_type,
         payload.serial_number, payload.assigned_to, payload.status,
         payload.purchase_date, payload.is_active, current_user.user_id)
    )
    return MessageResponse(message="Asset created successfully")


@router.put("/assets/{asset_id}", response_model=MessageResponse)
async def update_asset(asset_id: int, payload: AssetUpdate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("assets", "update"))):
    execute_write(
        """
        UPDATE assets SET asset_code=%s, asset_name=%s, asset_type=%s,
            serial_number=%s, assigned_to=%s, status=%s, purchase_date=%s,
            is_active=%s, updated_at=NOW()
        WHERE asset_id=%s""",
        (payload.asset_code, payload.asset_name, payload.asset_type,
         payload.serial_number, payload.assigned_to, payload.status,
         payload.purchase_date, payload.is_active, asset_id)
    )
    return MessageResponse(message="Asset updated successfully")


@router.delete("/assets/{asset_id}", response_model=MessageResponse)
async def delete_asset(asset_id: int, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("assets", "delete"))):
    execute_write("UPDATE assets SET is_active = FALSE, updated_at = NOW() WHERE asset_id = %s", (asset_id,))
    return MessageResponse(message="Asset deactivated successfully")


# ---------------------- Absence Management ----------------------
@router.get("/absence-management/{absence_id}")
async def get_absence(absence_id: int, current_user: UserResponse = Depends(get_current_active_user)):
    row = execute_one("SELECT * FROM employee_absences WHERE absence_id = %s", (absence_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Absence record not found")
    return row


@router.post("/absence-management", response_model=MessageResponse, status_code=201)
async def create_absence(payload: AbsenceCreate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("absence", "create"))):
    execute_one(
        """
        INSERT INTO employee_absences (employee_id, leave_type, start_date, end_date,
            status, reason, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING absence_id""",
        (payload.employee_id, payload.leave_type, payload.start_date, payload.end_date,
         payload.status, payload.reason, current_user.user_id)
    )
    return MessageResponse(message="Absence request created successfully")


@router.put("/absence-management/{absence_id}", response_model=MessageResponse)
async def update_absence(absence_id: int, payload: AbsenceUpdate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("absence", "update"))):
    execute_write(
        """
        UPDATE employee_absences SET employee_id=%s, leave_type=%s, start_date=%s,
            end_date=%s, status=%s, reason=%s, updated_at=NOW()
        WHERE absence_id=%s""",
        (payload.employee_id, payload.leave_type, payload.start_date,
         payload.end_date, payload.status, payload.reason, absence_id)
    )
    return MessageResponse(message="Absence request updated successfully")


@router.delete("/absence-management/{absence_id}", response_model=MessageResponse)
async def delete_absence(absence_id: int, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("absence", "delete"))):
    execute_write("UPDATE employee_absences SET status = 'CANCELLED', updated_at = NOW() WHERE absence_id = %s", (absence_id,))
    return MessageResponse(message="Absence request cancelled successfully")


# ---------------------- Expenses ----------------------
@router.get("/expenses/{expense_id}")
async def get_expense(expense_id: int, current_user: UserResponse = Depends(get_current_active_user)):
    row = execute_one("SELECT * FROM employee_expenses WHERE expense_id = %s", (expense_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Expense record not found")
    return row


@router.post("/expenses", response_model=MessageResponse, status_code=201)
async def create_expense(payload: ExpenseCreate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("expenses", "create"))):
    execute_one(
        """
        INSERT INTO employee_expenses (expense_no, employee_id, expense_type, expense_date,
            amount, currency, status, description, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING expense_id""",
        (payload.expense_no, payload.employee_id, payload.expense_type,
         payload.expense_date, payload.amount, payload.currency,
         payload.status, payload.description, current_user.user_id)
    )
    return MessageResponse(message="Expense created successfully")


@router.put("/expenses/{expense_id}", response_model=MessageResponse)
async def update_expense(expense_id: int, payload: ExpenseUpdate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("expenses", "update"))):
    execute_write(
        """
        UPDATE employee_expenses SET expense_no=%s, employee_id=%s, expense_type=%s,
            expense_date=%s, amount=%s, currency=%s, status=%s,
            description=%s, updated_at=NOW()
        WHERE expense_id=%s""",
        (payload.expense_no, payload.employee_id, payload.expense_type,
         payload.expense_date, payload.amount, payload.currency,
         payload.status, payload.description, expense_id)
    )
    return MessageResponse(message="Expense updated successfully")


@router.delete("/expenses/{expense_id}", response_model=MessageResponse)
async def delete_expense(expense_id: int, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("expenses", "delete"))):
    execute_write("UPDATE employee_expenses SET status = 'CANCELLED', updated_at = NOW() WHERE expense_id = %s", (expense_id,))
    return MessageResponse(message="Expense cancelled successfully")


# ---------------------- Time Sheets ----------------------
@router.get("/time-sheets/{timesheet_id}")
async def get_time_sheet(timesheet_id: int, current_user: UserResponse = Depends(get_current_active_user)):
    row = execute_one("SELECT * FROM time_sheets WHERE timesheet_id = %s", (timesheet_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Time sheet not found")
    return row


@router.post("/time-sheets", response_model=MessageResponse, status_code=201)
async def create_time_sheet(payload: TimeSheetCreate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("timesheets", "create"))):
    execute_one(
        """
        INSERT INTO time_sheets (timesheet_no, employee_id, week_start, submitted_date,
            status, notes, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING timesheet_id""",
        (payload.timesheet_no, payload.employee_id, payload.week_start,
         payload.submitted_date, payload.status, payload.notes, current_user.user_id)
    )
    return MessageResponse(message="Time sheet created successfully")


@router.put("/time-sheets/{timesheet_id}", response_model=MessageResponse)
async def update_time_sheet(timesheet_id: int, payload: TimeSheetUpdate, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("timesheets", "update"))):
    execute_write(
        """
        UPDATE time_sheets SET timesheet_no=%s, employee_id=%s, week_start=%s,
            submitted_date=%s, status=%s, notes=%s, updated_at=NOW()
        WHERE timesheet_id=%s""",
        (payload.timesheet_no, payload.employee_id, payload.week_start,
         payload.submitted_date, payload.status, payload.notes, timesheet_id)
    )
    return MessageResponse(message="Time sheet updated successfully")


@router.delete("/time-sheets/{timesheet_id}", response_model=MessageResponse)
async def delete_time_sheet(timesheet_id: int, current_user: UserResponse = Depends(get_current_active_user), permission: bool = Depends(require_permission("timesheets", "delete"))):
    execute_write("UPDATE time_sheets SET status = 'CANCELLED', updated_at = NOW() WHERE timesheet_id = %s", (timesheet_id,))
    return MessageResponse(message="Time sheet cancelled successfully")
