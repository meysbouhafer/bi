"""
TechStore ETL Pipeline
======================
Extract, Transform, and Load data from multiple sources into a Star Schema Data Warehouse.

Sources:
- MySQL ERP Database (boughida.com)
- Excel Files (marketing, targets, shipping)
- Web Scraping (competitor prices)
- Legacy Invoices (manual entry)

Output: techstore_dw.db (SQLite Data Warehouse)
"""

import pandas as pd
import numpy as np
import mysql.connector
import sqlite3
import requests
from bs4 import BeautifulSoup
from datetime import datetime
import warnings
warnings.filterwarnings('ignore')

# Try to import VADER for sentiment analysis
try:
    from nltk.sentiment.vader import SentimentIntensityAnalyzer
    import nltk
    try:
        nltk.data.find('vader_lexicon')
    except LookupError:
        nltk.download('vader_lexicon', quiet=True)
    VADER_AVAILABLE = True
except:
    VADER_AVAILABLE = False
    print("Warning: VADER not available. Sentiment analysis will use random scores.")

# ============================================================================
# CONFIGURATION
# ============================================================================
MYSQL_CONFIG = {
    'host': 'boughida.com',
    'database': 'techstore_erp',
    'user': 'student_user_4ing',
    'password': 'bi_guelma_2025'
}

# Currency conversion rate (1 USD = X DZD)
USD_TO_DZD = 135.0

# Paths
MARKETING_FILE = 'marketing_expenses.xlsx'
TARGETS_FILE = 'monthly_targets.xlsx'
SHIPPING_FILE = 'shipping_rates.xlsx'
DW_DATABASE = 'techstore_dw.db'
COMPETITOR_URL = 'https://boughida.com/competitor/'

# ============================================================================
# EXTRACTION FUNCTIONS
# ============================================================================

def extract_from_mysql():
    """Extract all tables from MySQL ERP database."""
    print("\n📥 Extracting from MySQL ERP...")
    
    conn = mysql.connector.connect(**MYSQL_CONFIG)
    
    tables = {
        'sales': 'SELECT * FROM table_sales',
        'products': 'SELECT * FROM table_products',
        'reviews': 'SELECT * FROM table_reviews',
        'categories': 'SELECT * FROM table_categories',
        'subcategories': 'SELECT * FROM table_subcategories',
        'stores': 'SELECT * FROM table_stores',
        'customers': 'SELECT * FROM table_customers',
        'cities': 'SELECT * FROM table_cities'
    }
    
    data = {}
    for name, query in tables.items():
        df = pd.read_sql(query, conn)
        data[name] = df
        print(f"   ✓ {name}: {len(df)} records")
    
    conn.close()
    return data

def extract_from_excel():
    """Extract data from departmental Excel files."""
    print("\n📥 Extracting from Excel files...")
    
    data = {}
    
    # Marketing expenses
    try:
        df_marketing = pd.read_excel(MARKETING_FILE)
        data['marketing'] = df_marketing
        print(f"   ✓ marketing_expenses: {len(df_marketing)} records")
    except Exception as e:
        print(f"   ✗ marketing_expenses: {e}")
        data['marketing'] = pd.DataFrame()
    
    # Monthly targets
    try:
        df_targets = pd.read_excel(TARGETS_FILE)
        data['targets'] = df_targets
        print(f"   ✓ monthly_targets: {len(df_targets)} records")
    except Exception as e:
        print(f"   ✗ monthly_targets: {e}")
        data['targets'] = pd.DataFrame()
    
    # Shipping rates
    try:
        df_shipping = pd.read_excel(SHIPPING_FILE)
        data['shipping'] = df_shipping
        print(f"   ✓ shipping_rates: {len(df_shipping)} records")
    except Exception as e:
        print(f"   ✗ shipping_rates: {e}")
        data['shipping'] = pd.DataFrame()
    
    return data

