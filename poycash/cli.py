from __future__ import annotations

import argparse

from .core import CashLedger, format_money


def main() -> int:
    parser = argparse.ArgumentParser(prog="poycash", description="A tiny cash ledger helper")
    parser.add_argument("--balance", action="store_true", help="Show the current ledger balance")
    args = parser.parse_args()

    ledger = CashLedger()
    ledger.add_transaction("opening balance", 100)
    ledger.add_transaction("coffee", -4.5)

    if args.balance:
        print(format_money(ledger.balance()))
    else:
        print("POYCASH ready")
    return 0


if __name__ == "__main__":
    main()
