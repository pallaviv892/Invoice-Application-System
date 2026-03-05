from datetime import date
from sqlalchemy import Column, Integer, String, Float, ForeignKey, Date
from sqlalchemy.orm import relationship
from .database import Base

class Company(Base):
    __tablename__ = "companies"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String)
    logo = Column(String, nullable=True)
    signature = Column(String, nullable=True)

    users = relationship("User", back_populates="company")
    invoices = relationship("Invoice", back_populates="company")
    expenses = relationship("Expense", back_populates="company")
    notifications = relationship("Notification", back_populates="company")
class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True)
    password = Column(String)
    role = Column(String)

    company_id = Column(Integer, ForeignKey("companies.id"))
    company = relationship("Company", back_populates="users")

class Invoice(Base):
    __tablename__ = "invoices"

    id = Column(Integer, primary_key=True, index=True)
    invoice_number = Column(String)

    customer_name = Column(String)
    customer_email = Column(String)

    product_name = Column(String)
    quantity = Column(Integer)
    unit_price = Column(Float)

    tax_percentage = Column(Float)
    discount_percentage = Column(Float)

    issue_date = Column(Date, default=date.today)
    due_date = Column(Date)

    subtotal = Column(Float)
    tax_amount = Column(Float)
    discount_amount = Column(Float)
    total_amount = Column(Float)

    payment_method = Column(String, default="N/A")
    status = Column(String, default="Pending")

    company_id = Column(Integer, ForeignKey("companies.id"))
    created_by = Column(Integer, ForeignKey("users.id"))
    company = relationship("Company", back_populates="invoices")

class Expense(Base):
    __tablename__ = "expenses"

    id = Column(Integer, primary_key=True, index=True)

    category = Column(String, nullable=False)
    description = Column(String, nullable=False)
    amount = Column(Float, nullable=False)
    expense_date = Column(Date, default=date.today)

    company_id = Column(Integer, ForeignKey("companies.id"))
    created_by = Column(Integer, ForeignKey("users.id"))   
    company = relationship("Company", back_populates="expenses")
from sqlalchemy import Column, Integer, String, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from datetime import datetime
from .database import Base

class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    message = Column(String, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    is_read = Column(Integer, default=0)

    company_id = Column(Integer, ForeignKey("companies.id"))

    company = relationship("Company", back_populates="notifications")