def extract_competitor_prices():
    """Web scrape competitor prices from TechWorld Algeria."""
    print("\n📥 Scraping competitor prices...")
    
    all_products = []
    pages = [
        'https://boughida.com/competitor/index.html',
        'https://boughida.com/competitor/competitor_page_2.html',
        'https://boughida.com/competitor/competitor_page_3.html'
    ]
    
    for page_url in pages:
        try:
            response = requests.get(page_url, timeout=10)
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Find all product cards
            cards = soup.find_all('div', class_='card')
            
            for card in cards:
                try:
                    # Extract product name
                    title = card.find('h5', class_='card-title')
                    if title:
                        name = title.text.strip()
                    else:
                        continue
                    
                    # Extract reference/ID
                    ref_text = card.find('p', class_='card-text')
                    if ref_text:
                        ref = ref_text.text.replace('Ref:', '').strip()
                    else:
                        ref = ''
                    
                    # Extract price
                    price_elem = card.find('span', class_='price')
                    if price_elem:
                        price_text = price_elem.text.replace('DZD', '').replace(',', '').strip()
                        price = float(price_text)
                    else:
                        # Try alternative price location
                        price_elem = card.find(class_='text-success')
                        if price_elem:
                            price_text = price_elem.text.replace('DZD', '').replace(',', '').strip()
                            price = float(price_text)
                        else:
                            price = 0
                    
                    all_products.append({
                        'Competitor_Product_Name': name,
                        'Product_ID': ref,
                        'Competitor_Price': price
                    })
                except Exception as e:
                    continue
                    
        except Exception as e:
            print(f"   ⚠ Error scraping {page_url}: {e}")
    
    df = pd.DataFrame(all_products)
    print(f"   ✓ competitor_prices: {len(df)} products")
    return df

def extract_legacy_invoices():
    """Manually entered data from scanned legacy invoices (2022)."""
    print("\n📥 Loading legacy invoices (manual entry)...")
    
    # Manual data from scanned invoices
    legacy_data = [
        {'Date': '2022-03-15', 'Total_Revenue': 45000, 'Quantity': 2, 'Customer_ID': 'C0001', 'Product_Name': 'Samsung S23 Ultra'},
        {'Date': '2022-05-22', 'Total_Revenue': 120000, 'Quantity': 1, 'Customer_ID': 'C0102', 'Product_Name': 'HP LaserJet Pro'},
        {'Date': '2022-07-10', 'Total_Revenue': 85000, 'Quantity': 3, 'Customer_ID': 'C0250', 'Product_Name': 'Canon i-Sensys'},
        {'Date': '2022-09-03', 'Total_Revenue': 250000, 'Quantity': 1, 'Customer_ID': 'C0400', 'Product_Name': 'Dell 24 Monitor'},
        {'Date': '2022-11-28', 'Total_Revenue': 15000, 'Quantity': 5, 'Customer_ID': 'C0512', 'Product_Name': 'Redmi Buds 4'},
    ]
    
    df = pd.DataFrame(legacy_data)
    df['Date'] = pd.to_datetime(df['Date'])
    df['Source'] = 'Legacy'
    print(f"   ✓ legacy_invoices: {len(df)} records")
    return df

# ============================================================================
# TRANSFORMATION FUNCTIONS
# ============================================================================

