from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from app.routers import users

from .database import engine
from . import models
from .routers import users, invoices, expenses, reports
from .routers import invoices
from app.routers import expenses
from fastapi.staticfiles import StaticFiles
import os
from .routers import admin
from apscheduler.schedulers.background import BackgroundScheduler
from app.utils.reminder import send_overdue_reminders
from app.database import SessionLocal



models.Base.metadata.create_all(bind=engine)

app = FastAPI()
app.include_router(admin.router, prefix="/admin", tags=["Admin"])
app.include_router(users.router, prefix="/users", tags=["Users"])
app.include_router(invoices.router, prefix="/invoices", tags=["Invoices"])
app.include_router(expenses.router, prefix="/expenses", tags=["Expenses"])
app.include_router(reports.router, prefix="/reports", tags=["Reports"])

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

static_path = os.path.join(BASE_DIR, "static")

app.mount("/static", StaticFiles(directory=static_path), name="static")


app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.options("/{full_path:path}")
async def preflight_handler(full_path: str):
    return {"message": "OK"}
app.include_router(users.router)
app.include_router(invoices.router)
app.include_router(expenses.router)
app.include_router(reports.router)
scheduler = BackgroundScheduler()

def run_reminder_job():
    db = SessionLocal()
    try:
        send_overdue_reminders(db)
    finally:
        db.close()

scheduler.add_job(run_reminder_job, "interval", hours=1)
scheduler.start()

@app.get("/")
def root():
    return {"message": "Backend Running 🚀"}
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

