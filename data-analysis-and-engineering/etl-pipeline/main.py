# This is the orchestrator. It imports all four functions and runs them in sequence:
# extract -> transform -> validate -> load

from extract import extract_from_api, extract_from_csv
from transform import transform
from validate import validate
from load import load

# the sequential execution of the pipeline

# extract
raw = extract_from_csv("orders.csv")
raw_2 = extract_from_api("https://jsonplaceholder.typicode.com/users")

# transform
transformed = transform(raw, raw_2)

# validate
valid = validate(transformed)

# load
load(valid, "postgresql://localhost/etl_demo", "orders")