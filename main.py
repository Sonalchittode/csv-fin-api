from contextlib import asynccontextmanager
from fastapi import FastAPI, File, HTTPException, UploadFile
from pydantic import BaseModel, Field
from database import init_db
from service import ExpenseService

@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield

app = FastAPI(title="Expense Tracker & CSV Ingestion API", lifespan = lifespan)
service = ExpenseService()

class ExpenseCreate(BaseModel):
    title: str = Field(..., min_length=1, max_length=100)
    category: str = Field(..., min_length=1, max_length=50)
    amount: float = Field(..., gt=0)

@app.post("/expenses",status_code=201)
def create_expense(payload: ExpenseCreate):
    return service.add_expense(payload.title, payload.category, payload.amount)

@app.get("/expenses")
def list_expenses(category: str | None = None):
    return service.get_all_expenses(category)

@app.get("/expenses/summary")
def category_summary():
    return service.get_category_summary()

@app.delete("/expenses/{expense_id}")
def remove_expense(expense_id: int):
    if not service.delete_expense(expense_id):
        raise HTTPException(status_code=404, detail="Expense not found.")
    return {"message": f"Expense {expense_id} deleted"}

@app.post("expenses/upload-csv")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename or not file.filename.endswith(".csv"):
        raise HTTPException(status_code=400, detail="Only CSV files are supported")
    content = (await file.read()).decode("utf-8")
    return service.ingest_csv(content)

