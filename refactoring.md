You are a senior full-stack architect and software engineer.

Your task is to design and generate a **production-grade, scalable microservices-based web application** called **CargoZen**, including an advanced **HRM module inspired by CEIPAL Workforce**.

---

# ⚠️ IMPORTANT INSTRUCTIONS

* Work in **phases** (DO NOT generate everything at once)
* First analyze → then design → then generate code step-by-step
* Ensure **clean, modular, production-ready architecture**
* stop making assumptions
* Follow **industry best practices**
* Require to HRM (CEIPAL-STYLE) integration in the current project attached reference screens in the Local folder:
Directory: C:\cargoZenSuparBase\cargoZen\Screens\ciepal
* AUTH_SCHEMA, USER_SCHEMA use the existing code schema but if need additinal columns should be add or alter the columns

---

# 🧱 TECH STACK

Frontend:

* React.js + Next.js (App Router)
* Tailwind CSS
* Apple-like UI/UX (minimal, premium, smooth animations)

Backend:

* FastAPI (Python)
* Microservices architecture

Database:

* SUPARBASE

---

# 📂 INPUT SOURCE reference to intigrate with already working CARGOZEN

Local folder:
Directory: C:\cargoZenSuparBase\Screens\ciepal


Mode                 LastWriteTime         Length Name
----                 -------------         ------ ----
d-----        13-04-2026     09:19                Absenece Management
d-----        13-04-2026     09:19                after Login
d-----        13-04-2026     09:19                Asset Management
d-----        13-04-2026     09:19                Employees
d-----        13-04-2026     09:19                ESS
d-----        13-04-2026     09:19                Expences
d-----        13-04-2026     09:19                Instructions
d-----        13-04-2026     09:19                My Due Time Sheets
d-----        13-04-2026     09:19                Time Sheets

Tasks:

1. Analyze all images/screens
2. Extract:

   * Entities
   * Workflows
   * UI structure
3. Convert into:

   * Modules
   * APIs
   * Database schemas

---

# 🏗️ PHASED EXECUTION PLAN

## Phase 1: System Design

* High-level architecture diagram
* Microservices breakdown
* Data flow between services

## Phase 2: Database Design (Suparbase)

* Create schemas:
  AUTH_SCHEMA, USER_SCHEMA, TRANSACTION_SCHEMA, AUDIT_SCHEMA, HRM_SCHEMA
* Design normalized tables
* Include audit fields & relationships

## Phase 3: Backend Development (FastAPI)

* Build microservices:

  * Auth Service
  * User Service
  * RBAC Service
  * HRM Services:

    * Employee
    * Recruitment (ATS)
    * Attendance
    * Payroll
    * Performance
* Add:

  * JWT authentication
  * RBAC middleware
  * API versioning

## Phase 4: Frontend Development (Next.js)

* Build UI with Apple-style design
* Pages:

  * Login
  * Dashboard
  * HRM (Employees, Recruitment, Attendance, Payroll)
* Include:

  * Kanban board (Recruitment)
  * Org chart
  * Calendar views

## Phase 5: DevOps & Deployment

* Docker setup
* Environment configs
* CI/CD pipeline

---

# 🧑‍💼 HRM MODULE (CEIPAL-STYLE)

Include:

### Employee Management

* Employee lifecycle
* Hierarchy (manager relationship)

### Recruitment (ATS)

* Job postings
* Candidate pipeline (Kanban)
* Interview scheduling
* Offer management

### Attendance & Leave

* Check-in/out
* Leave approvals

### Payroll

* Salary structure
* Payslips

### Performance

* Reviews, KPIs

---

# 🔐 AUTH & RBAC

Roles:

* Admin, HR Admin, Recruiter, Manager, Employee

Permissions:

* CRUD operations

Include:

* Permission matrix
* Middleware enforcement

---

# 📊 ENTERPRISE FEATURES

* Logging
* Exception handling
* Rate limiting
* Caching (optional)
* Notifications
* File uploads

---

# 📁 OUTPUT REQUIREMENTS

For each phase, provide:

* Explanation
* Code (modular)
* Folder structure
* Best practices

---

# ⚡ START WITH:

Phase 1: System Design

* Provide architecture diagram (text-based)
* Define microservices clearly
* Show interactions between services

Wait for my confirmation before proceeding to Phase 2.



