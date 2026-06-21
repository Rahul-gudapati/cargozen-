from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from app.api.deps import get_current_active_user
from app.api.security import require_permission
from app.core.database import execute_query, execute_one, execute_write
from app.models.schemas import (
    ApplicationCreate,
    ApplicationResponse,
    ApplicationUpdate,
    CandidateCreate,
    CandidateResponse,
    CandidateUpdate,
    InterviewCreate,
    InterviewResponse,
    InterviewUpdate,
    JobCreate,
    JobResponse,
    JobUpdate,
    MessageResponse,
    OfferCreate,
    OfferResponse,
    OfferUpdate,
    PaginatedResponse,
    UserResponse,
)

router = APIRouter(prefix="/ats", tags=["ATS"])
DEFAULT_ORG_ID = 1


@router.get("/jobs", response_model=PaginatedResponse)
async def list_jobs(
    page: int = Query(1, ge=1),
    limit: int = Query(20),
    search: Optional[str] = None,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("jobs", "view")),
):
    where = "org_id = %s"
    params = [DEFAULT_ORG_ID]
    if search:
        where += " AND (title ILIKE %s OR job_code ILIKE %s)"
        params.extend([f"%{search}%", f"%{search}%"])
    offset = (page - 1) * limit
    count_row = execute_one(f"SELECT COUNT(*) AS cnt FROM jobs WHERE {where}", tuple(params))
    total = count_row["cnt"] if count_row else 0
    rows = execute_query(
        f"SELECT * FROM jobs WHERE {where} ORDER BY job_id DESC LIMIT %s OFFSET %s",
        tuple(params + [limit, offset]),
    )
    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=(total // limit) + (1 if total % limit else 0),
    )


@router.post("/jobs", response_model=MessageResponse, status_code=201)
async def create_job(
    payload: JobCreate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("jobs", "create")),
):
    execute_one(
        """
        INSERT INTO jobs (org_id, job_code, title, department, location, description, employment_type, posted_date, closing_date, status, created_by)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s) RETURNING job_id
        """,
        (
            DEFAULT_ORG_ID,
            payload.job_code,
            payload.title,
            payload.department,
            payload.location,
            payload.description,
            payload.employment_type,
            payload.posted_date,
            payload.closing_date,
            payload.status,
            current_user.user_id,
        ),
    )
    return MessageResponse(message="Job created")


@router.get("/jobs/{job_id}", response_model=JobResponse)
async def get_job(
    job_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("jobs", "view")),
):
    row = execute_one("SELECT * FROM jobs WHERE job_id = %s AND org_id = %s", (job_id, DEFAULT_ORG_ID))
    if not row:
        raise HTTPException(status_code=404, detail="Job not found")
    return JobResponse(**row)


@router.put("/jobs/{job_id}", response_model=MessageResponse)
async def update_job(
    job_id: int,
    payload: JobUpdate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("jobs", "update")),
):
    execute_write(
        """
        UPDATE jobs SET title=%s, department=%s, location=%s, description=%s,
            employment_type=%s, posted_date=%s, closing_date=%s, status=%s, updated_at=NOW()
        WHERE job_id=%s AND org_id = %s
        """,
        (
            payload.title,
            payload.department,
            payload.location,
            payload.description,
            payload.employment_type,
            payload.posted_date,
            payload.closing_date,
            payload.status,
            job_id,
            DEFAULT_ORG_ID,
        ),
    )
    return MessageResponse(message="Job updated")


@router.delete("/jobs/{job_id}", response_model=MessageResponse)
async def delete_job(
    job_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("jobs", "delete")),
):
    execute_write("DELETE FROM jobs WHERE job_id = %s AND org_id = %s", (job_id, DEFAULT_ORG_ID))
    return MessageResponse(message="Job deleted")


@router.post("/candidates", response_model=MessageResponse, status_code=201)
async def create_candidate(
    payload: CandidateCreate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("candidates", "create")),
):
    execute_one(
        """
        INSERT INTO candidates (org_id, first_name, last_name, email, phone, resume_url, profile, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s,%s) RETURNING candidate_id
        """,
        (
            DEFAULT_ORG_ID,
            payload.first_name,
            payload.last_name,
            payload.email,
            payload.phone,
            payload.resume_url,
            payload.profile,
            payload.status,
        ),
    )
    return MessageResponse(message="Candidate created")


