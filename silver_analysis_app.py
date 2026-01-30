import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import geopandas as gpd
import matplotlib.pyplot as plt
from datetime import datetime
import numpy as np

# Page configuration
st.set_page_config(
    page_title="Silver Price Calculator & Sales Analysis",
    page_icon="💎",
    layout="wide"
)

# Load datasets
@st.cache_data
def load_data():
    historical_data = pd.read_csv('CIA-1/historical_silver_price.csv')
    state_data = pd.read_csv('CIA-1/state_wise_silver_purchased_kg.csv')
    return historical_data, state_data

# Generate January silver purchase data by state
@st.cache_data
def generate_january_silver_data():
    # January silver purchases by state (in kg)
    january_data = {
        'State': ['Maharashtra', 'Karnataka', 'Andhra Pradesh', 'Rajasthan', 'Tamil Nadu', 
                  'Uttar Pradesh', 'Gujarat', 'West Bengal', 'Odisha', 'Madhya Pradesh'],
        'Silver_Purchased_kg': [2200, 1400, 1500, 1600, 1400, 1250, 1150, 980, 680, 750]
    }
    
    january_df = pd.DataFrame(january_data)
    return january_df

# Currency conversion function
def convert_currency(amount_inr, target_currency):
    conversion_rates = {
        'USD': 0.012,  # 1 INR = 0.012 USD (approximate)
        'EUR': 0.011,  # 1 INR = 0.011 EUR (approximate)
        'GBP': 0.0095, # 1 INR = 0.0095 GBP (approximate)
        'AED': 0.044,  # 1 INR = 0.044 AED (approximate)
    }
    return amount_inr * conversion_rates.get(target_currency, 1)

# Load data
try:
    historical_df, state_df = load_data()
    january_sales = generate_january_silver_data()
except Exception as e:
    st.error(f"Error loading data files: {e}")
    st.stop()

# Main title
st.title("💎 Silver Price Calculator & Sales Analysis 💎")

# Create tabs for different sections
tab1, tab2, tab3 = st.tabs(["📊 Silver Price Calculator", "🗺️ Sales Dashboard", "📈 Sales Insights"])

