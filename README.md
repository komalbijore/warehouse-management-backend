# Warehouse Management System — Backend

A warehouse management REST API built using Django, Django REST Framework, and JWT authentication.

## Features

- JWT-based authentication.
- Role-based access control: Admin, Auditor, and Technician.
- User creation, updating, password reset, and deactivation by Admin.
- 5×5 warehouse grid with 24 storage locations and one transfer point (A1).
- Pallet loading and unloading.
- Prevention of loading into occupied locations.
- Shuttle status and battery information.
- Auditor dashboard with occupancy statistics and seven-day history.
- SQLite database persistence.

## Technology Stack

- Python
- Django
- Django REST Framework
- Simple JWT
- SQLite
- django-cors-headers

## Project Setup

### 1. Clone the repository

```bash
git clone https://github.com/komalbijore/warehouse-management-backend.git
cd warehouse-management-backend
```

### 2. Create and activate a virtual environment

Windows Git Bash:

```bash
python -m venv venv
source venv/Scripts/activate
```

Linux/macOS:

```bash
python -m venv venv
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the backend root directory.

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
CORS_ALLOWED_ORIGINS=http://localhost:5173

# Optional custom SQLite database path
# SQLITE_PATH=C:/path/to/warehouse.sqlite3

EVAL_ADMIN_USERNAME=demo_admin
EVAL_ADMIN_PASSWORD=your-admin-password

EVAL_AUDITOR_USERNAME=demo_auditor
EVAL_AUDITOR_PASSWORD=your-auditor-password

EVAL_TECHNICIAN_USERNAME=demo_technician
EVAL_TECHNICIAN_PASSWORD=your-technician-password
```

Use private, strong passwords. Never commit `.env` or real credentials to Git.

### 5. Apply database migrations

```bash
python manage.py migrate --noinput
```

### 6. Create demo data

```bash
python manage.py seed_demo_data
```

This command creates or updates the configured demo users, verifies the 25 warehouse locations, creates the shuttle if needed, and generates seven days of occupancy history.

### 7. Start the development server

```bash
python manage.py runserver 127.0.0.1:8000 --noreload
```

Backend API base URL:

`http://127.0.0.1:8000/api/auth/`

## API Endpoints

### Authentication

| Method | Endpoint | Purpose |
|---|---|---|
| POST | `/api/auth/login/` | Obtain JWT tokens |
| POST | `/api/auth/refresh/` | Refresh access token |
| POST | `/api/auth/logout/` | Blacklist refresh token |
| GET | `/api/auth/me/` | Get current user |

### User Management — Admin

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/auth/users/` | List users |
| POST | `/api/auth/users/` | Create user |
| GET | `/api/auth/users/{id}/` | Retrieve user |
| PATCH | `/api/auth/users/{id}/` | Update user, role, password, or access |

### Warehouse Operations

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/auth/warehouse/locations/` | View warehouse locations |
| GET | `/api/auth/warehouse/pallets/` | View pallets |
| POST | `/api/auth/warehouse/pallets/` | Load a pallet |
| DELETE | `/api/auth/warehouse/pallets/{id}/unload/` | Unload a pallet |
| GET | `/api/auth/warehouse/shuttle/` | View shuttle status |
| GET | `/api/auth/warehouse/dashboard/` | View occupancy dashboard |

## Role Permissions

| Feature | Admin | Auditor | Technician |
|---|---|---|---|
| View warehouse map | Yes | Yes | Yes |
| View pallet details | Yes | Yes | Yes |
| View shuttle status | Yes | Yes | Yes |
| View dashboard | Yes | Yes | No |
| Manage users | Yes | No | No |
| Load pallets | Yes | No | Yes |
| Unload pallets | Yes | No | Yes |

Permissions are enforced at the API level.

## Running Tests

Run all backend tests:

```bash
python manage.py test
```

Run warehouse-specific tests:

```bash
python manage.py test warehouse
```

## Database

SQLite is used by default. The database path can be customized using the `SQLITE_PATH` environment variable.

Migrations are maintained in `warehouse/migrations/`.

## Notes

- A1 is the warehouse transfer point.
- A2–E5 are storage locations.
- Each storage location can hold only one pallet.
- Shuttle operations are simulated through immediate database updates; no physical hardware integration is included.
- Occupancy history contains seven daily records for dashboard reporting.