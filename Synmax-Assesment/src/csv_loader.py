import pandas as pd

def load_apis(csv_file: str) -> list[str]:

    '''
    Load API numbers from a CSV file.
    Expects a column named 'api' with API numbers as strings.
    Args:
        csv_file: Path to the CSV file. 
        Returns:
            List of API numbers as strings.
    '''

    df = pd.read_csv(csv_file)

    df.columns = df.columns.str.strip()

    if "api" not in df.columns:
        raise ValueError("CSV must contain 'api' column")

    df["api"] = df["api"].astype(str).str.strip()

    df = df[df["api"] != ""].drop_duplicates(subset=["api"])

    return df["api"].tolist()