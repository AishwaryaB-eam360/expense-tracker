"""Fill the database with sample categories and expenses.

Run it with:  python seed.py
It deletes the old data first, so it is safe to run again.
"""

from datetime import date

from app.database import Base, SessionLocal, engine
from app.models import Category, Expense


def main():
    """Recreate the tables and insert the sample data."""
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with SessionLocal() as db:
        food = Category(name="Food")
        transport = Category(name="Transport")
        rent = Category(name="Rent")
        fun = Category(name="Fun")
        utilities = Category(name="Utilities")
        categories = [food, transport, rent, fun, utilities]
        db.add_all(categories)
        db.commit()

        expenses = [
            # March 2026
            Expense(amount=1200, description="March rent", spent_on=date(2026, 3, 1), category=rent),
            Expense(amount=250, description="Groceries", spent_on=date(2026, 3, 5), category=food),
            Expense(amount=100, description="Monthly bus pass", spent_on=date(2026, 3, 7), category=transport),
            Expense(amount=200, description="Concert ticket", spent_on=date(2026, 3, 14), category=fun),
            Expense(amount=150, description="Dinner out", spent_on=date(2026, 3, 18), category=food),
            Expense(amount=100, description="Electricity bill", spent_on=date(2026, 3, 20), category=utilities),
            # April 2026
            Expense(amount=1200, description="April rent", spent_on=date(2026, 4, 1), category=rent),
            Expense(amount=300, description="Groceries", spent_on=date(2026, 4, 6), category=food),
            Expense(amount=150, description="Train tickets", spent_on=date(2026, 4, 9), category=transport),
            Expense(amount=150, description="Movie night", spent_on=date(2026, 4, 17), category=fun),
            Expense(amount=100, description="Internet bill", spent_on=date(2026, 4, 21), category=utilities),
            Expense(amount=100, description="Team lunch", spent_on=date(2026, 4, 22), category=food),
        ]
        db.add_all(expenses)
        db.commit()

        print(f"Inserted {len(categories)} categories and {len(expenses)} expenses.")


if __name__ == "__main__":
    main()
