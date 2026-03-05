from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from ..database import get_db
from .. import models, schemas, auth
from ..auth import get_current_user
from app.routers.invoices import create_notification
router = APIRouter(tags=["Users"])


@router.post("/register")
def register(user: schemas.UserCreate, db: Session = Depends(get_db)):

    existing = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Email already exists"
        )


    company = models.Company(
        name=user.company_name,
        logo=None,
        signature=None
    )

    db.add(company)
    db.commit()
    db.refresh(company)


    hashed_password = auth.hash_password(user.password)

    new_user = models.User(
        email=user.email,
        password=hashed_password,
        role="manager",
        company_id=company.id
    )

    db.add(new_user)

    
    create_notification(
        db,
        f"New Manager registered: {new_user.email}",
        company.id
    )

    db.commit()

    return {"message": "Manager Registered Successfully ✅"}

@router.post("/login")
def login(user: schemas.UserLogin, db: Session = Depends(get_db)):

    db_user = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if not db_user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    if not auth.verify_password(user.password, db_user.password):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password"
        )

    access_token = auth.create_access_token(
       data={
        "user_id": db_user.id,
        "role": db_user.role,
        "company_id": db_user.company_id
    }
)
    

    return {
        "message": "Login successful",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": db_user.id,
            "email": db_user.email,
            "role": db_user.role,
            "company_id": db_user.company_id
        }
    }


@router.post("/create-employee")
def create_employee(
    user: schemas.UserCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Only manager can create employees")

    existing = db.query(models.User).filter(
        models.User.email == user.email
    ).first()

    if existing:
        raise HTTPException(status_code=400, detail="Email already exists")

    new_employee = models.User(
        email=user.email,
        password=auth.hash_password(user.password),
        role="employee",
        company_id=current_user.company_id
    )

    db.add(new_employee)
    create_notification(
        db,
        f"New Employee created: {new_employee.email}",
        current_user.company_id
    )
    db.commit()

    return {"message": "Employee created successfully ✅"}


@router.get("/my-employees")
def get_employees(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.User)

    if current_user.role == "admin":
        employees = query.filter(
            models.User.role == "employee"
        ).all()

    elif current_user.role == "manager":
        employees = query.filter(
            models.User.company_id == current_user.company_id,
            models.User.role == "employee"
         ).all()

    else:
     raise HTTPException(status_code=403, detail="Not allowed")

    return employees


@router.delete("/delete-employee/{user_id}")
def delete_employee(
    user_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    if current_user.role != "manager":
        raise HTTPException(status_code=403, detail="Only manager allowed")

    employee = db.query(models.User).filter(
        models.User.id == user_id,
        models.User.company_id == current_user.company_id,
        models.User.role == "employee"
    ).first()

    if not employee:
        raise HTTPException(status_code=404, detail="Employee not found")
    create_notification(
         db,
         f"Employee deleted: {employee.email}",
         current_user.company_id
    )
    db.delete(employee)
    db.commit()

    return {"message": "Employee deleted successfully ✅"}

@router.post("/create-admin")
def create_admin(user: schemas.UserLogin, db: Session = Depends(get_db)):

    existing = db.query(models.User).filter(models.User.email == user.email).first()
    if existing:
        raise HTTPException(status_code=400, detail="Admin already exists")

    admin = models.User(
        email=user.email,
        password=auth.hash_password(user.password),
        role="admin",
        company_id=None
    )

    db.add(admin)
    db.commit()

    return {"message": "Admin created successfully ✅"}
@router.put("/notifications/read/{id}")
def mark_notification_read(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    notification = db.query(models.Notification).filter(
        models.Notification.id == id,
        models.Notification.company_id == current_user.company_id
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Not found")

    notification.is_read = 1
    db.commit()

    return {"message": "Marked as read"}
@router.get("/notifications/unread-count")
def unread_count(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    count = db.query(models.Notification).filter(
        models.Notification.company_id == current_user.company_id,
        models.Notification.is_read == 0
    ).count()

    return {"unread": count}

from sqlalchemy import or_

@router.get("/notifications", response_model=list[schemas.NotificationOut])
def get_notifications(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    if current_user.role == "admin":
        # 🔥 Admin sees only his own action notifi
        notifications = db.query(models.Notification).filter(
            models.Notification.user_id == current_user.id
        ).order_by(models.Notification.id.desc()).all()

    else:
        # 🔥 Managers & Employees see company notifications
        notifications = db.query(models.Notification).filter(
            models.Notification.company_id == current_user.company_id
        ).order_by(models.Notification.id.desc()).all()

    return notifications

@router.delete("/notifications/delete/{id}")
def delete_notification(
    id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    notification = db.query(models.Notification).filter(
        models.Notification.id == id,
        models.Notification.company_id == current_user.company_id
    ).first()

    if not notification:
        raise HTTPException(status_code=404, detail="Notification not found")

    db.delete(notification)
    db.commit()

    return {"message": "Notification deleted successfully"}