def clean_and_standardize(data):
    """Clean and standardize all dataframes."""
    print("\n🔧 Cleaning and standardizing data...")
    
    # Clean sales data
    if 'sales' in data:
        df = data['sales']
        df = df.drop_duplicates()
        df['Date'] = pd.to_datetime(df['Date'])
        # Remove invalid values
        df = df[df['Total_Revenue'] >= 0]
        df = df[df['Quantity'] > 0]
        data['sales'] = df
        print(f"   ✓ Sales cleaned: {len(df)} records")
    
    # Clean products
    if 'products' in data:
        df = data['products']
        df = df.drop_duplicates()
        df['Product_Name'] = df['Product_Name'].str.strip()
        data['products'] = df
        print(f"   ✓ Products cleaned: {len(df)} records")
    
    # Clean categories - fix case sensitivity
    if 'categories' in data:
        df = data['categories']
        df['Category_Name'] = df['Category_Name'].str.strip().str.title()
        data['categories'] = df
    
    if 'subcategories' in data:
        df = data['subcategories']
        df['SubCat_Name'] = df['SubCat_Name'].str.strip().str.title()
        data['subcategories'] = df
    
    # Clean marketing - standardize category names
    if 'marketing' in data and len(data['marketing']) > 0:
        df = data['marketing']
        df['Category'] = df['Category'].str.strip().str.title()
        # Handle date parsing with errors='coerce'
        df['Date'] = pd.to_datetime(df['Date'], errors='coerce')
        df = df.dropna(subset=['Date'])  # Remove rows with invalid dates
        data['marketing'] = df
        print(f"   ✓ Marketing cleaned: {len(df)} records")
    
    # Clean targets - standardize Store_ID
    if 'targets' in data and len(data['targets']) > 0:
        df = data['targets']
        # Extract numeric part from Store_ID
        df['Store_ID'] = df['Store_ID'].astype(str).str.extract(r'(\d+)').astype(int)
        df['Month'] = pd.to_datetime(df['Month'], errors='coerce')
        # Convert Target_Revenue to numeric
        df['Target_Revenue'] = pd.to_numeric(df['Target_Revenue'], errors='coerce').fillna(0)
        df = df.dropna(subset=['Month'])
        data['targets'] = df
        print(f"   ✓ Targets cleaned: {len(df)} records")
    
    # Clean shipping
    if 'shipping' in data and len(data['shipping']) > 0:
        df = data['shipping']
        df['region_name'] = df['region_name'].str.strip().str.title()
        data['shipping'] = df
        print(f"   ✓ Shipping cleaned")
    
    return data

def analyze_sentiment(data):
    """Perform sentiment analysis on product reviews."""
    print("\n🔧 Analyzing sentiment from reviews...")
    
    if 'reviews' not in data or len(data['reviews']) == 0:
        return pd.DataFrame()
    
    reviews = data['reviews'].copy()
    
    if VADER_AVAILABLE:
        sia = SentimentIntensityAnalyzer()
        reviews['Sentiment_Score'] = reviews['Review_Text'].apply(
            lambda x: sia.polarity_scores(str(x))['compound'] if pd.notna(x) else 0
        )
    else:
        # Fallback: use rating to estimate sentiment
        reviews['Sentiment_Score'] = (reviews['Rating'] - 3) / 2  # Scale 1-5 to -1 to 1
    
    # Aggregate by product
    sentiment_by_product = reviews.groupby('Product_ID').agg({
        'Sentiment_Score': 'mean',
        'Rating': 'mean'
    }).reset_index()
    
    print(f"   ✓ Sentiment analyzed for {len(sentiment_by_product)} products")
    return sentiment_by_product

def convert_currency(data):
    """Convert marketing costs from USD to DZD."""
    print("\n🔧 Converting currency (USD → DZD)...")
    
    if 'marketing' in data and len(data['marketing']) > 0:
        data['marketing']['Marketing_Cost_DZD'] = data['marketing']['Marketing_Cost_USD'] * USD_TO_DZD
        print(f"   ✓ Marketing costs converted (rate: {USD_TO_DZD})")
    
    return data

def calculate_shipping_cost_by_region(data):
    """Calculate average shipping cost per region."""
    if 'shipping' not in data or len(data['shipping']) == 0:
        return pd.DataFrame()
    
    shipping = data['shipping']
    avg_shipping = shipping.groupby('region_name')['shipping_cost'].mean().reset_index()
    avg_shipping.columns = ['Region', 'Avg_Shipping_Cost']
    return avg_shipping

# ============================================================================
# DIMENSION TABLE BUILDERS
# ============================================================================

