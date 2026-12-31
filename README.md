# Employee and Inventory Management System

A backend application built using **Python, FastAPI, SQLAlchemy and PostgreSQL**. This project includes an Employee Management REST API and a separate menu-driven Inventory Management System.

## Project Overview

The project contains two modules:

1. **Employee Management System:** Manages employee records through REST APIs.
2. **Inventory Management System:** Manages suppliers, products, stock movements and inventory reports through a Python command-line interface.

Both modules use PostgreSQL and SQLAlchemy ORM for database operations.

---

# 1. Employee Management System

## Features

- Employee CRUD operations.
- PostgreSQL database integration using SQLAlchemy ORM.
- Employee data validation using Pydantic.
- Duplicate employee and email prevention.
- Search employees by name, department and employee code.
- Import employee records from CSV and Excel files.
- Export employee records to CSV with optional department filtering.
- Department-wise employee count and average salary reports.
- Exception handling and application logging.
- Automated API tests using Pytest.
- Separate PostgreSQL test database configuration.

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Check API status |
| POST | `/employees` | Create employee |
| GET | `/employees` | Get all employees |
| GET | `/employees/search` | Search employees |
| POST | `/employees/import` | Import CSV/Excel data |
| GET | `/employees/export` | Export employee data |
| GET | `/reports/departments` | Department statistics |
| GET | `/employees/{employee_id}` | Get employee by ID |
| PUT | `/employees/{employee_id}` | Update employee |
| DELETE | `/employees/{employee_id}` | Delete employee |

---

# 2. Inventory Management System

## Project Overview

The Inventory Management System is a menu-driven Python application that manages products, suppliers and stock transactions.

It uses PostgreSQL as the database and SQLAlchemy ORM for database operations.

## Features

### Supplier Management
- Add new suppliers.
- View all suppliers.
- Search suppliers.
- Update supplier details.
- Delete suppliers.
- Prevent duplicate supplier emails.
- Prevent deletion of suppliers linked to products.

### Product Management
- Add new products.
- View all products.
- Search products.
- Update product details.
- Delete products.
- Prevent duplicate product codes.
- Validate supplier references.
- Prevent deletion of products with transaction history.

### Stock Management
- Stock IN to increase product quantity.
- Stock OUT to decrease product quantity.
- Check available quantity before stock OUT.
- Automatically record stock transactions.
- Maintain transaction history.

### Reports
- Low Stock Report.
- Daily Transaction Report.
- Total Stock IN.
- Total Stock OUT.
- Net Stock Movement.

### CSV Operations
- Import product records from CSV.
- Export product records to CSV.
- Export stock transaction records to CSV.

## Inventory Menu

```text
==========================================
      INVENTORY MANAGEMENT SYSTEM
==========================================
1. Supplier Management
2. Product Management
3. Stock Management
4. Low Stock Report
5. Daily Transaction Report
6. Export Products to CSV
7. Export Transactions to CSV
8. Exit
```

---

# Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Pandas
- CSV
- Pytest
- HTTPX
- Uvicorn
- Git and GitHub

---

# Project Structure

```text
employee-management-system/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── logging_config.py
├── requirements.txt
├── README.md
├── .env.example
├── .gitignore
│
├── inventory/
│   ├── __init__.py
│   └── services.py
│
├── inventory_cli.py
├── products.csv
│
└── tests/
    └── test_main.py
```

---

# Setup Instructions

## 1. Clone the repository

```bash
git clone https://github.com/vedikaphatak/employee-management-system.git
cd employee-management-system
```

## 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

## 3. Install dependencies

```bash
pip install -r requirements.txt
```

## 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure your PostgreSQL database URLs:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/employee_db

TEST_DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/employee_test_db
```

Replace `YOUR_PASSWORD` with your local PostgreSQL password.

Create the required PostgreSQL databases before running the application.

Do not upload `.env` to GitHub.

---

# Running the Employee Management API

Start the FastAPI application:

```bash
uvicorn main:app --reload
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

APIs can be tested using Swagger UI or Postman.

---

# Running the Inventory Management System

Make sure the virtual environment is activated and PostgreSQL is running.

Execute:

```bash
python inventory_cli.py
```

The Inventory Management System will display its main menu.

Select the required option to manage suppliers, products, stock and reports.

---

# CSV Import and Export

The project includes `products.csv` as sample product import data.

To import products, use the CSV Import option in Product Management.

To export product and transaction records, select the corresponding CSV export options from the Inventory Management main menu.

Generated export files:

- `products_export.csv`
- `transactions_export.csv`

---

# Running Tests

The Employee Management API uses Pytest with a separate PostgreSQL test database.

Run:

```bash
python -m pytest -v
```

Make sure `TEST_DATABASE_URL` points to your dedicated test database.

---

# Database

PostgreSQL stores employee, supplier, product and inventory transaction records.

SQLAlchemy ORM handles database operations, while Pydantic schemas validate API and application data.

The inventory module maintains stock quantities and records stock IN and OUT transactions.

---

# API Testing

The Employee Management APIs can be tested through:

- Swagger UI
- Postman

Swagger documentation:

http://127.0.0.1:8000/docs

---

# Author

**Vedika Phatak**

GitHub: https://github.com/vedikaphatak

