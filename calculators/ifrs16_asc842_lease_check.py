"""Standalone IFRS 16 / HKFRS 16 & US GAAP ASC 842 single-lease reference check.

Uses Python standard-library Decimal arithmetic (no external dependencies).
Educational/engineering reference only — does not constitute CPA, audit, or legal
advice (independent of Hong Kong Cap. 588 / Cap. 571).
"""

from __future__ import annotations

from dataclasses import dataclass
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")


def q2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


@dataclass(frozen=True)
class LeasePeriodRow:
    period: int
    opening_liability: Decimal
    payment: Decimal
    interest_expense: Decimal
    principal_reduction: Decimal
    closing_liability: Decimal
    rou_amortization: Decimal
    closing_rou: Decimal


def monthly_rate_from_annual_effective(annual_ibr: Decimal) -> Decimal:
    """Convert an annual effective IBR (e.g. Decimal('0.06')) to monthly effective rate."""
    if annual_ibr <= Decimal("-1"):
        raise ValueError("annual_ibr must be greater than -1")
    return (Decimal("1") + annual_ibr) ** (Decimal("1") / Decimal("12")) - Decimal("1")


def present_value_lease_payments(
    payment: Decimal,
    periods: int,
    periodic_rate: Decimal,
    in_advance: bool = False,
) -> Decimal:
    """Compute PV of fixed lease payments (annuity-due when in_advance=True)."""
    if periods <= 0:
        raise ValueError("periods must be positive")
    if payment < 0:
        raise ValueError("payment cannot be negative")
    if periodic_rate < 0:
        raise ValueError("periodic_rate cannot be negative")

    if periodic_rate == 0:
        return q2(payment * periods)

    pv = Decimal("0")
    for t in range(1, periods + 1):
        exp = t - 1 if in_advance else t
        pv += payment / ((Decimal("1") + periodic_rate) ** exp)
    return q2(pv)


def build_single_lease_schedule(
    monthly_payment: Decimal,
    term_months: int,
    annual_effective_ibr: Decimal,
    in_advance: bool = False,
    initial_direct_costs: Decimal = Decimal("0"),
    prepayments_day1: Decimal = Decimal("0"),
    lease_incentives: Decimal = Decimal("0"),
) -> dict:
    """Generate a single-lease IFRS 16 / HKFRS 16 schedule with closing-balance tie-out.

    Note: Under ASC 842, initial operating lease ROU follows the same Day-1 formula,
    while subsequent P&L expense is straight-line. For full dual-standard portfolios,
    modifications, impairments, and deferred tax, see the browser engine:
    https://greatcountrytools.com/tools/leasepro/
    """
    monthly_payment = q2(monthly_payment)
    r = monthly_rate_from_annual_effective(annual_effective_ibr)
    # Day-1 lease liability excludes payments already made on or before commencement
    pv_all = present_value_lease_payments(monthly_payment, term_months, r, in_advance=in_advance)
    day1_liability = pv_all
    if in_advance:
        # Exclude the Day-1 advance payment from the liability balance after commencement
        day1_liability_after_p1 = q2(pv_all - monthly_payment)
    else:
        day1_liability_after_p1 = day1_liability

    # IFRS 16.24 / ASC 842-20-30-5 Day-1 ROU asset
    rou_day1 = q2(pv_all + initial_direct_costs + prepayments_day1 - lease_incentives)
    monthly_rou_amort = q2(rou_day1 / term_months)

    rows: list[LeasePeriodRow] = []
    bal = day1_liability
    rou_bal = rou_day1
    total_interest = Decimal("0")
    total_payments = Decimal("0")

    for p in range(1, term_months + 1):
        opening = bal
        pmt = monthly_payment
        if in_advance:
            # Payment occurs at start of period; interest accrues on remaining balance
            interest = q2((opening - pmt) * r) if p < term_months else Decimal("0.00")
            if p == term_months:
                pmt = opening
                principal = opening
                closing = Decimal("0.00")
            else:
                principal = q2(pmt - interest)
                closing = q2(opening - pmt + interest)
        else:
            if p == term_months:
                interest = q2(opening * r)
                pmt = q2(opening + interest)
                principal = opening
                closing = Decimal("0.00")
            else:
                interest = q2(opening * r)
                principal = q2(pmt - interest)
                closing = q2(opening - principal)

        if p == term_months:
            amort = rou_bal
            closing_rou = Decimal("0.00")
        else:
            amort = monthly_rou_amort
            closing_rou = q2(rou_bal - amort)

        rows.append(
            LeasePeriodRow(
                period=p,
                opening_liability=opening,
                payment=pmt,
                interest_expense=interest,
                principal_reduction=principal,
                closing_liability=closing,
                rou_amortization=amort,
                closing_rou=closing_rou,
            )
        )
        bal = closing
        rou_bal = closing_rou
        total_interest += interest
        total_payments += pmt

    return {
        "monthly_effective_rate": r.quantize(Decimal("0.000001"), rounding=ROUND_HALF_UP),
        "day1_pv_total": pv_all,
        "day1_liability_after_advance": day1_liability_after_p1,
        "day1_rou_asset": rou_day1,
        "total_payments": q2(total_payments),
        "total_interest": q2(total_interest),
        "closing_liability": rows[-1].closing_liability,
        "closing_rou": rows[-1].closing_rou,
        "schedule": rows,
    }


if __name__ == "__main__":
    result = build_single_lease_schedule(
        monthly_payment=Decimal("50000"),
        term_months=24,
        annual_effective_ibr=Decimal("0.06"),
        in_advance=True,
    )
    print("IFRS 16 / HKFRS 16 Single-Lease Check (24m @ HK$50,000/mo, 6% eff. IBR, In Advance)")
    print(f"  Monthly eff. rate         : {result['monthly_effective_rate']}")
    print(f"  Day-1 PV of all payments  : HK${result['day1_pv_total']:,.2f}")
    print(f"  Liability post Day-1 pmt  : HK${result['day1_liability_after_advance']:,.2f}")
    print(f"  Day-1 ROU Asset           : HK${result['day1_rou_asset']:,.2f}")
    print(f"  Total Interest (24m)      : HK${result['total_interest']:,.2f}")
    print(f"  Closing Liability / ROU   : HK${result['closing_liability']:,.2f} / HK${result['closing_rou']:,.2f}")
