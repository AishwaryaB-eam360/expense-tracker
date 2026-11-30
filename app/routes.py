"""The REST endpoints: categories, expenses and the monthly summary."""

from datetime import date, datetime

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.database import get_db
from app.models import Category, Expense
from app.schemas import (
    CategoryCreate,
    CategoryOut,
    CategorySummary,
    ExpenseCreate,
    ExpenseOut,
    SummaryOut,
)

router = APIRouter()


def get_or_404(db: Session, model, item_id: int):
    """Return the row with this id, or answer 404 if there is none."""
    item = db.get(model, item_id)
    if item is None:
        raise HTTPException(404, f"{model.__name__} not found")
    return item


def name_is_taken(db: Session, name: str) -> bool:
    """Tell whether a category with this name already exists."""
    return db.scalar(select(Category).where(Category.name == name)) is not None


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.scalars(select(Category)).all()


@router.get("/categories/{category_id}", response_model=CategoryOut)
def get_category(category_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Category, category_id)


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryCreate, db: Session = Depends(get_db)):
    if name_is_taken(db, data.name):
        raise HTTPException(409, "Category name already exists")
    category = Category(name=data.name)
    db.add(category)
    db.commit()
    db.refresh(category)
    return category


@router.put("/categories/{category_id}", response_model=CategoryOut)
def update_category(category_id: int, data: CategoryCreate, db: Session = Depends(get_db)):
    category = get_or_404(db, Category, category_id)
    if data.name != category.name and name_is_taken(db, data.name):
        raise HTTPException(409, "Category name already exists")
    category.name = data.name
    db.commit()
    db.refresh(category)
    return category


@router.delete("/categories/{category_id}", status_code=204)
def delete_category(category_id: int, db: Session = Depends(get_db)):
    category = get_or_404(db, Category, category_id)
    if category.expenses:
        raise HTTPException(409, "Category has expenses; delete or move them first")
    db.delete(category)
    db.commit()


def find_expenses(
    db: Session,
    category_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
) -> list[Expense]:
    """Return the expenses, narrowed by any filters that were given.

    REST and GraphQL both call this, so the filter rules live in one place.
    """
    query = select(Expense)
    if category_id is not None:
        query = query.where(Expense.category_id == category_id)
    if from_date is not None:
        query = query.where(Expense.spent_on >= from_date)
    if to_date is not None:
        query = query.where(Expense.spent_on <= to_date)
    return db.scalars(query.order_by(Expense.spent_on, Expense.id)).all()


@router.get("/expenses", response_model=list[ExpenseOut])
def list_expenses(
    category_id: int | None = None,
    from_date: date | None = None,
    to_date: date | None = None,
    db: Session = Depends(get_db),
):
    return find_expenses(db, category_id, from_date, to_date)


@router.get("/expenses/{expense_id}", response_model=ExpenseOut)
def get_expense(expense_id: int, db: Session = Depends(get_db)):
    return get_or_404(db, Expense, expense_id)


@router.post("/expenses", response_model=ExpenseOut, status_code=201)
def create_expense(data: ExpenseCreate, db: Session = Depends(get_db)):
    get_or_404(db, Category, data.category_id)
    expense = Expense(**data.model_dump())
    db.add(expense)
    db.commit()
    db.refresh(expense)
    return expense


@router.put("/expenses/{expense_id}", response_model=ExpenseOut)
def update_expense(expense_id: int, data: ExpenseCreate, db: Session = Depends(get_db)):
    expense = get_or_404(db, Expense, expense_id)
    get_or_404(db, Category, data.category_id)
    expense.amount = data.amount
    expense.description = data.description
    expense.spent_on = data.spent_on
    expense.category_id = data.category_id
    db.commit()
    db.refresh(expense)
    return expense


@router.delete("/expenses/{expense_id}", status_code=204)
def delete_expense(expense_id: int, db: Session = Depends(get_db)):
    db.delete(get_or_404(db, Expense, expense_id))
    db.commit()


@router.get("/summary", response_model=SummaryOut)
def get_summary(month: str | None = None, db: Session = Depends(get_db)):
    try:
        if month is None or len(month) != 7:
            raise ValueError
        datetime.strptime(month, "%Y-%m")
    except ValueError:
        raise HTTPException(400, "month is required, as YYYY-MM")

    totals = {}
    for expense in find_expenses(db):
        if expense.spent_on.strftime("%Y-%m") == month:
            name = expense.category.name
            totals[name] = totals.get(name, 0) + expense.amount

    total = sum(totals.values())
    categories = [
        CategorySummary(category=name, total=amount, percentage=round(amount / total * 100, 2))
        for name, amount in totals.items()
    ]
    return SummaryOut(month=month, total=total, categories=categories)
