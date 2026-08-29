from __future__ import annotations

from dataclasses import dataclass, field
from datetime import date, datetime
from decimal import Decimal, InvalidOperation, ROUND_HALF_UP
from typing import Any, Iterable


MONEY_QUANT = Decimal("0.01")


def _money(value: Any) -> Decimal:
    if isinstance(value, Decimal):
        amount = value
    elif isinstance(value, (int, float, str)):
        try:
            amount = Decimal(str(value))
        except InvalidOperation as exc:  # pragma: no cover - defensive
            raise ValueError(f"Invalid monetary value: {value!r}") from exc
    else:
        raise TypeError(f"Unsupported monetary value: {type(value).__name__}")

    return amount.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)


def _as_date(value: Any) -> date:
    if isinstance(value, datetime):
        return value.date()
    if isinstance(value, date):
        return value
    if isinstance(value, str):
        try:
            return date.fromisoformat(value)
        except ValueError as exc:
            raise ValueError(f"Unsupported date format: {value!r}") from exc
    raise TypeError(f"Unsupported date value: {type(value).__name__}")


@dataclass(frozen=True)
class Transaction:
    amount: Decimal | int | float | str
    description: str = ""
    category: str = "uncategorized"
    account: str = "default"
    date: date | datetime | str = field(default_factory=date.today)
    kind: str = "expense"
    metadata: dict[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        object.__setattr__(self, "amount", _money(self.amount))
        object.__setattr__(self, "date", _as_date(self.date))
        kind = str(self.kind).lower()
        if kind not in {"income", "expense"}:
            raise ValueError("kind must be either 'income' or 'expense'")
        object.__setattr__(self, "kind", kind)

    @property
    def signed_amount(self) -> Decimal:
        if self.kind == "income":
            return self.amount
        return -self.amount

    def as_dict(self) -> dict[str, Any]:
        return {
            "amount": str(self.amount),
            "description": self.description,
            "category": self.category,
            "account": self.account,
            "date": self.date.isoformat(),
            "kind": self.kind,
            "metadata": dict(self.metadata),
        }

    @classmethod
    def from_dict(cls, payload: dict[str, Any]) -> "Transaction":
        return cls(
            amount=payload["amount"],
            description=payload.get("description", ""),
            category=payload.get("category", "uncategorized"),
            account=payload.get("account", "default"),
            date=payload.get("date", date.today()),
            kind=payload.get("kind", "expense"),
            metadata=payload.get("metadata", {}),
        )


@dataclass
class Account:
    name: str
    starting_balance: Decimal | int | float | str = 0
    currency: str = "USD"
    metadata: dict[str, Any] = field(default_factory=dict)
    transactions: list[Transaction] = field(default_factory=list, repr=False)

    def __post_init__(self) -> None:
        self.name = str(self.name).strip() or "default"
        self.starting_balance = _money(self.starting_balance)
        self.currency = str(self.currency).upper()

    @property
    def balance(self) -> Decimal:
        total = self.starting_balance
        for txn in self.transactions:
            total += txn.signed_amount
        return total.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP)

    def as_dict(self) -> dict[str, Any]:
        return {
            "name": self.name,
            "starting_balance": str(self.starting_balance),
            "currency": self.currency,
            "metadata": dict(self.metadata),
        }


@dataclass
class Budget:
    category: str
    limit: Decimal | int | float | str
    period: str = "month"

    def __post_init__(self) -> None:
        self.category = str(self.category).strip() or "uncategorized"
        self.limit = _money(self.limit)
        self.period = str(self.period).lower()

    def as_dict(self) -> dict[str, Any]:
        return {
            "category": self.category,
            "limit": str(self.limit),
            "period": self.period,
        }


