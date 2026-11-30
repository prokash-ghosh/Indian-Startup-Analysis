import pandas as pd
import numpy as np
import re
import shutil
import os


def decode_escaped_text(val):
    """Decode literal backslash-escaped UTF-8 bytes, quotes, and whitespace."""
    if pd.isna(val):
        return val
    s = str(val).strip()

    # Decode literal \xNN sequences (e.g. \xc2\xa0, \xe2\x80\x99, \xc3\x98)
    # Collapse doubled backslashes before xNN or quotes first
    s = re.sub(r'\\+(x[0-9a-fA-F]{2})', r'\\\1', s)
    if '\\x' in s:
        def _replace_hex_run(match):
            hex_str = match.group(0)
            raw_bytes = bytes(int(h, 16) for h in re.findall(r'\\x([0-9a-fA-F]{2})', hex_str))
            try:
                return raw_bytes.decode('utf-8')
            except UnicodeDecodeError:
                return raw_bytes.decode('latin-1', errors='ignore')
        s = re.sub(r'(?:\\x[0-9a-fA-F]{2})+', _replace_hex_run, s)

    # Replace smart quotes, non-breaking spaces, escaped quotes, and newlines
    s = s.replace('\xa0', ' ')
    s = s.replace('\u2019', "'").replace('\u2018', "'")
    s = s.replace('\u201c', '"').replace('\u201d', '"')
    s = re.sub(r'\\+\'', "'", s)
    s = re.sub(r'\\+"', '"', s)
    s = re.sub(r'\\+n', ' ', s)
    s = re.sub(r'\s+', ' ', s).strip()

    # Strip matching or stray outer quotes
    s = s.strip('"\' ')
    return s


def clean_startup_names(series):
    """Normalize startup names and collapse domain/case/spacing duplicates."""
    explicit_map = {
        'Flipkart.com': 'Flipkart',
        'Ola Cabs': 'Ola',
        'Olacabs': 'Ola',
        'Oyo Rooms': 'Oyo',
        'OyoRooms': 'Oyo',
        'OYO Rooms': 'Oyo',
        'Paytm Marketplace': 'Paytm',
        "BYJU'S": "Byju's",
        "BYJU's": "Byju's",
        'Byjus': "Byju's",
        'Zomato Media Pvt. Ltd.': 'Zomato',
    }

    def _base_clean(val):
        s = str(val).strip(' "\'')
        s = explicit_map.get(s, s)
        # Strip trailing domain suffixes like .com, .in, .co.in, .co (case-insensitive)
        s = re.sub(r'\.(co\.in|com|in|co)$', '', s, flags=re.IGNORECASE).strip()
        s = explicit_map.get(s, s)
        return s

    cleaned = series.apply(_base_clean)

    # Group variants that differ only by case, spaces, or punctuation
    groups = {}
    counts = cleaned.value_counts()
    for name in cleaned.unique():
        key = re.sub(r'[^a-z0-9]', '', name.lower())
        if not key:
            continue
        groups.setdefault(key, []).append(name)

    canonical_map = {}
    for key, variants in groups.items():
        if len(variants) > 1:
            # Prefer highest frequency, then mixed-case/CamelCase over all-lowercase, then shorter
            best = max(
                variants,
                key=lambda v: (
                    counts.get(v, 0),
                    any(c.isupper() for c in v) and not v.isupper(),
                    ' ' not in v,
                    -len(v),
                ),
            )
            for v in variants:
                canonical_map[v] = best

    return cleaned.replace(canonical_map)


def clean_investors(val):
    """Clean investor strings and normalize undisclosed / crowdfunding phrasing."""
    if pd.isna(val) or not str(val).strip():
        return 'Undisclosed Investors'
    s = str(val).strip(' "\'')
    s = re.sub(r'\s*,\s*', ', ', s)
    s = re.sub(r'crowd\s+funding', 'crowdfunding', s, flags=re.IGNORECASE)
    if re.fullmatch(r'undisclosed(\s+investors?)?', s, flags=re.IGNORECASE):
        return 'Undisclosed Investors'
    return s


def explode_investors(df):
    """Split comma-separated investors into individual rows, one investor per row."""
    df = df.copy()
    df['Investors Name'] = df['Investors Name'].str.split(',')
    df = df.explode('Investors Name')
    df['Investors Name'] = (
        df['Investors Name']
        .fillna('')
        .astype(str)
        .str.strip(' "\'')
        .str.replace(r'\s*(?:&|and)\s+others\.?$', '', regex=True, flags=re.IGNORECASE)
        .str.strip()
    )
    # Remove empty entries or standalone 'others' produced after splitting
    mask_empty = df['Investors Name'].eq('') | df['Investors Name'].str.lower().isin(['others', 'and others'])
    df = df[~mask_empty]
    return df