# ==================== TAB 1: SILVER PRICE CALCULATOR ====================
with tab1:
    st.header("Silver Price Calculator")
    
    col1, col2 = st.columns([1, 1])
    
    with col1:
        st.subheader("Calculate Silver Cost")
        
        # Input fields
        weight_unit = st.radio("Select Weight Unit:", ["Grams", "Kilograms"], horizontal=True)
        
        if weight_unit == "Grams":
            weight = st.number_input("Enter Weight (grams):", min_value=0.0, value=100.0, step=1.0)
            weight_in_grams = weight
        else:
            weight = st.number_input("Enter Weight (kilograms):", min_value=0.0, value=1.0, step=0.1)
            weight_in_grams = weight * 1000
        
        price_per_gram = st.number_input("Current Silver Price (INR per gram):", min_value=0.0, value=75.0, step=0.1)
        
        # Calculate total cost
        total_cost_inr = weight_in_grams * price_per_gram
        
        st.markdown("---")
        
        # Display result
        st.success(f"### Total Cost: ₹{total_cost_inr:,.2f}")
        
        # Currency conversion
        st.markdown("#### Currency Conversion")
        currency_option = st.selectbox("Convert to:", ["USD", "EUR", "GBP", "AED"])
        
        converted_amount = convert_currency(total_cost_inr, currency_option)
        
        if currency_option == "USD":
            symbol = "$"
        elif currency_option == "EUR":
            symbol = "€"
        elif currency_option == "GBP":
            symbol = "£"
        elif currency_option == "AED":
            symbol = "AED"
        
        st.info(f"### Converted Amount: {symbol}{converted_amount:,.2f}")
    
    with col2:
        st.subheader("Cost Breakdown")
        
        # Create a breakdown table
        breakdown_data = {
            "Item": ["Weight", "Price per gram", "Total (INR)", f"Total ({currency_option})"],
            "Value": [
                f"{weight_in_grams:.2f} grams",
                f"₹{price_per_gram:.2f}",
                f"₹{total_cost_inr:,.2f}",
                f"{symbol}{converted_amount:,.2f}"
            ]
        }
        breakdown_df = pd.DataFrame(breakdown_data)
        st.table(breakdown_df)
        
        # Visual representation using Streamlit widgets
        st.markdown("#### Price Distribution")
        
        # Display price with colored indicator
        col_a, col_b = st.columns(2)
        with col_a:
            st.metric(
                label="Current Price per gram",
                value=f"₹{price_per_gram:.2f}",
                delta=f"{((price_per_gram - 75) / 75 * 100):.1f}% vs base (₹75)"
            )
        with col_b:
            st.metric(
                label="Price per kg",
                value=f"₹{price_per_gram * 1000:,.2f}"
            )
        
        # Price range indicator using progress bar
        st.markdown("**Price Range Indicator**")
        price_percentage = min(price_per_gram / 150, 1.0)
        st.progress(price_percentage, text=f"Price Position: {price_per_gram:.2f} / 150 INR")
        
        # Price category
        if price_per_gram <= 50:
            st.success("🟢 Low Price Range (0-50 INR/gram)")
        elif price_per_gram <= 100:
            st.info("🟡 Medium Price Range (50-100 INR/gram)")
        else:
            st.warning("🔴 High Price Range (100-150 INR/gram)")
    
    # Historical Price Chart with Filters
    st.divider()
    st.header("Historical Silver Prices")
    
    # Price filter options
    price_filter = st.radio(
        "Filter by Price Range (INR per kg):",
        ["All Prices", "≤ 20,000", "20,000 - 30,000", "≥ 30,000"],
        horizontal=True
    )
    
    # Apply filters
    filtered_historical = historical_df.copy()
    
    if price_filter == "≤ 20,000":
        filtered_historical = filtered_historical[filtered_historical['Silver_Price_INR_per_kg'] <= 20000]
    elif price_filter == "20,000 - 30,000":
        filtered_historical = filtered_historical[
            (filtered_historical['Silver_Price_INR_per_kg'] > 20000) & 
            (filtered_historical['Silver_Price_INR_per_kg'] <= 30000)
        ]
    elif price_filter == "≥ 30,000":
        filtered_historical = filtered_historical[filtered_historical['Silver_Price_INR_per_kg'] >= 30000]
    
    # Create date column for better visualization
    filtered_historical['Date'] = filtered_historical['Year'].astype(str) + '-' + filtered_historical['Month']
    
    # Plot historical prices
    fig_historical = px.line(
        filtered_historical,
        x=filtered_historical.index,
        y='Silver_Price_INR_per_kg',
        title=f'Historical Silver Prices ({price_filter})',
        labels={'x': 'Timeline', 'Silver_Price_INR_per_kg': 'Price (INR per kg)'},
        template='plotly_white'
    )
    
    fig_historical.update_traces(line_color='silver', line_width=2)
    fig_historical.update_layout(
        hovermode='x unified',
        height=500,
        xaxis_title="Timeline",
        yaxis_title="Price (INR per kg)"
    )
    
    st.plotly_chart(fig_historical, use_container_width=True)
    
    # Statistics
    col1, col2, col3, col4 = st.columns(4)
    
    with col1:
        st.metric("Minimum Price", f"₹{filtered_historical['Silver_Price_INR_per_kg'].min():,.0f}")
    with col2:
        st.metric("Maximum Price", f"₹{filtered_historical['Silver_Price_INR_per_kg'].max():,.0f}")
    with col3:
        st.metric("Average Price", f"₹{filtered_historical['Silver_Price_INR_per_kg'].mean():,.0f}")
    with col4:
        st.metric("Data Points", f"{len(filtered_historical)}")

