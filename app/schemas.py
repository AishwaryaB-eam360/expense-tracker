"""Pydantic schemas: the shape of the data the API accepts and returns."""

from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class CategoryCreate(BaseModel):
    """What the client sends to create or rename a category."""

    name: str = Field(min_length=1, max_length=50)


class CategoryOut(BaseModel):
    """What the API sends back for a category."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    name: str


class ExpenseCreate(BaseModel):
    """What the client sends to create or replace an expense."""

    amount: float = Field(gt=0)
    description: str = Field(min_length=1, max_length=200)
    spent_on: date
    category_id: int


class ExpenseOut(BaseModel):
    """What the API sends back for an expense, with its category inside."""

    model_config = ConfigDict(from_attributes=True)

    id: int
    amount: float
    description: str
    spent_on: date
    category: CategoryOut


class CategorySummary(BaseModel):
    """One category's share of a month."""

    category: str
    total: float
    percentage: float


class SummaryOut(BaseModel):
    """The spending of one month."""

    month: str
    total: float
    categories: list[CategorySummary]
