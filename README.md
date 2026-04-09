# 🎓 Student Management API

A **production-ready** REST API built with **FastAPI**, **PostgreSQL (Neon DB)**, **SQLAlchemy ORM**, **Alembic**, and **Pydantic**.

---

## 📁 Project Structure

```
neon project/
├── app/
│   ├── __init__.py
│   ├── main.py               # FastAPI app, lifespan, middleware
│   ├── database.py           # SQLAlchemy engine, session, Base
│   ├── models/
│   │   ├── __init__.py
│   │   └── student.py        # ORM model
│   ├── schemas/
│   │   ├── __init__.py
│   │   └── student.py        # Pydantic schemas (request/response)
│   ├── crud/
│   │   ├── __init__.py
│   │   └── student.py        # CRUD logic (create, read, update, delete)
│   ├── api/
│   │   ├── __init__.py
│   │   └── routes.py         # FastAPI route handlers
│   └── core/
│       ├── __init__.py
│       └── security.py       # bcrypt password hashing
├── alembic/
│   ├── env.py                # Alembic config (reads .env)
│   ├── script.py.mako        # Migration file template
│   └── versions/
│       └── 001_initial_migration.py
├── .env                      # Environment variables (DO NOT commit)
├── alembic.ini               # Alembic settings
├── requirements.txt          # Python dependencies
└── README.md
```

---

## ⚙️ Setup — Step by Step

### 1. Create & Activate Virtual Environment

```powershell
# Create virtual environment
python -m venv venv

# Activate (Windows PowerShell)
.\venv\Scripts\Activate.ps1

# Activate (Windows CMD)
.\venv\Scripts\activate.bat
```

### 2. Install Dependencies

```powershell
pip install -r requirements.txt
```

### 3. Verify `.env` File

Make sure your `.env` file contains:

```env
DATABASE_URL=postgresql://neondb_owner:npg_vLrFCEl7Qx0Z@ep-sparkling-smoke-a105kn2l.ap-southeast-1.aws.neon.tech/neondb?sslmode=require
```

### 4. Run Alembic Migrations (Create Tables)

```powershell
# Apply migration to create the students table
alembic upgrade head
```

### 5. Start the Development Server

```powershell
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

The server will be available at: **http://localhost:8000**

---

## 📖 Interactive API Docs

| Tool     | URL                             |
|----------|---------------------------------|
| Swagger  | http://localhost:8000/docs      |
| ReDoc    | http://localhost:8000/redoc     |
| Health   | http://localhost:8000/health    |

---

## 🔗 API Endpoints

| Method | Endpoint                      | Description                          |
|--------|-------------------------------|--------------------------------------|
| GET    | `/`                           | Root health check                    |
| GET    | `/health`                     | Health status                        |
| POST   | `/api/v1/students/`           | Create a new student                 |
| GET    | `/api/v1/students/`           | Get all students (paginated/search)  |
| GET    | `/api/v1/students/{id}`       | Get student by ID                    |
| PATCH  | `/api/v1/students/{id}`       | Update student (partial update)      |
| DELETE | `/api/v1/students/{id}`       | Delete student by ID                 |

### Query Parameters for GET `/api/v1/students/`

| Param       | Type    | Default | Description                          |
|-------------|---------|---------|--------------------------------------|
| `page`      | int     | 1       | Page number (starts at 1)            |
| `page_size` | int     | 10      | Results per page (max 100)           |
| `search`    | string  | null    | Search by name or email              |

---

## 📬 Example Requests

### ✅ Create a Student (POST)

```bash
curl -X POST http://localhost:8000/api/v1/students/ \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ali Hassan",
    "email": "ali@example.com",
    "phone": "+92-300-1234567",
    "password": "secret123"
  }'
```

**Response (201 Created):**
```json
{
  "id": 1,
  "name": "Ali Hassan",
  "email": "ali@example.com",
  "phone": "+92-300-1234567",
  "created_at": "2026-04-08T10:00:00Z",
  "updated_at": "2026-04-08T10:00:00Z"
}
```

---

### ✅ Get All Students (GET)

```bash
curl "http://localhost:8000/api/v1/students/?page=1&page_size=10"
```

**Response (200 OK):**
```json
{
  "total": 1,
  "page": 1,
  "page_size": 10,
  "students": [
    {
      "id": 1,
      "name": "Ali Hassan",
      "email": "ali@example.com",
      "phone": "+92-300-1234567",
      "created_at": "2026-04-08T10:00:00Z",
      "updated_at": "2026-04-08T10:00:00Z"
    }
  ]
}
```

---

### ✅ Search Students by Name or Email (GET)

```bash
curl "http://localhost:8000/api/v1/students/?search=ali"
```

---

### ✅ Get Student by ID (GET)

```bash
curl http://localhost:8000/api/v1/students/1
```

---

### ✅ Update Student (PATCH)

```bash
curl -X PATCH http://localhost:8000/api/v1/students/1 \
  -H "Content-Type: application/json" \
  -d '{
    "name": "Ali Hassan Updated",
    "phone": "+92-333-9876543"
  }'
```

---

### ✅ Delete Student (DELETE)

```bash
curl -X DELETE http://localhost:8000/api/v1/students/1
```

**Response (200 OK):**
```json
{
  "message": "Student with id=1 has been deleted successfully."
}
```

---

## 🔒 Security

- Passwords are **never stored in plain text**
- All passwords are hashed using **bcrypt** via `passlib`
- Password is **never returned** in any API response
- Email uniqueness is validated at both DB and application level

---

## ❌ Error Responses

| Status | Scenario                              |
|--------|---------------------------------------|
| 400    | Duplicate email / Validation error    |
| 404    | Student not found                     |
| 422    | Invalid request body (Pydantic error) |
| 500    | Internal server error                 |

**Example 404:**
```json
{
  "detail": "Student with id=99 not found."
}
```

**Example 400 (duplicate email):**
```json
{
  "detail": "A student with email 'ali@example.com' already exists."
}
```

---

## 🔄 Alembic Migration Commands

```powershell
# Apply all pending migrations
alembic upgrade head

# Create a new migration after changing models
alembic revision --autogenerate -m "your migration description"

# Rollback last migration
alembic downgrade -1

# View migration history
alembic history

# View current revision
alembic current
```

---

## 🛠️ Tech Stack

| Technology       | Purpose                        |
|------------------|--------------------------------|
| FastAPI          | Web framework                  |
| PostgreSQL (Neon)| Cloud database                 |
| SQLAlchemy       | ORM                            |
| Alembic          | Database migrations            |
| Pydantic v2      | Data validation & serialization|
| Passlib + bcrypt | Password hashing               |
| Uvicorn          | ASGI server                    |
| python-dotenv    | Environment variable loading   |