# ==================== TAB 2: SALES DASHBOARD ====================
with tab2:
    st.header("State-wise Silver Sales Dashboard")
    
    try:
        # Load India shapefile (using geopandas built-in data or custom shapefile)
        # For this example, we'll create a visualization using plotly
        
        st.info("🗺️ India State-wise Silver Purchase Map (Darker shades = Higher purchases)")
        
        # Create choropleth map using plotly
        # Note: For accurate India map, you would need GeoJSON data
        # Here's a simplified version using plotly's built-in features
        
        fig_map = px.choropleth(
            state_df,
            locations='State',
            locationmode='country names',
            color='Silver_Purchased_kg',
            hover_name='State',
            hover_data={'Silver_Purchased_kg': ':,.0f'},
            color_continuous_scale='Greys',
            title='State-wise Silver Purchases in India',
            labels={'Silver_Purchased_kg': 'Silver Purchased (kg)'}
        )
        
        fig_map.update_geos(
            visible=False,
            showcountries=True,
            countrycolor="lightgray"
        )
        
        fig_map.update_layout(
            height=600,
            geo=dict(
                center=dict(lat=22.5, lon=79),
                projection_scale=5
            )
        )
        
        st.plotly_chart(fig_map, use_container_width=True)
        
        # Alternative: Bar chart for better visibility
        st.markdown("### State-wise Silver Purchases (Bar Chart)")
        
        sorted_states = state_df.sort_values('Silver_Purchased_kg', ascending=True)
        
        fig_bar_all = px.bar(
            sorted_states,
            x='Silver_Purchased_kg',
            y='State',
            orientation='h',
            title='Silver Purchases by State',
            labels={'Silver_Purchased_kg': 'Silver Purchased (kg)', 'State': ''},
            color='Silver_Purchased_kg',
            color_continuous_scale='Greys',
            template='plotly_white'
        )
        
        fig_bar_all.update_layout(
            height=900,
            showlegend=False,
            xaxis_title="Silver Purchased (kg)",
            yaxis_title=""
        )
        
        st.plotly_chart(fig_bar_all, use_container_width=True)
        
    except Exception as e:
        st.error(f"Error creating map visualization: {e}")
        st.info("Displaying data in tabular format instead:")
        st.dataframe(state_df.sort_values('Silver_Purchased_kg', ascending=False))
    
    # Display state data table
    st.markdown("### Complete State Data")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Format the dataframe
        display_df = state_df.sort_values('Silver_Purchased_kg', ascending=False).reset_index(drop=True)
        display_df.index += 1
        display_df['Silver_Purchased_kg'] = display_df['Silver_Purchased_kg'].apply(lambda x: f"{x:,.0f}")
        st.dataframe(display_df, use_container_width=True, height=600)
    
    with col2:
        st.markdown("#### Quick Stats")
        total_silver = state_df['Silver_Purchased_kg'].sum()
        avg_silver = state_df['Silver_Purchased_kg'].mean()
        max_state = state_df.loc[state_df['Silver_Purchased_kg'].idxmax(), 'State']
        min_state = state_df.loc[state_df['Silver_Purchased_kg'].idxmin(), 'State']
        
        st.metric("Total Silver Purchased", f"{total_silver:,.0f} kg")
        st.metric("Average per State", f"{avg_silver:,.0f} kg")
        st.metric("Highest: " + max_state, f"{state_df['Silver_Purchased_kg'].max():,.0f} kg")
        st.metric("Lowest: " + min_state, f"{state_df['Silver_Purchased_kg'].min():,.0f} kg")

