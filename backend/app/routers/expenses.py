from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from ..database import SessionLocal
from .. import models, schemas
from ..auth import get_current_user
import pandas as pd
import io
import zipfile

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors

router = APIRouter()


# ================= DATABASE =================
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ================= CREATE =================
@router.post("/create-expense", response_model=schemas.ExpenseOut)
def create_expense(
    expense: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    new_expense = models.Expense(
        category=expense.category,
        description=expense.description,
        amount=expense.amount,
        expense_date=expense.expense_date,
        company_id=current_user.company_id,
        created_by=current_user.id
    )

    db.add(new_expense)

    create_notification(
        db,
        f"Expense {new_expense.category} created (₹{new_expense.amount})",
        current_user.company_id
    )

    db.commit()
    db.refresh(new_expense)

    return new_expense


# ================= GET ALL (ROLE BASED) =================
@router.get("/my-expenses", response_model=list[schemas.ExpenseOut])
def get_expenses(
    search: Optional[str] = "",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense)

    # ===== ROLE FILTER =====
    if current_user.role == "admin":
        pass

    elif current_user.role == "manager":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    elif current_user.role == "employee":
        query = query.filter(
            models.Expense.company_id == current_user.company_id,
            models.Expense.created_by == current_user.id
        )

    # ===== SEARCH =====
    if search:
        query = query.filter(
            or_(
                models.Expense.category.ilike(f"%{search}%"),
                models.Expense.description.ilike(f"%{search}%"),
            )
        )
        expenses = query.order_by(models.Expense.id.asc()).all()

        create_notification(
                db,
                "Viewed expense list",
                current_user.company_id
        )

        db.commit()

        return expenses

    return query.order_by(models.Expense.id.asc()).all()


# ================= DELETE =================
@router.delete("/delete-expense/{expense_id}")
def delete_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense).filter(models.Expense.id == expense_id)

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expense = query.first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    create_notification(
        db,
        f"Expense {expense.category} deleted",
        current_user.company_id
    )

    db.delete(expense)
    db.commit()

    return {"message": "Deleted successfully"}


# ================= SINGLE VIEW =================
@router.get("/expense/{expense_id}", response_model=schemas.ExpenseOut)
def get_single_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense).filter(models.Expense.id == expense_id)

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expense = query.first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")
    create_notification(
        db,
        f"Expense {expense.category} viewed",
        current_user.company_id
    )

    db.commit()
    return expense


# ================= UPDATE =================
@router.put("/update-expense/{expense_id}", response_model=schemas.ExpenseOut)
def update_expense(
    expense_id: int,
    updated: schemas.ExpenseCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense).filter(models.Expense.id == expense_id)

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expense = query.first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    expense.category = updated.category
    expense.description = updated.description
    expense.amount = updated.amount
    expense.expense_date = updated.expense_date

    create_notification(
        db,
        f"Expense {expense.category} updated",
        current_user.company_id
    )

    db.commit()
    db.refresh(expense)

    return expense


# ================= EXPORT PDF =================
@router.get("/export-expenses")
def export_expenses(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense)

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expenses = query.all()

    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>EXPENSE REPORT</b>", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["ID", "Category", "Description", "Amount", "Date"]]

    for exp in expenses:
        data.append([
            exp.id,
            exp.category,
            exp.description,
            f"₹{exp.amount}",
            str(exp.expense_date)
        ])

    table = Table(data)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ]))

    elements.append(table)
    doc.build(elements)

    buffer.seek(0)
    create_notification(
        db,
        "All expenses exported as PDF",
        current_user.company_id
    )

    db.commit()
    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=expenses.pdf"}
    )


# ================= ZIP DOWNLOAD =================
def create_expense_pdf(expense):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph(f"<b>Expense ID:</b> {expense.id}", styles["Title"]))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"Category: {expense.category}", styles["Normal"]))
    elements.append(Paragraph(f"Description: {expense.description}", styles["Normal"]))
    elements.append(Paragraph(f"Amount: ₹{expense.amount}", styles["Normal"]))
    elements.append(Paragraph(f"Date: {expense.expense_date}", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer


def generate_expense_zip(expenses):
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for expense in expenses:
            pdf_buffer = create_expense_pdf(expense)
            zip_file.writestr(
                f"expense_{expense.id}.pdf",
                pdf_buffer.getvalue()
            )

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=expenses.zip"}
    )


@router.get("/download-expenses/zip")
def download_expenses_zip(
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense)

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expenses = query.order_by(models.Expense.id.asc()).all()

    if not expenses:
        raise HTTPException(status_code=404, detail="No expenses found")
    create_notification(
        db,
        "All expenses downloaded as ZIP",
        current_user.company_id
    )

    db.commit()

    return generate_expense_zip(expenses)
    
@router.post("/import-expenses")
async def import_expenses(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):
    try:
        contents = await file.read()

        df = pd.read_excel(io.BytesIO(contents))
        df.columns = df.columns.str.strip().str.lower()

        required_columns = {"category", "description", "amount", "expense_date"}

        if not required_columns.issubset(set(df.columns)):
            raise HTTPException(
                status_code=400,
                detail="Excel must contain: category, description, amount, expense_date"
            )

        for _, row in df.iterrows():
            expense = models.Expense(
                category=str(row["category"]),
                description=str(row["description"]),
                amount=float(row["amount"]),
                expense_date=pd.to_datetime(row["expense_date"]).date(),
                company_id=current_user.company_id,
                created_by=current_user.id
            )
            db.add(expense)

        db.commit()
        create_notification(
            db,
            "Expenses imported from Excel",
             current_user.company_id
        )

        db.commit()

        return {"message": "Expenses imported successfully ✅"}

    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))
@router.get("/download-expense/{expense_id}")
def download_expense(
    expense_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Expense).filter(
        models.Expense.id == expense_id
    )

    if current_user.role != "admin":
        query = query.filter(
            models.Expense.company_id == current_user.company_id
        )

    expense = query.first()

    if not expense:
        raise HTTPException(status_code=404, detail="Expense not found")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>EXPENSE REPORT</b>", styles["Title"]))
    elements.append(Spacer(1, 20))
    elements.append(Paragraph(f"Category: {expense.category}", styles["Normal"]))
    elements.append(Paragraph(f"Description: {expense.description}", styles["Normal"]))
    elements.append(Paragraph(f"Amount: ₹{expense.amount}", styles["Normal"]))
    elements.append(Paragraph(f"Date: {expense.expense_date}", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=expense_{expense_id}.pdf"
        }
    )
from datetime import datetime

def create_notification(db, message, company_id):
    notification = models.Notification(
        message=message,
        company_id=company_id,
        created_at=datetime.utcnow(),
        is_read=0
    )
    db.add(notification)