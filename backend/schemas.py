
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class EmployeeCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=5, max_length=150)
    phone: str | None = None
    department: str

    pfnumber: str
    ESINumber: str
    accountnumber: str
    IFSCCode: str

    status: Literal["Active", "Inactive"] = "Active"


class EmployeeUpdate(BaseModel):
    full_name: str | None = Field(default=None, min_length=2)
    email: str | None = None
    phone: str | None = None
    department: str | None = None

    pfnumber: str | None = None
    ESINumber: str | None = None
    accountnumber: str | None = None
    IFSCCode: str | None = None

    status: Literal["Active", "Inactive"] | None = None


class EmployeeResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: str | None
    department: str

    pfnumber: str
    ESINumber: str
    accountnumber: str
    IFSCCode: str

    status: Literal["Active", "Inactive"]

    model_config = ConfigDict(from_attributes=True)

