from decimal import Decimal

import pytest

from poycash import Ledger, Transaction


def test_ledger_tracks_balances_and_summary():
    ledger = Ledger()
    ledger.add_account("Checking", starting_balance=1000)

    ledger.add_transaction(
        Transaction(25, "Groceries", category="food", account="Checking", kind="expense")
    )
    ledger.add_transaction(
        Transaction(50, "Paycheck", category="income", account="Checking", kind="income")
    )

    assert ledger.get_account_balance("Checking") == Decimal("1025.00")
    assert ledger.accounts["Checking"].balance == Decimal("1025.00")
    summary = ledger.summary()
    assert summary["income"] == Decimal("50.00")
    assert summary["expenses"] == Decimal("25.00")
    assert summary["net"] == Decimal("25.00")


def test_budget_status_computes_remaining_and_usage():
    ledger = Ledger()
    ledger.add_account("Checking")
    ledger.add_budget("food", 100)
    ledger.add_transaction(
        Transaction(60, "Dinner", category="food", account="Checking", kind="expense")
    )

    status = ledger.get_budget_status("food")
    assert status["spent"] == Decimal("60.00")
    assert status["remaining"] == Decimal("40.00")
    assert status["percent_used"] == Decimal("60.00")


def test_filter_transactions_supports_account_and_category_filters():
    ledger = Ledger()
    ledger.add_account("Checking")
    ledger.add_account("Savings")
    ledger.add_transaction(Transaction(10, "Coffee", category="food", account="Checking", kind="expense"))
    ledger.add_transaction(Transaction(20, "Lunch", category="food", account="Checking", kind="expense"))
    ledger.add_transaction(Transaction(100, "Bonus", category="income", account="Savings", kind="income"))

    account_results = ledger.filter_transactions(account="Checking")
    category_results = ledger.filter_transactions(category="food")
    assert len(account_results) == 2
    assert len(category_results) == 2


def test_unknown_accounts_raise_key_error():
    ledger = Ledger()
    with pytest.raises(KeyError):
        ledger.add_transaction(Transaction(10, "Coffee", category="food", account="Checking", kind="expense"))
