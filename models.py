
from sqlalchemy import Column, Integer, String, Numeric, DateTime, CheckConstraint, func

from database import Base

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
        CheckConstraint("salary >= 0", name="check_salary_positive"),
    )