# Data strategy and scope

Clinora uses a fully synthetic, reproducible dataset of 2,400 discharge encounters dated January through December 2025. A seeded Python generator creates diagnosis categories, insurance segments, campuses, age bands, synthetic risk scores, inpatient length of stay, and binary readmission flags. The CSV is imported into a local SQLite database.

Supported dimensions are diagnosis, insurance (payer), facility (campus), age group, risk band, and calendar month. The dataset is designed to exercise the agent pipeline, not represent any real hospital or population. Correlations and differences are intentionally simulated.

The dataset contains no real names, protected health information, identifiers linked to individuals, or medical records. Synthetic identifier fields exist only for database integrity and are not returned by the analytics tools. The data is not suitable for clinical validation, benchmarking actual hospitals, or generalizing to real patient outcomes.
