
from sqlalchemy.orm import Session
from sqlalchemy import func
from fastapi import HTTPException
from backend import models, schemas


def create_employee(db: Session, employee: schemas.EmployeeCreate):

    # Check duplicate email
    existing_employee = db.query(models.Employee).filter(
        models.Employee.email == employee.email
    ).first()

    if existing_employee:
        raise HTTPException(
            status_code=409,
            detail="Email already exists"
        )

    db_employee = models.Employee(**employee.model_dump())

    try:
        db.add(db_employee)
        db.commit()
        db.refresh(db_employee)

    except Exception:
        db.rollback()
        raise

    return db_employee


def get_employees(
    db: Session,
    search: str | None = None,
    company: str | None = None,
    status: str | None = None,
):
    query = db.query(models.Employee)

    if search:
        query = query.filter(
            models.Employee.full_name.ilike(f"%{search}%")
            | models.Employee.email.ilike(f"%{search}%")
        )

    if company:
        query = query.filter(
            models.Employee.company == company
        )

    if status:
        query = query.filter(models.Employee.status == status)

    return query.order_by(models.Employee.id.desc()).all()


def get_employee(db: Session, employee_id: int):
    return (
        db.query(models.Employee)
        .filter(models.Employee.id == employee_id)
        .first()
    )


def update_employee(
    db: Session,
    employee_id: int,
    employee_data: schemas.EmployeeUpdate,
):
    db_employee = get_employee(db, employee_id)

    if not db_employee:
        return None

    update_data = employee_data.model_dump(exclude_unset=True)

    for key, value in update_data.items():
        setattr(db_employee, key, value)

    db.commit()
    db.refresh(db_employee)

    return db_employee


def delete_employee(db: Session, employee_id: int):
    db_employee = get_employee(db, employee_id)

    if not db_employee:
        return False

    db.delete(db_employee)
    db.commit()

    return True


def get_dashboard_summary(db: Session):
    total = db.query(func.count(models.Employee.id)).scalar() or 0

    active = (
        db.query(func.count(models.Employee.id))
        .filter(models.Employee.status == "Active")
        .scalar()
        or 0
    )

    inactive = total - active

    average_salary = (
        db.query(func.avg(models.Employee.salary))
        .filter(models.Employee.status == "Active")
        .scalar()
        or 0
    )

    departments = (
        db.query(func.count(func.distinct(models.Employee.department)))
        .scalar()
        or 0
    )

    return {
        "total_employees": total,
        "active_employees": active,
        "inactive_employees": inactive,
        "total_departments": departments,
        "average_salary": round(float(average_salary), 2),
    }


def get_department_analytics(db: Session):
    results = (
        db.query(
            models.Employee.department,
            func.count(models.Employee.id).label("employee_count"),
            func.avg(models.Employee.salary).label("average_salary"),
        )
        .group_by(models.Employee.department)
        .all()
    )

    return [
        {
            "department": row.department,
            "employee_count": row.employee_count,
            "average_salary": round(float(row.average_salary or 0), 2),
        }
        for row in results
    ]
