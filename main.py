
import csv
import io
import pandas as pd

from fastapi import (
    FastAPI,
    Depends,
    HTTPException,
    UploadFile,
    File
)
from fastapi.responses import StreamingResponse
from inventory.routes import router as inventory_router
from pydantic import ValidationError
from sqlalchemy import func
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from logging_config import logger
from database import Base, engine, get_db
from models import Employee
from schemas import EmployeeCreate, EmployeeUpdate, EmployeeResponse


# DATABASE TABLE CREATION
Base.metadata.create_all(bind=engine)


# FASTAPI APPLICATION
app = FastAPI(
    title="Employee Management System",
    description="Employee CRUD and Search API using FastAPI and PostgreSQL",
    version="1.0.0"
)
app.include_router(inventory_router)

# HOME ROUTE
@app.get("/")
def home():
    logger.info("Home route accessed")
    return {
        "message": "Employee Management System API is running"
    }


# CREATE EMPLOYEE
@app.post(
    "/employees",
    response_model=EmployeeResponse,
    status_code=201
)
def create_employee(
    employee: EmployeeCreate,
    db: Session = Depends(get_db)
):
    new_employee = Employee(**employee.model_dump())

    try:
        db.add(new_employee)
        db.commit()
        db.refresh(new_employee)

        logger.info(
            f"Employee created successfully: {new_employee.employee_code}"
        )

        return new_employee

    except IntegrityError:
        db.rollback()

        logger.warning("Duplicate employee creation attempted")

        raise HTTPException(
            status_code=409,
            detail="Employee code or email already exists"
        )


# GET ALL EMPLOYEES
@app.get(
    "/employees",
    response_model=list[EmployeeResponse]
)
def get_employees(db: Session = Depends(get_db)):
    employees = db.query(Employee).all()

    logger.info(
        f"Employee list accessed. Total records: {len(employees)}"
    )

    return employees


# SEARCH EMPLOYEES
@app.get(
    "/employees/search",
    response_model=list[EmployeeResponse]
)
def search_employees(
    name: str | None = None,
    department: str | None = None,
    employee_code: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Employee)

    if name:
        query = query.filter(
            (Employee.first_name.ilike(f"%{name}%")) |
            (Employee.last_name.ilike(f"%{name}%"))
        )

    if department:
        query = query.filter(
            Employee.department.ilike(f"%{department}%")
        )

    if employee_code:
        query = query.filter(
            Employee.employee_code.ilike(f"%{employee_code}%")
        )

    results = query.all()

    logger.info(
        f"Employee search performed. Results: {len(results)}"
    )

    return results


# IMPORT EMPLOYEES FROM CSV OR EXCEL
@app.post("/employees/import")
def import_employees(
    file: UploadFile = File(...),
    db: Session = Depends(get_db)
):
    filename = (file.filename or "").lower()

    try:
        if filename.endswith(".csv"):
            df = pd.read_csv(file.file)

        elif filename.endswith((".xlsx", ".xls")):
            df = pd.read_excel(file.file)

        else:
            logger.warning("Unsupported employee import file format")
            raise HTTPException(
                status_code=400,
                detail="Only CSV and Excel files are allowed"
            )

    except HTTPException:
        raise

    except Exception:
        logger.exception("Unable to read employee import file")
        raise HTTPException(
            status_code=400,
            detail="Unable to read the uploaded file"
        )

    required_columns = {
        "employee_code",
        "first_name",
        "last_name",
        "email",
        "department",
        "salary"
    }

    if not required_columns.issubset(set(df.columns)):
        logger.warning("Employee import file is missing required columns")
        raise HTTPException(
            status_code=400,
            detail="File is missing required columns"
        )

    imported_employees = []
    errors = []

    seen_codes = set()
    seen_emails = set()

    for index, row in df.iterrows():
        row_number = index + 2

        try:
            data = row.where(pd.notna(row), None).to_dict()

            employee = EmployeeCreate.model_validate(data)

            if (
                employee.employee_code in seen_codes
                or employee.email in seen_emails
            ):
                raise ValueError(
                    "Duplicate employee in uploaded file"
                )

            existing = db.query(Employee).filter(
                (Employee.employee_code == employee.employee_code) |
                (Employee.email == employee.email)
            ).first()

            if existing:
                raise ValueError(
                    "Employee code or email already exists in database"
                )

            seen_codes.add(employee.employee_code)
            seen_emails.add(employee.email)

            imported_employees.append(
                Employee(**employee.model_dump())
            )

        except (ValidationError, ValueError) as error:
            errors.append({
                "row": row_number,
                "error": str(error)
            })

    try:
        db.add_all(imported_employees)
        db.commit()

        logger.info(
            f"Employee import completed. Imported: {len(imported_employees)}, "
            f"Skipped: {len(errors)}"
        )

    except IntegrityError:
        db.rollback()

        logger.exception("Database error during employee import")

        raise HTTPException(
            status_code=409,
            detail="Duplicate employee record detected during import"
        )

    return {
        "message": "Employee import completed",
        "imported_count": len(imported_employees),
        "skipped_count": len(errors),
        "errors": errors
    }


