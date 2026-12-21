import pandas as pd
from extract import extract_data

def formatting(data):
    """Function to formatting the messy data"""
    data['Region'] = data['Region'].str.strip().str.capitalize()
    data['Sales Rep'] = data['Sales Rep'].str.strip().str.capitalize()
    return data
def dedupe(data):
    """Function to delete the duplicate rows available in the dataframe"""
    data = data.drop_duplicates().reset_index(drop=True)
    return data
def dropping(data):
    """Function to dropping the unwanted rows"""
    data = data.dropna(subset=['Sales Rep']).reset_index(drop=True)
    return data
def filling(data):
    """Fill missing numbers from the neighbouring months of the same region."""
    data = data.sort_values(["Region", "Month"]).reset_index(drop=True)
    for col in ["Units Sold", "Revenue"]:
        data[col] = data.groupby("Region")[col].transform(
            lambda s: s.interpolate(limit_direction="both")
        )
    return data

if __name__ == "__main__":
    df = formatting(extract_data())
    df = dedupe(df)
    df = dropping(df)
    df = filling(df)
    print(df)
