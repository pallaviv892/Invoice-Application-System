from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
from sqlalchemy import or_
from typing import Optional
from ..database import SessionLocal
from .. import models, schemas
from ..auth import get_current_user
import threading
import io
import zipfile
import pandas as pd
from docx import Document

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4

router = APIRouter()

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()



@router.post("/create-invoice", response_model=schemas.InvoiceOut)
def create_invoice(
    invoice: schemas.InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    subtotal = invoice.quantity * invoice.unit_price
    tax = subtotal * (invoice.tax_percentage / 100)
    discount = subtotal * (invoice.discount_percentage / 100)
    total = subtotal + tax - discount

    new_invoice = models.Invoice(
        **invoice.dict(),
        subtotal=subtotal,
        tax_amount=tax,
        discount_amount=discount,
        total_amount=total,
        company_id=current_user.company_id,
        created_by=current_user.id   
    )

    db.add(new_invoice)

    create_notification(
        db,
        f"Invoice {new_invoice.invoice_number} created",
        current_user.company_id
    )

    db.commit()
    db.refresh(new_invoice)

    return new_invoice
from datetime import date
import smtplib
from email.mime.text import MIMEText

def send_overdue_email(invoice):
    print("Sending email to:", invoice.customer_email)

    sender_email = "venkateshpallavi53@gmail.com"
    sender_password = "ypkv nrxu iucj twjf"

    subject = f"Payment Reminder - Invoice {invoice.invoice_number}"

    body = f"""
Dear {invoice.customer_name},
Payment Details

Bank Name: State Bank of India
Account Name: Vamsi Technologies Pvt Ltd
Account Number: 12345678901
IFSC Code: SBIN0001234
Branch: Hyderabad Main Branch

UPI ID: vamsitech@okaxis

Please mention Invoice Number as reference while making payment.

Your invoice {invoice.invoice_number} is overdue.

Due Date: {invoice.due_date}
Amount: ₹{invoice.total_amount}

Please make payment as soon as possible.
For quick payment:
  {invoice.invoice_number}    

Thank you for your prompt payment.

Regards,
Vamsi Technologies Pvt Ltd

Thank you.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = sender_email
    msg["To"] = invoice.customer_email

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587, timeout=10)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, invoice.customer_email, msg.as_string())
        server.quit()
        print("Email sent successfully")

    except Exception as e:
        print("Email Error:", e)
@router.get("/my-invoices", response_model=list[schemas.InvoiceOut])
def get_invoices(
    search: Optional[str] = "",
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    query = db.query(models.Invoice)

    
    if current_user.role == "admin":
        pass

    elif current_user.role == "manager":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    elif current_user.role == "employee":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id,
            models.Invoice.created_by == current_user.id
        )

    
    if search:
        query = query.filter(
            or_(
                models.Invoice.invoice_number.ilike(f"%{search}%"),
                models.Invoice.customer_name.ilike(f"%{search}%"),
                models.Invoice.customer_email.ilike(f"%{search}%"),
            )
        )

    invoices =  query.order_by(models.Invoice.id.asc()).all()


    today = date.today()

    for invoice in invoices:
        if (
            invoice.due_date < today
            and invoice.status != "Paid"
            and invoice.status != "Overdue"
        ):
            invoice.status = "Overdue"
            create_notification(
                db,
                f"Invoice {invoice.invoice_number} marked as Overdue",
                invoice.company_id
            )


            try:
                send_overdue_email(invoice)
            except Exception as e:
                print("Email Error:", e)

    db.commit()

    return invoices

@router.get("/invoice/{invoice_id}", response_model=schemas.InvoiceOut)
def get_single_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    query = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id
    )

    if current_user.role != "admin":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    invoice = query.first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")
    create_notification(
        db,
        f"Invoice {invoice.invoice_number} viewed sucessfully",
        current_user.company_id
    )

    db.commit()
    return invoice


@router.put("/update-invoice/{invoice_id}")
def update_invoice(
    invoice_id: int,
    updated: schemas.InvoiceCreate,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):

    query = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id
    )

    if current_user.role != "admin":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    invoice = query.first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    subtotal = updated.quantity * updated.unit_price
    tax = subtotal * (updated.tax_percentage / 100)
    discount = subtotal * (updated.discount_percentage / 100)
    total = subtotal + tax - discount

    for key, value in updated.dict().items():
        setattr(invoice, key, value)

    invoice.subtotal = subtotal
    invoice.tax_amount = tax
    invoice.discount_amount = discount
    invoice.total_amount = total

    create_notification(
    db,
    f"Invoice {invoice.invoice_number} updated sucessfully",
    current_user.company_id
    )

    db.commit()
    db.refresh(invoice)

@router.get("/download-invoice/{invoice_id}")
def download_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id
    )

    if current_user.role != "admin":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    invoice = query.first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    logo_path = "app/static/uploads/logos/company1.png"
    sign_path = "app/static/uploads/signatures/sign1.png"

    header_data = []

    if os.path.exists(logo_path):
        logo = Image(logo_path, width=1.2 * inch, height=1.2 * inch)
    else:
        logo = Paragraph("Your Business Name", styles["Heading2"])

    header_text = Paragraph(
        f"<b>Invoice #{invoice.invoice_number}</b><br/>"
        f"Issue Date: {invoice.issue_date}<br/>"
        f"Due Date: {invoice.due_date}",
        styles["Normal"]
    )

    header_data.append([logo, header_text])
    header_table = Table(header_data, colWidths=[2.5 * inch, 3.5 * inch])

    elements.append(header_table)
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(
        f"<b>Bill To:</b><br/>{invoice.customer_name}<br/>{invoice.customer_email}",
        styles["Normal"]
    ))

    elements.append(Spacer(1, 20))

    subtotal = invoice.quantity * invoice.unit_price
    tax = subtotal * (invoice.tax_percentage / 100)
    discount = subtotal * (invoice.discount_percentage / 100)
    total = subtotal + tax - discount

    data = [
        ["Item", "Qty", "Unit Price", "Amount"],
        [
            invoice.product_name,
            invoice.quantity,
            f"₹{invoice.unit_price:.2f}",
            f"₹{total:.2f}"
        ]
    ]

    table = Table(data, colWidths=[2.5 * inch, 1 * inch, 1.5 * inch, 1.5 * inch])

    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#F4B400")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    totals_data = [
        ["Subtotal", f"₹{subtotal:.2f}"],
        ["Tax", f"₹{tax:.2f}"],
        ["Discount", f"-₹{discount:.2f}"],
        ["Total", f"₹{total:.2f}"],
    ]

    totals_table = Table(totals_data, colWidths=[3.5 * inch, 1.5 * inch])

    totals_table.setStyle(TableStyle([
        ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
        ("BACKGROUND", (0, -1), (-1, -1), colors.lightgrey),
        ("GRID", (0, 0), (-1, -1), 0.25, colors.grey),
    ]))

    elements.append(totals_table)
    elements.append(Spacer(1, 40))

    if os.path.exists(sign_path):
        signature = Image(sign_path, width=2 * inch, height=1 * inch)
        elements.append(signature)

    elements.append(Spacer(1, 10))
    elements.append(Paragraph("Authorized Signature", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)

    create_notification(
        db,
        f"Invoice {invoice.invoice_number} downloaded as PDF",
        current_user.company_id
    )

    db.commit()

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={
            "Content-Disposition": f"attachment; filename=invoice_{invoice_id}.pdf"
        }
    )

@router.get("/download-invoices/{file_type}")
def download_invoices(
    file_type: str,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Invoice)

    if current_user.role != "admin":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    invoices = query.all()

    company = db.query(models.Company).filter(
        models.Company.id == current_user.company_id
    ).first()

    if file_type == "zip":

        
        create_notification(
            db,
            "All invoices downloaded as ZIP",
            current_user.company_id
        )

        db.commit()

        return generate_zip(invoices, company)

def generate_pdf(invoices):

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    elements.append(Paragraph("<b>Invoices Report</b>", styles["Title"]))
    elements.append(Spacer(1, 20))

    data = [["Invoice No", "Customer", "Total"]]

    for inv in invoices:
        data.append([
            inv.invoice_number,
            inv.customer_name,
            f"₹{inv.total_amount}"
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

    return StreamingResponse(
        buffer,
        media_type="application/pdf",
        headers={"Content-Disposition": "attachment; filename=invoices.pdf"}
    )

from reportlab.platypus import Image
from reportlab.lib.units import inch
import os


def create_invoice_pdf(invoice, company):

    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    elements = []
    styles = getSampleStyleSheet()

    
    if company.logo:
        from reportlab.platypus import Image
        logo = Image(f"app/static/uploads/logos/{company.logo}", width=100, height=50)
        elements.append(logo)

    elements.append(Paragraph(f"<b>{company.name}</b>", styles["Title"]))
    elements.append(Spacer(1, 20))

    elements.append(Paragraph(f"Invoice No: {invoice.invoice_number}", styles["Normal"]))
    elements.append(Paragraph(f"Issue Date: {invoice.issue_date}", styles["Normal"]))
    elements.append(Paragraph(f"Due Date: {invoice.due_date}", styles["Normal"]))
    elements.append(Spacer(1, 20))


    elements.append(Paragraph("<b>Bill To:</b>", styles["Heading3"]))
    elements.append(Paragraph(invoice.customer_name, styles["Normal"]))
    elements.append(Paragraph(invoice.customer_email, styles["Normal"]))
    elements.append(Spacer(1, 20))

    subtotal = invoice.subtotal
    tax = invoice.tax_amount
    discount = invoice.discount_amount
    total = invoice.total_amount

    data = [
        ["Description", "Qty", "Unit Price", "GST %", "Total"],
        [
            invoice.product_name,
            invoice.quantity,
            f"₹{invoice.unit_price}",
            f"{invoice.tax_percentage}%",
            f"₹{total}"
        ]
    ]

    table = Table(data, colWidths=[150, 50, 80, 60, 80])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
    ]))

    elements.append(table)
    elements.append(Spacer(1, 20))

    
    elements.append(Paragraph(f"Subtotal: ₹{subtotal}", styles["Normal"]))
    elements.append(Paragraph(f"Tax: ₹{tax}", styles["Normal"]))
    elements.append(Paragraph(f"Discount: ₹{discount}", styles["Normal"]))
    elements.append(Spacer(1, 10))
    elements.append(Paragraph(f"<b>Grand Total: ₹{total}</b>", styles["Heading2"]))
    elements.append(Spacer(1, 40))


    if company.signature:
        from reportlab.platypus import Image
        sign = Image(f"app/static/uploads/signatures/{company.signature}", width=120, height=60)
        elements.append(sign)
        elements.append(Paragraph("Authorized Signature", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer
def generate_zip(invoices, company):
    zip_buffer = io.BytesIO()

    with zipfile.ZipFile(zip_buffer, "w", zipfile.ZIP_DEFLATED) as zip_file:
        for inv in invoices:
            pdf_buffer = create_invoice_pdf(inv, company)

            zip_file.writestr(
                f"invoice_{inv.invoice_number}.pdf",
                pdf_buffer.getvalue()
            )

    zip_buffer.seek(0)

    return StreamingResponse(
        zip_buffer,
        media_type="application/zip",
        headers={"Content-Disposition": "attachment; filename=invoices.zip"}
    )
def generate_word(invoices):
    document = Document()
    document.add_heading("Invoices Report", level=1)

    for inv in invoices:
        document.add_paragraph(f"Invoice: {inv.invoice_number}")
        document.add_paragraph(f"Customer: {inv.customer_name}")
        document.add_paragraph(f"Total: ₹{inv.total_amount}")
        document.add_paragraph("-----------")

    buffer = io.BytesIO()
    document.save(buffer)
    buffer.seek(0)

    return StreamingResponse(
        buffer,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=invoices.docx"},
    )
@router.delete("/delete-invoice/{invoice_id}")
def delete_invoice(
    invoice_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    invoice = db.query(models.Invoice).filter(
        models.Invoice.id == invoice_id,
        models.Invoice.company_id == current_user.company_id
    ).first()

    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    
    create_notification(
        db,
        f"Invoice {invoice.invoice_number} deleted successfully",
        current_user.company_id
    )

    db.delete(invoice)
    db.commit()

    return {"message": "Deleted successfully"}
@router.post("/import-invoices")
def import_invoices(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    df = pd.read_excel(file.file)
    df.columns = df.columns.str.strip().str.lower()

    for _, row in df.iterrows():
        subtotal = row["quantity"] * row["unit_price"]
        tax = subtotal * (row["tax_percentage"] / 100)
        discount = subtotal * (row["discount_percentage"] / 100)
        total = subtotal + tax - discount

        invoice = models.Invoice(
            invoice_number=row["invoice_number"],
            customer_name=row["customer_name"],
            customer_email=row["customer_email"],
            product_name=row["product_name"],
            quantity=int(row["quantity"]),
            unit_price=float(row["unit_price"]),
            tax_percentage=float(row["tax_percentage"]),
            discount_percentage=float(row["discount_percentage"]),
            issue_date=pd.to_datetime(row["issue_date"]).date(),
            due_date=pd.to_datetime(row["due_date"]).date(),
            payment_method=row.get("payment_method", "N/A"),
            status=row.get("status", "Pending"),
            subtotal=subtotal,
            tax_amount=tax,
            discount_amount=discount,
            total_amount=total,
            company_id=current_user.company_id,
        )

        db.add(invoice)

    db.commit()
    create_notification(
        db,
        "Invoices imported from Excel",
        current_user.company_id
    )

    db.commit()

    return {"message": "Invoices Imported Successfully ✅"}
from fastapi import Query
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart


from fastapi import Query
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from email.mime.application import MIMEApplication
import smtplib
import io

@router.post("/send-invoice/{invoice_id}")
def send_invoice(
    invoice_id: int,
    email: str = Query(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user)
):

    query = db.query(models.Invoice).filter(
    models.Invoice.id == invoice_id
)

    if current_user.role != "admin":
        query = query.filter(
            models.Invoice.company_id == current_user.company_id
        )

    invoice = query.first()
    if not invoice:
        raise HTTPException(status_code=404, detail="Invoice not found")

    company = db.query(models.Company).filter(
        models.Company.id == current_user.company_id
    ).first()

    pdf_buffer = create_invoice_pdf(invoice, company)
    pdf_bytes = pdf_buffer.getvalue()

    sender_email = "venkateshpallavi53@gmail.com"
    sender_password = "ypkv nrxu iucj twjf"

    subject = f"Invoice {invoice.invoice_number}"
    body = f"""
Hello,

Please find attached invoice.

Invoice Number: {invoice.invoice_number}
Customer: {invoice.customer_name}
Total: ₹{invoice.total_amount}

Thank you.
"""

    message = MIMEMultipart()
    message["From"] = sender_email
    message["To"] = email
    message["Subject"] = subject

    message.attach(MIMEText(body, "plain"))

    
    pdf_attachment = MIMEApplication(pdf_bytes, _subtype="pdf")
    pdf_attachment.add_header(
        "Content-Disposition",
        "attachment",
        filename=f"invoice_{invoice.invoice_number}.pdf"
    )

    message.attach(pdf_attachment)

    try:
        server = smtplib.SMTP("smtp.gmail.com", 587)
        server.starttls()
        server.login(sender_email, sender_password)
        server.sendmail(sender_email, email, message.as_string())
        server.quit()
        create_notification(
            db,
            f"Invoice {invoice.invoice_number} sent to {email}",
            current_user.company_id
        )

        db.commit()

        return {"message": "Invoice sent successfully ✅"}

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


from datetime import datetime
import pytz
def create_notification(db, message, company_id):

    # check if same notification already exists
    existing = db.query(models.Notification).filter(
        models.Notification.message == message,
        models.Notification.company_id == company_id
    ).first()

    # if already exists, do not create again
    if existing:
        return

    ist = pytz.timezone("Asia/Kolkata")

    notification = models.Notification(
        message=message,
        company_id=company_id,
        created_at=datetime.now(ist),
        is_read=0
    )

    db.add(notification)