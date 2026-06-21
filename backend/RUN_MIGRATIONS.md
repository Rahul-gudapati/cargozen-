# Setting up the database

This project uses direct SQL setup scripts and a PostgreSQL/Supabase-compatible connection.

Steps:

1. Set your database URL in the `DATABASE_URL` environment variable. Example:

```powershell
$Env:DATABASE_URL = "postgresql://user:pass@localhost:5432/cargozen"
```

2. Install dependencies (from project root):

```powershell
cd backend
python -m pip install -r requirements.txt
```

3. Run the backend setup script:

```powershell
cd backend
python setup_db.py
```

Alternative local development with Docker Compose:

```powershell
docker-compose -f ..\docker-compose.yml -f ..\docker-compose.local.yml up --build
```

Notes:
- For Supabase remote databases, `DATABASE_URL` must be the connection string provided by the Supabase dashboard.
- Remote Supabase connections require SSL (`sslmode=require`).
- For local development, use the local PostgreSQL service in `docker-compose.local.yml` and a matching `DATABASE_URL`.
