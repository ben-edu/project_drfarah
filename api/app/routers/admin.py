"""Admin API endpoints — Keycloak-protected.

GET  /api/v1/admin/me                          — return the authenticated user's token claims.
GET  /api/v1/admin/appointments                — list appointments (clinic-staff+)
GET  /api/v1/admin/appointments/{appointment_id} — appointment detail (clinic-staff+)
PATCH /api/v1/admin/appointments/{appointment_id} — update appointment status (clinic-staff+)
POST /api/v1/admin/appointments/{appointment_id}/archive — remove from active list (clinic-admin)
POST /api/v1/admin/appointments/{appointment_id}/restore — restore list visibility (clinic-admin)
"""

import datetime
import logging
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy import or_ as sa_or_
from sqlalchemy.orm import Session, joinedload

from app.core.auth import get_current_user, require_realm_role
from app.core.database import get_db
from app.emails.appointment import send_patient_status_notification
from app.models.appointment import Appointment, AppointmentArchive
from app.models.patient_registration import PatientRegistration
from app.schemas.admin import (
    AdminAppointmentDetail,
    AdminAppointmentListItem,
    AppointmentStatusEnum,
    AppointmentStatusUpdate,
    PaginatedAppointmentResponse,
    AdminRegistrationDetail,
    AdminRegistrationListItem,
    PaginatedRegistrationResponse,
)

logger = logging.getLogger(__name__)
router = APIRouter(tags=["admin"])

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _admin_appointment_list_item(appt: Appointment, archived: bool = False) -> dict:
    """Build a dict for AdminAppointmentListItem from an ORM object.

    The caller must ensure that appt.service is eagerly loaded (joinedload
    or selectinload) to avoid N+1 queries.
    """
    return {
        "id": appt.id,
        "service_code": appt.service.code,
        "service_name": appt.service.name,
        "starts_at": appt.starts_at,
        "first_name": appt.first_name,
        "last_name": appt.last_name,
        "email": appt.email,
        "phone": appt.phone,
        "reason_category": appt.reason_category,
        "status": appt.status,
        "archived": archived,
        "source": appt.source,
        "created_at": appt.created_at,
    }


def _admin_appointment_detail(appt: Appointment, archived: bool = False) -> dict:
    """Build a dict for AdminAppointmentDetail from an ORM object."""
    return {
        "id": appt.id,
        "service_code": appt.service.code,
        "service_name": appt.service.name,
        "starts_at": appt.starts_at,
        "ends_at": appt.ends_at,
        "timezone": appt.timezone,
        "first_name": appt.first_name,
        "last_name": appt.last_name,
        "email": appt.email,
        "phone": appt.phone,
        "reason_category": appt.reason_category,
        "status": appt.status,
        "archived": archived,
        "source": appt.source,
        "created_at": appt.created_at,
        "updated_at": appt.updated_at,
    }


def _admin_registration_list_item(registration: PatientRegistration) -> dict:
    return {
        "id": registration.id,
        "public_reference": registration.public_reference,
        "appointment_reference": registration.appointment_reference,
        "first_name": registration.first_name,
        "last_name": registration.last_name,
        "email": registration.email,
        "phone": registration.phone,
        "status": registration.status,
        "updated_at": registration.updated_at,
        "submitted_at": registration.submitted_at,
    }


def _admin_registration_detail(registration: PatientRegistration) -> dict:
    data = _admin_registration_list_item(registration)
    data.update({
        "date_of_birth": registration.date_of_birth.isoformat() if registration.date_of_birth else None,
        "address_line1": registration.address_line1,
        "address_line2": registration.address_line2,
        "city": registration.city,
        "state": registration.state,
        "postal_code": registration.postal_code,
        "emergency_contact_name": registration.emergency_contact_name,
        "emergency_contact_phone": registration.emergency_contact_phone,
        "privacy_acknowledged": registration.privacy_acknowledged,
    })
    return data


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------


@router.get("/admin/me")
async def admin_me(user: dict = Depends(get_current_user)):
    """Return the authenticated user's identity and realm roles.

    Protected by Keycloak JWT — any valid token from the realm is accepted.
    """
    return {
        "sub": user["sub"],
        "preferred_username": user["preferred_username"],
        "email": user["email"],
        "roles": user["roles"],
    }


