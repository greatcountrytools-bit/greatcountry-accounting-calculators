"""Standalone Hong Kong 2025-2026 SME Employment Compliance Reference Checks.

Covers:
1. Abolition of MPF offsetting (effective 1 May 2025): Pre- vs. Post-transition
   LSP / SP split with HK$22,500 x 2/3 wage cap and HK$390,000 total ceiling.
2. "468" continuous contract rule (effective 18 Jan 2026): Rolling 4-week
   68-hour threshold (and 17-hour/week check for legacy comparison).

Educational reference only — does not constitute legal or CPA advice (Cap. 588).
Interactive browser tools: https://sme.greatcountrytools.com/
"""

from __future__ import annotations

from datetime import date, timedelta
from decimal import Decimal, ROUND_HALF_UP

CENT = Decimal("0.01")
TRANSITION_DATE = date(2025, 5, 1)
PRE_END_DATE = date(2025, 4, 30)
MONTHLY_WAGE_CAP = Decimal("22500")
TOTAL_STATUTORY_CAP = Decimal("390000")


def q2(value: Decimal) -> Decimal:
    return value.quantize(CENT, rounding=ROUND_HALF_UP)


def _add_years(d: date, years: int) -> date:
    try:
        return d.replace(year=d.year + years)
    except ValueError:
        # Handle Feb 29 -> Feb 28 in non-leap year
        return d.replace(year=d.year + years, day=28)


def service_years_inclusive(start: date, end: date) -> Decimal:
    """Inclusive service years (full years + remaining days / 365)."""
    if end < start:
        return Decimal("0")
    end_plus = end + timedelta(days=1)
    full = end_plus.year - start.year
    anniv = _add_years(start, full)
    if anniv > end_plus:
        full -= 1
        anniv = _add_years(start, full)
    rem_days = (end_plus - anniv).days
    return Decimal(full) + (Decimal(rem_days) / Decimal("365"))


def calc_mpf_offset_split(
    start: date,
    end: date,
    pre_transition_monthly_salary: Decimal,
    last_monthly_salary: Decimal,
    employer_mandatory_mpf_accrued: Decimal,
    payment_type: str = "SP",
) -> dict:
    """Calculate pre/post 1 May 2025 LSP/SP split before SSA government subsidy."""
    if end < start:
        raise ValueError("end date cannot be earlier than start date")
    if payment_type not in ("SP", "LSP"):
        raise ValueError("payment_type must be 'SP' or 'LSP'")

    min_years = Decimal("2") if payment_type == "SP" else Decimal("5")
    y_total = service_years_inclusive(start, end)
    eligible = y_total >= min_years

    y_pre = service_years_inclusive(start, min(end, PRE_END_DATE)) if start <= PRE_END_DATE else Decimal("0")
    y_post = service_years_inclusive(max(start, TRANSITION_DATE), end) if end >= TRANSITION_DATE else Decimal("0")

    sal_pre = min(MONTHLY_WAGE_CAP, max(Decimal("0"), pre_transition_monthly_salary))
    sal_post = min(MONTHLY_WAGE_CAP, max(Decimal("0"), last_monthly_salary))
    mpf_er = max(Decimal("0"), employer_mandatory_mpf_accrued)

    gross_pre_raw = sal_pre * (Decimal("2") / Decimal("3")) * y_pre if eligible else Decimal("0")
    gross_post_raw = sal_post * (Decimal("2") / Decimal("3")) * y_post if eligible else Decimal("0")

    capped_pre = min(TOTAL_STATUTORY_CAP, gross_pre_raw)
    capped_post = min(TOTAL_STATUTORY_CAP - capped_pre, gross_post_raw)
    total_gross = capped_pre + capped_post
    offset_used = min(capped_pre, mpf_er)
    net_employer_before_ssa = max(Decimal("0"), total_gross - offset_used)

    return {
        "eligible": eligible,
        "years_total": y_total.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
        "years_pre": y_pre.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
        "years_post": y_post.quantize(Decimal("0.0001"), rounding=ROUND_HALF_UP),
        "pre_transition_capped": q2(capped_pre),
        "post_transition_capped": q2(capped_post),
        "total_statutory_gross": q2(total_gross),
        "offsettable_amount": q2(offset_used),
        "net_employer_before_ssa": q2(net_employer_before_ssa),
    }


def check_468_continuous_contract(weekly_hours: list[Decimal]) -> dict:
    """Check Hong Kong 468 continuous contract rule (rolling 4-week sum >= 68 hrs)."""
    if len(weekly_hours) != 4:
        raise ValueError("weekly_hours must contain exactly 4 values")
    if any(h < 0 for h in weekly_hours):
        raise ValueError("weekly_hours cannot be negative")
    total = sum(weekly_hours, Decimal("0"))
    all_17 = all(h >= Decimal("17") for h in weekly_hours)
    all_18 = all(h >= Decimal("18") for h in weekly_hours)
    triggered = total >= Decimal("68") or all_17
    return {
        "total_4w_hours": total.quantize(Decimal("0.1"), rounding=ROUND_HALF_UP),
        "triggered_468": triggered,
        "hours_to_threshold": max(Decimal("0"), Decimal("68") - total).quantize(Decimal("0.1"), rounding=ROUND_HALF_UP),
        "meets_legacy_418": all_18,
    }


if __name__ == "__main__":
    split = calc_mpf_offset_split(
        start=date(2022, 5, 1),
        end=date(2027, 4, 30),
        pre_transition_monthly_salary=Decimal("20000"),
        last_monthly_salary=Decimal("24000"),
        employer_mandatory_mpf_accrued=Decimal("45000"),
        payment_type="SP",
    )
    print("HK MPF Offsetting Abolition Split (2022-05-01 to 2027-04-30, SP)")
    for k, v in split.items():
        print(f"  {k}: {v}")

    r468 = check_468_continuous_contract([Decimal("16"), Decimal("18"), Decimal("16"), Decimal("18")])
    print("\nHK 468 Continuous Contract Check ([16, 18, 16, 18])")
    for k, v in r468.items():
        print(f"  {k}: {v}")
