# Runtime dataset

`processed/coffee_daily_dataset.csv` is the daily Coffee dataset used by the
built-in dashboard, evaluation, scenarios, and simulation. It covers
2023-01-01 through 2023-06-30 and contains 181 daily records.

The original transaction workbook and the cleaned transaction-level export
are intentionally not committed. The source is Maven Roasters' Coffee Shop
Sales dataset on [Kaggle](https://www.kaggle.com/datasets/ahmedabbas757/coffee-sales).

The observations describe realized Coffee sales and revenue; they do not
include historical inventory, unmet demand, material cost, or operating
expenses. Simulated costs and profit therefore depend on explicitly entered
model assumptions.
