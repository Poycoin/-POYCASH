from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP
from typing import List


@dataclass(frozen=True)
class Transaction:
    description: str
    amount: Decimal


class CashLedger:
    def __init__(self) -> None:
        self._transactions: List[Transaction] = []

    def add_transaction(self, description: str, amount: Decimal | int | float) -> Transaction:
        normalized = Decimal(str(amount))
        transaction = Transaction(description=description, amount=normalized)
        self._transactions.append(transaction)
        return transaction

    def balance(self) -> Decimal:
        return sum((transaction.amount for transaction in self._transactions), Decimal("0"))

    def transactions(self) -> List[Transaction]:
        return list(self._transactions)


def format_money(amount: Decimal | int | float) -> str:
    normalized = Decimal(str(amount)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
    return f"${normalized:,.2f}"