# ==================== TAB 3: SALES INSIGHTS ====================
with tab3:
    st.header("Silver Sales Insights")
    
    # Top 5 States
    st.markdown("### 🏆 Top 5 States with Highest Silver Purchases")
    
    top_5_states = state_df.nlargest(5, 'Silver_Purchased_kg')
    
    fig_top5 = px.bar(
        top_5_states,
        x='State',
        y='Silver_Purchased_kg',
        title='Top 5 States by Silver Purchase',
        labels={'Silver_Purchased_kg': 'Silver Purchased (kg)', 'State': 'State'},
        color='Silver_Purchased_kg',
        color_continuous_scale='Greys',
        text='Silver_Purchased_kg',
        template='plotly_white'
    )
    
    fig_top5.update_traces(
        texttemplate='%{text:,.0f} kg',
        textposition='outside'
    )
    
    fig_top5.update_layout(
        height=500,
        showlegend=False,
        xaxis_title="State",
        yaxis_title="Silver Purchased (kg)"
    )
    
    st.plotly_chart(fig_top5, use_container_width=True)
    
    # Display top 5 table
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown("#### Top 5 States Data")
        display_top5 = top_5_states.copy()
        display_top5['Rank'] = range(1, 6)
        display_top5 = display_top5[['Rank', 'State', 'Silver_Purchased_kg']]
        display_top5['Silver_Purchased_kg'] = display_top5['Silver_Purchased_kg'].apply(lambda x: f"{x:,.0f} kg")
        st.table(display_top5)
    
    with col2:
        st.markdown("#### Market Share")
        total = state_df['Silver_Purchased_kg'].sum()
        top5_total = top_5_states['Silver_Purchased_kg'].sum()
        top5_percentage = (top5_total / total) * 100
        st.metric("Top 5 Share", f"{top5_percentage:.1f}%")
        st.metric("Others", f"{100-top5_percentage:.1f}%")
    
    with col3:
        st.markdown("#### Comparison")
        st.metric("Top 5 Total", f"{top5_total:,.0f} kg")
        st.metric("Overall Total", f"{total:,.0f} kg")
    
    # Pie chart for top 5
    fig_pie = px.pie(
        top_5_states,
        values='Silver_Purchased_kg',
        names='State',
        title='Market Share - Top 5 States',
        template='plotly_white',
        color_discrete_sequence=px.colors.sequential.Greys
    )
    
    fig_pie.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>%{value:,.0f} kg<br>%{percent}'
    )
    
    st.plotly_chart(fig_pie, use_container_width=True)
    
    # January Silver Sales Insights
    st.divider()
    st.header("📅 January Silver Purchase Sales Trends")
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # Sort for better visualization
        january_sorted = january_sales.sort_values('Silver_Purchased_kg', ascending=True)
        
        fig_january = px.bar(
            january_sorted,
            x='Silver_Purchased_kg',
            y='State',
            title='January Silver Purchases by State',
            labels={'Silver_Purchased_kg': 'Silver Purchased (kg)', 'State': 'State'},
            color='Silver_Purchased_kg',
            color_continuous_scale='Greys',
            template='plotly_white'
        )
        
        fig_january.update_layout(
            height=500,
            showlegend=False,
            xaxis_title="Silver Purchased (kg)",
            yaxis_title=""
        )
        
        st.plotly_chart(fig_january, use_container_width=True)
    
    with col2:
        st.markdown("#### January Statistics")
        st.metric("Total January Sales", f"{january_sales['Silver_Purchased_kg'].sum():,.0f} kg")
        st.metric("Average per State", f"{january_sales['Silver_Purchased_kg'].mean():,.0f} kg")
        
        top_state = january_sales.loc[january_sales['Silver_Purchased_kg'].idxmax()]
        st.metric("Top Selling State", top_state['State'])
        st.metric("Top Sales", f"{top_state['Silver_Purchased_kg']:,.0f} kg")
    
    # January sales data table
    st.markdown("#### January Sales Data")
    display_january = january_sales.sort_values('Silver_Purchased_kg', ascending=False).reset_index(drop=True)
    display_january.index += 1
    display_january['Silver_Purchased_kg'] = display_january['Silver_Purchased_kg'].apply(lambda x: f"{x:,.0f} kg")
    st.dataframe(display_january, use_container_width=True)
    
    # January sales pie chart
    st.markdown("#### January Market Share by State")
    fig_january_pie = px.pie(
        january_sales,
        values='Silver_Purchased_kg',
        names='State',
        title='January Sales Distribution Across States',
        template='plotly_white',
        color_discrete_sequence=px.colors.sequential.Greys
    )
    
    fig_january_pie.update_traces(
        textposition='inside',
        textinfo='percent+label',
        hovertemplate='<b>%{label}</b><br>%{value:,.0f} kg<br>%{percent}'
    )
    
    st.plotly_chart(fig_january_pie, use_container_width=True)