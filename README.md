# Machine Learning System

A production-ready Machine Learning system that integrates backend engineering with ML pipelines. This project demonstrates authentication, role-based access control, data analysis, and model deployment using FastAPI.

## Features

- User authentication and role-based access control (RBAC).
- Admin dashboard for managing users and data.
- Data analysis and visualization.
- Machine learning model training and deployment.
- API endpoints for model inference.
- Secure data handling and storage.

## Tech Stack

- Python 3.10+
- FastAPI + Starlette
- Jinja2 templates
- SQLAlchemy + Alembic
- Pandas + OpenPyXL + Scikit-learn + TensorFlow/PyTorch
- PyMySQL (MySQL)

## Project Structure

`app/` contains:

- `controllers/` API route handlers (authentication, data, ML inference)
- `services/` business logic (data processing, ML model training/deployment)
- `templates/` Jinja HTML templates for admin dashboard
- `static/` CSS/JS and static assets
- `database/` DB connection and models

## Prerequisites

- Python 3.10+ installed
- MySQL running locally
- Linux/macOS terminal (or equivalent shell on Windows)

## Setup

1. Clone the repository:

```bash
git clone https://github.com/istkharali9319/machine-learning.git
cd machine-learning
```

2. Create and activate virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
```

3. Install dependencies:

```bash
pip install -r requirements.txt
```

4. Configure environment:

- Create/update `.env` with your DB URL:

```env
DATABASE_URL=mysql+pymysql://<user>:<password>@localhost/fastapi_mvc
```

5. Run migrations (required for first setup):

```bash
alembic upgrade head
```

To verify migration status:

```bash
alembic current
alembic history --verbose
```

## Demo User

Create one admin user after migrations so you can log in immediately.

1. Generate a bcrypt password hash (example password: `Admin@123`):

```bash
python3 - <<'PY'
from passlib.context import CryptContext
pwd = CryptContext(schemes=["bcrypt"], deprecated="auto")
print(pwd.hash("Admin@123"))
PY
```

2. Insert demo admin user into MySQL (replace `<GENERATED_BCRYPT_HASH>`):

```sql
INSERT INTO users (name, email, password, role, status, created_at, updated_at)
VALUES ('Demo Admin', 'admin.demo@istkhar.local', '<GENERATED_BCRYPT_HASH>', 'admin', 1, NOW(), NOW());
```

3. Login credentials:

- Email: `admin.demo@istkhar.local`
- Password: `Admin@123`

## Run the App

Use the provided script:

```bash
./run.sh
```

Or run directly:

```bash
./venv/bin/uvicorn app.main:app --reload --reload-exclude 'venv/*' --reload-exclude '.git/*'
```

Open in browser:

- `http://localhost:8000/login`
- Admin dashboard: `http://localhost:8000/admin/dashboard`

## Output Files

- Model predictions and data exports are stored under:
  - `app/static/exports/`
- Trained models are saved in the `models/` directory.

## Verification Commands

Run these before commit:

```bash
python3 -m compileall -q app
```

Migration check:

```bash
alembic current
```

## Notes

- Do not commit secrets (`.env`, DB credentials, local export files).
- Keep `venv/` and generated CSV/Excel artifacts ignored via `.gitignore`.