class Ledger:
    def __init__(self, accounts: Iterable[Account] | None = None, budgets: Iterable[Budget] | None = None) -> None:
        self.accounts: dict[str, Account] = {}
        self.transactions: list[Transaction] = []
        self.budgets: dict[str, Budget] = {}

        for account in accounts or []:
            self.add_account(account)

        for budget in budgets or []:
            self.add_budget(budget)

    def add_account(
        self,
        account: Account | str,
        starting_balance: Decimal | int | float | str = 0,
        currency: str = "USD",
    ) -> Account:
        if isinstance(account, str):
            account_obj = Account(account, starting_balance=starting_balance, currency=currency)
        elif isinstance(account, Account):
            account_obj = account
        else:
            raise TypeError("account must be an Account instance or a name")

        self.accounts[account_obj.name] = account_obj
        return account_obj

    def add_transaction(self, transaction: Transaction | dict[str, Any]) -> Transaction:
        if isinstance(transaction, dict):
            txn = Transaction.from_dict(transaction)
        elif isinstance(transaction, Transaction):
            txn = transaction
        else:
            raise TypeError("transaction must be a Transaction instance or a dictionary")

        if txn.account not in self.accounts:
            raise KeyError(f"Unknown account: {txn.account}")

        self.accounts[txn.account].transactions.append(txn)
        self.transactions.append(txn)
        return txn

    def add_budget(
        self,
        budget: Budget | str,
        limit: Decimal | int | float | str = 0,
        period: str = "month",
    ) -> Budget:
        if isinstance(budget, str):
            budget_obj = Budget(budget, limit=limit, period=period)
        elif isinstance(budget, Budget):
            budget_obj = budget
        else:
            raise TypeError("budget must be a Budget instance or a category name")

        self.budgets[budget_obj.category] = budget_obj
        return budget_obj

    def filter_transactions(
        self,
        *,
        account: str | None = None,
        category: str | None = None,
        kind: str | None = None,
        start: date | str | None = None,
        end: date | str | None = None,
    ) -> list[Transaction]:
        filtered = list(self.transactions)

        if account is not None:
            filtered = [txn for txn in filtered if txn.account == account]
        if category is not None:
            filtered = [txn for txn in filtered if txn.category == category]
        if kind is not None:
            filtered = [txn for txn in filtered if txn.kind == kind.lower()]
        if start is not None:
            start_date = _as_date(start)
            filtered = [txn for txn in filtered if txn.date >= start_date]
        if end is not None:
            end_date = _as_date(end)
            filtered = [txn for txn in filtered if txn.date <= end_date]

        return filtered

    def get_account_balance(self, account_name: str) -> Decimal:
        account = self.accounts.get(account_name)
        if account is None:
            raise KeyError(f"Unknown account: {account_name}")

        return account.balance

    def get_budget_status(self, category: str) -> dict[str, Decimal | str]:
        if category not in self.budgets:
            raise KeyError(f"Unknown budget category: {category}")

        budget = self.budgets[category]
        spent = Decimal("0")
        for txn in self.filter_transactions(category=category, kind="expense"):
            spent += txn.amount

        remaining = budget.limit - spent
        used = (spent / budget.limit * Decimal("100")) if budget.limit else Decimal("0")
        return {
            "category": category,
            "limit": budget.limit,
            "spent": spent.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP),
            "remaining": remaining.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP),
            "percent_used": used.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP),
            "period": budget.period,
        }

    def summary(self) -> dict[str, Decimal | dict[str, Decimal]]:
        income = Decimal("0")
        expenses = Decimal("0")
        for txn in self.transactions:
            if txn.kind == "income":
                income += txn.amount
            else:
                expenses += txn.amount

        balances = {name: self.get_account_balance(name) for name in self.accounts}
        return {
            "income": income.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP),
            "expenses": expenses.quantize(MONEY_QUANT, rounding=ROUND_HALF_UP),
            "net": (income - expenses).quantize(MONEY_QUANT, rounding=ROUND_HALF_UP),
            "accounts": balances,
        }

    def __iter__(self):
        return iter(self.transactions)


__all__ = ["Account", "Budget", "Ledger", "Transaction"]
