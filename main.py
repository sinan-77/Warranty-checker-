import argparse
import sys
import os
import pandas as pd
from vendors.dell import DellWarrantyChecker
from vendors.lenovo import LenovoWarrantyChecker
from vendors.hp import HPWarrantyChecker
from vendors.apple import AppleWarrantyChecker

class WarrantyAgent:
    def __init__(self):
        self.vendors = {
            "dell": DellWarrantyChecker(),
            "lenovo": LenovoWarrantyChecker(),
            "hp": HPWarrantyChecker(),
            "apple": AppleWarrantyChecker()
        }

    def check(self, brand: str, serial: str):
        brand_key = brand.lower()
        if brand_key not in self.vendors:
            print(f"Error: Unsupported brand '{brand}'. Supported brands: {', '.join(self.vendors.keys())}")
            return

        print(f"Checking warranty for {brand.capitalize()} device (Serial: {serial})...")
        checker = self.vendors[brand_key]
        result = checker.check_warranty(serial)
        
        print("\n" + "="*40)
        print(f"RESULTS FOR {brand.upper()} SERIAL: {serial}")
        print("="*40)
        print(f"Status:   {result.get('status', 'Unknown')}")
        print(f"End Date: {result.get('end_date', 'N/A')}")
        print(f"Details:  {result.get('details', '')}")
        print(f"Source:   {result.get('url', '')}")
        print("="*40 + "\n")
        
        self.save_to_excel(brand, serial, result)

    def save_to_excel(self, brand, serial, result):
        filename = "warranty_results.xlsx"
        new_data = {
            "Brand": [brand],
            "Serial Number": [serial],
            "Expiration Date": [result.get("end_date", "N/A")],
            "Status": [result.get("status", "Unknown")],
            "Details": [result.get("details", "")],
            "Source URL": [result.get("url", "")]
        }
        df_new = pd.DataFrame(new_data)
        
        if os.path.exists(filename):
            try:
                # Read existing file
                df_existing = pd.read_excel(filename)
                # Append new data
                df_final = pd.concat([df_existing, df_new], ignore_index=True)
            except Exception as e:
                print(f"Error reading existing Excel file: {e}. Creating a new one.")
                df_final = df_new
        else:
            df_final = df_new
            
        try:
            df_final.to_excel(filename, index=False)
            print(f"Results successfully saved to {filename}")
        except Exception as e:
            print(f"Error saving to Excel: {e}")

def main():
    parser = argparse.ArgumentParser(description="Laptop Warranty Check Agent")
    parser.add_argument("--brand", type=str, required=True, help="Brand of the laptop (dell, lenovo, hp, apple)")
    parser.add_argument("--serial", type=str, required=True, help="Serial number / Service Tag of the device")
    
    args = parser.parse_args()
    
    agent = WarrantyAgent()
    agent.check(args.brand, args.serial)

if __name__ == "__main__":
    main()
