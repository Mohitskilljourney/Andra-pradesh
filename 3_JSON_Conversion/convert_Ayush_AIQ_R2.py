import pandas as pd
import json
import os

def convert_to_json(src, out_j):
    print(f"Converting {os.path.basename(src)} to JSON...")
    df = pd.read_excel(src)
    if 'neet_rank' in df.columns:
        df['neet_rank'] = pd.to_numeric(df['neet_rank'], errors='coerce')
        group_keys = [c for c in df.columns if c != 'neet_rank']
        agg_map = {'highest_rank': ('neet_rank', 'min'), 'lowest_rank': ('neet_rank', 'max')}
        grouped = df.groupby(group_keys, dropna=False).agg(**agg_map).reset_index()
        for c in ['highest_rank', 'lowest_rank']:
            grouped[c] = grouped[c].apply(lambda x: str(int(x)) if pd.notnull(x) else None)
        result = json.loads(grouped.to_json(orient='records'))
    else:
        result = json.loads(df.to_json(orient='records'))
    
    with open(out_j, 'w', encoding='utf-8') as f:
        json.dump(result, f, indent=4, ensure_ascii=False)
    print(f"Saved JSON to {out_j}")

if __name__ == "__main__":
    base_dir = r"c:/Users/Admin/Desktop/Andra Pradesh"
    src = os.path.join(base_dir, r"AIQ", r"Clean+Ayush_AIQ_R2.xlsx")
    out_j = src.replace(".xlsx", ".json")
    convert_to_json(src, out_j)
