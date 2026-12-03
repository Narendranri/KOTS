
from sqlalchemy import (
    Column,
    Integer,
    String,
    CheckConstraint,
)
from backend.database import Base


class Employee(Base):
    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    full_name = Column(String(100), nullable=False)

    employee_code: str= Column(String(15), nullable=False)

    email = Column(String(150), unique=True, nullable=False, index=True)

    phone = Column(String(20), nullable=True)

    department = Column(String(100), nullable=False, index=True)
    company  = Column(String(30), nullable=False)

    pfnumber = Column(String(30), nullable=False)

    ESINumber = Column(String(30), nullable=False)

    accountnumber = Column(String(30), nullable=False)

    IFSCCode = Column(String(20), nullable=False)

    status = Column(String(20), default="Active", nullable=False)

    __table_args__ = (
        CheckConstraint(
            "status IN ('Active', 'Inactive')",
            name="check_employee_status",
        ),
    )
