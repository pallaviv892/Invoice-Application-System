from datetime import date
from sqlalchemy.orm import Session
from app import models
import smtplib
from email.mime.text import MIMEText

from datetime import date
from app import models
from sqlalchemy.orm import Session

def send_overdue_reminders(db: Session):

    today = date.today()

    overdue_invoices = db.query(models.Invoice).filter(
        models.Invoice.due_date < today,
        models.Invoice.status != "Paid",
        models.Invoice.status != "Overdue"   # important
    ).all()

    for invoice in overdue_invoices:

        # ✅ Update status
        invoice.status = "Overdue"

        # ✅ SAVE NOTIFICATION HERE
        notification = models.Notification(
            message=f"Invoice {invoice.invoice_number} is overdue",
            company_id=invoice.company_id
        )

        db.add(notification)

        # ✅ Send email
        send_email(invoice)

    db.commit()
def send_email(invoice):

    sender_email = "venkateshpallavi53@gmail.com"
    sender_password = "ypkv nrxu iucj twjf"

    subject = f"Payment Reminder - Invoice {invoice.invoice_number}"

    body = f"""
Dear {invoice.customer_name},

Your invoice {invoice.invoice_number} is overdue.

Due Date: {invoice.due_date}
Amount: ₹{invoice.total_amount}

Please make payment as soon as possible.

Thank you.
"""

    msg = MIMEText(body)
    msg["Subject"] = subject
    msg["From"] = "venkateshpallavi53@gmail.com"
    msg["To"] = invoice.customer_email

    server = smtplib.SMTP("smtp.gmail.com", 587)
    server.starttls()
    server.login("venkateshpallavi53@gmail.com", "ypkv nrxu iucj twjf")
    server.sendmail("venkateshpallavi53@gmail.com", invoice.customer_email, msg.as_string())
    server.quit()