def build_dim_date(sales_df, legacy_df=None):
    """Build date dimension table."""
    print("\n📦 Building Dim_Date...")
    
    # Collect all dates
    dates = pd.to_datetime(sales_df['Date'])
    if legacy_df is not None and len(legacy_df) > 0:
        dates = pd.concat([dates, pd.to_datetime(legacy_df['Date'])])
    
    dates = dates.drop_duplicates().sort_values()
    
    dim_date = pd.DataFrame({
        'Date_Key': range(1, len(dates) + 1),
        'Full_Date': dates.values,
        'Day': pd.DatetimeIndex(dates).day,
        'Month': pd.DatetimeIndex(dates).month,
        'Month_Name': pd.DatetimeIndex(dates).strftime('%B'),
        'Quarter': pd.DatetimeIndex(dates).quarter,
        'Year': pd.DatetimeIndex(dates).year
    })
    
    print(f"   ✓ Dim_Date: {len(dim_date)} records")
    return dim_date

def build_dim_product(data, sentiment_df, competitor_df):
    """Build product dimension table with hierarchy, sentiment, and competitor prices."""
    print("\n📦 Building Dim_Product...")
    
    products = data['products'].copy()
    subcats = data['subcategories'].copy()
    cats = data['categories'].copy()
    
    # Join product hierarchy
    dim_product = products.merge(subcats, on='SubCat_ID', how='left')
    dim_product = dim_product.merge(cats, on='Category_ID', how='left')
    
    # Add sentiment scores
    if len(sentiment_df) > 0:
        dim_product = dim_product.merge(sentiment_df[['Product_ID', 'Sentiment_Score']], 
                                        on='Product_ID', how='left')
    else:
        dim_product['Sentiment_Score'] = 0
    
    dim_product['Sentiment_Score'] = dim_product['Sentiment_Score'].fillna(0)
    
    # Add competitor prices
    if len(competitor_df) > 0:
        dim_product = dim_product.merge(competitor_df[['Product_ID', 'Competitor_Price']], 
                                        on='Product_ID', how='left')
    else:
        dim_product['Competitor_Price'] = None
    
    # Create surrogate key
    dim_product['Product_Key'] = range(1, len(dim_product) + 1)
    
    # Select final columns
    dim_product = dim_product[[
        'Product_Key', 'Product_ID', 'Product_Name', 'SubCat_Name', 'Category_Name',
        'Unit_Price', 'Unit_Cost', 'Sentiment_Score', 'Competitor_Price'
    ]]
    
    print(f"   ✓ Dim_Product: {len(dim_product)} records")
    return dim_product

def build_dim_store(data):
    """Build store dimension table with targets."""
    print("\n📦 Building Dim_Store...")
    
    stores = data['stores'].copy()
    cities = data['cities'].copy()
    targets = data.get('targets', pd.DataFrame())
    
    # Join with cities
    dim_store = stores.merge(cities, on='City_ID', how='left')
    
    # Aggregate targets by store (latest or average)
    if len(targets) > 0:
        store_targets = targets.groupby('Store_ID').agg({
            'Target_Revenue': 'sum',
            'Manager_Name': 'first'
        }).reset_index()
        dim_store = dim_store.merge(store_targets, on='Store_ID', how='left')
    else:
        dim_store['Target_Revenue'] = 0
        dim_store['Manager_Name'] = 'Unknown'
    
    # Create surrogate key
    dim_store['Store_Key'] = range(1, len(dim_store) + 1)
    
    # Handle missing values
    dim_store['Target_Revenue'] = dim_store['Target_Revenue'].fillna(0)
    dim_store['Manager_Name'] = dim_store['Manager_Name'].fillna('Unknown')
    
    dim_store = dim_store[[
        'Store_Key', 'Store_ID', 'Store_Name', 'City_Name', 'Region', 
        'Target_Revenue', 'Manager_Name'
    ]]
    
    print(f"   ✓ Dim_Store: {len(dim_store)} records")
    return dim_store

