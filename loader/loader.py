import pandas as pd


def load_csv_excel():
    df = pd.read_json("output.json")
    df.to_csv("output.csv", index=False)
    excel_file_path = (
        r"C:\Users\Tenzin Nyima\OneDrive\Documents\excel_files\car_dealers.xlsx"
    )
    df.to_excel(excel_file_path, index=False)
