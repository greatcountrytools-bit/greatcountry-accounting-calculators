"""Standalone IFRS 18 / HKFRS 18 (effective 1 Jan 2027) P&L reclassification bridge check.

Classifies income statement line items into Operating, Investing, Financing,
Income Taxes, and Discontinued Operations, verifying tie-out to Profit for the Period.

Educational reference only — independent of Hong Kong Cap. 588 / Cap. 571.
Interactive browser tool: https://greatcountrytools.com/tools/ifrs18/
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
VALID_CATEGORIES = ("operating", "investing", "financing", "tax", "discontinued")


def q2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class LineItem:
    label: str
    amount: Decimal  # positive = income / gain, negative = expense / loss
    category: str


def summarize_ifrs18_pnl(items: list[LineItem]) -> dict:
    """Summarize line items into IFRS 18 mandatory subtotals and verify tie-out."""
    totals = {cat: Decimal("0.00") for cat in VALID_CATEGORIES}
    for item in items:
        if item.category not in VALID_CATEGORIES:
            raise ValueError(f"Invalid IFRS 18 category: {item.category!r}")
        totals[item.category] += item.amount

    operating_profit = q2(totals["operating"])
    profit_before_financing_and_tax = q2(operating_profit + totals["investing"])
    profit_before_tax = q2(profit_before_financing_and_tax + totals["financing"])
    profit_continuing = q2(profit_before_tax + totals["tax"])
    net_profit = q2(profit_continuing + totals["discontinued"])
    raw_sum = q2(sum((it.amount for it in items), Decimal("0")))

    return {
        "operating_profit": operating_profit,
        "investing_total": q2(totals["investing"]),
        "profit_before_financing_and_tax": profit_before_financing_and_tax,
        "financing_total": q2(totals["financing"]),
        "profit_before_tax": profit_before_tax,
        "tax_total": q2(totals["tax"]),
        "profit_from_continuing_operations": profit_continuing,
        "discontinued_total": q2(totals["discontinued"]),
        "net_profit": net_profit,
        "tie_out_diff": q2(net_profit - raw_sum),
    }


if __name__ == "__main__":
    sample = [
        LineItem("Revenue", Decimal("12000000"), "operating"),
        LineItem("Cost of sales", Decimal("-7200000"), "operating"),
        LineItem("Staff & admin expenses", Decimal("-2400000"), "operating"),
        LineItem("Share of profit of associates (equity method)", Decimal("350000"), "investing"),
        LineItem("Interest income on cash equivalents", Decimal("180000"), "investing"),
        LineItem("Interest expense on bank loans", Decimal("-290000"), "financing"),
        LineItem("Lease liability interest (IFRS 16)", Decimal("-110000"), "financing"),
        LineItem("Income tax expense", Decimal("-420000"), "tax"),
    ]
    res = summarize_ifrs18_pnl(sample)
    print("IFRS 18 / HKFRS 18 Bridge Check (General Corporate Entity)")
    print(f"  Operating profit                   : {res['operating_profit']:,.2f}")
    print(f"  Profit before financing & tax      : {res['profit_before_financing_and_tax']:,.2f}")
    print(f"  Profit before tax                  : {res['profit_before_tax']:,.2f}")
    print(f"  Profit for the period              : {res['net_profit']:,.2f}")
    print(f"  Tie-out diff                       : {res['tie_out_diff']:,.2f}")
