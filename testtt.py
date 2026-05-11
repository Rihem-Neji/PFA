import pandas as pd

# =========================
# LOAD DATASET
# =========================
DATA_PATH = r"C:\Users\chaie\Downloads\df.csv"  # <-- ton dataset
df = pd.read_csv(DATA_PATH)
features = [col for col in df.columns if col not in ['diseases','diseases_clean']]
#print(features)
#print(df.columns[1:300])
print(df['diseases'].drop_duplicates().tolist())