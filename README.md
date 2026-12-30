# Employee Management System

A backend application built using **Python, FastAPI, SQLAlchemy and PostgreSQL** to manage employee records through REST APIs.

## Project Overview

The Employee Management System provides APIs to create, retrieve, update, delete, search, import and export employee records.

It also provides department-wise employee statistics and input validation to maintain data consistency.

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

## Technology Stack

- Python
- FastAPI
- PostgreSQL
- SQLAlchemy
- Pydantic
- Pandas
- Pytest
- HTTPX
- Uvicorn
- Git and GitHub

## Project Structure

```text
employee-management-system/
│
├── main.py
├── database.py
├── models.py
├── schemas.py
├── logging_config.py
├── requirements.txt
├── .env.example
├── .gitignore
├── employees_import.csv
│
└── tests/
    └── test_main.py
```

## Setup Instructions

### 1. Clone the repository

```bash
git clone https://github.com/vedikaphatak/employee-management-system.git
cd employee-management-system
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

Activate it on Windows:

```powershell
.venv\Scripts\Activate.ps1
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a reference.

Configure your PostgreSQL database URLs:

```env
DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/employee_db

TEST_DATABASE_URL=postgresql+psycopg://postgres:YOUR_PASSWORD@localhost:5432/employee_test_db
```

Replace `YOUR_PASSWORD` with your local PostgreSQL password. Do not commit the `.env` file.

Create the required PostgreSQL databases before running the application.

### 5. Run the application

```bash
uvicorn main:app --reload
```

### 6. Open API documentation

Visit:

http://127.0.0.1:8000/docs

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

## Running Tests

The project uses Pytest with a separate PostgreSQL test database.

Run:

```bash
python -m pytest -v
```

Make sure `TEST_DATABASE_URL` points to your dedicated test database, not your main application database.

## Database

PostgreSQL stores employee records. SQLAlchemy ORM handles database operations, while Pydantic schemas validate incoming and outgoing API data.

### Postman Collection

The Postman collection is included in the project repository.

It contains API requests and automated test scripts for
employee CRUD operations, search, import, export and
department reports.

The collection was tested with 32 passing assertions.

## API Testing

APIs can be tested through Swagger UI or Postman.

Swagger documentation:

http://127.0.0.1:8000/docs

## Author

**Vedika Phatak**

GitHub: https://github.com/vedikaphatak

