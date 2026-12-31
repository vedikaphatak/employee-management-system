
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


# =====================================
# SUPPLIER SCHEMAS
# =====================================

class SupplierCreate(BaseModel):

    name: str = Field(min_length=2, max_length=100)

    email: EmailStr | None = None

    phone: str = Field(min_length=10, max_length=20)

    address: str | None = Field(
        default=None,
        max_length=200
    )


class SupplierUpdate(BaseModel):

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    email: EmailStr | None = None

    phone: str | None = Field(
        default=None,
        min_length=10,
        max_length=20
    )

    address: str | None = Field(
        default=None,
        max_length=200
    )


class SupplierResponse(BaseModel):

    id: int

    name: str

    email: EmailStr | None

    phone: str

    address: str | None

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =====================================
# PRODUCT SCHEMAS
# =====================================

from decimal import Decimal


class ProductCreate(BaseModel):

    product_code: str = Field(
        min_length=2,
        max_length=30
    )

    name: str = Field(
        min_length=2,
        max_length=100
    )

    category: str = Field(
        min_length=2,
        max_length=50
    )

    price: Decimal = Field(ge=0)

    quantity: int = Field(ge=0)

    supplier_id: int = Field(gt=0)


class ProductUpdate(BaseModel):

    product_code: str | None = Field(
        default=None,
        min_length=2,
        max_length=30
    )

    name: str | None = Field(
        default=None,
        min_length=2,
        max_length=100
    )

    category: str | None = Field(
        default=None,
        min_length=2,
        max_length=50
    )

    price: Decimal | None = Field(
        default=None,
        ge=0
    )

    quantity: int | None = Field(
        default=None,
        ge=0
    )

    supplier_id: int | None = Field(
        default=None,
        gt=0
    )


class ProductResponse(BaseModel):

    id: int

    product_code: str

    name: str

    category: str

    price: Decimal

    quantity: int

    supplier_id: int

    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


# =====================================
# STOCK MANAGEMENT SCHEMA
# =====================================

class StockMovementRequest(BaseModel):
    product_id: int = Field(gt=0)
    quantity: int = Field(gt=0)
