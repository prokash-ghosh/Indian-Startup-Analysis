import pandas as pd
import numpy as np
import re
import shutil
import os

def clean_dataset(input_csv='startup_funding.csv', output_csv='startup_funding_cleaned.csv'):
    # 1. Backup original file if not backed up
    backup_path = 'startup_funding_backup.csv'
    if not os.path.exists(backup_path):
        shutil.copyfile(input_csv, backup_path)
        print(f"Created backup at {backup_path}")

    df = pd.read_csv(input_csv)
    print(f"Loaded {len(df)} rows from {input_csv}")

    # Helper function to remove escaped artifacts
    def clean_unicode_escapes(val):
        if pd.isna(val):
            return val
        s = str(val).strip()
        s = re.sub(r'\\+xc2\\+xa0|\\+xa0', '', s)
        s = re.sub(r'\\+xe2\\+x80\\+x99|\\+xe2\\+x80\\+x98', "'", s)
        s = re.sub(r'\\+xe2\\+x80\\+x9c|\\+xe2\\+x80\\+x9d', '"', s)
        s = re.sub(r'\\+n', ' ', s)
        s = re.sub(r'\s+', ' ', s)
        return s.strip()

    # Apply unicode cleaning to all object columns
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].apply(clean_unicode_escapes)

    # 2. Clean Date
    def clean_date_series(series):
        s = series.astype(str).str.replace('.', '/', regex=False).str.replace('//', '/', regex=False)
        s = s.str.replace('05/072018', '05/07/2018', regex=False).str.replace('01/07/015', '01/07/2015', regex=False)
        extracted = s.str.extract(r'(\d{1,2}/\d{1,2}/\d{4})')[0]
        dt = pd.to_datetime(extracted, format='%d/%m/%Y', errors='coerce')
        return dt

    df['Date'] = clean_date_series(df['Date dd/mm/yyyy'])
    df['Year'] = df['Date'].dt.year.astype('Int64')
    df['Month'] = df['Date'].dt.month.astype('Int64')

    # 3. Clean Amount in USD
    def clean_amount(series):
        s = series.fillna('0').astype(str)
        s = s.str.replace(',', '', regex=False)
        s = s.str.replace('+', '', regex=False)
        s = s.str.strip()
        s = s.replace(['undisclosed', 'unknown', 'Undisclosed', 'N/A', '', 'nan'], '0')
        amt = pd.to_numeric(s, errors='coerce').fillna(0)
        return amt

    df['Amount in USD'] = clean_amount(df['Amount in USD'])
    # Amount in INR (in Crores), assuming ~82.5 INR per USD
    df['Amount in INR (Cr)'] = (df['Amount in USD'] * 82.5 / 10000000).round(2)

    # 4. Standardize Startup Names
    startup_map = {
        'Flipkart.com': 'Flipkart',
        'Ola Cabs': 'Ola',
        'Olacabs': 'Ola',
        'Oyo Rooms': 'Oyo',
        'OyoRooms': 'Oyo',
        'OYO Rooms': 'Oyo',
        'Paytm Marketplace': 'Paytm',
        "BYJU'S": "Byju's",
        "BYJU’S": "Byju's",
        "BYJU's": "Byju's",
        "Byju’s": "Byju's",
        "Byjus": "Byju's",
        'Zomato Media Pvt. Ltd.': 'Zomato',
        'Grofers': 'Grofers',
        'BigBasket': 'BigBasket',
        'Bigbasket': 'BigBasket',
        'PolicyBazaar': 'PolicyBazaar',
        'Policybazaar': 'PolicyBazaar'
    }
    df['Startup Name'] = df['Startup Name'].str.strip(' "\'').replace(startup_map)

    # 5. Clean City
    def clean_city(val):
        if pd.isna(val) or val.strip() == '':
            return 'Unknown'
        city = val.split('/')[0].strip().strip(',')
        city_map = {
            'Bengaluru': 'Bangalore',
            'Gurugram': 'Gurgaon',
            'New Delhi': 'Delhi',
            'San Jose,': 'San Jose'
        }
        return city_map.get(city, city)

    df['City'] = df['City  Location'].apply(clean_city)

    # 6. Clean Industry Vertical
    def clean_vertical(val):
        if pd.isna(val) or val.strip() == '':
            return 'Other'
        v = val.strip()
        if v.lower() in ['ecommerce', 'e-commerce']:
            return 'E-Commerce'
        if v.lower() in ['fintech', 'fin-tech']:
            return 'FinTech'
        if v.lower() in ['edtech', 'ed-tech', 'e-tech']:
            return 'EdTech'
        if v.lower() in ['healthcare', 'health and wellness']:
            return 'Healthcare'
        return v

    df['Industry Vertical'] = df['Industry Vertical'].apply(clean_vertical)

    # 7. Clean Investment Type
    def clean_investment_type(val):
        if pd.isna(val) or val.strip() == '':
            return 'Undisclosed'
        t = val.strip()
        t = re.sub(r'\s+', ' ', t)
        type_map = {
            'Seed / Angel Funding': 'Seed / Angel',
            'Seed/Angel Funding': 'Seed / Angel',
            'Seed / Angle Funding': 'Seed / Angel',
            'Seed/ Angel Funding': 'Seed / Angel',
            'Angel / Seed Funding': 'Seed / Angel',
            'Seed funding': 'Seed / Angel',
            'Seed Funding': 'Seed / Angel',
            'Seed': 'Seed / Angel',
            'Angel': 'Seed / Angel',
            'Angel Funding': 'Seed / Angel',
            'Angel Round': 'Seed / Angel',
            'Seed Round': 'Seed / Angel',
            'Seed Funding Round': 'Seed / Angel',
            'Private Equity': 'Private Equity',
            'PrivateEquity': 'Private Equity',
            'Private Funding': 'Private Equity',
            'Crowd funding': 'Crowd Funding',
            'Crowd Funding': 'Crowd Funding',
            'Debt Funding': 'Debt Funding',
            'Debt-Funding': 'Debt Funding',
            'Debt': 'Debt Funding',
            'pre-series A': 'Pre-Series A',
            'Pre-series A': 'Pre-Series A',
            'Pre Series A': 'Pre-Series A',
            'pre-Series A': 'Pre-Series A',
            'Pre-Series A': 'Pre-Series A'
        }
        return type_map.get(t, t)

    df['Investment Type'] = df['InvestmentnType'].apply(clean_investment_type)

    # 8. Clean Investors Name
    df['Investors Name'] = df['Investors Name'].fillna('Undisclosed Investors').str.strip()

    # 9. Clean SubVertical
    df['SubVertical'] = df['SubVertical'].fillna('Not Specified').str.strip()

    # Drop old/redundant columns
    drop_cols = ['Sr No', 'Date dd/mm/yyyy', 'City  Location', 'InvestmentnType', 'Remarks']
    cleaned_df = df.drop(columns=[col for col in drop_cols if col in df.columns])

    # Reorder columns nicely
    preferred_order = [
        'Date', 'Year', 'Month', 'Startup Name', 'Industry Vertical',
        'SubVertical', 'City', 'Investors Name', 'Investment Type',
        'Amount in USD', 'Amount in INR (Cr)'
    ]
    cleaned_df = cleaned_df[preferred_order]

    # Save cleaned csv
    cleaned_df.to_csv(output_csv, index=False)
    print(f"Cleaned dataset saved to {output_csv} with {len(cleaned_df)} rows and {len(cleaned_df.columns)} columns.")

    # Also overwrite startup_funding.csv so downstream scripts immediately benefit
    cleaned_df.to_csv(input_csv, index=False)
    print(f"Updated {input_csv} with cleaned data.")

    return cleaned_df

if __name__ == '__main__':
    clean_dataset()
