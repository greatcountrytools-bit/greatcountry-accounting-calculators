import unittest
from datetime import date
from decimal import Decimal

from calculators.hk_mpf_offset_468 import calc_mpf_offset_split, check_468_continuous_contract
from calculators.ifrs16_asc842_lease_check import build_single_lease_schedule
from calculators.ifrs18_reclass_bridge import LineItem, summarize_ifrs18_pnl


class TestOpenSourceCalculators(unittest.TestCase):
    def test_ifrs16_in_advance_ties_to_zero(self):
        res = build_single_lease_schedule(
            monthly_payment=Decimal("50000"),
            term_months=24,
            annual_effective_ibr=Decimal("0.06"),
            in_advance=True,
        )
        self.assertEqual(res["closing_liability"], Decimal("0.00"))
        self.assertEqual(res["closing_rou"], Decimal("0.00"))
        self.assertEqual(res["day1_liability_after_advance"], res["day1_pv_total"] - Decimal("50000.00"))

    def test_ifrs16_in_arrears_ties_to_zero(self):
        res = build_single_lease_schedule(
            monthly_payment=Decimal("25000"),
            term_months=36,
            annual_effective_ibr=Decimal("0.05"),
            in_advance=False,
        )
        self.assertEqual(res["closing_liability"], Decimal("0.00"))
        self.assertEqual(res["closing_rou"], Decimal("0.00"))
        self.assertGreater(res["total_interest"], Decimal("0.00"))

    def test_ifrs18_bridge_tie_out(self):
        items = [
            LineItem("Revenue", Decimal("12000000"), "operating"),
            LineItem("Cost of sales", Decimal("-7200000"), "operating"),
            LineItem("Staff & admin", Decimal("-2400000"), "operating"),
            LineItem("Associates profit", Decimal("350000"), "investing"),
            LineItem("Interest income", Decimal("180000"), "investing"),
            LineItem("Loan interest", Decimal("-290000"), "financing"),
            LineItem("Lease interest", Decimal("-110000"), "financing"),
            LineItem("Tax", Decimal("-420000"), "tax"),
        ]
        res = summarize_ifrs18_pnl(items)
        self.assertEqual(res["operating_profit"], Decimal("2400000.00"))
        self.assertEqual(res["profit_before_financing_and_tax"], Decimal("2930000.00"))
        self.assertEqual(res["profit_before_tax"], Decimal("2530000.00"))
        self.assertEqual(res["net_profit"], Decimal("2110000.00"))
        self.assertEqual(res["tie_out_diff"], Decimal("0.00"))

    def test_hk_mpf_offset_split_caps_and_non_offsettable_post(self):
        res = calc_mpf_offset_split(
            start=date(2022, 5, 1),
            end=date(2027, 4, 30),
            pre_transition_monthly_salary=Decimal("20000"),
            last_monthly_salary=Decimal("24000"),  # capped at 22,500
            employer_mandatory_mpf_accrued=Decimal("45000"),
            payment_type="SP",
        )
        self.assertTrue(res["eligible"])
        # Pre = 3 yrs * 20,000 * 2/3 = 40,000; Post = 2 yrs * 22,500 * 2/3 = 30,000
        self.assertEqual(res["pre_transition_capped"], Decimal("40000.00"))
        self.assertEqual(res["post_transition_capped"], Decimal("30000.00"))
        self.assertEqual(res["offsettable_amount"], Decimal("40000.00"))
        self.assertEqual(res["net_employer_before_ssa"], Decimal("30000.00"))

    def test_hk_468_rule(self):
        hit = check_468_continuous_contract([Decimal("16"), Decimal("18"), Decimal("16"), Decimal("18")])
        self.assertTrue(hit["triggered_468"])
        self.assertFalse(hit["meets_legacy_418"])
        safe = check_468_continuous_contract([Decimal("16"), Decimal("16"), Decimal("16"), Decimal("16")])
        self.assertFalse(safe["triggered_468"])
        self.assertEqual(safe["hours_to_threshold"], Decimal("4.0"))


if __name__ == "__main__":
    unittest.main()
