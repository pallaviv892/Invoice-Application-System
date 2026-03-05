from pydantic import BaseModel, EmailStr
from datetime import date
from typing import Optional
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr
    password: str
    company_name: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class InvoiceCreate(BaseModel):
    invoice_number: str
    customer_name: str
    customer_email: EmailStr
    product_name: str
    quantity: int
    unit_price: float
    tax_percentage: float
    discount_percentage: float
    issue_date: date
    due_date: date
    payment_method: str
    status: str


class InvoiceOut(BaseModel):
    id: int
    invoice_number: str
    customer_name: str
    customer_email: str
    product_name: str
    quantity: int
    unit_price: float
    tax_percentage: float
    discount_percentage: float
    issue_date: date
    due_date: date

    subtotal: Optional[float]
    tax_amount: Optional[float]
    discount_amount: Optional[float]
    total_amount: Optional[float]

    payment_method: str
    status: str

    class Config:
        from_attributes = True



class ExpenseCreate(BaseModel):
    category: str
    description: str
    amount: float
    expense_date: date


class ExpenseOut(BaseModel):
    id: int
    category: str
    description: str
    amount: float
    expense_date: date

    class Config:
        from_attributes = True
class EmployeeCreate(BaseModel):
    email: EmailStr
    password: str
class NotificationOut(BaseModel):
    id: int
    message: str
    company_id: int
    is_read: int
    created_at: datetime

    class Config:
        from_attributes = True