@router.get(
    "/admin/appointments",
    response_model=PaginatedAppointmentResponse,
    dependencies=[Depends(require_realm_role("clinic-staff"))],
)
def list_admin_appointments(
    status_filter: Optional[str] = Query(
        default=None,
        alias="status",
        description="Filter by appointment status (e.g. pending, confirmed)",
    ),
    date_from: Optional[str] = Query(
        default=None,
        description="ISO date/datetime — filter starts_at >= this value",
    ),
    date_to: Optional[str] = Query(
        default=None,
        description="ISO date/datetime — filter starts_at <= this value",
    ),
    q: Optional[str] = Query(
        default=None,
        description="Search query — matches name, email, phone, or appointment id",
    ),
    limit: int = Query(default=25, ge=1, le=100, description="Page size"),
    offset: int = Query(default=0, ge=0, description="Offset for pagination"),
    order: str = Query(
        default="starts_at.asc",
        description="Sort field and direction: starts_at.asc (default) or starts_at.desc",
    ),
    archived: bool = Query(default=False, description="Archived appointments only (clinic-admin)"),
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """List appointments with filtering and pagination.

    Requires clinic-staff (or clinic-admin, which inherits it).
    """
    # --- Build base query (eager-load service to avoid N+1) ---
    if archived and "clinic-admin" not in user["roles"]:
        raise HTTPException(status_code=403, detail="Requires clinic-admin role")
    archive_exists = db.query(AppointmentArchive).filter(
        AppointmentArchive.appointment_id == Appointment.id
    ).exists()
    query = db.query(Appointment).options(joinedload(Appointment.service)).filter(
        archive_exists if archived else ~archive_exists
    )

    # --- Status filter ---
    if status_filter is not None:
        if status_filter not in AppointmentStatusEnum.__members__:
            raise HTTPException(
                status_code=422,
                detail=f"Invalid status '{status_filter}'. "
                f"Valid values: {', '.join(AppointmentStatusEnum.__members__)}",
            )
        query = query.filter(Appointment.status == status_filter)

    # --- Date range filters ---
    if date_from is not None:
        try:
            dt_from = datetime.datetime.fromisoformat(date_from)
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail="Invalid date_from format — use ISO 8601 (e.g. 2026-07-01 or 2026-07-01T00:00:00)",
            )
        query = query.filter(Appointment.starts_at >= dt_from)

    if date_to is not None:
        try:
            dt_to = datetime.datetime.fromisoformat(date_to)
        except ValueError:
            raise HTTPException(
                status_code=422,
                detail="Invalid date_to format — use ISO 8601 (e.g. 2026-07-31 or 2026-07-31T23:59:59)",
            )
        query = query.filter(Appointment.starts_at <= dt_to)

    # --- Free-text search ---
    if q is not None:
        search = f"%{q}%"
        # Also match by integer id if q looks like a number.
        filters = [
            Appointment.first_name.ilike(search),
            Appointment.last_name.ilike(search),
            Appointment.email.ilike(search),
            Appointment.phone.ilike(search),
        ]
        try:
            ref_id = int(q)
            filters.append(Appointment.id == ref_id)
        except ValueError:
            pass
        query = query.filter(sa_or_(*filters))

    # --- Count total (before pagination) ---
    total = query.count()

    # --- Ordering ---
    if order == "starts_at.desc":
        query = query.order_by(Appointment.starts_at.desc())
    else:
        query = query.order_by(Appointment.starts_at.asc())

    # --- Pagination ---
    appointments = query.offset(offset).limit(limit).all()

    items = [_admin_appointment_list_item(a, archived) for a in appointments]
    return {
        "items": items,
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get(
    "/admin/appointments/{appointment_id}",
    response_model=AdminAppointmentDetail,
    dependencies=[Depends(require_realm_role("clinic-staff"))],
)
def get_admin_appointment(
    appointment_id: int,
    user: dict = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    """Return full detail for a single appointment.

    Requires clinic-staff (or clinic-admin, which inherits it).
    """
    appt = (
        db.query(Appointment)
        .options(joinedload(Appointment.service))
        .filter(Appointment.id == appointment_id)
        .first()
    )
    if appt is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    archived = db.get(AppointmentArchive, appointment_id) is not None
    if archived and "clinic-admin" not in user["roles"]:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return _admin_appointment_detail(appt, archived)


@router.patch(
    "/admin/appointments/{appointment_id}",
    response_model=AdminAppointmentDetail,
    dependencies=[Depends(require_realm_role("clinic-staff"))],
)
def patch_admin_appointment(
    appointment_id: int,
    body: AppointmentStatusUpdate,
    db: Session = Depends(get_db),
):
    """Update an appointment's status.

    Requires clinic-staff (or clinic-admin, which inherits it). A real
    transition to confirmed or cancelled triggers a privacy-safe patient
    email after the status is committed. Email failure never rolls back the
    status change.
    """
    appt = (
        db.query(Appointment)
        .options(joinedload(Appointment.service))
        .filter(Appointment.id == appointment_id)
        .with_for_update(of=Appointment)
        .first()
    )
    if appt is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    if db.get(AppointmentArchive, appointment_id) is not None:
        raise HTTPException(status_code=409, detail="Restore the archived appointment before changing its status")

    previous_status = appt.status
    new_status = body.status.value

    appt.status = new_status
    appt.updated_at = datetime.datetime.now(datetime.timezone.utc)
    db.commit()
    db.refresh(appt)

    logger.info(
        "Admin status update: appointment %s %s -> %s by staff",
        appointment_id,
        previous_status,
        new_status,
    )

    if previous_status != new_status and new_status in {"confirmed", "cancelled"}:
        try:
            accepted = send_patient_status_notification(appt, new_status)
        except Exception:
            # Defensive guard: the email orchestrator is designed never to
            # raise, but a provider or future implementation must not turn a
            # persisted status change into an API failure.
            logger.exception(
                "Unexpected patient status email failure for appointment %s",
                appointment_id,
            )
        else:
            if not accepted:
                logger.warning(
                    "Patient %s email was not accepted for appointment %s",
                    new_status,
                    appointment_id,
                )

    return _admin_appointment_detail(appt)


def _lock_appointment(db: Session, appointment_id: int) -> Appointment:
    appt = db.query(Appointment).filter(
        Appointment.id == appointment_id
    ).with_for_update().first()
    if appt is None:
        raise HTTPException(status_code=404, detail="Appointment not found")
    return appt


@router.post("/admin/appointments/{appointment_id}/archive")
def archive_admin_appointment(
    appointment_id: int,
    user: dict = Depends(require_realm_role("clinic-admin")),
    db: Session = Depends(get_db),
):
    """Remove a terminal appointment from the normal list without deleting data."""
    appt = _lock_appointment(db, appointment_id)
    if appt.status not in {"cancelled", "completed", "no_show"}:
        raise HTTPException(status_code=409, detail="Cancel an active appointment before archiving it")
    if db.get(AppointmentArchive, appointment_id) is None:
        if not user.get("sub"):
            raise HTTPException(status_code=403, detail="Authenticated subject required")
        db.add(AppointmentArchive(appointment_id=appointment_id, archived_by=user["sub"]))
        db.commit()
        logger.info("Admin appointment archived: id=%s", appointment_id)
    return {"id": appointment_id, "archived": True}


@router.post("/admin/appointments/{appointment_id}/restore")
def restore_admin_appointment(
    appointment_id: int,
    user: dict = Depends(require_realm_role("clinic-admin")),
    db: Session = Depends(get_db),
):
    """Restore visibility only; never reactivate a cancelled appointment."""
    _lock_appointment(db, appointment_id)
    archive = db.get(AppointmentArchive, appointment_id)
    if archive is not None:
        db.delete(archive)
        db.commit()
        logger.info("Admin appointment restored: id=%s", appointment_id)
    return {"id": appointment_id, "archived": False}


@router.get(
    "/admin/registrations",
    response_model=PaginatedRegistrationResponse,
    dependencies=[Depends(require_realm_role("clinic-staff"))],
)
def list_admin_registrations(
    status_filter: Optional[str] = Query(default=None, alias="status"),
    q: Optional[str] = Query(default=None),
    limit: int = Query(default=25, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    db: Session = Depends(get_db),
):
    query = db.query(PatientRegistration)
    if status_filter:
        if status_filter not in ("draft", "submitted"):
            raise HTTPException(status_code=422, detail="Invalid registration status")
        query = query.filter(PatientRegistration.status == status_filter)
    if q:
        search = f"%{q}%"
        query = query.filter(sa_or_(
            PatientRegistration.public_reference.ilike(search),
            PatientRegistration.first_name.ilike(search),
            PatientRegistration.last_name.ilike(search),
            PatientRegistration.email.ilike(search),
            PatientRegistration.phone.ilike(search),
        ))
    total = query.count()
    rows = query.order_by(PatientRegistration.updated_at.desc()).offset(offset).limit(limit).all()
    return {
        "items": [_admin_registration_list_item(row) for row in rows],
        "total": total,
        "limit": limit,
        "offset": offset,
    }


@router.get(
    "/admin/registrations/{registration_id}",
    response_model=AdminRegistrationDetail,
    dependencies=[Depends(require_realm_role("clinic-staff"))],
)
def get_admin_registration(registration_id: int, db: Session = Depends(get_db)):
    registration = db.query(PatientRegistration).filter(PatientRegistration.id == registration_id).first()
    if registration is None:
        raise HTTPException(status_code=404, detail="Registration not found")
    return _admin_registration_detail(registration)

