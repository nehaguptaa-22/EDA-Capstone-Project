import pandas as pd
import numpy as np


def load_data(filepath: str) -> pd.DataFrame:
    """Load raw e-commerce dataset."""
    df = pd.read_csv(filepath, low_memory=False)
    print(f"Loaded raw dataset: {df.shape[0]:,} rows x {df.shape[1]} columns")
    return df


def phase1_dedup_and_nulls(df: pd.DataFrame) -> pd.DataFrame:
    """Phase 1: Remove duplicate IDs and impute ratings/payment modes."""
    df = df.dropna(subset=['transaction_id']).drop_duplicates(subset=['transaction_id'], keep='first').copy()
    df['user_id'] = pd.to_numeric(df['user_id'], errors='coerce')
    df = df[df['user_id'].notna() & (df['user_id'] > 0)].copy()
    df['user_id'] = df['user_id'].astype(int)

    for col in ['seller_rating', 'customer_rating']:
        df[col] = pd.to_numeric(df[col], errors='coerce').clip(lower=1.0, upper=5.0)
        df[col] = df.groupby('product_category')[col].transform(lambda x: x.fillna(x.median()))

    df['payment_mode'] = df['payment_mode'].fillna(df['payment_mode'].mode()[0])
    return df


def phase2_standardize_formats(df: pd.DataFrame) -> pd.DataFrame:
    """Phase 2: Trim whitespace, unify text casing, state codes, booleans, and dates."""
    for col in df.select_dtypes(include='object').columns:
        df[col] = df[col].astype(str).str.strip().replace({'nan': np.nan, 'None': np.nan, '': np.nan})

    title_cols = ['product_category', 'sub_category', 'order_status', 'return_reason',
                  'customer_segment', 'device_type', 'browser_type']
    for col in title_cols:
        df[col] = df[col].str.title()

    payment_map = {'COD': 'COD', 'UPI': 'UPI', 'CARD': 'Card', 'NET BANKING': 'Net Banking', 'WALLET': 'Wallet'}
    df['payment_mode'] = df['payment_mode'].str.upper().map(payment_map).fillna(df['payment_mode'])

    state_map = {
        'MAHARASHTRA': 'MH', 'DELHI': 'DL', 'KARNATAKA': 'KA', 'TAMIL NADU': 'TN',
        'GUJARAT': 'GJ', 'ANDHRA PRADESH': 'AP', 'UTTAR PRADESH': 'UP', 'WEST BENGAL': 'WB',
        'HARYANA': 'HR', 'PUNJAB': 'PN', 'RAJASTHAN': 'RJ', 'MADHYA PRADESH': 'MP', 'OTHERS': 'Others'
    }
    for col in ['buyer_state', 'seller_state']:
        df[col] = df[col].str.upper().replace(state_map).replace({'OTHERS': 'Others'})

    bool_map = {'1': 1, '1.0': 1, 'YES': 1, 'TRUE': 1, '0': 0, '0.0': 0, 'NO': 0, 'FALSE': 0}
    for col in ['return_flag', 'has_reviews', 'loyalty_member']:
        df[col] = df[col].astype(str).str.upper().map(bool_map).fillna(0).astype(int)

    for col in ['transaction_date', 'delivery_date', 'return_date']:
        df[col] = pd.to_datetime(df[col], format='mixed', dayfirst=True, errors='coerce')

    return df


def phase3_logical_fixes(df: pd.DataFrame) -> pd.DataFrame:
    """Phase 3: Fix delivery/return date contradictions and recalculate prices."""
    df = df[~(df['delivery_date'].notna() & (df['delivery_date'] < df['transaction_date']))].copy()
    df['delivery_days'] = (df['delivery_date'] - df['transaction_date']).dt.days

    return_mismatch = (df['return_flag'] == 0) & (df['return_reason'].notna() | df['return_date'].notna())
    df.loc[return_mismatch, 'return_flag'] = 1
    df = df[~(df['return_date'].notna() & (df['return_date'] < df['transaction_date']))].copy()

    invalid_discount = df['discount_percent'].isna() | (df['discount_percent'] < 0) | (df['discount_percent'] > 100)
    df.loc[invalid_discount, 'discount_percent'] = np.nan
    df['discount_percent'] = df.groupby('product_category')['discount_percent'].transform(lambda x: x.fillna(x.median()))

    df['product_price'] = df.groupby('product_category')['product_price'].transform(lambda x: x.fillna(x.median()))
    df['final_price'] = (df['product_price'] * (1 - df['discount_percent'] / 100)).round(2)
    return df


def phase4_outliers_and_anomalies(df: pd.DataFrame) -> pd.DataFrame:
    """Phase 4: Fix invalid shipping/GST values and filter bot sessions/extreme prices."""
    invalid_shipping = df['shipping_cost'].isna() | (df['shipping_cost'] < 0) | (df['shipping_cost'] > 500)
    df.loc[invalid_shipping & ((df['final_price'] * df['quantity']) > 500), 'shipping_cost'] = 0.0
    df.loc[invalid_shipping & ((df['final_price'] * df['quantity']) <= 500), 'shipping_cost'] = 100.0

    df = df[~(df['session_duration_min'].notna() & (df['session_duration_min'] > 600))].copy()
    df['session_duration_min'] = df['session_duration_min'].fillna(df['session_duration_min'].median())

    gst_rates = {
        'Books': 0.05, 'Groceries': 0.05,
        'Clothing': 0.12, 'Home': 0.12, 'Sports': 0.12,
        'Electronics': 0.18, 'Beauty': 0.18, 'Furniture': 0.18
    }
    invalid_gst = df['gst_amount'].isna() | (df['gst_amount'] <= 0)
    df.loc[invalid_gst, 'gst_amount'] = (
        df.loc[invalid_gst, 'final_price'] * df.loc[invalid_gst, 'quantity'] *
        df.loc[invalid_gst, 'product_category'].map(gst_rates).fillna(0.18)
    ).round(2)

    df = df[df['product_price'] <= 500000].copy()
    return df


def run_cleaning_pipeline(raw_path: str, clean_path: str) -> pd.DataFrame:
    """Execute complete 4-phase cleaning pipeline and save cleaned CSV."""
    df = load_data(raw_path)
    df = phase1_dedup_and_nulls(df)
    df = phase2_standardize_formats(df)
    df = phase3_logical_fixes(df)
    df = phase4_outliers_and_anomalies(df)
    df.to_csv(clean_path, index=False)
    print(f"Pipeline complete. Cleaned dataset saved ({df.shape[0]:,} rows x {df.shape[1]} columns).")
    return df


if __name__ == "__main__":
    RAW_FILE = "/content/drive/MyDrive/EDA_Capstone_Project/data/ecommerce-transactions-raw.csv"
    CLEAN_FILE = "/content/drive/MyDrive/EDA_Capstone_Project/data/ecommerce-transactions-cleaned.csv"
    run_cleaning_pipeline(RAW_FILE, CLEAN_FILE)