def clean_dataset(input_csv='startup_funding.csv', output_csv='startup_funding_cleaned.csv'):
    backup_path = 'startup_funding_backup.csv'
    source_csv = backup_path if os.path.exists(backup_path) else input_csv
    if not os.path.exists(backup_path):
        shutil.copyfile(input_csv, backup_path)
        print(f"Created backup at {backup_path}")

    df = pd.read_csv(source_csv)
    print(f"Loaded {len(df)} rows from {source_csv}")

    # Drop Remarks column and set Sr No as index
    if 'Remarks' in df.columns:
        df = df.drop(columns=['Remarks'])
    if 'Sr No' in df.columns:
        df = df.set_index('Sr No')

    # Decode escaped characters across all text columns
    for col in df.columns:
        if df[col].dtype == object or str(df[col].dtype) in ('str', 'string'):
            df[col] = df[col].apply(decode_escaped_text)

    # 1. Rename Date dd/mm/yyyy to Date and convert to datetime
    df = df.rename(columns={'Date dd/mm/yyyy': 'Date'})
    s_date = df['Date'].astype(str).str.replace('.', '/', regex=False).str.replace('//', '/', regex=False)
    s_date = s_date.str.replace('05/072018', '05/07/2018', regex=False).str.replace('01/07/015', '01/07/2015', regex=False)
    extracted = s_date.str.extract(r'(\d{1,2}/\d{1,2}/\d{4})')[0]
    df['Date'] = pd.to_datetime(extracted, format='%d/%m/%Y', errors='coerce')
    df['Year'] = df['Date'].dt.year.astype('Int64')
    df['Month'] = df['Date'].dt.month.astype('Int64')

    # 2. Clean Amount in USD & INR
    s_amt = df['Amount in USD'].fillna('0').astype(str)
    s_amt = s_amt.str.replace(',', '', regex=False).str.replace('+', '', regex=False).str.strip()
    s_amt = s_amt.replace(['undisclosed', 'unknown', 'Undisclosed', 'N/A', '', 'nan'], '0')
    df['Amount in USD'] = pd.to_numeric(s_amt, errors='coerce').fillna(0)
    df['Amount in INR (Cr)'] = (df['Amount in USD'] * 82.5 / 10000000).round(2)

    # 3. Clean Startup Names
    df['Startup Name'] = clean_startup_names(df['Startup Name'])

    # 4. Clean City
    city_map = {
        'Bengaluru': 'Bangalore',
        'Bengaluru and Gurugram': 'Bangalore',
        'Kormangala': 'Bangalore',
        'Gurugram': 'Gurgaon',
        'New Delhi': 'Delhi',
        'Nw Delhi': 'Delhi',
        'Delhi & Cambridge': 'Delhi',
        'Ahemadabad': 'Ahmedabad',
        'Ahemdabad': 'Ahmedabad',
        'Bhubneswar': 'Bhubaneswar',
        'Kolkatta': 'Kolkata',
        'Andheri': 'Mumbai',
        'Chembur': 'Mumbai',
        'Taramani': 'Chennai',
        'SFO': 'San Francisco',
        'US': 'USA',
    }

    def _clean_city(val):
        if pd.isna(val) or not str(val).strip():
            return 'Unknown'
        city = str(val).split('/')[0].split(',')[0].strip(' ,')
        return city_map.get(city, city)

    df['City'] = df['City  Location'].apply(_clean_city)

    # 5. Clean Industry Vertical
    def _clean_vertical(val):
        if pd.isna(val) or not str(val).strip():
            return 'Other'
        v = str(val).strip()
        low = v.lower()
        if low in ['ecommerce', 'e-commerce']:
            return 'E-Commerce'
        if low in ['fintech', 'fin-tech']:
            return 'FinTech'
        if low in ['edtech', 'ed-tech', 'e-tech']:
            return 'EdTech'
        if low in ['healthcare', 'health and wellness']:
            return 'Healthcare'
        return v

    df['Industry Vertical'] = df['Industry Vertical'].apply(_clean_vertical)

    # 6. Clean Investment Type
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
        'Private Equity Round': 'Private Equity',
        'PrivateEquity': 'Private Equity',
        'Private Funding': 'Private Equity',
        'Private': 'Private Equity',
        'Crowd funding': 'Crowd Funding',
        'Crowd Funding': 'Crowd Funding',
        'Debt Funding': 'Debt Funding',
        'Debt-Funding': 'Debt Funding',
        'Debt': 'Debt Funding',
        'pre-series A': 'Pre-Series A',
        'Pre-series A': 'Pre-Series A',
        'Pre Series A': 'Pre-Series A',
        'pre-Series A': 'Pre-Series A',
        'Pre-Series A': 'Pre-Series A',
        'Venture Round': 'Venture',
        'Equity Based Funding': 'Equity',
    }

    def _clean_investment_type(val):
        if pd.isna(val) or not str(val).strip():
            return 'Undisclosed'
        t = re.sub(r'\s+', ' ', str(val).strip())
        return type_map.get(t, t)

    df['Investment Type'] = df['InvestmentnType'].apply(_clean_investment_type)

    # 7. Clean Investors Name, explode comma-separated investors, & clean SubVertical
    df['Investors Name'] = df['Investors Name'].apply(clean_investors)
    df = explode_investors(df)
    df['SubVertical'] = df['SubVertical'].fillna('Not Specified').astype(str).str.strip()

    drop_cols = ['City  Location', 'InvestmentnType']
    cleaned_df = df.drop(columns=[col for col in drop_cols if col in df.columns])

    cleaned_df = cleaned_df.rename(columns={
        'Startup Name': 'startup',
        'Industry Vertical': 'vertical',
        'SubVertical': 'subvertical',
        'City': 'city',
        'Investors Name': 'investors',
        'Investment Type': 'round',
        'Amount in USD': 'amount',
    })

    preferred_order = [
        'Date', 'Year', 'Month', 'startup', 'vertical',
        'subvertical', 'city', 'investors', 'round',
        'amount', 'Amount in INR (Cr)'
    ]
    cleaned_df = cleaned_df[preferred_order]

    cleaned_df.to_csv(output_csv, index=True)
    cleaned_df.to_csv(input_csv, index=True)
    print(f"Saved {len(cleaned_df)} rows to {output_csv} and {input_csv}")
    return cleaned_df


if __name__ == '__main__':
    clean_dataset()
