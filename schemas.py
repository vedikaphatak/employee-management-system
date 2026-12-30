
from datetime import datetime
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# Schema for creating a new employee
class EmployeeCreate(BaseModel):
    employee_code: str = Field(min_length=1, max_length=20)
    first_name: str = Field(min_length=2, max_length=50)
    last_name: str = Field(min_length=2, max_length=50)
    email: EmailStr
    department: str = Field(min_length=1, max_length=50)
    salary: float = Field(ge=0)


# Schema for updating employee details
class EmployeeUpdate(BaseModel):
    employee_code: str | None = Field(default=None, min_length=1, max_length=20)
    first_name: str | None = Field(default=None, min_length=2, max_length=50)
    last_name: str | None = Field(default=None, min_length=2, max_length=50)
    email: EmailStr | None = None
    department: str | None = Field(default=None, min_length=1, max_length=50)
    salary: float | None = Field(default=None, ge=0)


# Schema for returning employee details
class EmployeeResponse(BaseModel):
    id: int
    employee_code: str
    first_name: str
    last_name: str
    email: EmailStr
    department: str
    salary: float
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)
