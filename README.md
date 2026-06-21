# 🚢 CargoZen — Freight & Logistics Management System

A full-stack enterprise freight management system built with **React.js**, **FastAPI**, and **PostgreSQL / Supabase**.

---

## 🏗️ Architecture

```
cargozen/
├── frontend/          # React.js + TypeScript + Vite + Tailwind CSS
├── backend/           # FastAPI (Python) middleware
├── database/          # SQL schemas & seed data
└── docker-compose.yml # Docker orchestration
```

### Tech Stack
| Layer | Technology |
|-------|-----------|
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, Zustand, React Hook Form, Lucide React |
| Middleware | FastAPI, Python 3.11, Pydantic v2, Python-Jose (JWT), Passlib (bcrypt) |
| Backend | PostgreSQL / Supabase-compatible SQL |
| Auth | JWT (access token 30min + refresh token 24h) |

---

## 📦 Modules

### Administration
| Module | Description |
|--------|-------------|
| Organizations | Customer/vendor/agent/carrier master with approval workflow |
| Organization Groups | Group organizations by type |
| Airlines | Airline master with IATA/ICAO codes |
| Shipping Lines | Ocean carrier master with SCAC codes |
| Accounts | Chart of accounts (hierarchical) |
| Charge Master | Freight charges with type/category/applicability |
| Default Charges | Default charge assignments by job/mode |
| Business Dimensions | Branches, departments, cost centers |
| Commodities | Cargo types with HS codes and dangerous goods classification |
| Vendor Contracts | Rate agreements with vendors |
| Custom Clearing Setup | Import/export customs procedure setup |
| System Settings | Global application configuration |

### Transactions
| Module | Description |
|--------|-------------|
| Import Jobs | Sea/air/road freight import jobs with charge lines |
| Bank Payments | Outgoing payments with allocation to jobs |
| Bank Receipts | Incoming receipts from customers |
| Journal Entries | Double-entry bookkeeping with line items |
| General Debit Notes | Debit notes issued to parties |
| Purchase Bills | Vendor invoices with line items |
| Customs Export | Export customs declarations |

### Reports
- Import Jobs Report
- Financial Ledger Report
- AP Aging Report

---

## 🚀 Getting Started

### Prerequisites
- Node.js 20+
- Python 3.11+
- PostgreSQL or Supabase-compatible database
- Git

### 1. Database Setup

Use the backend setup script to create tables and seed initial data:
```powershell
cd backend
python -m pip install -r requirements.txt
python setup_db.py
```

### 2. Backend Setup

```powershell
cd backend

# Copy and configure environment
Copy-Item .env.example .env
# Edit .env with your DATABASE_URL and JWT secret

# Create virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run database setup
python setup_db.py

# Start the API server
uvicorn app.main:app --reload --port 8000
```

API docs available at: http://localhost:8000/api/docs

### 3. Frontend Setup

```powershell
cd frontend

# Install dependencies
npm install

# Start development server
npm run dev
```

App available at: http://localhost:5173

### 4. Docker (Full Stack)

```bash
# Copy backend env
cp backend/.env.example backend/.env
# Edit backend/.env

docker-compose up --build
```

### 5. Local Postgres Development

If you want to run the backend locally with a PostgreSQL container instead of a remote database, use the local Compose override:

```bash
docker-compose -f docker-compose.yml -f docker-compose.local.yml up --build
```

This starts a local Postgres database and configures the backend to connect to it automatically.

---

## 🔐 Authentication

Default credentials (change immediately in production):
- **Username:** `admin`
- **Password:** `Admin@123`

### JWT Flow
```
POST /api/auth/login  →  { access_token (30min), refresh_token (24h) }
                    ↓
Axios interceptor injects Bearer token on every request
                    ↓
On 401 → auto-refresh via POST /api/auth/refresh
                    ↓
On refresh failure → redirect to /login
```

---

## 🗄️ Database Structure

