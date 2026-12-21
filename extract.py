import pandas as pd

def extract_data(path="data/sales_history.csv"):
    """ Function to extract data from a source."""

    data = pd.read_csv(path)
    return data

if __name__ == "__main__":
    df = extract_data()
    print(df)
