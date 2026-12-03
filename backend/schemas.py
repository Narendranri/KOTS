
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    employee_code: str
    email: str = Field(min_length=5, max_length=150)
    phone: str | None = None
    department: str
    company : str 
    pfnumber: str
    ESINumber: str
    accountnumber: str
    IFSCCode: str

    status: Literal["Active", "Inactive"] = "Active"


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2)
    employee_code:str
    email: str | None = None
    phone: str | None = None
    department: str | None = None
    company: str
    pfnumber: str | None = None
    ESINumber: str | None = None
    accountnumber: str | None = None
    IFSCCode: str | None = None

    status: Literal["Active", "Inactive"] | None = None


class EmployeeResponse(BaseModel):
    id: int
    full_name: str
    employee_code: str
    email: str
    phone: str | None
    department: str
    company: str
    pfnumber: str
    ESINumber: str
    accountnumber: str
    IFSCCode: str

    status: Literal["Active", "Inactive"]

    model_config = ConfigDict(from_attributes=True)

