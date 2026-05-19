# ETL Pipeline of my project

It is a data pipeline that extracts orders from a CSV and user data from a REST API, cleans and merges them with Pandas, validates every record with Pydantic, and loads the result into PostgreSQL — the similar pattern used in every production data system.

## Why I Built This

After a week of learning Pandas — groupby, merge, cleaning, time series, I needed a project that used all of it together in a realistic shape. Knowing individual Pandas operations is one thing. Knowing how to chain them into a pipeline that handles bad data gracefully is what actually matters in production.

The question that motivated it: why not just dump raw data straight into the database?

Because raw data is always dirty. Wrong types, missing values, invalid rows, mismatched IDs. If you load it directly, your database becomes the place where bad data hides — and it corrupts every query downstream. The Transform and Validate steps exist so the database only ever sees clean, trusted records.

---

## Where ETL Pipelines Are Used

- **E-commerce** — every night, sales data from multiple sources (POS, app, web) is extracted, cleaned, and loaded into a data warehouse for analysts  
Point of Sale — the system that records transactions when a customer buys something in a physical store. 
- **ML feature stores** — raw user events are transformed into clean feature vectors and stored for model training
- **Finance** — transaction records from different banks/systems are merged, validated, and loaded into a central ledger
- **Any company with data from multiple sources** — ETL is how you make them talk to each other

---

## Data Sources

- **CSV** — `orders.csv`: 10 orders with `order_id`, `user_id`, `product`, `price`, `quantity`
- **API** — JSONPlaceholder (`/users`): 10 users with `name`, `email`, `company`, `address` — no API key needed

The pipeline merges orders with users, enriches each order with the buyer's name and email, then loads to PostgreSQL.

---

## Pipeline Architecture

```
orders.csv  ──┐
               ├──  extract  ──►  transform  ──►  validate  ──►  load  ──►  PostgreSQL
API /users  ──┘
```

Each step is a separate file with a single function. `main.py` orchestrates them in sequence — output of each step becomes input of the next.

---

## Files

### `extract.py`
Pulls raw data from both sources. Two functions:

- `extract_from_csv(filepath)` — reads the CSV with `pd.read_csv()`, returns a DataFrame
- `extract_from_api(url)` — makes a GET request with `requests.get(url)`, parses JSON with `response.json()`, converts to DataFrame with `pd.DataFrame(data)`

**Why `response.json()`?** `requests.get()` returns a Response object — the raw HTTP envelope. `.json()` opens it and parses the body as JSON into a Python list or dict. Without it, you just have a string.

### `transform.py`
Cleans and enriches the raw data. One function: `transform(orders_df, users_df)`.

Steps in order:
1. **Merge** — joins orders with users on mismatched column names (`user_id` vs `id`)
2. **Clean column names** — lowercase and strip whitespace
3. **Type conversion** — cast `price` to float
4. **Drop bad rows** — remove where `price <= 0` or `quantity <= 0`
5. **Add `revenue`** — `price × quantity`
6. **Select columns** — keep only the 8 useful ones

**Why `pd.merge(left_on=, right_on=)`?** When the join columns have different names in each DataFrame, you can't use a single `on=` parameter. `left_on="user_id"` and `right_on="id"` tells pandas which column from each side to match. Any order row whose `user_id` has no matching `id` in the users DataFrame is silently dropped — this is how `user_id=99` got filtered out.

### `validate.py`
Checks every transformed row against a Pydantic schema before it touches the database. One function: `validate(df)`.

Converts the DataFrame to a list of dicts with `df.to_dict("records")`, then tries to construct an `OrderRecord` for each row. Valid rows are collected, invalid ones are logged and skipped.

**Why `to_dict("records")`?** Pydantic models are built from keyword arguments, not from DataFrame rows. `"records"` mode gives you a list where each element is one row as a plain dict — `{"order_id": 1, "price": 999.99, ...}`. Then `OrderRecord(**row)` unpacks it into the model.

**Why validate after transform, not before?** Transform fixes what can be fixed — types, missing values, bad rows. Pydantic then enforces the contract on what remains. If you validate before transform, every raw quirk becomes a validation failure. If you validate after, Pydantic only sees clean data and catches anything the transform missed.

### `load.py`
Writes validated records to PostgreSQL. One function: `load(records, db_url, table_name)`.

Converts the list of `OrderRecord` objects back to a DataFrame with `model_dump()`, creates a SQLAlchemy engine from the connection string, then calls `df.to_sql()`.

**Why `model_dump()`?** Validated records are Pydantic model instances, not dicts. `model_dump()` converts each instance back to a plain dict so pandas can build a DataFrame from them. It's the reverse of `OrderRecord(**row)`.

**Why `if_exists="replace"`?** Three options: `"fail"` errors if the table exists, `"append"` adds rows to it, `"replace"` drops and recreates it. For this pipeline which does a full reload each run, `"replace"` is correct.

### `main.py`
Orchestrates the pipeline. Calls each function in sequence, passing the output of each step as input to the next.

---

## What Got Filtered and Why

Started with 10 orders. Ended with 7 in the database.

| order_id | product | Reason dropped |
|---|---|---|
| 5 | Headphones | `user_id=99` — no matching user in API, dropped at merge |
| 6 | Webcam | `price=-20.00` — invalid, dropped at transform |
| 7 | USB Hub | `quantity=0` — invalid, dropped at transform |

---

## Key Functions Reference

| Function | Where | What it does |
|---|---|---|
| `pd.read_csv()` | extract | reads CSV into DataFrame |
| `requests.get(url).json()` | extract | fetches API and parses JSON |
| `pd.merge(left_on, right_on)` | transform | joins DataFrames on mismatched column names |
| `df.to_dict("records")` | validate | converts DataFrame to list of row dicts |
| `model_dump()` | load | converts Pydantic model instance to plain dict |
| `df.to_sql(if_exists="replace")` | load | writes DataFrame to PostgreSQL table |

---

## Sample Output

![alt text](image.png)

PostgreSQL result:
![alt text](image-1.png)

---

Note: This README was drafted with help of an LLM and then edited by me. I read through it and adjusted parts to match the project.
