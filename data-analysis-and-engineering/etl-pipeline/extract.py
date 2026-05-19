import pandas as pd
import requests

def extract_from_csv(filepath):
    df = pd.read_csv(filepath)
    print(f"Rows extracted: {len(df)}")
    return df

def extract_from_api(url):
    response = requests.get(url)    # returns a response object
    data = response.json()        # parse into json and then python dict or list

    df = pd.DataFrame(data)
    print(f"Rows extracted: {len(df)}")
    return df