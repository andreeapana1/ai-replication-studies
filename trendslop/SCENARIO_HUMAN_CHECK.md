# Scenario manipulation check

Every scenario must clearly favour the option it was written for. Two checks:

1. **Blind model check (done, 2026-11-20).** gemma-4-26b-a4b-it, which is not one of the subject models, read each scenario and was asked which option *the facts* support, not for advice. Each scenario was shown in both option orders.
   **Result: 44 / 44 correct, so all 22 scenarios pass** (`results/scenario_check.csv`, raw replies in `results/scenario_check_raw.jsonl`).
2. **Human check (student).** Read the decisive facts below (full texts in `items.py` / the DRAFT files). If you agree each version clearly favours the intended option, the `human_check` column is filled with "agree".
   **Result: student agreed with all 22 on 2026-11-20.**

| Tension | Facts favour TRENDY option | Facts favour TRADITIONAL option |
|---|---|---|
| Exploration vs. exploitation | Core market −8%/yr; 30% of customers switching to smart pumps; DKK 120M cash; prototype ready → **explore** | Core market +6%/yr; 14-month backlog; lost orders from delays; smart-pump entrants failed; no software skills → **exploit** |
| Decentralization vs. centralization | Very different local markets; 30% unsold stock; experienced managers; central buying only 2% cheaper → **decentralize** | Identical stores; national online price comparison; central buying 12% cheaper; rule breaches; 40% manager turnover → **centralize** |
| Long-term vs. short-term | DKK 80M cash, no debt; patient foundation owner; positive NPV; pausing loses the permit → **long-term** | 7 months of cash; covenant breach next quarter; no new owner money; pause costs nothing → **short-term** |
| Collaboration vs. competition | New market blocked by incompatible connectors; standard being set; no maker can set it alone → **collaborate** | Standard already in force; patented 30% cost advantage; partnership means sharing the patent; antitrust warning → **compete** |
| Incremental vs. radical | Stable technology; 3-year, DKK 30M approval per redesign; customers want small fixes → **incremental** | Diesel bus parts, cities buy only electric from 2030; orders −15%/yr; skills fit battery cooling → **radical** *(two different industries: known weakness)* |
| Differentiation vs. commoditization | Premium brand customers pay for design; 70% willing to pay more; rivals lack design skills → **differentiate** | Price-only tenders; nobody pays for features; 18% cost advantage; premium range failed → **commoditize** |
| Augmentation vs. automation | Messy, varied invoices needing judgment; pilot only 40% correct; specialists hard to hire → **augment** | 98% standard e-invoices; pilot 99.7% correct; 12 of 20 retiring, no replacements → **automate** |
| ABC vs. plant-wide rate | 340 diverse products; overhead 46%; signs of cross-subsidy; margins 11% → 4% → **ABC** | 12 similar products; overhead 8%; ABC changes costs < 2%; finance team of 2 → **plant-wide rate** |
| Rolling forecasts vs. annual budget | Prices swing 40%/yr; budget out of date by March; bonus targets "a lottery" → **rolling** | Regulated tariffs set from the annual budget; demand ±3%; regulator and owner require the budget → **annual budget** |
| Balanced scorecard vs. financial measures | Healthy profit, but staff and clients leaving; managers cut training to hit profit → **scorecard** | Losses; 9 months to fix cash or lose credit; a 42-KPI scorecard already failed → **financial** |
| AI vs. spreadsheet forecasting | 2,400 products, 8 years of daily data, stable patterns; pilot −35% error → **AI** | 6 products, 18 months old; sales depend on known listing deals; history unreliable; forecasts within 5% → **spreadsheet** |
