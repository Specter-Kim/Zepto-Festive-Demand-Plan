# AI-assisted workflow log

## Prompt

**Task:** Draft only the Context, Insight, and Recommendation sections of a concise decision memo for a simulated festive stock-planning exercise. Do not recalculate any numbers.

**Context:** Use only these verified results: committed weekly units versus planned weekly units are Dry Fruits & Gifting 6,090 vs 5,894, Pooja & Decor 7,030 vs 7,356, Snacks & Beverages 10,250 vs 10,116, and Sweets & Mithai 9,800 vs 10,290. Festive versus regular stock-out incidence is 22.50% vs 6.01%. Five of eight focus SKUs are below 0.80 cover probability; top-ups total 2,117 units, with Ghee 777, Kaju Katli 535, and Incense Sticks 429. Category hold-back actual-versus-clean-baseline gaps are Dry Fruits -3.37%, Pooja -2.77%, Snacks -1.15%, Sweets +2.12%. No focus SKU is marked Review; the largest mean-minus-median gap is Ghee at about 0.43 standard deviations. The simulated first planned week is week 89, starting 2026-10-19.

**Constraints:** Do not invent causes or facts. Name the benchmark whenever comparing numbers. Avoid hype. Describe hold-back as a limited historical check, not proof of forecast accuracy. State that no SKU is marked Review. Recommendations must start with verbs, include an owner role and due date, and use only supplied numbers. Keep the four main sections within 250 words combined; list limitations separately.

**Format:** Headline, Context, Insight, Recommendation, then a separate Limitations section. Use short prose and action bullets.

## First-draft review and prompt changes

1. **Problem:** The first draft used “festive demand is skyrocketing,” a hype claim unsupported by these data. **Prompt change:** Added “Avoid hype” and instructed the draft to use only verified values.
2. **Problem:** The first draft said “commitments are short by 486” without naming the comparison benchmark. **Prompt change:** Added “Name the benchmark whenever comparing numbers” and explicitly labeled the provided totals as committed weekly units versus planned weekly units.
3. **Problem:** The first draft attributed festive stock-outs to supplier delays, which the dataset does not identify. **Prompt change:** Added “Do not invent causes or facts” and required limitations to mark unknown causes as unknown.

## Validation note

- **Title:** Zepto Festive Demand Plan — SQL, Python & Spreadsheet Stocking-Risk Review.
- **Sources:** The supplied exercise brief, committed SQLite database, SQL exports, Python check output, and workbook calculations.
- **AI usage:** Drafted and reviewed the memo wording from the supplied verified-results table; no AI was asked to recompute the analysis.
- **Manual checks actually performed:** Confirmed the four table counts; verified the Python output ends in `ALL CHECKS PASSED`; queried category hold-back gaps and all-weeks uplifts; calculated each focus SKU's cover probability and top-up independently from clean CSV values; inspected workbook formula cells and conditional-formatting rules.
- **Changes made:** Replaced hype, removed the unsupported supplier-delay cause, named comparison benchmarks, reported the absence of Review flags, and added explicit owners, scenario due dates, and limitations.
- **Analysis limits:** Inputs are simulated; clean sales still do not reveal all censored demand; probability estimates depend on normality and uplift-scaled variability assumptions; the short hold-back is not proof of future accuracy.
