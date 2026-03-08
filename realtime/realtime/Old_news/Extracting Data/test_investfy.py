import pandas as pd


def audit_investify_data(csv_file='Karachi 100 Historical Data.csv'):
    print(f"Loading and auditing {csv_file}...")
    
    # 1. Load the clean CSV
    try:
        df = pd.read_csv(csv_file)
    except FileNotFoundError:
        print(f"Error: Could not find '{csv_file}'.")
        return
    
    # Auto-detect the date column (handles 'Date', 'date', 'Time', etc.)
    date_col = [col for col in df.columns if 'date' in col.lower() or 'time' in col.lower()]
    if not date_col:
        print("Error: Could not find a Date column in your CSV.")
        print(f"Available columns are: {df.columns.tolist()}")
        return
    
    # 2. Set up the Datetime index and sort chronologically
    date_col = date_col[0]
    df[date_col] = pd.to_datetime(df[date_col])
    df.set_index(date_col, inplace=True)
    df.sort_index(inplace=True) # Ensure oldest to newest
    
    # 3. Define the "Perfect" business day calendar
    start_date = df.index.min()
    end_date = df.index.max()
    perfect_calendar = pd.date_range(start=start_date, end=end_date, freq='B')
    
    # 4. Create the Analysis DataFrame
    analysis_df = pd.DataFrame(index=perfect_calendar)
    analysis_df['Expected_Days'] = 1
    analysis_df['Actual_Days'] = analysis_df.index.isin(df.index).astype(int)
    analysis_df['Missing_Days'] = 1 - analysis_df['Actual_Days']
    
    analysis_df['Year'] = analysis_df.index.year
    analysis_df['Month'] = analysis_df.index.strftime('%B')
    analysis_df['Month_Num'] = analysis_df.index.month
    
    # ==========================================
    # REPORT 1: YEAR-WISE SUMMARY
    # ==========================================
    print("\n" + "="*50)
    print(" 1. YEAR-WISE SUMMARY")
    print("="*50)
    year_summary = analysis_df.groupby('Year')[['Expected_Days', 'Actual_Days', 'Missing_Days']].sum()
    print(year_summary.to_string())
    
    # ==========================================
    # REPORT 2: MONTH-WISE SUMMARY (Missing Only)
    # ==========================================
    print("\n" + "="*50)
    print(" 2. MONTHS WITH MISSING DATA")
    print("="*50)
    month_summary = analysis_df.groupby(['Year', 'Month_Num', 'Month'])[['Expected_Days', 'Actual_Days', 'Missing_Days']].sum()
    missing_months = month_summary[month_summary['Missing_Days'] > 0].copy()
    
    if missing_months.empty:
        print("Wow! Zero missing business days found.")
    else:
        missing_months = missing_months.reset_index().drop(columns=['Month_Num']).set_index(['Year', 'Month'])
        print(missing_months.to_string())
    
    # ==========================================
    # REPORT 3: EXACT MISSING DATES
    # ==========================================
    print("\n" + "="*50)
    print(" 3. EXACT MISSING DATES (Holiday Check)")
    print("="*50)
    
    missing_dates_df = analysis_df[analysis_df['Missing_Days'] == 1]
    
    for year, group_yr in missing_dates_df.groupby('Year'):
        print(f"\n--- [ {year} ] ---")
        for month_num, group_mo in group_yr.groupby('Month_Num'):
            month_name = group_mo['Month'].iloc[0]
            dates_list = group_mo.index.strftime('%Y-%m-%d').tolist()
            print(f"{month_name} ({len(dates_list)} days missing): {', '.join(dates_list)}")

# Run the analyzer
if __name__ == "__main__":
    audit_investify_data()