@router.get("/candidates", response_model=PaginatedResponse)
async def list_candidates(
    page: int = Query(1, ge=1),
    limit: int = Query(20),
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("candidates", "view")),
):
    offset = (page - 1) * limit
    count_row = execute_one("SELECT COUNT(*) AS cnt FROM candidates WHERE org_id = %s", (DEFAULT_ORG_ID,))
    total = count_row["cnt"] if count_row else 0
    rows = execute_query(
        "SELECT * FROM candidates WHERE org_id = %s ORDER BY candidate_id DESC LIMIT %s OFFSET %s",
        (DEFAULT_ORG_ID, limit, offset),
    )
    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=(total // limit) + (1 if total % limit else 0),
    )


@router.get("/candidates/{candidate_id}", response_model=CandidateResponse)
async def get_candidate(
    candidate_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("candidates", "view")),
):
    row = execute_one(
        "SELECT * FROM candidates WHERE candidate_id = %s AND org_id = %s",
        (candidate_id, DEFAULT_ORG_ID),
    )
    if not row:
        raise HTTPException(status_code=404, detail="Candidate not found")
    return CandidateResponse(**row)


@router.put("/candidates/{candidate_id}", response_model=MessageResponse)
async def update_candidate(
    candidate_id: int,
    payload: CandidateUpdate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("candidates", "update")),
):
    execute_write(
        """
        UPDATE candidates SET first_name=%s, last_name=%s, email=%s, phone=%s,
            resume_url=%s, profile=%s, status=%s, updated_at=NOW()
        WHERE candidate_id=%s AND org_id = %s
        """,
        (
            payload.first_name,
            payload.last_name,
            payload.email,
            payload.phone,
            payload.resume_url,
            payload.profile,
            payload.status,
            candidate_id,
            DEFAULT_ORG_ID,
        ),
    )
    return MessageResponse(message="Candidate updated")


@router.delete("/candidates/{candidate_id}", response_model=MessageResponse)
async def delete_candidate(
    candidate_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("candidates", "delete")),
):
    execute_write(
        "DELETE FROM candidates WHERE candidate_id = %s AND org_id = %s",
        (candidate_id, DEFAULT_ORG_ID),
    )
    return MessageResponse(message="Candidate deleted")


@router.post("/applications", response_model=MessageResponse, status_code=201)
async def create_application(
    payload: ApplicationCreate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("applications", "create")),
):
    execute_one(
        """
        INSERT INTO applications (job_id, candidate_id, org_id, stage, score, notes, status)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING application_id
        """,
        (
            payload.job_id,
            payload.candidate_id,
            DEFAULT_ORG_ID,
            payload.stage,
            payload.score,
            payload.notes,
            "ACTIVE",
        ),
    )
    return MessageResponse(message="Application created")


@router.get("/applications", response_model=PaginatedResponse)
async def list_applications(
    page: int = Query(1, ge=1),
    limit: int = Query(20),
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("applications", "view")),
):
    offset = (page - 1) * limit
    count_row = execute_one(
        "SELECT COUNT(*) AS cnt FROM applications WHERE org_id = %s",
        (DEFAULT_ORG_ID,),
    )
    total = count_row["cnt"] if count_row else 0
    rows = execute_query(
        "SELECT * FROM applications WHERE org_id = %s ORDER BY application_id DESC LIMIT %s OFFSET %s",
        (DEFAULT_ORG_ID, limit, offset),
    )
    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=(total // limit) + (1 if total % limit else 0),
    )


@router.get("/applications/{application_id}", response_model=ApplicationResponse)
async def get_application(
    application_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("applications", "view")),
):
    row = execute_one(
        "SELECT * FROM applications WHERE application_id = %s AND org_id = %s",
        (application_id, DEFAULT_ORG_ID),
    )
    if not row:
        raise HTTPException(status_code=404, detail="Application not found")
    return ApplicationResponse(**row)


@router.put("/applications/{application_id}", response_model=MessageResponse)
async def update_application(
    application_id: int,
    payload: ApplicationUpdate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("applications", "update")),
):
    execute_write(
        """
        UPDATE applications SET job_id=%s, candidate_id=%s, stage=%s, score=%s, notes=%s, status=%s
        WHERE application_id=%s AND org_id = %s
        """,
        (
            payload.job_id,
            payload.candidate_id,
            payload.stage,
            payload.score,
            payload.notes,
            payload.status,
            application_id,
            DEFAULT_ORG_ID,
        ),
    )
    return MessageResponse(message="Application updated")


@router.delete("/applications/{application_id}", response_model=MessageResponse)
async def delete_application(
    application_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("applications", "delete")),
):
    execute_write(
        "DELETE FROM applications WHERE application_id = %s AND org_id = %s",
        (application_id, DEFAULT_ORG_ID),
    )
    return MessageResponse(message="Application deleted")


