"""Read and analyze the SharePoint export Excel file."""

import pandas as pd
import json

# Read the Excel file
file_path = r"C:\Users\pjyacob\Downloads\query.iqy.xlsx"

print("[PUPPY] Reading Excel file...")
print(f"   File: {file_path}")
print("="*60)

try:
    # Read the Excel file
    df = pd.read_excel(file_path)
    
    # Display column info
    print("\n[SCHEMA] COLUMNS FOUND:")
    print("-"*60)
    
    schema = []
    for col in df.columns:
        dtype = str(df[col].dtype)
        non_null = df[col].notna().sum()
        total = len(df)
        sample_values = df[col].dropna().head(3).tolist()
        
        print(f"  * {col}")
        print(f"      Type: {dtype}")
        print(f"      Non-null: {non_null}/{total}")
        if sample_values:
            # Truncate long sample values
            samples_str = str(sample_values)[:80]
            print(f"      Samples: {samples_str}")
        print()
        
        schema.append({
            "name": col,
            "type": dtype,
            "non_null_count": int(non_null),
            "total_count": int(total),
            "sample_values": [str(v)[:50] for v in sample_values]
        })
    
    # Save schema
    with open("schema.json", "w", encoding="utf-8") as f:
        json.dump(schema, f, indent=2)
    print("\n[SAVED] Schema saved to: schema.json")
    
    # Display sample rows
    print("\n[DATA] SAMPLE ROWS (first 5):")
    print("="*60)
    print(df.head().to_string())
    
    # Save sample data
    df.head(20).to_json("sample_data.json", orient="records", indent=2, date_format="iso")
    print("\n[SAVED] Sample data saved to: sample_data.json")
    
    print(f"\n[SUCCESS] Found {len(df.columns)} columns and {len(df)} rows!")
    
except Exception as e:
    print(f"[ERROR] Failed to read file: {e}")
