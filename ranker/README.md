# rank_rules.py

The evaluation step from the page. It takes an AI agent's past answers and the same queries rerun with one candidate rule added, and ranks the rules by how many answers moved 3% or more.

It does not find candidate rules or write the rewritten queries. In this test both were written by hand from rule text that was frozen before any query ran.

```
python3 rank_rules.py stores/ga4.json
python3 rank_rules.py stores/thelook.json
```

Each store file holds the agent's answers, the one-rule rewrites, the column that holds each question's answer, and the share of data each rule touches. The rows are copied unchanged from the BigQuery results.

- `stores/ga4.json` uses Google's GA4 sample ecommerce data, Nov 2020 to Jan 2021. The same-order rule is keyed on the order number plus the shopper.
- `stores/thelook.json` uses TheLook, a generated public dataset.

Python 3.9 or later, no packages needed.
