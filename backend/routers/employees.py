
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from backend.database import get_db
from backend import crud, schemas

router = APIRouter(prefix="/employees", tags=["Employees"])


@router.post("/", response_model=schemas.EmployeeResponse, status_code=201)
def create_employee(
    employee: schemas.EmployeeCreate,
    db: Session = Depends(get_db),
):
    return crud.create_employee(db, employee)


@router.get("/", response_model=list[schemas.EmployeeResponse])
def list_employees(
    search: str | None = None,
    department: str | None = None,
    status: str | None = None,
    db: Session = Depends(get_db),
):
    return crud.get_employees(db, search, department, status)


@router.get("/{employee_id}", response_model=schemas.EmployeeResponse)
def employee_details(
    employee_id: int,
    db: Session = Depends(get_db),
):
    employee = crud.get_employee(db, employee_id)

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")

    return employee


@router.put("/{employee_id}", response_model=schemas.EmployeeResponse)
def edit_employee(
    employee_id: int,
    employee: schemas.EmployeeUpdate,
    db: Session = Depends(get_db),
):
    updated = crud.update_employee(db, employee_id, employee)

    if not updated:
        raise HTTPException(status_code=404, detail="Employee not found")

    return updated


@router.delete("/{employee_id}")
def remove_employee(
    employee_id: int,
    db: Session = Depends(get_db),
):
    deleted = crud.delete_employee(db, employee_id)

    if not deleted:
        raise HTTPException(status_code=404, detail="Employee not found")

    return {"message": "Employee deleted successfully"}


analytics_router = APIRouter(prefix="/analytics", tags=["Analytics"])


@analytics_router.get("/summary")
def dashboard_summary(db: Session = Depends(get_db)):
    return crud.get_dashboard_summary(db)


@analytics_router.get("/departments")
def department_analytics(db: Session = Depends(get_db)):
    return crud.get_department_analytics(db)
