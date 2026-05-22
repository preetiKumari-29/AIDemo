# Customer Details API

A comprehensive CRUD (Create, Read, Update, Delete) API for managing customer details built with **FastAPI**, featuring in-memory storage, comprehensive unit tests, and complete API documentation.

## 🎯 Features

- ✅ **Complete CRUD Operations** - Create, read, update, and delete customer records
- ✅ **RESTful API Design** - Follow REST principles for all endpoints
- ✅ **In-Memory Database** - Fast, lightweight mock database with 5 pre-loaded sample customers
- ✅ **Comprehensive Testing** - 50+ unit tests covering all functionality
- ✅ **Input Validation** - Pydantic models ensure data integrity
- ✅ **Advanced Filtering** - Search by city, state, name, or email
- ✅ **API Documentation** - Interactive Swagger UI and ReDoc documentation
- ✅ **Error Handling** - Proper HTTP status codes and error messages
- ✅ **Professional Structure** - Clean, maintainable project layout

## 📋 Project Structure

```
.
├── src/
│   ├── __init__.py              # Package initialization
│   ├── main.py                  # FastAPI application entry point
│   ├── models.py                # Pydantic models for request/response validation
│   ├── schemas.py               # Database schemas
│   ├── crud.py                  # CRUD operations layer
│   ├── database.py              # Mock in-memory database with sample data
│   └── routers/
│       ├── __init__.py
│       └── customers.py         # Customer API endpoints
├── tests/
│   ├── __init__.py
│   ├── conftest.py              # Pytest configuration and fixtures
│   ├── test_customer_crud.py     # CRUD operation unit tests
│   ├── test_customer_routes.py   # API endpoint integration tests
│   └── test_database.py          # Database operation tests
├── requirements.txt             # Project dependencies
├── README.md                    # This file
└── .github/
    └── copilot-instructions.md  # Copilot configuration
```

## 🚀 Quick Start

### Prerequisites

- Python 3.8+
- pip package manager

### Installation

1. **Clone or navigate to the project directory:**
   ```bash
   cd Customer\ Details\ API
   ```

2. **Create a virtual environment (recommended):**
   ```bash
   python -m venv venv
   ```

3. **Activate the virtual environment:**

   **Windows:**
   ```bash
   venv\Scripts\activate
   ```

   **macOS/Linux:**
   ```bash
   source venv/bin/activate
   ```

4. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

### Running the API

Start the development server:

```bash
uvicorn src.main:app --reload
```

The API will be available at `http://localhost:8000`

**Interactive API Documentation:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Running Tests

Run all tests with verbose output:

```bash
pytest tests/ -v
```

Run tests with coverage report:

```bash
pytest tests/ --cov=src --cov-report=html
```

Run specific test file:

```bash
pytest tests/test_customer_routes.py -v
```

Run tests matching a pattern:

```bash
pytest tests/ -k "test_create" -v
```

## 📚 API Endpoints

### Root & Health

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/` | API information and available endpoints |
| GET | `/health` | Health check endpoint |

### Customer Operations

| Method | Endpoint | Description |
|--------|----------|-------------|
| POST | `/api/customers/` | Create a new customer |
| GET | `/api/customers/` | List all customers (with pagination and filters) |
| GET | `/api/customers/{customer_id}` | Get a specific customer |
| PUT | `/api/customers/{customer_id}` | Update a customer |
| DELETE | `/api/customers/{customer_id}` | Delete a customer |
| GET | `/api/customers/stats/count` | Get customer statistics |

### Query Parameters

**For listing customers (`GET /api/customers/`):**

- `skip` (int, default=0): Number of records to skip
- `limit` (int, default=10, max=100): Maximum number of records to return
- `city` (string, optional): Filter by city
- `state` (string, optional): Filter by state
- `search` (string, optional): Search by first name, last name, or email

**Examples:**

```bash
# List first 10 customers
curl http://localhost:8000/api/customers/

# Get customers from New York (pagination)
curl http://localhost:8000/api/customers/?city=New%20York&limit=5

# Search for customers
curl http://localhost:8000/api/customers/?search=John

# Filter by state
curl http://localhost:8000/api/customers/?state=CA
```

## 📝 Sample Data

The application comes with 5 pre-loaded sample customers:

1. **John Doe** - New York, NY
2. **Jane Smith** - Los Angeles, CA
3. **Robert Johnson** - Chicago, IL
4. **Emily Williams** - Houston, TX
5. **Michael Brown** - Phoenix, AZ

These are automatically loaded when the application starts.

## 🧪 Testing Overview

### Test Coverage

- **test_database.py** (25 tests)
  - Database initialization and mock data
  - CRUD operations on the database layer
  - Search and filtering functionality
  - Timestamp handling

- **test_customer_crud.py** (19 tests)
  - CRUD operations through the service layer
  - Input validation
  - Business logic validation
  - Workflow testing

- **test_customer_routes.py** (26 tests)
  - API endpoint testing
  - Request/response validation
  - Error handling
  - Pagination and filtering
  - Full API workflow testing

**Total: 70+ unit tests**

### Running Tests

```bash
# Run all tests
pytest tests/ -v

