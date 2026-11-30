# cURL commands

Start the server first: `fastapi dev app/main.py`

## Create an expense

```bash
curl -X POST http://127.0.0.1:8000/expenses \
  -H "Content-Type: application/json" \
  -d '{"amount": 80, "description": "Taxi", "spent_on": "2026-04-25", "category_id": 2}'
```

Answer: `201 Created`, with the new expense and its `id`.

## Fetch expenses

```bash
curl "http://127.0.0.1:8000/expenses?category_id=1&from_date=2026-03-01&to_date=2026-03-31"
```

Answer: `200 OK`, with the Food expenses of March.

## Update an expense

```bash
curl -X PUT http://127.0.0.1:8000/expenses/13 \
  -H "Content-Type: application/json" \
  -d '{"amount": 95, "description": "Taxi to airport", "spent_on": "2026-04-25", "category_id": 2}'
```

Answer: `200 OK`, with the changed expense.

## Delete an expense

```bash
curl -X DELETE http://127.0.0.1:8000/expenses/13 -v
```

Answer: `204 No Content`. The `-v` flag shows the status, because there is no body.
