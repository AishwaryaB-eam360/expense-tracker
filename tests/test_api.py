"""Tests for the REST endpoints and the GraphQL endpoint."""

# ---------- REST ----------


def add_category(client, name="Food"):
    """Create a category and return its id."""
    return client.post("/categories", json={"name": name}).json()["id"]


def add_expense(client, category_id, amount=100, spent_on="2026-03-10"):
    """Create an expense and return the response."""
    body = {
        "amount": amount,
        "description": "Test expense",
        "spent_on": spent_on,
        "category_id": category_id,
    }
    return client.post("/expenses", json=body)


def test_create_and_read_expense(client):
    food = add_category(client)
    created = add_expense(client, food, amount=250)
    assert created.status_code == 201

    fetched = client.get(f"/expenses/{created.json()['id']}")
    assert fetched.status_code == 200
    assert fetched.json()["amount"] == 250
    assert fetched.json()["category"]["name"] == "Food"


def test_filter_expenses(client):
    food = add_category(client, "Food")
    rent = add_category(client, "Rent")
    add_expense(client, food, spent_on="2026-03-10")
    add_expense(client, food, spent_on="2026-04-10")
    add_expense(client, rent, spent_on="2026-03-01")

    assert len(client.get(f"/expenses?category_id={food}").json()) == 2
    assert len(client.get("/expenses?from_date=2026-04-01").json()) == 1
    march_food = f"/expenses?category_id={food}&from_date=2026-03-01&to_date=2026-03-31"
    assert len(client.get(march_food).json()) == 1


def test_negative_amount_is_422(client):
    food = add_category(client)
    assert add_expense(client, food, amount=-5).status_code == 422


def test_missing_expense_is_404(client):
    assert client.get("/expenses/999").status_code == 404


def test_duplicate_category_is_409(client):
    add_category(client, "Food")
    assert client.post("/categories", json={"name": "Food"}).status_code == 409


def test_delete_category_with_expenses_is_409(client):
    food = add_category(client)
    add_expense(client, food)
    assert client.delete(f"/categories/{food}").status_code == 409


def test_summary(client):
    food = add_category(client, "Food")
    rent = add_category(client, "Rent")
    add_expense(client, rent, amount=750, spent_on="2026-03-01")
    add_expense(client, food, amount=250, spent_on="2026-03-10")
    add_expense(client, food, amount=999, spent_on="2026-04-10")  # another month

    summary = client.get("/summary?month=2026-03").json()
    assert summary["total"] == 1000
    assert summary["categories"] == [
        {"category": "Rent", "total": 750, "percentage": 75},
        {"category": "Food", "total": 250, "percentage": 25},
    ]


def test_summary_without_valid_month_is_400(client):
    assert client.get("/summary").status_code == 400
    assert client.get("/summary?month=hello").status_code == 400


# ---------- GraphQL ----------


def graphql(client, query, variables=None):
    """Send a GraphQL operation and return the JSON answer."""
    response = client.post("/graphql", json={"query": query, "variables": variables})
    assert response.status_code == 200
    return response.json()


ADD_EXPENSE = """
mutation ($input: ExpenseInput!) {
  addExpense(input: $input) { id amount category { name } }
}
"""


def test_add_expense_mutation(client):
    food = client.post("/categories", json={"name": "Food"}).json()["id"]
    new = {"amount": 80, "description": "Lunch", "spentOn": "2026-03-10", "categoryId": food}

    answer = graphql(client, ADD_EXPENSE, {"input": new})

    assert "errors" not in answer
    assert answer["data"]["addExpense"]["amount"] == 80
    assert answer["data"]["addExpense"]["category"]["name"] == "Food"


def test_expenses_query_with_nested_category(client):
    food = client.post("/categories", json={"name": "Food"}).json()["id"]
    new = {"amount": 80, "description": "Lunch", "spentOn": "2026-03-10", "categoryId": food}
    graphql(client, ADD_EXPENSE, {"input": new})

    answer = graphql(client, "{ expenses { description category { name } } }")

    assert answer["data"]["expenses"] == [
        {"description": "Lunch", "category": {"name": "Food"}}
    ]


def test_delete_missing_expense_is_an_error(client):
    answer = graphql(client, "mutation { deleteExpense(id: 999) }")
    assert answer["errors"][0]["message"] == "Expense not found"