@router.post("/interviews", response_model=MessageResponse, status_code=201)
async def create_interview(
    payload: InterviewCreate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("interviews", "create")),
):
    execute_one(
        """
        INSERT INTO interviews (application_id, scheduled_at, interviewer_id, mode, location, outcome, notes)
        VALUES (%s,%s,%s,%s,%s,%s,%s) RETURNING interview_id
        """,
        (
            payload.application_id,
            payload.scheduled_at,
            payload.interviewer_id,
            payload.mode,
            payload.location,
            payload.outcome,
            payload.notes,
        ),
    )
    return MessageResponse(message="Interview created")


@router.get("/interviews", response_model=PaginatedResponse)
async def list_interviews(
    page: int = Query(1, ge=1),
    limit: int = Query(20),
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("interviews", "view")),
):
    offset = (page - 1) * limit
    count_row = execute_one("SELECT COUNT(*) AS cnt FROM interviews", ())
    total = count_row["cnt"] if count_row else 0
    rows = execute_query("SELECT * FROM interviews ORDER BY interview_id DESC LIMIT %s OFFSET %s", (limit, offset))
    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=(total // limit) + (1 if total % limit else 0),
    )


@router.get("/interviews/{interview_id}", response_model=InterviewResponse)
async def get_interview(
    interview_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("interviews", "view")),
):
    row = execute_one("SELECT * FROM interviews WHERE interview_id = %s", (interview_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Interview not found")
    return InterviewResponse(**row)


@router.put("/interviews/{interview_id}", response_model=MessageResponse)
async def update_interview(
    interview_id: int,
    payload: InterviewUpdate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("interviews", "update")),
):
    execute_write(
        """
        UPDATE interviews SET scheduled_at=%s, interviewer_id=%s, mode=%s,
            location=%s, outcome=%s, notes=%s
        WHERE interview_id=%s
        """,
        (
            payload.scheduled_at,
            payload.interviewer_id,
            payload.mode,
            payload.location,
            payload.outcome,
            payload.notes,
            interview_id,
        ),
    )
    return MessageResponse(message="Interview updated")


@router.delete("/interviews/{interview_id}", response_model=MessageResponse)
async def delete_interview(
    interview_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("interviews", "delete")),
):
    execute_write("DELETE FROM interviews WHERE interview_id = %s", (interview_id,))
    return MessageResponse(message="Interview deleted")


@router.post("/offers", response_model=MessageResponse, status_code=201)
async def create_offer(
    payload: OfferCreate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("offers", "create")),
):
    execute_one(
        """
        INSERT INTO offers (application_id, offer_date, salary, currency, status, accepted_at)
        VALUES (%s,%s,%s,%s,%s,%s) RETURNING offer_id
        """,
        (
            payload.application_id,
            payload.offer_date,
            payload.salary,
            payload.currency,
            payload.status,
            payload.accepted_at,
        ),
    )
    return MessageResponse(message="Offer created")


@router.get("/offers", response_model=PaginatedResponse)
async def list_offers(
    page: int = Query(1, ge=1),
    limit: int = Query(20),
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("offers", "view")),
):
    offset = (page - 1) * limit
    count_row = execute_one("SELECT COUNT(*) AS cnt FROM offers", ())
    total = count_row["cnt"] if count_row else 0
    rows = execute_query("SELECT * FROM offers ORDER BY offer_id DESC LIMIT %s OFFSET %s", (limit, offset))
    return PaginatedResponse(
        data=rows,
        total=total,
        page=page,
        limit=limit,
        total_pages=(total // limit) + (1 if total % limit else 0),
    )


@router.get("/offers/{offer_id}", response_model=OfferResponse)
async def get_offer(
    offer_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("offers", "view")),
):
    row = execute_one("SELECT * FROM offers WHERE offer_id = %s", (offer_id,))
    if not row:
        raise HTTPException(status_code=404, detail="Offer not found")
    return OfferResponse(**row)


@router.put("/offers/{offer_id}", response_model=MessageResponse)
async def update_offer(
    offer_id: int,
    payload: OfferUpdate,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("offers", "update")),
):
    execute_write(
        """
        UPDATE offers SET offer_date=%s, salary=%s, currency=%s,
            status=%s, accepted_at=%s
        WHERE offer_id=%s
        """,
        (
            payload.offer_date,
            payload.salary,
            payload.currency,
            payload.status,
            payload.accepted_at,
            offer_id,
        ),
    )
    return MessageResponse(message="Offer updated")


@router.delete("/offers/{offer_id}", response_model=MessageResponse)
async def delete_offer(
    offer_id: int,
    current_user: UserResponse = Depends(get_current_active_user),
    permission: bool = Depends(require_permission("offers", "delete")),
):
    execute_write("DELETE FROM offers WHERE offer_id = %s", (offer_id,))
    return MessageResponse(message="Offer deleted")
