import os
import subprocess
import sys

# Datasets to process
DATASETS = [
    "MBBS_CQ_R1", "MBBS_CQ_R2", "MBBS_CQ_R3",
    "BDS_CQ_R1", "BDS_CQ_R2", "BDS_CQ_R3",
    "Ayush_CQ_R1", "Ayush_CQ_R2", "Ayush_CQ_R3",
    "MBBS_MQ_R1", "MBBS_MQ_R2", "MBBS_MQ_R3",
    "BDS_MQ_R1", "BDS_MQ_R2", "BDS_MQ_R3",
    "Ayush_MQ_R1", "Ayush_MQ_R2", "Ayush_MQ_R3",
    "Ayush_AIQ_R1", "Ayush_AIQ_R2", "Ayush_AIQ_R3"
]

def run_script(script_path):
    print(f"\n>>> Running: {script_path}")
    try:
        result = subprocess.run([sys.executable, script_path], check=True, capture_output=True, text=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"!!! Error running {script_path}:")
        print(e.stderr)

def main():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    
    print("Starting Andhra Pradesh Admission Data Pipeline...")
    
    for ds in DATASETS:
        print(f"\n--- Processing Dataset: {ds} ---")
        # 1. Extraction
        run_script(os.path.join(base_dir, "1_Extraction", f"extract_{ds}.py"))
        # 2. Cleaning
        run_script(os.path.join(base_dir, "2_Cleaning", f"clean_{ds}.py"))
        # 3. Conversion
        run_script(os.path.join(base_dir, "3_JSON_Conversion", f"convert_{ds}.py"))

    print("\nAll datasets processed successfully!")

if __name__ == "__main__":
    main()
