from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import SessionLocal
from .. import models
from ..auth import get_current_user

router = APIRouter()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def create_notification(db: Session, message: str, user_id: int):
    notification = models.Notification(
        message=message,
        user_id=user_id
    )
    db.add(notification)
@router.get("/dashboard")
def admin_dashboard(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access Denied")

    total_companies = db.query(models.Company).count()
    total_users = db.query(models.User).count()
    total_managers = db.query(models.User).filter(models.User.role == "manager").count()
    total_employees = db.query(models.User).filter(models.User.role == "employee").count()
    total_invoices = db.query(models.Invoice).count()

    total_revenue = db.query(
        func.sum(models.Invoice.total_amount)
    ).scalar() or 0

    return {
        "total_companies": total_companies,
        "total_users": total_users,
        "total_managers": total_managers,
        "total_employees": total_employees,
        "total_invoices": total_invoices,
        "total_revenue": float(total_revenue)
    }
@router.get("/users")
def get_all_users(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access Denied")

    users = db.query(models.User).all()

    return users
@router.delete("/delete-user/{user_id}")
def delete_user(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access Denied")

    user = db.query(models.User).filter(models.User.id == user_id).first()

    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()

    return {"message": "User deleted successfully"}
@router.get("/companies")
def get_all_companies(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access Denied")

    companies = db.query(models.Company).all()

    return companies
@router.delete("/delete-company/{company_id}")
def delete_company(
    company_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "admin":
        raise HTTPException(status_code=403, detail="Access Denied")

    company = db.query(models.Company).filter(models.Company.id == company_id).first()

    if not company:
        raise HTTPException(status_code=404, detail="Company not found")

    db.delete(company)
    db.commit()

    return {"message": "Company deleted successfully"}
