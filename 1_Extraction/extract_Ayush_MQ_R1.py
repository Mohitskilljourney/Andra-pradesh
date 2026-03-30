import pdfplumber
import pandas as pd
import re
import os

COLLEGE_MAPPING = {'ACSR': 'ACSR Government Medical College, Nellore', 'AGMP': 'Anna Gowri Medical College and Hospital', 'AHUK': 'Dr. Abdul Haq Unani Medical College, Kurnool', 'ALUR': 'Dr. Allu Ramalingaiah Govt. Homoeo College, Rajamahendravaram', 'AMCV': 'Andhra Medical College, Visakhapatnam', 'APLC': 'Apollo Institute of Medical Sciences & Research, Chittoor', 'ASRA': 'Alluri Sitarama Raju Academy of Medical Sciences, Eluru', 'ASRH': 'A.S.R. Homoeopathic Medical College, Prathipadu', 'BMCT': 'Sri Balaji Medical College Hospital and Research Institute, Renigunta, Tirupati', 'CARE': 'Care Dental College, Guntur', 'CKST': 'C.K.S. Teja Institute of Dental Sciences, Tirupati', 'FIMS': 'Fathima Institute of Medical Sciences, Kadapa', 'GDCK': 'Government Dental College, Kadapa', 'GDCV': 'Government Dental College, Vijayawada', 'GEMS': 'Great Eastern Medical School and Hospital, Srikakulam', 'GITM': 'GITAM Institute of Medical Sciences and Research, Visakhapatnam', 'GITV': 'GITAM Dental College, Visakhapatnam', 'GMCA': 'Government Medical College, Anantapur', 'GMCE': 'Government Medical College, Eluru', 'GMCG': 'Guntur Medical College, Guntur', 'GMCK': 'Government Medical College, Kadapa', 'GMCM': 'Government Medical College, Machilipatnam', 'GMCN': 'Government Medical College, Nandyal', 'GMCO': 'Government Medical College, Ongole', 'GMCP': 'Government Medical College, Paderu', 'GMCR': 'Government Medical College, Rajamahendravaram', 'GMCS': 'Government Medical College, Srikakulam', 'GMCV': 'Government Medical College, Vizianagaram', 'GPRK': 'G. Pulla Reddy Dental College, Kurnool', 'GSLR': 'GSL Medical College, Rajamahendravaram', 'GVPT': 'Gayatri Vidya Parishad Institute of Health Care & Medical Technology, Visakhapatnam', 'KATR': 'Katuri Medical College and Hospital, Guntur', 'KDCA': 'KIMS Dental College & Hospital, Amalapuram', 'KIMS': 'Konaseema Institute of Medical Sciences & Research Foundation, Amalapuram', 'KKHP': 'KKC Homoeopathic Medical College, Parameswaramangalam', 'KMCK': 'Kurnool Medical College, Kurnool', 'KONA': 'Konaseema Institute of Medical Sciences & Research Foundation, Amalapuram', 'LIDR': 'Lenora Institute of Dental Sciences, Rajahmundry', 'MAHA': "Maharajah's Institute of Medical Sciences, Vizianagaram", 'MIMH': 'Maharaja Institute of Homoeopathy Sciences, Vizianagaram', 'NARN': 'Narayana Medical College, Nellore', 'NDCN': 'Narayana Dental College, Nellore', 'NIDS': 'Nimra Institute of Dental Sciences', 'NIMR': 'Nimra Institute of Medical Sciences, Ibrahimpatnam', 'NRIM': 'NRI Medical College, Chinakakani', 'NRVP': 'NRI Institute of Medical Sciences, Visakhapatnam', 'NRSA': 'NRI Institute of Medical Sciences, Visakhapatnam', 'PADT': 'Sri Padmavathi Medical College for Women, Tirupati', 'PESK': 'P.E.S. Institute of Medical Sciences & Research, Kuppam', 'PSIM': 'Dr. Pinnamaneni Siddhartha Institute of Medical Sciences, Gannavaram', 'RMCK': 'Rangaraya Medical College, Kakinada', 'SIBG': 'Sibar Institute of Dental Sciences, Guntur', 'SJDE': 'St. Joseph Dental College, Eluru', 'SMCV': 'Siddhartha Medical College, Vijayawada', 'SNDC': 'Sree Sai Dental College, Srikakulam', 'SRMC': 'Santhiram Medical College, Nandyal', 'SSDC': 'Sri Sai Dental College, Vikarabad', 'SSHG': 'Sri Satya Sai Homoeopathic Medical College', 'SVAT': 'S.V. Ayurvedic College, Tirupati', 'SVIM': 'Sri Padmavathi Medical College for Women, Tirupati (under SVIMS)', 'SVMC': 'Sri Venkateswara Medical College, Tirupati', 'VDCB': 'Vishnu Dental College, Bhimavaram', 'VMCK': 'Viswabharathi Medical College, Kurnool'}

def get_college_from_code(code):
    code = code.strip()
    return COLLEGE_MAPPING.get(code, None)

