import pandas as pd
import re
import os


def parse_cq_improved(val):
    if not isinstance(val, str): return pd.Series([None] * 10)
    try:
        val = val.replace('\u2013', '-').replace('\u2014', '-')
        m_phase = re.search(r'Phase-(\d)', val)
        phase = f"Phase-{m_phase.group(1)}" if m_phase else None
        m_seat = re.search(r'---(\d+)', val)
        seat = m_seat.group(1) if m_seat else None
        s_clean = val
        if phase: s_clean = s_clean.replace(phase, '')
        if m_seat: s_clean = s_clean.replace(m_seat.group(0), '')
        parts = [p.strip() for p in re.split(r'[- ]+', s_clean) if p.strip()]
        res = {'college_code': parts[0] if len(parts) > 0 else None, 'course': parts[1] if len(parts) > 1 else None,
               'allotted_region': None, 'allotted_category': None, 'special_quota': None, 'allotted_seat_type': None, 
               'minority_quota': None, 'quota_type': None, 'allotted_seat_number': seat, 'phase': phase}
        regions = {'AU', 'SVU', 'OU', 'APUR', 'UR', 'NL', 'LOC', 'NON-LOC', 'NON_LOC'}
        cats = {'OC', 'BCA', 'BCB', 'BCC', 'BCD', 'BCE', 'SC', 'ST', 'EWS', 'BC-A', 'BC-B', 'BC-C', 'BC-D', 'BC-E'}
        specials = {'PH', 'CAP', 'NCC', 'SMC', 'PMC', 'ANG', 'SG'}
        genders = {'G', 'F', 'M', 'W'}
        for p in parts[2:]:
            p_up = p.upper()
            if p_up in regions: res['allotted_region'] = p
            elif p_up in cats: res['allotted_category'] = p
            elif p_up in specials: res['special_quota'] = p
            elif p_up in genders: res['allotted_seat_type'] = p
            elif p_up == 'MRC': res['minority_quota'] = p
            elif p_up in {'CON', 'UR'} and res['allotted_region'] != p: res['quota_type'] = p
        return pd.Series([res['college_code'], res['course'], res['allotted_region'], res['allotted_category'], res['special_quota'], res['allotted_seat_type'], res['minority_quota'], res['quota_type'], res['allotted_seat_number'], res['phase']])
    except Exception: return pd.Series([None] * 10)


def clean_file(src, out_x, category_type, category_name):
    print(f"Cleaning {os.path.basename(src)}...")
    df = pd.read_excel(src)
    df.columns = [str(c).strip().lower() for c in df.columns]
    rename_map = {'college name': 'college_name', 'neet rank': 'neet_rank', 'allotment details': 'allotment_details', 'local area': 'local_area'}
    df = df.rename(columns=rename_map)
    
    if 'allotment_details' in df.columns:
        df['allotment_details'] = df['allotment_details'].astype(str).str.replace(r'\\s*-\\s*', '-', regex=True).str.strip()
        
        p_cols = ['college_code', 'course', 'allotted_region', 'allotted_category', 'special_quota', 'allotted_seat_type', 'minority_quota', 'quota_type', 'allotted_seat_number', 'phase_parsed']
        parsed_results = df['allotment_details'].apply(parse_cq_improved)
        parsed_df = pd.DataFrame(parsed_results.values.tolist(), columns=p_cols, index=df.index)
        for c in p_cols:
            if c == 'phase_parsed':
                if 'phase' not in df.columns: df['phase'] = None
                df['phase'] = df['phase'].fillna(parsed_df['phase_parsed'])
            else: df[c] = parsed_df[c]


    df['state'] = "Andhra Pradesh"
    df['year'] = "2025"
    if 'round' not in df.columns or df['round'].isnull().all(): df['round'] = "R2"
    
    unwanted = ['s.no.', 'neet roll no', 'score', 'name of the candidate']
    df = df.drop(columns=[c for c in df.columns if c in unwanted])
    
    primary_cols = ['college_name', 'college_code', 'course', 'allotted_region', 'allotted_category', 'special_quota', 'allotted_seat_type', 'minority_quota', 'quota_type', 'allotted_block', 'allotted_seat_number', 'phase', 'neet_rank', 'gender', 'category', 'local_area', 'state', 'year', 'round', 'allotment_details']
    final_cols = [c for c in primary_cols if c in df.columns] + [c for c in df.columns if c not in primary_cols]
    df = df[final_cols]
    df.to_excel(out_x, index=False)
    print(f"Saved cleaned excel to {out_x}")

if __name__ == "__main__":
    base_dir = r"c:/Users/Admin/Desktop/Andra Pradesh"
    src = os.path.join(base_dir, r"CQ", r"Ayush_CQ_R2.xlsx")
    out_x = os.path.join(base_dir, r"CQ", r"Clean+{os.path.basename(src)}")
    clean_file(src, out_x, "CQ", "Ayush")