# EXPORT EMPLOYEES TO CSV
@app.get("/employees/export")
def export_employees(
    department: str | None = None,
    db: Session = Depends(get_db)
):
    query = db.query(Employee)

    if department:
        query = query.filter(
            Employee.department.ilike(f"%{department}%")
        )

    employees = query.all()

    logger.info(
        f"CSV export completed. Records exported: {len(employees)}"
    )

    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow([
        "employee_code",
        "first_name",
        "last_name",
        "email",
        "department",
        "salary"
    ])

    for employee in employees:
        writer.writerow([
            employee.employee_code,
            employee.first_name,
            employee.last_name,
            employee.email,
            employee.department,
            employee.salary
        ])

    output.seek(0)

    return StreamingResponse(
        iter([output.getvalue()]),
        media_type="text/csv",
        headers={
            "Content-Disposition":
            "attachment; filename=employees_export.csv"
        }
    )


# DEPARTMENT-WISE EMPLOYEE REPORT
@app.get("/reports/departments")
def department_report(db: Session = Depends(get_db)):
    results = (
        db.query(
            Employee.department,
            func.count(Employee.id).label("employee_count"),
            func.avg(Employee.salary).label("average_salary")
        )
        .group_by(Employee.department)
        .all()
    )

    report = []

    for row in results:
        report.append({
            "department": row.department,
            "employee_count": row.employee_count,
            "average_salary": round(
                float(row.average_salary or 0), 2
            )
        })

    logger.info("Department-wise employee report generated")

    return {
        "message": "Department report generated successfully",
        "total_departments": len(report),
        "departments": report
    }


# GET SINGLE EMPLOYEE
@app.get(
    "/employees/{employee_id}",
    response_model=EmployeeResponse
)
def get_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        logger.warning(
            f"Employee not found. ID: {employee_id}"
        )
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    logger.info(f"Employee retrieved. ID: {employee_id}")

    return employee


# UPDATE EMPLOYEE
@app.put(
    "/employees/{employee_id}",
    response_model=EmployeeResponse
)
def update_employee(
    employee_id: int,
    employee_data: EmployeeUpdate,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        logger.warning(
            f"Employee update failed. ID not found: {employee_id}"
        )
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    update_data = employee_data.model_dump(
        exclude_unset=True
    )

    for key, value in update_data.items():
        setattr(employee, key, value)

    try:
        db.commit()
        db.refresh(employee)

        logger.info(
            f"Employee updated successfully: {employee.employee_code}"
        )

        return employee

    except IntegrityError:
        db.rollback()

        logger.warning(
            f"Duplicate employee details during update. ID: {employee_id}"
        )

        raise HTTPException(
            status_code=409,
            detail="Employee code or email already exists"
        )


# DELETE EMPLOYEE
@app.delete("/employees/{employee_id}")
def delete_employee(
    employee_id: int,
    db: Session = Depends(get_db)
):
    employee = db.query(Employee).filter(
        Employee.id == employee_id
    ).first()

    if not employee:
        logger.warning(
            f"Employee deletion failed. ID not found: {employee_id}"
        )
        raise HTTPException(
            status_code=404,
            detail="Employee not found"
        )

    employee_code = employee.employee_code

    db.delete(employee)
    db.commit()

    logger.info(
        f"Employee deleted successfully: {employee_code}"
    )

    return {
        "message": "Employee deleted successfully"
    }