def build_dim_customer(data):
    """Build customer dimension table."""
    print("\n📦 Building Dim_Customer...")
    
    customers = data['customers'].copy()
    cities = data['cities'].copy()
    
    dim_customer = customers.merge(cities, on='City_ID', how='left')
    
    # Create surrogate key
    dim_customer['Customer_Key'] = range(1, len(dim_customer) + 1)
    
    dim_customer = dim_customer[[
        'Customer_Key', 'Customer_ID', 'Full_Name', 'City_Name', 'Region'
    ]]
    
    print(f"   ✓ Dim_Customer: {len(dim_customer)} records")
    return dim_customer

def build_fact_sales(data, dim_date, dim_product, dim_store, dim_customer, avg_shipping, legacy_df=None):
    """Build the central fact table with calculated Net_Profit."""
    print("\n📦 Building Fact_Sales...")
    
    sales = data['sales'].copy()
    products = data['products'].copy()
    marketing = data.get('marketing', pd.DataFrame())
    stores = data['stores'].copy()
    cities = data['cities'].copy()
    
    # Get store regions for shipping cost lookup
    store_regions = stores.merge(cities, on='City_ID', how='left')[['Store_ID', 'Region']]
    
    # Join sales with products to get Unit_Cost
    fact = sales.merge(products[['Product_ID', 'Unit_Cost', 'SubCat_ID']], on='Product_ID', how='left')
    
    # Get category for marketing cost lookup
    subcats = data['subcategories']
    cats = data['categories']
    product_cats = products.merge(subcats, on='SubCat_ID', how='left').merge(cats, on='Category_ID', how='left')
    fact = fact.merge(product_cats[['Product_ID', 'Category_Name']], on='Product_ID', how='left')
    
    # Add store region for shipping cost
    fact = fact.merge(store_regions, on='Store_ID', how='left')
    fact['Region'] = fact['Region'].str.title()
    
    # Add shipping cost based on region
    if len(avg_shipping) > 0:
        fact = fact.merge(avg_shipping, on='Region', how='left')
        fact['Shipping_Cost'] = fact['Avg_Shipping_Cost'].fillna(500) * fact['Quantity']
    else:
        fact['Shipping_Cost'] = 500 * fact['Quantity']  # Default cost
    
    # Add marketing cost (allocated proportionally)
    if len(marketing) > 0:
        # Calculate monthly marketing cost per category
        marketing['Month'] = marketing['Date'].dt.to_period('M')
        monthly_marketing = marketing.groupby(['Month', 'Category'])['Marketing_Cost_DZD'].sum().reset_index()
        
        fact['Month'] = pd.to_datetime(fact['Date']).dt.to_period('M')
        fact = fact.merge(monthly_marketing, left_on=['Month', 'Category_Name'], 
                         right_on=['Month', 'Category'], how='left')
        
        # Simple allocation: divide marketing cost by number of transactions
        category_counts = fact.groupby(['Month', 'Category_Name']).size().reset_index(name='tx_count')
        fact = fact.merge(category_counts, on=['Month', 'Category_Name'], how='left')
        fact['Marketing_Cost'] = fact['Marketing_Cost_DZD'].fillna(0) / fact['tx_count'].replace(0, 1)
    else:
        fact['Marketing_Cost'] = 0
    
    # Calculate Product Cost
    fact['Product_Cost'] = fact['Unit_Cost'].astype(float) * fact['Quantity']
    
    # Calculate Net Profit
    fact['Net_Profit'] = (
        fact['Total_Revenue'].astype(float) 
        - fact['Product_Cost'] 
        - fact['Shipping_Cost'] 
        - fact['Marketing_Cost']
    )
    
    # Add dimension keys
    date_lookup = dim_date[['Date_Key', 'Full_Date']].copy()
    date_lookup['Full_Date'] = pd.to_datetime(date_lookup['Full_Date']).dt.date
    fact['Date_Only'] = pd.to_datetime(fact['Date']).dt.date
    fact = fact.merge(date_lookup, left_on='Date_Only', right_on='Full_Date', how='left')
    
    product_lookup = dim_product[['Product_Key', 'Product_ID']]
    fact = fact.merge(product_lookup, on='Product_ID', how='left')
    
    store_lookup = dim_store[['Store_Key', 'Store_ID']]
    fact = fact.merge(store_lookup, on='Store_ID', how='left')
    
    customer_lookup = dim_customer[['Customer_Key', 'Customer_ID']]
    fact = fact.merge(customer_lookup, on='Customer_ID', how='left')
    
    # Select final columns
    fact_sales = fact[[
        'Trans_ID', 'Date_Key', 'Store_Key', 'Product_Key', 'Customer_Key',
        'Quantity', 'Total_Revenue', 'Net_Profit', 'Shipping_Cost', 'Marketing_Cost'
    ]].copy()
    
    # Handle missing keys
    fact_sales['Date_Key'] = fact_sales['Date_Key'].fillna(1).astype(int)
    fact_sales['Store_Key'] = fact_sales['Store_Key'].fillna(1).astype(int)
    fact_sales['Product_Key'] = fact_sales['Product_Key'].fillna(1).astype(int)
    fact_sales['Customer_Key'] = fact_sales['Customer_Key'].fillna(1).astype(int)
    
    print(f"   ✓ Fact_Sales: {len(fact_sales)} records")
    return fact_sales

