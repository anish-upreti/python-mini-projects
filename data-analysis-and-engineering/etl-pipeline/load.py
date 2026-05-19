from sqlalchemy import create_engine
import pandas as pd


def load(records, db_url, table_name):
    df  = pd.DataFrame([r.model_dump() for r in records])   # converts the OrderRecord objects returned by our validate function to plain dict so pandas can convert that into dataframe
    
    # connection string format: postgresql://user:password@host:port/database
    engine = create_engine(db_url)

    df.to_sql(
        name = table_name,
        con = engine,
        if_exists = "replace",  # "replace" (drop+recreate) or "append" (add rows) or "fail"
        index = False,            # don't write the DataFrame index as a column
    )
    print(f"Loaded rows: {len(df)}")
    return df 