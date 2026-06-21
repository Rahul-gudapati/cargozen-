# CEIPAL Screens -> CargoZen Integration Mapping

This document maps reference CEIPAL screens (from `Screens/ciepal`) to CargoZen modules, backend tables, API endpoints, and frontend pages to implement.

Summary (high-level)
- Employees screens -> `HRM` (`employees` table, `/api/hr/employees`, frontend `pages/hr/EmployeesPage.tsx`)
- Asset Management -> `assets` table, `/api/hr/assets`, frontend `pages/hr/AssetManagementPage.tsx`
- Absence / Leave -> `employee_absences`, `/api/hr/absence-management`, frontend `pages/hr/AbsenceManagementPage.tsx`
- Expenses -> `employee_expenses`, `/api/hr/expenses`, frontend `pages/hr/ExpensesPage.tsx`
- Time Sheets / My Due Time Sheets -> `time_sheets`, `/api/hr/time-sheets`, frontend `pages/hr/TimeSheetsPage.tsx`
- ESS / Instructions -> ESS profile endpoints plus `documents`/`instructions` artifacts
- ATS (Jobs / Candidates / Pipeline) -> NEW: `jobs`, `candidates`, `applications`, `interviews`, `offers`; APIs under `/api/ats/*`; frontend under `pages/ats/`

Screen -> Module mapping (detailed)

1) Employees
- Screens: Employee list, profile, employment details, reporting tree
- DB: `employees`, `employment_details` (suggested), `employee_documents`
- API: `/api/hr/employees` (list, get, create, update, deactivate)
- Frontend: `pages/hr/EmployeesPage.tsx`, `pages/hr/EmployeeProfile.tsx`

2) Asset Management
- Screens: Asset inventory, assignment, return history
- DB: `assets`, `asset_assignments` (history)
- API: `/api/hr/assets` (+ `/api/hr/assets/{id}/assign` if needed)
- Frontend: `pages/hr/AssetManagementPage.tsx`

3) Absence / Leave
- Screens: Leave calendar, request form, approval workflow
- DB: `employee_absences`, `leave_policies` (optional)
- API: `/api/hr/absence-management` (+ endpoints for approvals)
- Frontend: `pages/hr/AbsenceManagementPage.tsx`, calendar widgets

4) Expenses
- Screens: Claim list, submit claim, receipts viewer
- DB: `employee_expenses`, `expense_receipts` (file refs)
- API: `/api/hr/expenses` (+ approve endpoints)
- Frontend: `pages/hr/ExpensesPage.tsx`

5) Time Sheets
- Screens: Timesheet entry, weekly view, my-due-timesheets
- DB: `time_sheets`, `time_sheet_lines` (task/hour rows)
- API: `/api/hr/time-sheets` (+ lines endpoints)
- Frontend: `pages/hr/TimeSheetsPage.tsx`, `pages/hr/MyDueTimeSheets.tsx`

6) ESS / Instructions
- Screens: Profile, payslips, instructions, self-service actions
- DB: `employee_documents`, `payslips` (payslip metadata), `instructions`
- API: `/api/ess/*` and existing HR endpoints for profile
- Frontend: `pages/hr/ESSPage.tsx`, `pages/hr/InstructionsPage.tsx`

7) ATS (New module)
- Screens: Jobs list, job details, candidate profile, candidate pipeline (kanban), interview schedule, offers
- DB: `jobs`, `candidates`, `applications`, `application_stages`, `interviews`, `offers`
- API: `/api/ats/jobs`, `/api/ats/candidates`, `/api/ats/applications`, `/api/ats/interviews`, `/api/ats/offers`
- Frontend: `pages/ats/JobsPage.tsx`, `pages/ats/CandidatesPage.tsx`, `pages/ats/PipelinePage.tsx`

Permissions & Roles mapping (recommended)
- `HR_ADMIN`: full HRM access (employees, absence, payroll view)
- `RECRUITER`: ATS access (jobs, candidates, pipeline)
- `MANAGER`: Approvals (absence, expenses, timesheets for direct reports)
- `EMPLOYEE`: ESS (profile, self-submitted leaves, expenses, timesheets)

Notes & Next steps
- Add `org_id` tenant column and soft-delete fields to all HRM/ATS tables using the current database setup scripts.
- Create ATS tables and endpoints (scaffold next).
- Implement RLS and enforce `org_id` filtering via `get_current_active_user` dependency.
- Add file/document storage integration for receipts/payslips (Supabase storage or S3).
