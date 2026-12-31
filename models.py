
from sqlalchemy import (
    Column,
    Integer,
    String,
    Numeric,
    DateTime,
    ForeignKey,
    CheckConstraint,
    func
)

from sqlalchemy.orm import relationship

from database import Base


# =====================================
# EMPLOYEE MODEL (EXISTING)
# =====================================

class Employee(Base):

    __tablename__ = "employees"

    id = Column(Integer, primary_key=True, index=True)

    employee_code = Column(
        String(20),
        unique=True,
        nullable=False,
        index=True
    )

    first_name = Column(String(50), nullable=False)

    last_name = Column(String(50), nullable=False)

    email = Column(
        String(100),
        unique=True,
        nullable=False,
        index=True
    )

    department = Column(String(50), nullable=False)

    salary = Column(Numeric(12, 2), nullable=False)

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    __table_args__ = (
        CheckConstraint(
            "salary >= 0",
            name="check_salary_positive"
        ),
    )


# =====================================
# SUPPLIER MODEL
# =====================================

class Supplier(Base):

    __tablename__ = "suppliers"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    name = Column(
        String(100),
        nullable=False
    )

    email = Column(
        String(100),
        unique=True,
        nullable=True
    )

    phone = Column(
        String(20),
        nullable=False
    )

    address = Column(
        String(200),
        nullable=True
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # One supplier can supply many products
    products = relationship(
        "Product",
        back_populates="supplier"
    )

    # One supplier can be associated with many transactions
    transactions = relationship(
        "Transaction",
        back_populates="supplier"
    )


# =====================================
# PRODUCT MODEL
# =====================================

class Product(Base):

    __tablename__ = "products"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    product_code = Column(
        String(30),
        unique=True,
        nullable=False,
        index=True
    )

    name = Column(
        String(100),
        nullable=False,
        index=True
    )

    category = Column(
        String(50),
        nullable=False,
        index=True
    )

    price = Column(
        Numeric(12, 2),
        nullable=False
    )

    quantity = Column(
        Integer,
        nullable=False,
        default=0
    )

    # Foreign key connecting product with supplier
    supplier_id = Column(
        Integer,
        ForeignKey("suppliers.id"),
        nullable=False
    )

    created_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False
    )

    # Product belongs to one supplier
    supplier = relationship(
        "Supplier",
        back_populates="products"
    )

    # One product can have many stock transactions
    transactions = relationship(
        "Transaction",
        back_populates="product"
    )

    __table_args__ = (
        CheckConstraint(
            "price >= 0",
            name="check_product_price"
        ),

        CheckConstraint(
            "quantity >= 0",
            name="check_product_quantity"
        ),
    )


# =====================================
# TRANSACTION MODEL
# =====================================

class Transaction(Base):

    __tablename__ = "transactions"

    id = Column(
        Integer,
        primary_key=True,
        index=True
    )

    # Product involved in the transaction
    product_id = Column(
        Integer,
        ForeignKey("products.id"),
        nullable=False,
        index=True
    )

    # Supplier associated with stock IN (optional)
    supplier_id = Column(
        Integer,
        ForeignKey("suppliers.id"),
        nullable=True
    )

    transaction_type = Column(
        String(10),
        nullable=False
    )

    quantity = Column(
        Integer,
        nullable=False
    )

    transaction_date = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        nullable=False,
        index=True
    )

    # Transaction belongs to one product
    product = relationship(
        "Product",
        back_populates="transactions"
    )

    # Transaction can be associated with a supplier
    supplier = relationship(
        "Supplier",
        back_populates="transactions"
    )

    __table_args__ = (
        CheckConstraint(
            "quantity > 0",
            name="check_transaction_quantity"
        ),

        CheckConstraint(
            "transaction_type IN ('IN', 'OUT')",
            name="check_transaction_type"
        ),
    )
