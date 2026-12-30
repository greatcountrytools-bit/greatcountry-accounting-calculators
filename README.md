# GreatCountry Open-Source Accounting Calculators

Zero-dependency, `Decimal`-precise Python 3 reference calculators for common **IFRS 16 / HKFRS 16**, **US GAAP ASC 842**, **IFRS 18 / HKFRS 18 (2027)**, and **Hong Kong 2025–2026 SME Employment Compliance** calculations.

Built as an open verification toolkit for accountants, financial controllers, auditors, and engineers.

---

## Included Modules

| Module | Standard / Rule | What It Checks |
| :--- | :--- | :--- |
| [`calculators/ifrs16_asc842_lease_check.py`](calculators/ifrs16_asc842_lease_check.py) | **IFRS 16 / HKFRS 16 / ASC 842** | Effective monthly IBR conversion, annuity-due vs. arrears Day-1 PV, Day-1 ROU asset, full monthly schedule tying to `0.00`. |
| [`calculators/ifrs18_reclass_bridge.py`](calculators/ifrs18_reclass_bridge.py) | **IFRS 18 / HKFRS 18 (2027)** | Operating / Investing / Financing / Tax / Discontinued Operations subtotals and P&L tie-out diff check. |
| [`calculators/hk_mpf_offset_468.py`](calculators/hk_mpf_offset_468.py) | **HK MPF Offsetting (1 May 2025) & 468 Rule (18 Jan 2026)** | Pre/post-transition LSP/SP split (`HK$22,500 × 2/3` cap, `HK$390,000` ceiling, non-offsettable post-transition ERMC) and rolling 4-week 68-hour continuous contract check. |

---

## Quick Start (Python 3.10+, No Packages Required)

```bash
python calculators/ifrs16_asc842_lease_check.py
python calculators/ifrs18_reclass_bridge.py
python calculators/hk_mpf_offset_468.py
python -m unittest discover -s tests -v
```

### Example: HK MPF Offsetting Abolition Split (Pre vs. Post 1 May 2025)
- Service: `2022-05-01` → `2027-04-30` (3 yrs pre-transition, 2 yrs post-transition)
- Salary: `HK$20,000` (pre-transition) / `HK$24,000` (final, capped at `HK$22,500`)
- Employer mandatory MPF accrued: `HK$45,000`
- Result:
  - Pre-transition SP (offsettable): `3 × 20,000 × 2/3 = HK$40,000.00`
  - Post-transition SP (non-offsettable by ERMC): `2 × 22,500 × 2/3 = HK$30,000.00`
  - Offset used: `HK$40,000.00`
  - Employer net payable (before 25-year SSA subsidy): `HK$30,000.00`

---

## Free Interactive Browser Tools & Excel Workpapers

Prefer a browser UI (no install, 100% local computation) or zero-VBA audit-ready Excel workbooks?

- **LeasePro Global (IFRS 16 / HKFRS 16 / ASC 842):** [https://greatcountrytools.com/tools/leasepro/](https://greatcountrytools.com/tools/leasepro/)
- **IFRS 18 / HKFRS 18 Transition & Bridge:** [https://greatcountrytools.com/tools/ifrs18/](https://greatcountrytools.com/tools/ifrs18/)
- **HK SME-FRS & BIR51 Tax Comp:** [https://greatcountrytools.com/tools/hk-sme-frs/](https://greatcountrytools.com/tools/hk-sme-frs/)
- **Project SME — Hong Kong SME Hub (Bilingual `繁中 | EN`, 10 free tools + 5 startup guides):** [https://sme.greatcountrytools.com/](https://sme.greatcountrytools.com/)

---

## License & Disclaimer

Licensed under the [MIT License](LICENSE).

All code and examples are provided **"AS IS"** for educational, engineering, and mathematical verification purposes only. They **do not constitute formal accounting, audit, tax, employment law, legal, or investment advice** (independent of Hong Kong Cap. 588 Accounting and Financial Reporting Council Ordinance and Cap. 571 Securities and Futures Ordinance). Always verify statutory filings with the relevant authorities (IRD, Labour Department, MPFA, CR) or a qualified practitioner.
