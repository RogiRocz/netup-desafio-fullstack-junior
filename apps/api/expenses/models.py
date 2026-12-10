"""Expense domain models.

TODO (candidate): implement the ``Expense`` model (app label ``expenses``,
model name ``Expense``) with the fields described in CONTRACT.md:

- title, description, amount (decimal, greater than zero), category
- requester (FK to the requesting user)
- created_at (automatic), status (pending | approved | rejected)
- rejection_reason (optional), approved_at (optional)

Generate the migrations with ``python manage.py makemigrations expenses``.
The acceptance tests locate the model with
``django.apps.apps.get_model("expenses", "Expense")``.
"""
