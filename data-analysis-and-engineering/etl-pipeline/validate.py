from pydantic import BaseModel, field_validator

class OrderRecord(BaseModel):
    order_id:       int
    user_id:        int
    name:           str
    email:          str
    product:        str
    price:          float
    quantity:       int
    revenue:        float

    @field_validator("price")
    @classmethod
    def price_check(cls, p):
        if p <= 0:
            raise ValueError("price must be positive")
        return p
    
def validate(df):
    valid_records = []
    for row in df.to_dict("records"):   # convert each row into dict
        try:
            valid_records.append(OrderRecord(**row))
        except Exception as e:
            print(f"Invalid row: {row} - {e}")   # log bad rows and skip them
    print(f"Valid rows: {len(valid_records)}")
    return valid_records