def extract_data(pdf_path):
    all_data_rows = []
    with pdfplumber.open(pdf_path) as pdf:
        current_college = ""
        for i, page in enumerate(pdf.pages):
            words = page.extract_words()
            words.sort(key=lambda w: (w['top'], w['x0']))
            lines = []
            current_line = []
            last_top = 0
            for word in words:
                if not current_line:
                    current_line.append(word)
                    last_top = word['top']
                else:
                    if abs(word['top'] - last_top) < 3:
                        current_line.append(word)
                    else:
                        lines.append(current_line)
                        current_line = [word]
                        last_top = word['top']
            if current_line: lines.append(current_line)
            
            refined_lines = []
            for line_words in lines:
                line_words.sort(key=lambda w: w['x0'])
                avg_y = sum(w['top'] for w in line_words) / len(line_words)
                line_text = " ".join([w['text'] for w in line_words]).strip()
                refined_lines.append({"words": line_words, "text": line_text, "y": avg_y})
            
            page_rows = []
            for line in refined_lines:
                text = line['text']
                if (("Medical College" in text or "Institute" in text or "Academy" in text or 
                     "University" in text or "Private" in text or "Deemed" in text or 
                     "Dental College" in text or "Homoeo" in text or "Ayurvedic" in text) and \
                    "Allotment Details" not in text and "Note:" not in text and 
                    "Dr. N.T.R" not in text and "S.No." not in text and \
                    not text.strip().split()[0].isdigit()):
                    current_college = text
                    continue
                
                if "S.No." in text or "Page" in text or "Dr. N.T.R" in text or "Classes will commence" in text:
                    continue

                row_data = {"College Name": current_college, "S.No.": "", "NEET RANK": "", "NEET Roll No": "", "Score": "", 
                            "Name of the Candidate": "", "Gender": "", "Category": "", "Local Area": "", "Allotment Details": "", 
                            "Phase": "", "Year": "2025", "State": "Andhra Pradesh", "Round": "R1", "y": line['y'], "is_primary": False}
                
                for word in line['words']:
                    x = word['x0']
                    val = word['text']
                    
                    if x < 95: row_data["S.No."] = val
                    elif 95 <= x < 160: row_data["NEET RANK"] = val
                    elif 160 <= x < 240: row_data["NEET Roll No"] = val
                    elif 240 <= x < 270: row_data["Score"] = val
                    elif 270 <= x < 425: row_data["Name of the Candidate"] += " " + val
                    elif 425 <= x < 460: row_data["Gender"] = val
                    elif 460 <= x < 520: row_data["Category"] = val
                    elif 520 <= x < 560: row_data["Local Area"] = val
                    elif 545 <= x < 692: row_data["Allotment Details"] += " " + val
                    elif x >= 692: row_data["Phase"] = val


                for k in row_data:
                    if isinstance(row_data[k], str): row_data[k] = row_data[k].strip()
                
                if row_data["S.No."].isdigit() and row_data["NEET RANK"].isdigit():
                    row_data["is_primary"] = True
                    if int(row_data["S.No."]) == 1:
                        details = row_data["Allotment Details"]
                        if "-" in details:
                            code = details.split("-")[0].strip()
                            if code and code not in ["MBBS", "BDS", "BAMS", "BHMS", "BUMS"]:
                                new_name = get_college_from_code(code)
                                if new_name: current_college = new_name
                    row_data["College Name"] = current_college
                page_rows.append(row_data)

            primary_rows = [r for r in page_rows if r["is_primary"]]
            text_rows = [r for r in page_rows if not r["is_primary"]]
            for t_row in text_rows:
                if not primary_rows: continue
                closest_row = min(primary_rows, key=lambda p: abs(p['y'] - t_row['y']))
                if abs(closest_row['y'] - t_row['y']) < 25:
                    if t_row['Name of the Candidate']:
                        if t_row['y'] < closest_row['y']: closest_row['Name of the Candidate'] = t_row['Name of the Candidate'] + " " + closest_row['Name of the Candidate']
                        else: closest_row['Name of the Candidate'] = closest_row['Name of the Candidate'] + " " + t_row['Name of the Candidate']
                    if t_row['Allotment Details']:
                        if t_row['y'] < closest_row['y']: closest_row['Allotment Details'] = t_row['Allotment Details'] + " " + closest_row['Allotment Details']
                        else: closest_row['Allotment Details'] = closest_row['Allotment Details'] + " " + t_row['Allotment Details']
                    if 'Local Area' in t_row and t_row['Local Area']:
                        closest_row['Local Area'] = closest_row['Local Area'] + " " + t_row['Local Area']
            
            for r in primary_rows:
                r["Name of the Candidate"] = " ".join(r["Name of the Candidate"].split())
                r["Allotment Details"] = " ".join(r["Allotment Details"].split())
                if "Local Area" in r: r["Local Area"] = " ".join(r["Local Area"].split())
                if r["NEET RANK"]:
                    del r['y']
                    del r['is_primary']
                    all_data_rows.append(r)
    return all_data_rows

if __name__ == "__main__":
    base_dir = r"c:/Users/Admin/Desktop/Andra Pradesh"
    pdf_path = os.path.join(base_dir, r"MQ/Ayush+Ap+MQ +25+PSL+R1.pdf")
    output_excel = os.path.join(base_dir, r"MQ", r"Ayush_MQ_R1.xlsx")
    
    if not os.path.exists(pdf_path):
        print(f"File not found: {pdf_path}")
    else:
        print(f"Processing pdf...")
        extracted_data = extract_data(pdf_path)
        df = pd.DataFrame(extracted_data)
        cols = ["College Name", "S.No.", "NEET RANK", "NEET Roll No", "Score", "Name of the Candidate", "Gender", "Category", "Local Area", "Allotment Details", "Phase", "Year", "State", "Round"]
        for c in cols:
            if c not in df.columns: df[c] = ""
        df = df[cols]
        df.to_excel(output_excel, index=False)
        print(f"Saved to {output_excel}")
