import pandas as pd

def transform(orders_df, users_df):
    # merge the 2 dataframes with different column names
    merged_df = pd.merge(orders_df, users_df, left_on="user_id", right_on="id")
    # clean column names
    merged_df.columns  = merged_df.columns.str.lower().str.strip()
    # type conversion of price to float
    merged_df["price"] = merged_df["price"].astype(float)
    # drop bad rows where price <=0 and quantity <= 0
    merged_df = merged_df[(merged_df["price"] > 0) & (merged_df["quantity"] > 0)]
    # add revenue column
    merged_df["revenue"] = merged_df["price"] * merged_df["quantity"]

    # keep only the necessary columns
    merged_df = merged_df[["order_id", "user_id", "name", "email", "product", "price", "quantity", "revenue"]]

    print(f"After transform, No. of rows: {len(merged_df)}")
    return merged_df

