import pandas as pd
import re
import os


def parse_details(val, category):
    if not isinstance(val, str): return pd.Series([None, None, None, None])
    try:
        val = val.replace('\u2013', '-').replace('\u2014', '-')
        parts = [p.strip() for p in re.split(r'[- ]+', val) if p.strip()]
        if category == 'Ayush':
            if len(parts) >= 3: return pd.Series([parts[0], parts[1], None, parts[-1]])
            return pd.Series([parts[0], None, None, None])
        else:
            if len(parts) >= 4: return pd.Series([parts[0], parts[1], parts[2], parts[-1]])
            return pd.Series([parts[0], None, None, None])
    except Exception: return pd.Series([None, None, None, None])


def clean_file(src, out_x, category_type, category_name):
    print(f"Cleaning {os.path.basename(src)}...")
    df = pd.read_excel(src)
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename_map = {'college name': 'college_name', 'neet rank': 'neet_rank', 'allotment details': 'allotment_details', 'local area': 'local_area'}
    df = df.rename(columns=rename_map)
    
    if 'allotment_details' in df.columns:
        df['allotment_details'] = df['allotment_details'].astype(str).str.replace(r'\\s*-\\s*', '-', regex=True).str.strip()
        
        p_cols = ['college_code', 'course', 'allotted_block', 'allotted_seat_number_parsed']
        parsed_results = df['allotment_details'].apply(lambda x: parse_details(x, category_name))
        parsed_df = pd.DataFrame(parsed_results.values.tolist(), columns=p_cols, index=df.index)
        if category_name == 'Ayush': parsed_df = parsed_df.drop(columns=['allotted_block'])
        for c in parsed_df.columns:
            if c == 'allotted_seat_number_parsed':
                if 'allotted_seat_number' not in df.columns: df['allotted_seat_number'] = None
                df['allotted_seat_number'] = df['allotted_seat_number'].fillna(parsed_df[c])
            else: df[c] = parsed_df[c]


    df['state'] = "Andhra Pradesh"
    df['year'] = "2025"
    if 'round' not in df.columns or df['round'].isnull().all(): df['round'] = "R1"
    
    unwanted = ['s.no.', 'neet roll no', 'score', 'name of the candidate']
    df = df.drop(columns=[c for c in df.columns if c in unwanted])
    
    primary_cols = ['college_name', 'college_code', 'course', 'allotted_region', 'allotted_category', 'special_quota', 'allotted_seat_type', 'minority_quota', 'quota_type', 'allotted_block', 'allotted_seat_number', 'phase', 'neet_rank', 'gender', 'category', 'local_area', 'state', 'year', 'round', 'allotment_details']
    final_cols = [c for c in primary_cols if c in df.columns] + [c for c in df.columns if c not in primary_cols]
    df = df[final_cols]
    df.to_excel(out_x, index=False)
    print(f"Saved cleaned excel to {out_x}")

if __name__ == "__main__":
    base_dir = r"c:/Users/Admin/Desktop/Andra Pradesh"
    src = os.path.join(base_dir, r"MQ", r"Ayush_MQ_R1.xlsx")
    out_x = os.path.join(base_dir, r"MQ", r"Clean+{os.path.basename(src)}")
    clean_file(src, out_x, "MQ", "Ayush")
