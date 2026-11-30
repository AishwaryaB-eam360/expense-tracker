"""The GraphQL API, built with Strawberry on the same models and session as REST."""

from datetime import date

import strawberry
from fastapi import Depends
from sqlalchemy import select
from sqlalchemy.orm import Session
from strawberry.fastapi import GraphQLRouter

from app.database import get_db
from app.models import Category, Expense
from app.routes import find_expenses
from app.schemas import ExpenseCreate


@strawberry.type(name="Category")
class CategoryType:
    """A category as GraphQL shows it."""

    id: int
    name: str
    expenses: list["ExpenseType"]


@strawberry.type(name="Expense")
class ExpenseType:
    """An expense as GraphQL shows it."""

    id: int
    amount: float
    description: str
    spent_on: date
    category: CategoryType


@strawberry.input
class ExpenseInput:
    """The data needed to add an expense."""

    amount: float
    description: str
    spent_on: date
    category_id: int


@strawberry.type
class Query:
    """Everything a client can read."""

    @strawberry.field
    def expenses(
        self,
        info: strawberry.Info,
        category_id: int | None = None,
        from_date: date | None = None,
        to_date: date | None = None,
    ) -> list[ExpenseType]:
        """Return the expenses, narrowed by any filters that were given."""
        db: Session = info.context["db"]
        return find_expenses(db, category_id, from_date, to_date)

    @strawberry.field
    def categories(self, info: strawberry.Info) -> list[CategoryType]:
        """Return all categories."""
        db: Session = info.context["db"]
        return db.scalars(select(Category).order_by(Category.id)).all()


@strawberry.type
class Mutation:
    """Everything a client can change."""

    @strawberry.mutation
    def add_expense(self, info: strawberry.Info, input: ExpenseInput) -> ExpenseType:
        """Create an expense and return it."""
        db: Session = info.context["db"]
        data = ExpenseCreate(**strawberry.asdict(input))  # the same rules as REST
        if db.get(Category, data.category_id) is None:
            raise ValueError("Category not found")
        expense = Expense(**data.model_dump())
        db.add(expense)
        db.commit()
        db.refresh(expense)
        return expense

    @strawberry.mutation
    def delete_expense(self, info: strawberry.Info, id: int) -> bool:
        """Delete an expense. A missing id is a GraphQL error."""
        db: Session = info.context["db"]
        expense = db.get(Expense, id)
        if expense is None:
            raise ValueError("Expense not found")
        db.delete(expense)
        db.commit()
        return True


def get_context(db: Session = Depends(get_db)):
    """Give every GraphQL request the same kind of session that REST gets."""
    return {"db": db}


schema = strawberry.Schema(query=Query, mutation=Mutation)
graphql_app = GraphQLRouter(schema, context_getter=get_context)
