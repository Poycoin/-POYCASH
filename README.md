# Poycash

Poycash is a lightweight personal finance toolkit for tracking accounts, transactions, and budgets.

## Quick start

```python
from decimal import Decimal
from poycash import Ledger, Transaction

ledger = Ledger()
ledger.add_account("Checking", starting_balance=Decimal("1000.00"))
ledger.add_transaction(Transaction(25, "Groceries", category="food", account="Checking", kind="expense"))
ledger.add_transaction(Transaction(50, "Paycheck", category="income", account="Checking", kind="income"))

print(ledger.get_account_balance("Checking"))
print(ledger.summary())
```

## Features

- Account creation with starting balances
- Transaction records for income and expenses
- Category budgets with remaining balances and usage percentages
- Filtering and summary reporting across ledgers
