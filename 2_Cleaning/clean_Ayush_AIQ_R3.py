import pandas as pd
import re
import os


def parse_aiq(val):
    if not isinstance(val, str): return pd.Series([None] * 3)
    try:
        val = val.replace('\u2013', '-').replace('\u2014', '-')
        parts = [p.strip() for p in re.split(r'[- ]+', val) if p.strip()]
        if len(parts) >= 3: return pd.Series([parts[0], parts[1], parts[-1]])
        elif len(parts) == 2: return pd.Series([parts[0], parts[1], None])
        else: return pd.Series([val, None, None])
    except Exception: return pd.Series([None] * 3)


def clean_file(src, out_x, category_type, category_name):
    print(f"Cleaning {os.path.basename(src)}...")
    df = pd.read_excel(src)
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename_map = {'college name': 'college_name', 'neet rank': 'neet_rank', 'allotment details': 'allotment_details', 'local area': 'local_area'}
    df = df.rename(columns=rename_map)
    
    if 'allotment_details' in df.columns:
        df['allotment_details'] = df['allotment_details'].astype(str).str.replace(r'\\s*-\\s*', '-', regex=True).str.strip()
        
        p_cols = ['college_code', 'course', 'seat']
        parsed_results = df['allotment_details'].apply(parse_aiq)
        df[p_cols] = pd.DataFrame(parsed_results.values.tolist(), columns=p_cols, index=df.index)


    df['state'] = "Andhra Pradesh"
    df['year'] = "2025"
    if 'round' not in df.columns or df['round'].isnull().all(): df['round'] = "R3"
    
    unwanted = ['s.no.', 'neet roll no', 'score', 'name of the candidate']
    df = df.drop(columns=[c for c in df.columns if c in unwanted])
    
    primary_cols = ['college_name', 'college_code', 'course', 'allotted_region', 'allotted_category', 'special_quota', 'allotted_seat_type', 'minority_quota', 'quota_type', 'allotted_block', 'allotted_seat_number', 'phase', 'neet_rank', 'gender', 'category', 'local_area', 'state', 'year', 'round', 'allotment_details']
    final_cols = [c for c in primary_cols if c in df.columns] + [c for c in df.columns if c not in primary_cols]
    df = df[final_cols]
    df.to_excel(out_x, index=False)
    print(f"Saved cleaned excel to {out_x}")

if __name__ == "__main__":
    base_dir = r"c:/Users/Admin/Desktop/Andra Pradesh"
    src = os.path.join(base_dir, r"AIQ", r"Ayush_AIQ_R3.xlsx")
    out_x = os.path.join(base_dir, r"AIQ", r"Clean+{os.path.basename(src)}")
    clean_file(src, out_x, "AIQ", "Ayush")