```
cargozen database
├── AUTH tables
│   ├── users
│   ├── roles
│   ├── role_permissions
│   ├── user_column_prefs
│   └── token_blacklist
├── ADMIN tables
│   ├── organization_groups
│   ├── organizations
│   ├── airlines
│   ├── shipping_lines
│   ├── accounts
│   ├── charge_master
│   ├── default_charges
│   ├── business_dimensions
│   ├── commodities
│   ├── system_settings
│   ├── vendor_contracts
│   ├── vendor_contract_rates
│   └── custom_clearing_setup
└── TXN tables
    ├── import_jobs
    ├── job_charges
    ├── bank_payments
    ├── payment_allocations
    ├── bank_receipts
    ├── journal_entries
    ├── journal_lines
    ├── general_debit_notes
    ├── purchase_bills
    ├── purchase_bill_lines
    └── customs_export
```

---

## 📁 Frontend Structure

```
src/
├── api/
│   ├── client.ts          # Axios instance with JWT interceptors + auto-refresh
│   └── hooks/             # TanStack Query hooks per module
├── components/
│   ├── layout/
│   │   ├── AppLayout.tsx  # Main layout with sidebar
│   │   └── Sidebar.tsx    # Collapsible navigation
│   └── common/
│       ├── DataTable/     # Reusable paginated table with search/sort
│       ├── Modal.tsx      # Accessible modal dialog
│       ├── PageHeader.tsx # Page title + action buttons
│       └── StatusBadge.tsx
├── pages/
│   ├── auth/              # Login page
│   ├── dashboard/         # KPI dashboard
│   ├── administration/    # 12 admin modules
│   ├── transactions/      # 7 transaction modules
│   ├── reports/           # Report runner
│   └── GenericListPage.tsx
├── router/                # React Router v6 + ProtectedRoute
├── store/
│   ├── authStore.ts       # Zustand auth state (persisted)
│   └── uiStore.ts         # UI state (sidebar)
└── types/index.ts         # TypeScript interfaces
```

---

## 🌐 API Endpoints

### Auth
```
POST   /api/auth/login          # Login
POST   /api/auth/refresh        # Refresh access token
POST   /api/auth/logout         # Logout (blacklist token)
```

### Standard CRUD Pattern (all modules)
```
GET    /api/{module}            # List with pagination + search
GET    /api/{module}/{id}       # Get single record
POST   /api/{module}            # Create
PUT    /api/{module}/{id}       # Update
DELETE /api/{module}/{id}       # Soft delete (set IS_ACTIVE=FALSE)
GET    /api/{module}/search-select?q=  # Lightweight lookup for dropdowns
```

### Special Endpoints
```
PATCH  /api/organizations/{id}/approval    # Approve/Reject organization
GET    /api/reports/dashboard-summary      # KPI cards
GET    /api/reports/import-jobs-report     # Jobs report
GET    /api/reports/financial-report       # Ledger report
GET    /api/reports/ar-aging               # AP aging
```

---

## 🔧 Environment Variables

### Backend (.env)
```env
DATABASE_URL=postgresql://postgres:postgres@localhost:5432/cargozen

JWT_SECRET_KEY=your-super-secret-key-change-in-production-min-32-chars
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_HOURS=24

APP_NAME=CargoZen
APP_ENV=development
DEBUG=true
CORS_ORIGINS=http://localhost:5173,http://localhost:3000
```

---

## 🛡️ Security Features
- JWT with short-lived access tokens (30 min)
- Refresh token rotation (24h, stored server-side)
- Token blacklisting on logout
- bcrypt password hashing
- CORS configured for specific origins
- Soft deletes (no data destruction)
- Approval workflow for organizations

---

## 📝 Development Notes

### Adding a New Module
1. Add schema or table definition to `database/01_schema.sql`
2. Add Pydantic schemas to `backend/app/models/schemas.py`
3. Add FastAPI router to `backend/app/api/routes/`
4. Register router in `backend/app/main.py`
5. Create React page in `frontend/src/pages/`
6. Add route to `frontend/src/router/index.tsx`
7. Add nav item to `frontend/src/components/layout/Sidebar.tsx`

### Building for Production
```bash
# Frontend
cd frontend && npm run build

# Backend
uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 4
```
