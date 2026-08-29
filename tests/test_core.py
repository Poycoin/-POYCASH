import unittest
from decimal import Decimal

from poycash import CashLedger, Transaction, format_money


class CashLedgerTests(unittest.TestCase):
    def test_add_transaction_updates_balance(self) -> None:
        ledger = CashLedger()
        ledger.add_transaction("initial deposit", 100)
        ledger.add_transaction("coffee", -4.5)

        self.assertEqual(ledger.balance(), Decimal("95.5"))
        self.assertEqual(ledger.transactions()[0], Transaction("initial deposit", Decimal("100")))

    def test_format_money_uses_two_decimals(self) -> None:
        self.assertEqual(format_money(9.005), "$9.01")


if __name__ == "__main__":
    unittest.main()
