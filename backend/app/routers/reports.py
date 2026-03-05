from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from ..database import SessionLocal
from .. import models
from ..auth import get_current_user 
from app.utils.reminder import send_overdue_reminders
router = APIRouter()



def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/dashboard-summary")
def dashboard_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    
    invoice_query = db.query(models.Invoice)

    if current_user.role == "admin":
        pass  

    elif current_user.role == "manager":
        invoice_query = invoice_query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    elif current_user.role == "employee":
        invoice_query = invoice_query.filter(
            models.Invoice.company_id == current_user.company_id,
            models.Invoice.created_by == current_user.id
        )

    invoices = invoice_query.all()

    total_income = 0

    for inv in invoices:
        subtotal = inv.quantity * inv.unit_price
        tax = subtotal * (inv.tax_percentage / 100)
        discount = subtotal * (inv.discount_percentage / 100)
        total_income += subtotal + tax - discount


    
    expense_query = db.query(func.sum(models.Expense.amount))

    if current_user.role == "admin":
        pass  

    elif current_user.role == "manager":
        expense_query = expense_query.filter(
            models.Expense.company_id == current_user.company_id
        )

    elif current_user.role == "employee":
        expense_query = expense_query.filter(
            models.Expense.company_id == current_user.company_id,
            models.Expense.created_by == current_user.id
        )

    total_expense = expense_query.scalar() or 0

    return {
        "total_income": float(total_income),
        "total_expense": float(total_expense),
        "net_profit": float(total_income - total_expense)
    }
@router.get("/employee-summary")
def employee_summary(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    total_invoices = db.query(models.Invoice).filter(
        models.Invoice.created_by == current_user.id
    ).count()

    total_expenses = db.query(models.Expense).filter(
        models.Expense.created_by == current_user.id
    ).count()

    return {
        "total_invoices": total_invoices,
        "total_expenses": total_expenses
    }
@router.get("/test-reminder")
def test_reminder(db: Session = Depends(get_db)):
    send_overdue_reminders(db)
    return {"message": "Reminder check completed"}