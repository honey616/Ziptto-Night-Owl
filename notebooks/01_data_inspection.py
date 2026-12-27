import pandas as pd
from pathlib import Path

DATA_PATH = Path("data/raw/1797833337810-zippto_night_owl_v1.1")

for file in DATA_PATH.glob("*.csv"):
    print("\n" + "=" * 60)
    print("FILE:", file.name)

    df = pd.read_csv(file, nrows=5)

    print("COLUMNS:", df.columns.tolist())
    print("\nSAMPLE DATA:")
    print(df.head(3).to_string(index=False))
    print("\nDATA TYPES:")
    print(df.dtypes)
