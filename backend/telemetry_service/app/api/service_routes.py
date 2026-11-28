
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.dependencies import get_db
from app.models.service import Service
from app.schemas.service import ServiceCreate, ServiceResponse

router = APIRouter(prefix="/services", tags=["Services"])


@router.post(
    "",
    response_model=ServiceResponse,
    status_code=status.HTTP_201_CREATED,
)
def register_service(
    service: ServiceCreate,
    db: Session = Depends(get_db),
):
    existing_service = (
        db.query(Service)
        .filter(Service.service_name == service.service_name)
        .first()
    )

    if existing_service:
        raise HTTPException(
            status_code=409,
            detail="Service is already registered.",
        )

    new_service = Service(
        service_name=service.service_name,
        description=service.description,
    )

    try:
        db.add(new_service)
        db.commit()
        db.refresh(new_service)
        return new_service

    except IntegrityError:
        db.rollback()
        raise HTTPException(
            status_code=409,
            detail="Service is already registered.",
        )


@router.get("", response_model=list[ServiceResponse])
def get_services(db: Session = Depends(get_db)):
    return db.query(Service).order_by(Service.id).all()
