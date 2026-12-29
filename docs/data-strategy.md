# Synthetic data strategy

The dataset is generated locally by `python -m clinora.data` with a fixed seed (2025). It contains 2,400 simulated discharge encounters from 2025. Each row is a discharge, not a unique patient. No data was obtained from any healthcare provider.

| Field | Type | Meaning |
| --- | --- | --- |
| encounter_id | TEXT | Synthetic unique row key (not exposed by tools) |
| discharge_date | ISO DATE text | Simulated discharge date in 2025 |
| diagnosis | TEXT | Six broad illustrative categories |
| insurance | TEXT | Medicare, Medicaid, Private, Self-pay |
| facility | TEXT | North, Central, West Campus (fictional) |
| age_group | TEXT | 18–39, 40–59, 60–74, 75+ |
| risk_score | REAL | Simulated risk score, 0–1 |
| risk_band | TEXT | Low: score < .35; Moderate: .35 ≤ score < .65; High: score ≥ .65 |
| length_of_stay | INTEGER | Simulated inpatient days |
| readmitted_30d | INTEGER | Binary simulated readmission flag |

Metrics:

- Encounters = number of eligible discharges.
- 30-day readmission rate = readmission flags / encounters × 100.
- Readmissions = sum of the binary flags.
- Average length of stay = mean inpatient days.
- Mean risk = mean synthetic score.
- High risk = count of encounters in synthetic High band.

The generated data is intentionally correlated with simulated risk and diagnosis; results are illustrative, not empirical. The readmission flag is generated from a random probability, risk is not trained or calibrated, and the dataset has no claim of demographic representativeness.

SQLite loading uses schema constraints, indexes, parameterized inserts and atomic replacement. Aggregate results use a read-only connection, bound parameters and a minimum cohort threshold of 10. The CSV is versioned; SQLite is generated and ignored by Git. Run the generation command to reproduce it.