# ============================================================================
# LOAD TO DATA WAREHOUSE
# ============================================================================

def load_to_warehouse(fact_sales, dim_date, dim_product, dim_store, dim_customer):
    """Load all tables to SQLite Data Warehouse."""
    print(f"\n💾 Loading to Data Warehouse ({DW_DATABASE})...")
    
    conn = sqlite3.connect(DW_DATABASE)
    
    # Load dimension tables
    dim_date.to_sql('Dim_Date', conn, if_exists='replace', index=False)
    print(f"   ✓ Dim_Date loaded")
    
    dim_product.to_sql('Dim_Product', conn, if_exists='replace', index=False)
    print(f"   ✓ Dim_Product loaded")
    
    dim_store.to_sql('Dim_Store', conn, if_exists='replace', index=False)
    print(f"   ✓ Dim_Store loaded")
    
    dim_customer.to_sql('Dim_Customer', conn, if_exists='replace', index=False)
    print(f"   ✓ Dim_Customer loaded")
    
    # Load fact table
    fact_sales.to_sql('Fact_Sales', conn, if_exists='replace', index=False)
    print(f"   ✓ Fact_Sales loaded")
    
    conn.close()
    print(f"\n✅ Data Warehouse created successfully: {DW_DATABASE}")

# ============================================================================
# MAIN ETL PIPELINE
# ============================================================================

def run_etl():
    """Run the complete ETL pipeline."""
    print("=" * 60)
    print("🚀 TechStore ETL Pipeline")
    print("=" * 60)
    
    # ========== EXTRACTION ==========
    mysql_data = extract_from_mysql()
    excel_data = extract_from_excel()
    competitor_prices = extract_competitor_prices()
    legacy_invoices = extract_legacy_invoices()
    
    # Combine all data
    data = {**mysql_data, **excel_data}
    
    # ========== TRANSFORMATION ==========
    data = clean_and_standardize(data)
    data = convert_currency(data)
    sentiment_scores = analyze_sentiment(data)
    avg_shipping = calculate_shipping_cost_by_region(data)
    
    # ========== BUILD STAR SCHEMA ==========
    dim_date = build_dim_date(data['sales'], legacy_invoices)
    dim_product = build_dim_product(data, sentiment_scores, competitor_prices)
    dim_store = build_dim_store(data)
    dim_customer = build_dim_customer(data)
    fact_sales = build_fact_sales(data, dim_date, dim_product, dim_store, dim_customer, avg_shipping, legacy_invoices)
    
    # ========== LOAD ==========
    load_to_warehouse(fact_sales, dim_date, dim_product, dim_store, dim_customer)
    
    print("\n" + "=" * 60)
    print("🎉 ETL Pipeline completed successfully!")
    print("=" * 60)
    
    return fact_sales, dim_date, dim_product, dim_store, dim_customer

if __name__ == "__main__":
    run_etl()