# Run with coverage
pytest tests/ --cov=src --cov-report=html

# Run specific test file
pytest tests/test_customer_routes.py -v

# Run specific test
pytest tests/test_customer_routes.py::TestCustomerRoutes::test_create_customer_success -v
```

## 📊 Data Models

### Customer Model

```json
{
  "customer_id": 1,
  "first_name": "John",
  "last_name": "Doe",
  "email": "john.doe@example.com",
  "phone": "+1-555-0101",
  "address": "123 Main St",
  "city": "New York",
  "state": "NY",
  "zip_code": "10001",
  "country": "USA",
  "created_at": "2024-01-01T00:00:00",
  "updated_at": "2024-01-01T00:00:00"
}
```

### Pagination Response

```json
{
  "total": 5,
  "items": [...],
  "page": 1,
  "per_page": 10
}
```

## 🔍 API Usage Examples

### Create a Customer

```bash
curl -X POST "http://localhost:8000/api/customers/" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Alice",
    "last_name": "Johnson",
    "email": "alice.johnson@example.com",
    "phone": "+1-555-0200",
    "address": "789 Elm St",
    "city": "Seattle",
    "state": "WA",
    "zip_code": "98101",
    "country": "USA"
  }'
```

### Get All Customers

```bash
curl http://localhost:8000/api/customers/
```

### Get Specific Customer

```bash
curl http://localhost:8000/api/customers/1
```

### Update a Customer

```bash
curl -X PUT "http://localhost:8000/api/customers/1" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "newemail@example.com",
    "city": "Boston"
  }'
```

### Delete a Customer

```bash
curl -X DELETE http://localhost:8000/api/customers/1
```

### Search Customers

```bash
curl "http://localhost:8000/api/customers/?search=John"
```

### Filter by City

```bash
curl "http://localhost:8000/api/customers/?city=New%20York"
```

## ⚙️ Dependencies

- **fastapi** - Modern web framework for building APIs
- **uvicorn** - ASGI web server
- **pydantic** - Data validation using Python type annotations
- **pytest** - Testing framework
- **pytest-cov** - Code coverage plugin for pytest
- **httpx** - HTTP client for testing

## 🛠️ Development Workflow

### Adding a New Field

1. Update `models.py` - Add field to Pydantic models
2. Update `schemas.py` - Add field to database schema
3. Update `database.py` - Handle new field in mock data
4. Add tests in appropriate test files
5. Run tests to ensure nothing breaks

### Adding a New Endpoint

1. Create endpoint in `src/routers/customers.py`
2. Add CRUD operation in `src/crud.py` if needed
3. Add tests in `tests/test_customer_routes.py`
4. Test via Swagger UI at `/docs`

## 📖 Documentation

### API Documentation (Interactive)

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

### Code Documentation

All functions and classes include comprehensive docstrings:

```bash
python -c "from src.crud import CustomerCRUD; help(CustomerCRUD.create_customer)"
```

## ✅ Validation Rules

- **first_name** & **last_name**: 1-100 characters
- **email**: Valid email format (RFC 5321)
- **phone**: 7-20 characters
- **address**: 1-200 characters
- **city**: 1-50 characters
- **state**: 2-50 characters
- **zip_code**: 3-20 characters
- **country**: Maximum 50 characters (default: "USA")

## 🐛 Error Handling

The API returns standard HTTP status codes:

- **200 OK** - Successful GET/PUT request
- **201 Created** - Successful POST request
- **204 No Content** - Successful DELETE request
- **400 Bad Request** - Invalid request format
- **404 Not Found** - Resource not found
- **422 Unprocessable Entity** - Validation error
- **500 Internal Server Error** - Server error

### Error Response Example

```json
{
  "detail": "Customer with ID 999 not found"
}
```

## 🔐 Security Considerations

For production use, consider:

- ✅ Add authentication (JWT tokens, OAuth2)
- ✅ Implement authorization (role-based access)
- ✅ Use a real database (PostgreSQL, MongoDB)
- ✅ Add request rate limiting
- ✅ Enable HTTPS/TLS
- ✅ Add CORS restrictions
- ✅ Implement input sanitization
- ✅ Add API key authentication

## 📈 Performance Notes

- In-memory storage is fast but not persistent
- For production, use a real database
- Maximum pagination limit is 100 items
- Search is case-insensitive and full-text

## 🤝 Contributing

When contributing:

1. Maintain the existing code style
2. Add tests for new features
3. Ensure all tests pass
4. Update documentation
5. Keep docstrings comprehensive

## 📄 License

This project is provided as-is for educational and development purposes.

## 🆘 Support

For issues or questions:

1. Check the interactive API documentation at `/docs`
2. Review the comprehensive test files for usage examples
3. Check docstrings in source files

## 📝 Changelog

### Version 1.0.0 (Initial Release)
- ✅ Complete CRUD API implementation
- ✅ 70+ unit tests
- ✅ Comprehensive API documentation
- ✅ In-memory database with sample data
- ✅ Advanced filtering and search

---

**Happy coding! 🎉**
