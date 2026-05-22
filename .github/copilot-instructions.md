# Customer Details API - Copilot Instructions

## Project Overview
A comprehensive CRUD API for customer details management built with FastAPI, featuring:
- RESTful API endpoints for Create, Read, Update, Delete operations
- In-memory data storage with mock data
- Comprehensive unit tests with pytest
- Full API documentation
- Professional project structure

## Project Structure
```
.
├── src/
│   ├── main.py                 # FastAPI application entry point
│   ├── models.py               # Pydantic models for request/response
│   ├── schemas.py              # Database schemas
│   ├── crud.py                 # CRUD operations
│   ├── database.py             # Mock database and storage
│   └── routers/
│       └── customers.py        # Customer endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py             # Pytest fixtures
│   ├── test_customer_crud.py    # CRUD operation tests
│   ├── test_customer_routes.py  # API endpoint tests
│   └── test_database.py         # Database operation tests
├── requirements.txt            # Project dependencies
├── README.md                   # Project documentation
└── .github/
    └── copilot-instructions.md # This file
```

## Development Status
- [x] Project structure created
- [x] CRUD operations implemented
- [x] Unit tests with pytest
- [x] Mock data fixtures
- [x] API documentation
- [ ] Run tests before deployment

## Commands

### Install Dependencies
```bash
pip install -r requirements.txt
```

### Run the API
```bash
uvicorn src.main:app --reload
```

### Run Tests
```bash
pytest tests/ -v
```

### Generate Coverage Report
```bash
pytest tests/ --cov=src --cov-report=html
```

## API Endpoints
- `GET /` - Root endpoint
- `POST /api/customers/` - Create customer
- `GET /api/customers/` - List all customers
- `GET /api/customers/{customer_id}` - Get customer by ID
- `PUT /api/customers/{customer_id}` - Update customer
- `DELETE /api/customers/{customer_id}` - Delete customer

## Testing
All CRUD operations are covered with unit tests including:
- Valid input tests
- Invalid input handling
- Edge cases
- Database operations
