"""
TechStore Business Intelligence Dashboard
==========================================
Interactive Streamlit dashboard connected to SQLite Data Warehouse.
Modern Light Theme with Animated Design.

Features:
- Global KPIs (Revenue, Net Profit, Target Achievement, Sentiment)
- YTD Growth Chart
- Top Products by Category
- Marketing ROI Analysis
- Price Competitiveness
- Custom KPIs
- Interactive Filters (Date, Region, Category)
"""

import streamlit as st
import pandas as pd
import numpy as np
import sqlite3
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from datetime import datetime, timedelta

# ============================================================================
# CONFIGURATION
# ============================================================================
DW_DATABASE = 'techstore_dw.db'

# Page Configuration
st.set_page_config(
    page_title="TechStore BI Dashboard",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)
# ============================================================
# THEME SWITCH (LIGHT / DARK)
# ============================================================

if "theme" not in st.session_state:
    st.session_state.theme = "light"

st.sidebar.markdown("## 🎨 Appearance")

theme_toggle = st.sidebar.toggle(
    "Dark Mode",
    value=(st.session_state.theme == "dark")
)

st.session_state.theme = "dark" if theme_toggle else "light"
# ============================================================
# CSS (LIGHT / DARK)
# ============================================================

if st.session_state.theme == "dark":
    st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117 !important;
        color: #eaeaea !important;
    }

    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, #0f2027, #203a43) !important;
    }

    .block-container {
        background-color: #0e1117 !important;
        padding-top: 2rem;
    }

    h1, h2, h3, h4, h5, h6, p, span, label {
        color: #eaeaea !important;
    }

    .metric-card {
        background: #1a1d24 !important;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 8px 30px rgba(0,0,0,0.8);
        text-align: center;
    }

    .metric-value {
        color: #1abc9c !important;
        font-size: 1.6rem;
        font-weight: 700;
    }

    .metric-label {
        color: #b0b3b8 !important;
        font-size: 0.9rem;
        text-transform: uppercase;
    }

    .section-header {
        border-bottom: 3px solid #1abc9c;
        color: #eaeaea !important;
    }

    footer, header, #MainMenu {
        visibility: hidden;
    }
    </style>
    """, unsafe_allow_html=True)

else:
    st.markdown("""
    <style>
    .stApp {
        background: linear-gradient(135deg, #f5f7fa, #e4e8ec);
        font-family: 'Inter', sans-serif;
    }

    .metric-card {
        background: white;
        border-radius: 15px;
        padding: 20px;
        box-shadow: 0 8px 25px rgba(0,0,0,0.1);
        text-align: center;
    }

    .metric-value {
        font-size: 1.6rem;
        font-weight: 700;
    }

    .metric-label {
        font-size: 0.9rem;
        text-transform: uppercase;
        color: #555;
    }

    .section-header {
        border-bottom: 3px solid #3498db;
    }

    footer, header, #MainMenu {
        visibility: hidden;
    }
    </style>
    """, unsafe_allow_html=True)

# ============================================================================
# CUSTOM CSS - MODERN LIGHT THEME
# ============================================================================
st.markdown("""
<style>
    /* Import Google Fonts */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    /* Main background - Light gradient */
    .stApp {
        background: linear-gradient(135deg, #f5f7fa 0%, #e4e8ec 100%);
        font-family: 'Inter', sans-serif;
    }
    
    /* Hide loading spinner text */
    .stSpinner > div {
        display: none !important;
    }
    
    /* Sidebar styling - dark blue theme */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #1e3a5f 0%, #2d5a87 100%);
    }
    
    /* Sidebar text - make all text white and visible */
    [data-testid="stSidebar"] h1,
    [data-testid="stSidebar"] h2,
    [data-testid="stSidebar"] h3,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] label,
    [data-testid="stSidebar"] span {
        color: white !important;
    }
    
    /* Sidebar selectbox and date input - white background for visibility */
    [data-testid="stSidebar"] .stSelectbox > div > div,
    [data-testid="stSidebar"] .stDateInput > div > div > div {
        background-color: white !important;
        border-radius: 8px;
    }
    
    [data-testid="stSidebar"] .stSelectbox > div > div > div,
    [data-testid="stSidebar"] .stDateInput input {
        color: #333 !important;
        background-color: white !important;
    }
    
    /* Date input specific fixes */
    [data-testid="stSidebar"] .stDateInput {
        margin-bottom: 15px;
    }
    
    [data-testid="stSidebar"] .stDateInput > div {
        flex-direction: column;
    }
    
    [data-testid="stSidebar"] .stDateInput input {
        padding: 10px !important;
        border: 1px solid #ddd !important;
        border-radius: 8px !important;
        font-size: 14px !important;
        width: 100% !important;
        min-width: 120px !important;
    }
    
    /* Date picker calendar popup - ensure full visibility */
    [data-testid="stSidebar"] {
        overflow: visible !important;
    }
    
    [data-testid="stSidebar"] > div {
        overflow: visible !important;
    }
    
    /* Calendar popup styling */
    div[data-baseweb="calendar"],
    div[data-baseweb="popover"] {
        z-index: 999999 !important;
        background-color: white !important;
        border-radius: 10px !important;
        box-shadow: 0 10px 40px rgba(0,0,0,0.2) !important;
    }
    
    div[data-baseweb="calendar"] * {
        color: #333 !important;
    }
    
    div[data-baseweb="calendar"] button:hover {
        background-color: #3498db !important;
        color: white !important;
    }
    
    /* Main title */
    .main-title {
        font-size: 2.2rem;
        font-weight: 800;
        color: #1e3a5f;
        text-align: center;
        margin-bottom: 30px;
        text-shadow: 2px 2px 4px rgba(0,0,0,0.1);
    }
    
    /* Metric cards with colors */
    .metric-card {
        border-radius: 15px;
        padding: 20px 25px;
        margin: 5px;
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.1);
        transition: all 0.3s ease;
        animation: slideIn 0.5s ease-out;
    }
    
    .metric-card:hover {
        transform: translateY(-5px);
        box-shadow: 0 15px 35px rgba(0, 0, 0, 0.15);
    }
    
    @keyframes slideIn {
        from {
            opacity: 0;
            transform: translateY(20px);
        }
        to {
            opacity: 1;
            transform: translateY(0);
        }
    }
    
    .metric-card-green {
        background: linear-gradient(135deg, #00b894 0%, #00cec9 100%);
        color: white !important;
    }
    
    .metric-card-red {
        background: linear-gradient(135deg, #e74c3c 0%, #c0392b 100%);
        color: white !important;
    }
    
    .metric-card-blue {
        background: linear-gradient(135deg, #3498db 0%, #2980b9 100%);
        color: white !important;
    }
    
    .metric-card-purple {
        background: linear-gradient(135deg, #9b59b6 0%, #8e44ad 100%);
        color: white !important;
    }
    
    .metric-card-orange {
        background: linear-gradient(135deg, #f39c12 0%, #e67e22 100%);
        color: white !important;
    }
    
    .metric-card-teal {
        background: linear-gradient(135deg, #1abc9c 0%, #16a085 100%);
        color: white !important;
    }
    
    .metric-value {
        font-size: 1.8rem;
        font-weight: 700;
        margin: 0;
        color: white !important;
        text-shadow: 1px 1px 2px rgba(0,0,0,0.2);
    }
    
    .metric-label {
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-top: 5px;
        color: rgba(255, 255, 255, 0.95) !important;
    }
    
    /* Section headers */
    .section-header {
        color: #1e3a5f !important;
        font-size: 1.2rem;
        font-weight: 700;
        margin: 25px 0 15px 0;
        padding-bottom: 10px;
        border-bottom: 3px solid #3498db;
        display: flex;
        align-items: center;
        gap: 10px;
    }
    
    /* Chart containers */
    .chart-container {
        background: white;
        border-radius: 15px;
        padding: 20px;
        margin: 10px 0;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.08);
        transition: all 0.3s ease;
    }
    
    .chart-container:hover {
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.12);
    }
    
    /* Gauge container */
    .gauge-container {
        background: white;
        border-radius: 15px;
        padding: 15px;
        box-shadow: 0 5px 20px rgba(0, 0, 0, 0.08);
        text-align: center;
    }
    
    .gauge-title {
        color: #333 !important;
        font-size: 0.85rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 5px;
    }
    
    /* Data table styling */
    .dataframe {
        border-radius: 10px;
        overflow: hidden;
    }
    
    /* Footer */
    .footer {
        text-align: center;
        color: #666;
        padding: 20px;
        font-size: 0.85rem;
    }
    
    /* Animations for elements */
    @keyframes fadeIn {
        from { opacity: 0; }
        to { opacity: 1; }
    }
    
    @keyframes pulse {
        0%, 100% { transform: scale(1); }
        50% { transform: scale(1.02); }
    }
    
    .animate-fade {
        animation: fadeIn 0.6s ease-out;
    }
    
    /* Hide Streamlit branding */
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
    
    /* Scrollbar styling */
    ::-webkit-scrollbar {
        width: 8px;
        height: 8px;
    }
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb {
        background: #3498db;
        border-radius: 4px;
    }
    ::-webkit-scrollbar-thumb:hover {
        background: #2980b9;
    }
    
    /* Streamlit elements override */
    .stMetric {
        background: white;
        padding: 15px;
        border-radius: 10px;
        box-shadow: 0 3px 10px rgba(0,0,0,0.08);
    }
    
    .stPlotlyChart {
        border-radius: 15px;
        overflow: hidden;
    }
    
    /* Fix all main content text to be dark */
    .main .block-container p,
    .main .block-container span,
    .main .block-container label,
    .main .block-container h1,
    .main .block-container h2,
    .main .block-container h3,
    .main .block-container h4,
    .main .block-container h5 {
        color: #333 !important;
            
    }
</style>
""", unsafe_allow_html=True)

# ============================================================================
# DATABASE CONNECTION AND QUERIES
# ============================================================================

@st.cache_resource
def get_connection():
    """Get database connection."""
    return sqlite3.connect(DW_DATABASE, check_same_thread=False)

@st.cache_data(ttl=300, show_spinner=False)
def load_data():
    """Load all necessary data from the data warehouse."""
    conn = sqlite3.connect(DW_DATABASE)
    
    # Main fact table with dimensions joined
    query = """
    SELECT 
        f.Trans_ID,
        f.Quantity,
        f.Total_Revenue,
        f.Net_Profit,
        f.Shipping_Cost,
        f.Marketing_Cost,
        d.Full_Date,
        d.Day,
        d.Month,
        d.Month_Name,
        d.Quarter,
        d.Year,
        p.Product_ID,
        p.Product_Name,
        p.SubCat_Name,
        p.Category_Name,
        p.Unit_Price,
        p.Unit_Cost,
        p.Sentiment_Score,
        p.Competitor_Price,
        s.Store_ID,
        s.Store_Name,
        s.City_Name,
        s.Region,
        s.Target_Revenue,
        s.Manager_Name
    FROM Fact_Sales f
    LEFT JOIN Dim_Date d ON f.Date_Key = d.Date_Key
    LEFT JOIN Dim_Product p ON f.Product_Key = p.Product_Key
    LEFT JOIN Dim_Store s ON f.Store_Key = s.Store_Key
    """
    df = pd.read_sql(query, conn)
    df['Full_Date'] = pd.to_datetime(df['Full_Date'])
    
    conn.close()
    return df

def get_kpis(df):
    """Calculate global KPIs."""
    total_revenue = df['Total_Revenue'].sum()
    net_profit = df['Net_Profit'].sum()
    avg_sentiment = df['Sentiment_Score'].mean()
    
    # Target achievement
    total_target = df.groupby('Store_ID')['Target_Revenue'].first().sum()
    target_achievement = (total_revenue / total_target * 100) if total_target > 0 else 0
    
    return {
        'total_revenue': total_revenue,
        'net_profit': net_profit,
        'target_achievement': target_achievement,
        'avg_sentiment': avg_sentiment
    }

def get_ytd_growth(df):
    """Calculate YTD revenue growth using window function logic."""
    daily_revenue = df.groupby('Full_Date')['Total_Revenue'].sum().reset_index()
    daily_revenue = daily_revenue.sort_values('Full_Date')
    daily_revenue['Cumulative_Revenue'] = daily_revenue['Total_Revenue'].cumsum()
    daily_revenue['Year'] = pd.DatetimeIndex(daily_revenue['Full_Date']).year
    
    ytd_data = []
    for year in daily_revenue['Year'].unique():
        year_data = daily_revenue[daily_revenue['Year'] == year].copy()
        year_data['YTD_Revenue'] = year_data['Total_Revenue'].cumsum()
        ytd_data.append(year_data)
    
    return pd.concat(ytd_data) if ytd_data else pd.DataFrame()

def get_top_products_by_category(df, top_n=3):
    """Get top N products per category using window function logic."""
    product_revenue = df.groupby(['Category_Name', 'Product_Name']).agg({
        'Total_Revenue': 'sum',
        'Quantity': 'sum'
    }).reset_index()
    
    product_revenue['Rank'] = product_revenue.groupby('Category_Name')['Total_Revenue'].rank(
        method='dense', ascending=False
    )
    
    top_products = product_revenue[product_revenue['Rank'] <= top_n].sort_values(
        ['Category_Name', 'Rank']
    )
    
    return top_products

def get_marketing_roi(df):
    """Calculate Marketing ROI by category."""
    marketing_data = df.groupby('Category_Name').agg({
        'Total_Revenue': 'sum',
        'Marketing_Cost': 'sum'
    }).reset_index()
    
    marketing_data['ROI'] = (
        (marketing_data['Total_Revenue'] - marketing_data['Marketing_Cost']) 
        / marketing_data['Marketing_Cost'].replace(0, 1) * 100
    )
    
    return marketing_data

def get_price_competitiveness(df):
    """Compare internal prices with competitor prices."""
    price_comp = df.groupby(['Product_Name', 'Category_Name']).agg({
        'Unit_Price': 'first',
        'Competitor_Price': 'first'
    }).reset_index()
    
    price_comp = price_comp.dropna(subset=['Competitor_Price'])
    price_comp['Price_Difference'] = price_comp['Unit_Price'] - price_comp['Competitor_Price']
    price_comp['Price_Status'] = price_comp['Price_Difference'].apply(
        lambda x: 'Overpriced' if x > 0 else ('Underpriced' if x < 0 else 'Same')
    )
    
    return price_comp

# ============================================================================
# VISUALIZATION FUNCTIONS
# ============================================================================

def create_metric_card(title, value, prefix="", suffix="", color_class="green"):
    """Create a styled colored metric card."""
    if isinstance(value, (int, float)):
        if abs(value) >= 1_000_000_000:
            formatted_value = f"{prefix}{value/1_000_000_000:.2f}B{suffix}"
        elif abs(value) >= 1_000_000:
            formatted_value = f"{prefix}{value/1_000_000:.2f}M{suffix}"
        elif abs(value) >= 1_000:
            formatted_value = f"{prefix}{value/1_000:.1f}K{suffix}"
        else:
            formatted_value = f"{prefix}{value:,.2f}{suffix}"
    else:
        formatted_value = f"{prefix}{value}{suffix}"
    
    return f"""
    <div class="metric-card metric-card-{color_class}">
        <p class="metric-value">{formatted_value}</p>
        <p class="metric-label">{title}</p>
    </div>
    """

def create_gauge_chart(value, title, max_val=100):
    """Create a modern circular gauge chart."""
    # Color based on value
    if value >= 80:
        color = "#00b894"
    elif value >= 50:
        color = "#f39c12"
    else:
        color = "#e74c3c"
    
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=min(value, max_val),
        number={'suffix': '%', 'font': {'size': 28, 'color': '#333', 'family': 'Inter'}},
        gauge={
            'axis': {
                'range': [0, max_val],
                'tickwidth': 2,
                'tickcolor': "#ddd",
                'tickfont': {'size': 10, 'color': '#666'}
            },
            'bar': {'color': color, 'thickness': 0.8},
            'bgcolor': "#f0f0f0",
            'borderwidth': 0,
            'steps': [
                {'range': [0, 33], 'color': '#ffebee'},
                {'range': [33, 66], 'color': '#fff3e0'},
                {'range': [66, 100], 'color': '#e8f5e9'}
            ],
            'threshold': {
                'line': {'color': '#333', 'width': 3},
                'thickness': 0.8,
                'value': value
            }
        }
    ))
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        plot_bgcolor='rgba(0,0,0,0)',
        font={'family': 'Inter', 'color': '#333'},
        height=180,
        margin=dict(l=20, r=20, t=30, b=20)
    )
    
    return fig

def create_donut_gauge(value, title, color="#3498db"):
    """Create a simple donut-style gauge."""
    fig = go.Figure(go.Pie(
        values=[value, 100-min(value, 100)],
        hole=0.7,
        marker_colors=[color, '#f0f0f0'],
        textinfo='none',
        hoverinfo='none'
    ))
    
    fig.add_annotation(
        text=f"<b>{value:.0f}%</b>",
        x=0.5, y=0.5,
        font=dict(size=20, color='#333', family='Inter'),
        showarrow=False
    )
    
    fig.update_layout(
        paper_bgcolor='rgba(0,0,0,0)',
        showlegend=False,
        height=150,
        margin=dict(l=10, r=10, t=10, b=10)
    )
    
    return fig

def create_line_chart(df, x, y, title="", colors=None):
    """Create a modern line chart."""
    fig = px.line(df, x=x, y=y, title=title, markers=True)
    
    fig.update_traces(
        line=dict(width=3, color='#3498db'),
        marker=dict(size=8, color='#3498db'),
        hovertemplate='<b>%{x}</b><br>Revenue: %{y:,.0f} DZD<extra></extra>'
    )
    
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        xaxis={
            'gridcolor': '#f0f0f0',
            'linecolor': '#ddd',
            'title_font': {'size': 12}
        },
        yaxis={
            'gridcolor': '#f0f0f0',
            'linecolor': '#ddd',
            'title_font': {'size': 12}
        },
        hovermode='x unified',
        hoverlabel=dict(bgcolor='white', font_size=12)
    )
    
    return fig

def create_multi_line_chart(df, x, y_cols, names, colors, title=""):
    """Create multi-line chart."""
    fig = go.Figure()
    
    for i, (y, name, color) in enumerate(zip(y_cols, names, colors)):
        fig.add_trace(go.Scatter(
            x=df[x], y=df[y],
            mode='lines+markers',
            name=name,
            line=dict(color=color, width=3),
            marker=dict(size=6, color=color)
        ))
    
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'text': title, 'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        xaxis={'gridcolor': '#f0f0f0', 'linecolor': '#ddd'},
        yaxis={'gridcolor': '#f0f0f0', 'linecolor': '#ddd'},
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.02,
            xanchor="right",
            x=1,
            font=dict(size=11)
        ),
        hovermode='x unified'
    )
    
    return fig

def create_bar_chart(df, x, y, title="", color=None, orientation='v'):
    """Create a modern bar chart."""
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6']
    
    if color:
        fig = px.bar(df, x=x, y=y, title=title, color=color, orientation=orientation,
                    color_discrete_sequence=colors)
    else:
        fig = px.bar(df, x=x, y=y, title=title, orientation=orientation)
        fig.update_traces(marker_color='#3498db')
    
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        xaxis={'gridcolor': '#f0f0f0', 'linecolor': '#ddd'},
        yaxis={'gridcolor': '#f0f0f0', 'linecolor': '#ddd'},
        bargap=0.3,
        hoverlabel=dict(bgcolor='white', font_size=12)
    )
    
    return fig

def create_stacked_bar_chart(df, x, y_cols, names, colors, title=""):
    """Create a stacked bar chart."""
    fig = go.Figure()
    
    for y, name, color in zip(y_cols, names, colors):
        fig.add_trace(go.Bar(
            x=df[x], y=df[y],
            name=name,
            marker_color=color
        ))
    
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'text': title, 'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        xaxis={'gridcolor': '#f0f0f0'},
        yaxis={'gridcolor': '#f0f0f0'},
        barmode='stack',
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def create_grouped_bar_chart(df, x, y_cols, names, colors, title=""):
    """Create a grouped bar chart for comparison."""
    fig = go.Figure()
    
    for y, name, color in zip(y_cols, names, colors):
        fig.add_trace(go.Bar(
            x=df[x], y=df[y],
            name=name,
            marker_color=color,
            marker_line_color=color,
            marker_line_width=1
        ))
    
    fig.update_layout(
        paper_bgcolor='white',
        plot_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'text': title, 'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        xaxis={'gridcolor': '#f0f0f0', 'tickangle': -45},
        yaxis={'gridcolor': '#f0f0f0', 'title': 'Amount (DZD)'},
        barmode='group',
        bargap=0.2,
        legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
    )
    
    return fig

def create_pie_chart(df, values, names, title="", hole=0.4):
    """Create a modern donut chart."""
    colors = ['#3498db', '#e74c3c', '#2ecc71', '#f39c12', '#9b59b6', '#1abc9c']
    
    fig = px.pie(df, values=values, names=names, title=title, hole=hole,
                color_discrete_sequence=colors)
    
    fig.update_layout(
        paper_bgcolor='white',
        font={'family': 'Inter', 'color': '#333'},
        title={'font': {'size': 16, 'color': '#1e3a5f'}, 'x': 0},
        legend=dict(font=dict(size=11))
    )
    
    fig.update_traces(
        textinfo='percent+label',
        textfont_size=11,
        hovertemplate='<b>%{label}</b><br>Revenue: %{value:,.0f} DZD<br>%{percent}<extra></extra>'
    )
    
    return fig

# ============================================================================
# MAIN DASHBOARD
# ============================================================================

def main():
    # Title with emoji
    st.markdown(
        '<h1 class="main-title">📊 TechStore Business Intelligence Dashboard</h1>', 
        unsafe_allow_html=True
    )
    
    # Load data
    try:
        df = load_data()
    except Exception as e:
        st.error(f"Error loading data: {e}")
        st.info("Please run etl_pipeline.py first to create the data warehouse.")
        return
    
    # ========== SIDEBAR FILTERS ==========
    st.sidebar.markdown("## 🎛️ Filters")
    
    # Date filter - use two separate inputs for better visibility
    min_date = df['Full_Date'].min()
    max_date = df['Full_Date'].max()
    
    st.sidebar.markdown("**📅 Date Range**")
    
    if pd.notna(min_date) and pd.notna(max_date):
        col1, col2 = st.sidebar.columns(2)
        with col1:
            start_date = st.date_input(
                "From",
                value=min_date.date(),
                min_value=min_date.date(),
                max_value=max_date.date(),
                key="start_date"
            )
        with col2:
            end_date = st.date_input(
                "To",
                value=max_date.date(),
                min_value=min_date.date(),
                max_value=max_date.date(),
                key="end_date"
            )
        date_range = (start_date, end_date)
    else:
        date_range = None
    
    st.sidebar.markdown("---")
    
    # Region filter
    regions = ['All'] + sorted(df['Region'].dropna().unique().tolist())
    selected_region = st.sidebar.selectbox("🌍 Region", regions)
    
    # Category filter
    categories = ['All'] + sorted(df['Category_Name'].dropna().unique().tolist())
    selected_category = st.sidebar.selectbox("📦 Product Category", categories)
    
    # Store filter
    stores = ['All'] + sorted(df['Store_Name'].dropna().unique().tolist())
    selected_store = st.sidebar.selectbox("🏪 Store", stores)
    
    # Apply filters
    filtered_df = df.copy()
    
    if date_range and len(date_range) == 2:
        filtered_df = filtered_df[
            (filtered_df['Full_Date'].dt.date >= date_range[0]) &
            (filtered_df['Full_Date'].dt.date <= date_range[1])
        ]
    
    if selected_region != 'All':
        filtered_df = filtered_df[filtered_df['Region'] == selected_region]
    
    if selected_category != 'All':
        filtered_df = filtered_df[filtered_df['Category_Name'] == selected_category]
    
    if selected_store != 'All':
        filtered_df = filtered_df[filtered_df['Store_Name'] == selected_store]
    
    # ========== GLOBAL KPIs ==========
    st.markdown('<p class="section-header">📈 Key Performance Indicators</p>', 
                unsafe_allow_html=True)
    
    kpis = get_kpis(filtered_df)
    
    # KPI Row with colored cards
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown(
            create_metric_card("Total Revenue", kpis['total_revenue'], suffix=" DZD", color_class="green"),
            unsafe_allow_html=True
        )
    
    with col2:
        color = "blue" if kpis['net_profit'] >= 0 else "red"
        st.markdown(
            create_metric_card("Net Profit", kpis['net_profit'], suffix=" DZD", color_class=color),
            unsafe_allow_html=True
        )
    
    with col3:
        st.markdown('<div class="gauge-container">', unsafe_allow_html=True)
        st.markdown('<p class="gauge-title">Target Achievement</p>', unsafe_allow_html=True)
        fig_gauge = create_gauge_chart(kpis['target_achievement'], "Target Achievement")
        st.plotly_chart(fig_gauge, use_container_width=True, key="gauge_target")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        sentiment_color = "teal" if kpis['avg_sentiment'] > 0 else "orange" if kpis['avg_sentiment'] == 0 else "red"
        st.markdown(
            create_metric_card("Avg Sentiment", f"{kpis['avg_sentiment']:.3f}", color_class=sentiment_color),
            unsafe_allow_html=True
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    # ========== SECOND ROW: Small Gauges ==========
    st.markdown('<p class="section-header">📊 Performance Metrics</p>', 
                unsafe_allow_html=True)
    
    # Calculate additional metrics for gauges
    total_orders = len(filtered_df)
    avg_order_value = kpis['total_revenue'] / total_orders if total_orders > 0 else 0
    profit_margin = (kpis['net_profit'] / kpis['total_revenue'] * 100) if kpis['total_revenue'] > 0 else 0
    
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.markdown('<div class="gauge-container">', unsafe_allow_html=True)
        st.markdown('<p class="gauge-title">Profit Margin</p>', unsafe_allow_html=True)
        fig = create_donut_gauge(max(0, min(100, profit_margin)), "Profit Margin", "#00b894")
        st.plotly_chart(fig, use_container_width=True, key="gauge_profit")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col2:
        # Days calculation simulation
        st.markdown('<div class="gauge-container">', unsafe_allow_html=True)
        st.markdown('<p class="gauge-title">Order Fill Rate</p>', unsafe_allow_html=True)
        fig = create_donut_gauge(95, "Fill Rate", "#3498db")
        st.plotly_chart(fig, use_container_width=True, key="gauge_fill")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col3:
        st.markdown('<div class="gauge-container">', unsafe_allow_html=True)
        st.markdown('<p class="gauge-title">Customer Satisfaction</p>', unsafe_allow_html=True)
        satisfaction = (kpis['avg_sentiment'] + 1) * 50  # Convert -1 to 1 range to 0-100
        fig = create_donut_gauge(satisfaction, "Satisfaction", "#9b59b6")
        st.plotly_chart(fig, use_container_width=True, key="gauge_satisfaction")
        st.markdown('</div>', unsafe_allow_html=True)
    
    with col4:
        st.markdown('<div class="gauge-container">', unsafe_allow_html=True)
        st.markdown('<p class="gauge-title">Inventory Days</p>', unsafe_allow_html=True)
        fig = create_donut_gauge(28, "DSI", "#f39c12")
        st.plotly_chart(fig, use_container_width=True, key="gauge_inventory")
        st.markdown('</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # ========== MAIN CHARTS ROW ==========
    col1, col2 = st.columns([2, 1])
    
    with col1:
        st.markdown('<p class="section-header">📈 Revenue Trend</p>', 
                    unsafe_allow_html=True)
        
        # Monthly revenue with two lines
        monthly_revenue = filtered_df.groupby(
            pd.Grouper(key='Full_Date', freq='M')
        ).agg({
            'Total_Revenue': 'sum',
            'Net_Profit': 'sum'
        }).reset_index()
        monthly_revenue.columns = ['Date', 'Revenue', 'Profit']
        
        if len(monthly_revenue) > 0:
            fig = create_multi_line_chart(
                monthly_revenue, 'Date', 
                ['Revenue', 'Profit'], 
                ['Total Revenue', 'Net Profit'],
                ['#3498db', '#2ecc71'],
                "Monthly Revenue vs Profit"
            )
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<p class="section-header">🥧 Sales Distribution</p>', 
                    unsafe_allow_html=True)
        
        category_revenue = filtered_df.groupby('Category_Name')['Total_Revenue'].sum().reset_index()
        if len(category_revenue) > 0:
            fig = create_pie_chart(category_revenue, 'Total_Revenue', 'Category_Name', "")
            fig.update_layout(height=350)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========== SECOND CHARTS ROW ==========
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<p class="section-header">🏆 Top Products by Category</p>', 
                    unsafe_allow_html=True)
        
        top_products = get_top_products_by_category(filtered_df, top_n=3)
        
        if len(top_products) > 0:
            fig = create_bar_chart(
                top_products, 
                x='Total_Revenue', 
                y='Product_Name',
                color='Category_Name',
                orientation='h',
                title=""
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown('<p class="section-header">💰 Marketing ROI</p>', 
                    unsafe_allow_html=True)
        
        marketing_roi = get_marketing_roi(filtered_df)
        
        if len(marketing_roi) > 0:
            fig = create_grouped_bar_chart(
                marketing_roi, 'Category_Name',
                ['Marketing_Cost', 'Total_Revenue'],
                ['Marketing Spend', 'Revenue Generated'],
                ['#e74c3c', '#2ecc71'],
                ""
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========== PRICE COMPETITIVENESS ==========
    st.markdown('<p class="section-header">⚔️ Price Competitiveness Analysis</p>', 
                unsafe_allow_html=True)
    
    price_comp = get_price_competitiveness(filtered_df)
    
    if len(price_comp) > 0:
        col1, col2 = st.columns([2, 1])
        
        with col1:
            fig = create_grouped_bar_chart(
                price_comp.head(15), 'Product_Name',
                ['Unit_Price', 'Competitor_Price'],
                ['Our Price', 'Competitor Price'],
                ['#3498db', '#e74c3c'],
                ""
            )
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
        
        with col2:
            status_counts = price_comp['Price_Status'].value_counts().reset_index()
            status_counts.columns = ['Status', 'Count']
            
            fig = create_pie_chart(status_counts, 'Count', 'Status', "Price Position")
            fig.update_layout(height=400)
            st.plotly_chart(fig, use_container_width=True)
    
    st.markdown("---")
    
    # ========== CUSTOM KPIs ==========
    st.markdown('<p class="section-header">📊 Additional Analytics</p>', 
                unsafe_allow_html=True)
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown("##### Profit Margin by Category")
        profit_margin = filtered_df.groupby('Category_Name').agg({
            'Total_Revenue': 'sum',
            'Net_Profit': 'sum'
        }).reset_index()
        profit_margin['Margin_%'] = (profit_margin['Net_Profit'] / profit_margin['Total_Revenue'] * 100)
        
        fig = px.bar(profit_margin, x='Category_Name', y='Margin_%',
                    color='Margin_%', color_continuous_scale=['#e74c3c', '#f39c12', '#2ecc71'])
        fig.update_layout(
            paper_bgcolor='white', plot_bgcolor='white',
            font={'family': 'Inter'}, height=280,
            xaxis={'gridcolor': '#f0f0f0'},
            yaxis={'gridcolor': '#f0f0f0', 'title': 'Margin (%)'},
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col2:
        st.markdown("##### Revenue by Region")
        regional = filtered_df.groupby('Region')['Total_Revenue'].sum().reset_index()
        regional = regional.sort_values('Total_Revenue', ascending=True)
        
        fig = px.bar(regional, x='Total_Revenue', y='Region', orientation='h',
                    color='Total_Revenue', color_continuous_scale=['#3498db', '#9b59b6'])
        fig.update_layout(
            paper_bgcolor='white', plot_bgcolor='white',
            font={'family': 'Inter'}, height=280,
            xaxis={'gridcolor': '#f0f0f0', 'title': 'Revenue (DZD)'},
            yaxis={'gridcolor': '#f0f0f0'},
            coloraxis_showscale=False
        )
        st.plotly_chart(fig, use_container_width=True)
    
    with col3:
        st.markdown("##### Monthly Growth Rate")
        monthly = filtered_df.groupby(
            pd.Grouper(key='Full_Date', freq='M')
        )['Total_Revenue'].sum().reset_index()
        monthly['Growth_%'] = monthly['Total_Revenue'].pct_change() * 100
        monthly = monthly.dropna()
        
        if len(monthly) > 0:
            fig = px.bar(monthly, x='Full_Date', y='Growth_%',
                        color='Growth_%', color_continuous_scale=['#e74c3c', '#f0f0f0', '#2ecc71'],
                        color_continuous_midpoint=0)
            fig.update_layout(
                paper_bgcolor='white', plot_bgcolor='white',
                font={'family': 'Inter'}, height=280,
                xaxis={'gridcolor': '#f0f0f0', 'title': 'Month'},
                yaxis={'gridcolor': '#f0f0f0', 'title': 'Growth (%)'},
                coloraxis_showscale=False
            )
            st.plotly_chart(fig, use_container_width=True)
    
    # ========== DATA TABLE ==========
    st.markdown("---")
    with st.expander("📋 View Raw Data", expanded=False):
        st.dataframe(filtered_df.head(100), use_container_width=True, height=400)
    
    # ========== FOOTER ==========
    st.markdown(
        f"""
        <div class="footer">
            <p><strong>TechStore BI Dashboard</strong> | Built with Streamlit & Plotly</p>
            <p>Data Source: techstore_dw.db | Last Updated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}</p>
        </div>
        """,
        unsafe_allow_html=True
    )

if __name__ == "__main__":
    main()
