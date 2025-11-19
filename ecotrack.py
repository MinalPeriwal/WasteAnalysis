"""
ECOTRACK - Waste & Recycling Analysis
Transform waste data into environmental action
"""
import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
import matplotlib.pyplot as plt
import seaborn as sns
from io import BytesIO
import warnings
import time
import base64
warnings.filterwarnings('ignore')

# Standardized color palette
COLOR_PALETTE = {
    'primary': '#2E86AB',
    'secondary': '#A23B72', 
    'success': '#F18F01',
    'warning': '#C73E1D',
    'info': '#64ffda',
    'waste': ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7'],
    'recycling': ['#00b894', '#00cec9', '#0984e3', '#6c5ce7', '#a29bfe']
}

# Page config
st.set_page_config(
    page_title="ECOTRACK - Waste Analysis",
    page_icon="🌍",
    layout="wide"
)

# Initialize session state
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Theme toggle in sidebar
with st.sidebar:
    st.markdown("### 🎨 Theme Settings")
    if st.button("🌙 Dark Mode" if not st.session_state.dark_mode else "☀️ Light Mode", 
                 use_container_width=True):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Apply theme CSS
if st.session_state.dark_mode:
    st.markdown("""
    <style>
        .stApp {
            background-color: #0e1117;
            color: #fafafa;
        }
        .main-header {
            font-size: 4rem !important;
            color: #64ffda !important;
            text-align: center !important;
            font-weight: bold !important;
            margin-bottom: 1rem !important;
            text-shadow: 0 0 20px rgba(100, 255, 218, 0.5) !important;
        }
        .metric-card {
            background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%) !important;
            color: #64ffda !important;
            padding: 1.5rem !important;
            border-radius: 15px !important;
            text-align: center !important;
            border: 2px solid #64ffda !important;
            box-shadow: 0 0 20px rgba(100, 255, 218, 0.3) !important;
        }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
        .stApp {
            background-color: #f8f9fa;
            color: #212529;
        }
        .main-header {
            font-size: 4rem !important;
            color: #28a745 !important;
            text-align: center !important;
            font-weight: bold !important;
            margin-bottom: 1rem !important;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.1) !important;
        }
        .metric-card {
            background: linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%) !important;
            color: #1565c0 !important;
            padding: 1.5rem !important;
            border-radius: 15px !important;
            text-align: center !important;
            border: 2px solid #2196f3 !important;
            box-shadow: 0 4px 12px rgba(33, 150, 243, 0.2) !important;
        }
    </style>
    """, unsafe_allow_html=True)

@st.cache_data
def load_data():
    """Load and preprocess data with progress indicator"""
    progress_bar = st.progress(0)
    status_text = st.empty()
    
    try:
        status_text.text('Loading data...')
        progress_bar.progress(25)
        time.sleep(0.1)
        
        df = pd.read_csv('data.csv')
        
        status_text.text('Calculating metrics...')
        progress_bar.progress(50)
        time.sleep(0.1)
        
        # Calculate derived metrics
        df['Waste_Per_Capita'] = df['Total_Waste'] / df['Population']
        df['Plastic_Pct'] = (df['Plastic'] / df['Total_Waste']) * 100
        df['Paper_Pct'] = (df['Paper'] / df['Total_Waste']) * 100
        df['Organic_Pct'] = (df['Organic'] / df['Total_Waste']) * 100
        df['E_Waste_Pct'] = (df['E_Waste'] / df['Total_Waste']) * 100
        
        # Performance indicators
        df['Recycling_Status'] = df['Recycling_Rate'].apply(lambda x: 
            'Excellent' if x >= 40 else 
            'Good' if x >= 30 else 
            'Needs Improvement'
        )
        
        status_text.text('Finalizing...')
        progress_bar.progress(75)
        time.sleep(0.1)
        
        # Handle any NaN values
        df = df.fillna(0)
        
        progress_bar.progress(100)
        status_text.text('Data loaded successfully!')
        time.sleep(0.5)
        progress_bar.empty()
        status_text.empty()
        
        return df
    except Exception as e:
        progress_bar.empty()
        status_text.empty()
        st.error(f"Error loading data: {str(e)}")
        return None

def export_chart_as_image(fig, filename):
    """Export chart as PNG"""
    try:
        img_bytes = fig.to_image(format="png", width=1200, height=800)
        b64 = base64.b64encode(img_bytes).decode()
        href = f'<a href="data:image/png;base64,{b64}" download="{filename}.png">📥 Download Chart</a>'
        return href
    except:
        return "Export not available"

def create_comparison_table(df, states, year):
    """Create side-by-side state comparison table"""
    filtered_df = df[(df['State'].isin(states)) & (df['Year'] == year)]
    comparison_data = filtered_df[['State', 'Total_Waste', 'Recycling_Rate', 'Waste_Per_Capita', 'Recycling_Status']].copy()
    comparison_data['Total_Waste'] = comparison_data['Total_Waste'].apply(lambda x: f"{x/1e6:.1f}M tons")
    comparison_data['Recycling_Rate'] = comparison_data['Recycling_Rate'].apply(lambda x: f"{x:.1f}%")
    comparison_data['Waste_Per_Capita'] = comparison_data['Waste_Per_Capita'].apply(lambda x: f"{x:.3f} tons")
    return comparison_data

def create_waste_chart(df):
    """Create waste generation chart"""
    try:
        if df.empty:
            return None
            
        latest = df[df['Year'] == df['Year'].max()].copy()
        if latest.empty:
            return None
            
        latest = latest.sort_values('Total_Waste', ascending=False)
        
        latest_year = latest['Year'].iloc[0] if not latest.empty else 2023
        fig = px.bar(
            latest, 
            x='State', 
            y='Total_Waste',
            title=f'Waste Generation by Indian States ({int(latest_year)})',
            color='Total_Waste',
            color_continuous_scale='Oranges'
        )
        
        # Apply theme and styling
        fig.update_layout(
            xaxis_tickangle=-45,
            showlegend=False,
            height=500
        )
        
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        
        return fig
    except Exception as e:
        return None

def create_recycling_chart(df):
    """Create recycling rate chart"""
    try:
        if df.empty:
            return None
            
        latest = df[df['Year'] == df['Year'].max()].copy()
        if latest.empty:
            return None
            
        latest = latest.sort_values('Recycling_Rate', ascending=False)
        
        latest_year = latest['Year'].iloc[0] if not latest.empty else 2023
        fig = px.bar(
            latest,
            x='State', 
            y='Recycling_Rate',
            title=f'Recycling Performance by Indian States ({int(latest_year)})',
            color='Recycling_Rate',
            color_continuous_scale='Greens'
        )
        
        # Apply theme and styling
        fig.update_layout(
            xaxis_tickangle=-45,
            showlegend=False,
            height=500
        )
        
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        
        return fig
    except Exception as e:
        return None

def create_composition_pie(df, state):
    """Create waste composition pie chart"""
    try:
        latest = df[(df['State'] == state) & (df['Year'] == df['Year'].max())]
        if latest.empty:
            return None
        
        data = latest.iloc[0]
        values = [data['Plastic'], data['Paper'], data['Organic'], data['E_Waste']]
        labels = ['Plastic', 'Paper', 'Organic', 'E-Waste']
        
        fig = px.pie(
            values=values, 
            names=labels,
            title=f'Waste Composition - {state} (2023)',
            color_discrete_sequence=COLOR_PALETTE['waste'],
            hover_template='<b>%{label}</b><br>Amount: %{value:,.0f} tons<br>Percentage: %{percent}<extra></extra>'
        )
        
        # Add smooth animations
        fig.update_layout(transition_duration=500)
        fig.update_traces(textposition='inside', textinfo='percent+label')
        
        # Apply theme
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        else:
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                font_color='#212529'
            )
        
        return fig
    except Exception as e:
        st.error(f"Error creating pie chart: {str(e)}")
        return None

def create_trend_chart(df, states, metric):
    """Create trend analysis chart"""
    try:
        if not states:
            return None
            
        filtered = df[df['State'].isin(states)].copy()
        
        if filtered.empty:
            return None
        
        metric_display = metric.replace('_', ' ').title()
        
        fig = px.line(
            filtered, 
            x='Year', 
            y=metric, 
            color='State',
            title=f'{metric_display} Trends (2020-2023)',
            markers=True,
            color_discrete_sequence=COLOR_PALETTE['waste'],
            hover_template='<b>%{fullData.name}</b><br>Year: %{x}<br>' + metric_display + ': %{y:,.0f}<extra></extra>'
        )
        
        # Add smooth animations
        fig.update_layout(transition_duration=500)
        
        # Apply theme
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        else:
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                font_color='#212529'
            )
        
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        return fig
    except Exception as e:
        st.error(f"Error creating trend chart: {str(e)}")
        return None

def create_matplotlib_chart(df):
    """Create matplotlib chart for comparison"""
    try:
        latest = df[df['Year'] == df['Year'].max()].copy()
        
        # Set style based on theme
        if st.session_state.dark_mode:
            plt.style.use('dark_background')
            bg_color = '#0e1117'
            text_color = '#fafafa'
        else:
            plt.style.use('default')
            bg_color = 'white'
            text_color = 'black'
        
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(15, 6))
        fig.patch.set_facecolor(bg_color)
        
        # Waste generation bar chart
        ax1.bar(latest['State'], latest['Total_Waste']/1e6, 
                color='orange', alpha=0.7)
        ax1.set_title('Total Waste Generation (Million Tons)', 
                     color=text_color, fontsize=14, fontweight='bold')
        ax1.set_ylabel('Waste (Million Tons)', color=text_color)
        ax1.tick_params(axis='x', rotation=45, colors=text_color)
        ax1.tick_params(axis='y', colors=text_color)
        ax1.set_facecolor(bg_color)
        
        # Recycling rate scatter plot
        ax2.scatter(latest['Waste_Per_Capita'], latest['Recycling_Rate'], 
                   s=latest['Population']/1e6, alpha=0.7, c='green')
        ax2.set_title('Waste Per Capita vs Recycling Rate', 
                     color=text_color, fontsize=14, fontweight='bold')
        ax2.set_xlabel('Waste Per Capita (tons)', color=text_color)
        ax2.set_ylabel('Recycling Rate (%)', color=text_color)
        ax2.tick_params(colors=text_color)
        ax2.set_facecolor(bg_color)
        
        # Add state labels
        for i, state in enumerate(latest['State']):
            ax2.annotate(state, 
                        (latest.iloc[i]['Waste_Per_Capita'], 
                         latest.iloc[i]['Recycling_Rate']),
                        xytext=(5, 5), textcoords='offset points',
                        fontsize=8, color=text_color)
        
        plt.tight_layout()
        
        # Convert to bytes for streamlit
        buf = BytesIO()
        plt.savefig(buf, format='png', facecolor=bg_color, 
                   edgecolor='none', bbox_inches='tight')
        buf.seek(0)
        plt.close()
        
        return buf
    except Exception as e:
        st.error(f"Error creating matplotlib chart: {str(e)}")
        return None

def generate_smart_insights(df):
    """Generate smart summaries and insights"""
    try:
        insights = []
        latest_year = df['Year'].max()
        previous_year = latest_year - 1
        
        # Current year data
        current = df[df['Year'] == latest_year]
        previous = df[df['Year'] == previous_year]
        
        # Top and bottom performers - Recycling Rate
        best_recycling = current.loc[current['Recycling_Rate'].idxmax()]
        worst_recycling = current.loc[current['Recycling_Rate'].idxmin()]
        insights.append(f"🏆 **{latest_year} Recycling Leaders:** {best_recycling['State']} achieved the highest recycling rate at {best_recycling['Recycling_Rate']:.1f}%, while {worst_recycling['State']} lagged at {worst_recycling['Recycling_Rate']:.1f}%.")
        
        # Waste generation leaders
        highest_waste = current.loc[current['Total_Waste'].idxmax()]
        lowest_waste = current.loc[current['Total_Waste'].idxmin()]
        insights.append(f"📊 **Waste Generation:** {highest_waste['State']} generated the most waste ({highest_waste['Total_Waste']/1e6:.1f}M tons), while {lowest_waste['State']} generated the least ({lowest_waste['Total_Waste']/1e6:.1f}M tons).")
        
        # Year-over-year changes
        if not previous.empty:
            for state in current['State'].unique():
                curr_data = current[current['State'] == state].iloc[0]
                prev_data = previous[previous['State'] == state]
                
                if not prev_data.empty:
                    prev_data = prev_data.iloc[0]
                    
                    # Plastic waste change
                    plastic_change = ((curr_data['Plastic'] - prev_data['Plastic']) / prev_data['Plastic']) * 100
                    if abs(plastic_change) > 10:  # Significant change
                        direction = "increase" if plastic_change > 0 else "decrease"
                        insights.append(f"📈 **{state}** showed a {abs(plastic_change):.1f}% {direction} in plastic waste compared to {previous_year}.")
                    
                    # Recycling rate change
                    recycling_change = curr_data['Recycling_Rate'] - prev_data['Recycling_Rate']
                    if abs(recycling_change) > 5:  # Significant change
                        direction = "improved" if recycling_change > 0 else "declined"
                        insights.append(f"♻️ **{state}** recycling rate {direction} by {abs(recycling_change):.1f} percentage points.")
        
        # Outliers detection
        waste_per_capita_mean = current['Waste_Per_Capita'].mean()
        waste_per_capita_std = current['Waste_Per_Capita'].std()
        
        for _, row in current.iterrows():
            z_score = abs((row['Waste_Per_Capita'] - waste_per_capita_mean) / waste_per_capita_std)
            if z_score > 1.5:  # Outlier threshold
                if row['Waste_Per_Capita'] > waste_per_capita_mean:
                    insights.append(f"⚠️ **Anomaly Alert:** {row['State']} shows unusually high waste per capita ({row['Waste_Per_Capita']:.3f} tons/person).")
                else:
                    insights.append(f"✅ **Efficiency Note:** {row['State']} maintains remarkably low waste per capita ({row['Waste_Per_Capita']:.3f} tons/person).")
        
        return insights[:6]  # Limit to 6 key insights
    except Exception as e:
        return [f"Error generating insights: {str(e)}"]

def display_insights_section(df):
    """Display smart insights in visually appealing cards"""
    insights = generate_smart_insights(df)
    
    if st.session_state.dark_mode:
        card_bg = "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)"
        card_color = "#fafafa"
        card_border = "2px solid #64ffda"
        shadow = "0 0 20px rgba(100, 255, 218, 0.3)"
    else:
        card_bg = "linear-gradient(135deg, #f8f9fa 0%, #e9ecef 100%)"
        card_color = "#212529"
        card_border = "2px solid #28a745"
        shadow = "0 4px 12px rgba(40, 167, 69, 0.2)"
    
    st.markdown(f"""
    <div style='background: {card_bg}; color: {card_color}; 
                padding: 1.5rem; border-radius: 15px; 
                border: {card_border}; box-shadow: {shadow}; 
                margin-bottom: 1rem;'>
        <h3 style='margin-bottom: 1rem; text-align: center;'>🧠 Smart Insights & Executive Summary</h3>
    </div>
    """, unsafe_allow_html=True)
    
    # Display insights in columns
    cols = st.columns(2)
    for i, insight in enumerate(insights):
        with cols[i % 2]:
            st.markdown(f"""
            <div style='background: {card_bg}; color: {card_color}; 
                        padding: 1rem; border-radius: 10px; 
                        border: 1px solid rgba(255,255,255,0.1); 
                        margin-bottom: 0.5rem; font-size: 0.9rem;'>
                {insight}
            </div>
            """, unsafe_allow_html=True)

def create_adaptive_forecast(df, state, metric):
    """Create adaptive forecast that works with any amount of historical data"""
    try:
        state_data = df[df['State'] == state].sort_values('Year')
        
        # Work with whatever data is available (even single data point)
        if len(state_data) == 0:
            return None, None, None
        
        years = state_data['Year'].values
        values = state_data[metric].values
        
        # Determine forecast capability based on available data
        if len(state_data) == 1:
            # Single data point - use simple growth assumption
            base_year = years[0]
            base_value = values[0]
            
            # Conservative growth assumptions
            if metric == 'Recycling_Rate':
                annual_change = 1.5  # 1.5% improvement per year
            else:  # Total_Waste
                annual_change = 0.02  # 2% growth per year
            
            forecast_years = list(range(max(2024, base_year + 1), 2031))
            forecast_values = []
            
            for year in forecast_years:
                years_ahead = year - base_year
                if metric == 'Recycling_Rate':
                    forecast_value = min(85, base_value + (annual_change * years_ahead))
                else:
                    forecast_value = base_value * ((1 + annual_change) ** years_ahead)
                forecast_values.append(forecast_value)
                
        else:
            # Multiple data points - use linear regression
            n = len(years)
            sum_x = sum(years)
            sum_y = sum(values)
            sum_xy = sum(years * values)
            sum_x2 = sum(years * years)
            
            slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
            intercept = (sum_y - slope * sum_x) / n
            
            # Generate forecasts adaptively
            last_year = years[-1]
            forecast_years = list(range(max(2024, int(last_year) + 1), 2031))
            forecast_values = []
            
            for year in forecast_years:
                forecast_value = slope * year + intercept
                
                # Apply realistic bounds
                if metric == 'Recycling_Rate':
                    current_rate = values[-1]
                    years_ahead = year - last_year
                    max_improvement = min(85, current_rate + (years_ahead * 1.5))
                    forecast_value = max(0, min(max_improvement, forecast_value))
                elif metric == 'Total_Waste':
                    # Ensure positive growth with sustainability constraints
                    years_ahead = year - last_year
                    growth_factor = 1 + (0.025 * (1 - years_ahead * 0.03))
                    forecast_value = max(values[-1] * (growth_factor ** years_ahead), forecast_value * 0.8)
                
                forecast_values.append(forecast_value)
        
        return years, values, (forecast_years, forecast_values)
    except Exception as e:
        return None, None, None

def create_forecast(df, state, metric, forecast_years=1):
    """Create simple forecast using linear regression (for backward compatibility)"""
    try:
        state_data = df[df['State'] == state].sort_values('Year')
        if len(state_data) < 2:
            return None, None
        
        # Simple linear regression
        years = state_data['Year'].values
        values = state_data[metric].values
        
        # Calculate slope and intercept
        n = len(years)
        sum_x = sum(years)
        sum_y = sum(values)
        sum_xy = sum(years * values)
        sum_x2 = sum(years * years)
        
        slope = (n * sum_xy - sum_x * sum_y) / (n * sum_x2 - sum_x * sum_x)
        intercept = (sum_y - slope * sum_x) / n
        
        # Generate forecast
        last_year = years[-1]
        forecast_year = last_year + forecast_years
        forecast_value = slope * forecast_year + intercept
        
        # Ensure reasonable bounds
        if metric == 'Recycling_Rate':
            forecast_value = max(0, min(100, forecast_value))
        elif metric == 'Total_Waste':
            forecast_value = max(0, forecast_value)
        
        return forecast_year, forecast_value
    except Exception as e:
        return None, None

def generate_adaptive_summary(df, state):
    """Generate adaptive forecast summary based on available data"""
    try:
        # Get forecasts for both metrics
        waste_hist_years, waste_hist_values, waste_forecast = create_adaptive_forecast(df, state, 'Total_Waste')
        recycling_hist_years, recycling_hist_values, recycling_forecast = create_adaptive_forecast(df, state, 'Recycling_Rate')
        
        if waste_forecast is None or recycling_forecast is None:
            return f"No data available for {state}."
        
        waste_forecast_years, waste_forecast_values = waste_forecast
        recycling_forecast_years, recycling_forecast_values = recycling_forecast
        
        # Get latest available data
        latest_waste = waste_hist_values[-1] if len(waste_hist_values) > 0 else 0
        latest_recycling = recycling_hist_values[-1] if len(recycling_hist_values) > 0 else 0
        
        # Get forecast endpoints (2030 or latest available)
        if len(waste_forecast_values) > 0 and len(recycling_forecast_values) > 0:
            end_year = min(waste_forecast_years[-1], recycling_forecast_years[-1])
            
            # Find values for end year
            waste_end_idx = waste_forecast_years.index(end_year) if end_year in waste_forecast_years else -1
            recycling_end_idx = recycling_forecast_years.index(end_year) if end_year in recycling_forecast_years else -1
            
            waste_end = waste_forecast_values[waste_end_idx] / 1e6 if waste_end_idx >= 0 else latest_waste / 1e6
            recycling_end = recycling_forecast_values[recycling_end_idx] if recycling_end_idx >= 0 else latest_recycling
            
            # Calculate changes
            if latest_waste > 0:
                waste_change = ((waste_end * 1e6 - latest_waste) / latest_waste) * 100
            else:
                waste_change = 0
            
            recycling_change = recycling_end - latest_recycling
            
            summary = f"By {int(end_year)}, **{state}** is projected to generate **{waste_end:.1f} million tons** of waste "
            summary += f"({waste_change:+.1f}% change) with a recycling rate of **{recycling_end:.1f}%** "
            summary += f"({recycling_change:+.1f} percentage points change)."
        else:
            summary = f"**{state}** current data: **{latest_waste/1e6:.1f} million tons** waste, **{latest_recycling:.1f}%** recycling rate. Limited forecast available."
        
        return summary
    except Exception as e:
        return f"Analysis available for {state} with limited historical data."

def generate_forecast_summary(df, state):
    """Generate plain English forecast summary (backward compatibility)"""
    try:
        waste_year, waste_forecast = create_forecast(df, state, 'Total_Waste')
        recycling_year, recycling_forecast = create_forecast(df, state, 'Recycling_Rate')
        
        if waste_forecast is None or recycling_forecast is None:
            return f"Insufficient data for forecasting {state}."
        
        waste_millions = waste_forecast / 1e6
        summary = f"In {int(waste_year)}, **{state}** is projected to generate **{waste_millions:.1f} million tons** of waste with a recycling rate of **{recycling_forecast:.1f}%**."
        
        return summary
    except Exception as e:
        return f"Error generating forecast for {state}: {str(e)}"

def create_adaptive_forecast_chart(df, state, metric):
    """Create adaptive forecast chart that works with any amount of data"""
    # Define display mapping for metric names
    display_mapping = {
        'Total_Waste': 'Total Waste',
        'Recycling_Rate': 'Recycling Rate',
        'Waste_Per_Capita': 'Waste Per Capita',
        'E_Waste': 'E-Waste'
    }
    
    try:
        # Get adaptive forecast
        hist_years, hist_values, forecast_data = create_adaptive_forecast(df, state, metric)
        
        if hist_years is None:
            return None
        
        # Create figure
        fig = go.Figure()
        
        # Historical data (always show what's available)
        if len(hist_years) > 0:
            fig.add_trace(go.Scatter(
                x=hist_years, y=hist_values,
                mode='lines+markers',
                name=f'Historical ({int(hist_years[0])}-{int(hist_years[-1])})',
                line=dict(color='#2E86AB', width=4),
                marker=dict(size=10, symbol='circle')
            ))
        
        # Forecast data (if available)
        if forecast_data is not None:
            forecast_years, forecast_values = forecast_data
            
            if len(forecast_years) > 0 and len(forecast_values) > 0:
                # Connect historical to forecast
                if len(hist_years) > 0:
                    connection_years = [hist_years[-1]] + list(forecast_years)
                    connection_values = [hist_values[-1]] + list(forecast_values)
                else:
                    connection_years = list(forecast_years)
                    connection_values = list(forecast_values)
                
                # Forecast line
                fig.add_trace(go.Scatter(
                    x=connection_years, y=connection_values,
                    mode='lines+markers',
                    name=f'Forecast ({int(forecast_years[0])}-{int(forecast_years[-1])})',
                    line=dict(color='#F18F01', width=4, dash='dash'),
                    marker=dict(size=10, symbol='diamond')
                ))
                
                # Confidence band for forecast
                if len(forecast_values) > 1:
                    upper_bound = [v * 1.15 for v in forecast_values]
                    lower_bound = [v * 0.85 for v in forecast_values]
                    
                    fig.add_trace(go.Scatter(
                        x=list(forecast_years) + list(forecast_years)[::-1],
                        y=upper_bound + lower_bound[::-1],
                        fill='toself',
                        fillcolor='rgba(241, 143, 1, 0.2)',
                        line=dict(color='rgba(255,255,255,0)'),
                        name='Uncertainty Range',
                        showlegend=True
                    ))
        
        # Styling
        metric_display = display_mapping.get(metric, metric.replace('_', ' ').title())
        
        # Determine year range for display
        all_years = list(hist_years) if len(hist_years) > 0 else []
        if forecast_data and len(forecast_data[0]) > 0:
            all_years.extend(forecast_data[0])
        
        if len(all_years) > 0:
            year_range = [min(all_years) - 0.5, max(all_years) + 0.5]
            title_range = f"({int(min(all_years))}-{int(max(all_years))})"
        else:
            year_range = [2019.5, 2030.5]
            title_range = ""
        
        fig.update_layout(
            title=f'{metric_display} Forecast - {state} {title_range}',
            xaxis_title='Year',
            yaxis_title=metric_display,
            showlegend=True,
            hovermode='x unified',
            height=500
        )
        
        # Apply theme
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        else:
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                font_color='#212529'
            )
        
        # Set x-axis range
        fig.update_xaxes(range=year_range)
        
        return fig
    except Exception as e:
        return None

def create_forecast_chart(df, state, metric):
    """Create forecast chart with historical and predicted data (backward compatibility)"""
    try:
        state_data = df[df['State'] == state].sort_values('Year')
        if len(state_data) < 2:
            return None
        
        # Historical data
        years = list(state_data['Year'])
        values = list(state_data[metric])
        
        # Forecast for next 2 years
        forecast_data = []
        for i in range(1, 3):
            forecast_year, forecast_value = create_forecast(df, state, metric, i)
            if forecast_year and forecast_value is not None:
                forecast_data.append({'Year': forecast_year, 'Value': forecast_value})
        
        if not forecast_data:
            return None
        
        # Create combined chart
        fig = go.Figure()
        
        # Historical data
        fig.add_trace(go.Scatter(
            x=years, y=values,
            mode='lines+markers',
            name='Historical',
            line=dict(color='#2E86AB', width=3),
            marker=dict(size=8)
        ))
        
        # Forecast data
        forecast_years = [years[-1]] + [d['Year'] for d in forecast_data]
        forecast_values = [values[-1]] + [d['Value'] for d in forecast_data]
        
        fig.add_trace(go.Scatter(
            x=forecast_years, y=forecast_values,
            mode='lines+markers',
            name='Forecast',
            line=dict(color='#F18F01', width=3, dash='dash'),
            marker=dict(size=8, symbol='diamond')
        ))
        
        # Styling
        metric_title = metric.replace('_', ' ').title()
        fig.update_layout(
            title=f'{metric_title} Forecast - {state}',
            xaxis_title='Year',
            yaxis_title=metric_title,
            showlegend=True,
            hovermode='x unified'
        )
        
        # Apply theme
        if st.session_state.dark_mode:
            fig.update_layout(
                plot_bgcolor='rgba(0,0,0,0)',
                paper_bgcolor='rgba(0,0,0,0)',
                font_color='#fafafa',
                title_font_color='#64ffda'
            )
        else:
            fig.update_layout(
                plot_bgcolor='white',
                paper_bgcolor='white',
                font_color='#212529'
            )
        
        return fig
    except Exception as e:
        return None

def create_combined_dataframe(df):
    """Create combined DataFrame with historical and forecasted data"""
    try:
        combined_data = []
        
        # Add historical data
        for _, row in df.iterrows():
            combined_data.append({
                'Year': row['Year'],
                'State': row['State'],
                'Total_Waste': row['Total_Waste'],
                'Recycling_Rate': row['Recycling_Rate'],
                'Plastic': row['Plastic'],
                'Paper': row['Paper'],
                'Organic': row['Organic'],
                'E_Waste': row['E_Waste'],
                'Population': row['Population'],
                'Waste_Per_Capita': row['Waste_Per_Capita'],
                'isForecast': False
            })
        
        # Add forecasted data for each state
        for state in df['State'].unique():
            # Get forecasts for key metrics
            waste_hist, waste_vals, waste_forecast = create_adaptive_forecast(df, state, 'Total_Waste')
            recycling_hist, recycling_vals, recycling_forecast = create_adaptive_forecast(df, state, 'Recycling_Rate')
            plastic_hist, plastic_vals, plastic_forecast = create_adaptive_forecast(df, state, 'Plastic')
            
            if waste_forecast and recycling_forecast and plastic_forecast:
                waste_years, waste_values = waste_forecast
                recycling_years, recycling_values = recycling_forecast
                plastic_years, plastic_values = plastic_forecast
                
                # Get latest population for forecasts
                latest_pop = df[df['State'] == state]['Population'].iloc[-1]
                
                for i, year in enumerate(waste_years):
                    if i < len(recycling_values) and i < len(plastic_values):
                        combined_data.append({
                            'Year': year,
                            'State': state,
                            'Total_Waste': waste_values[i],
                            'Recycling_Rate': recycling_values[i],
                            'Plastic': plastic_values[i],
                            'Paper': plastic_values[i] * 0.8,  # Estimate
                            'Organic': plastic_values[i] * 1.5,  # Estimate
                            'E_Waste': plastic_values[i] * 0.1,  # Estimate
                            'Population': latest_pop,
                            'Waste_Per_Capita': waste_values[i] / latest_pop,
                            'isForecast': True
                        })
        
        return pd.DataFrame(combined_data)
    except Exception as e:
        return df.copy()  # Return original if error

def process_natural_query(df, query):
    """Process natural language queries for both historical (2020-2023) and forecasted (2024-2030) data
    Always returns tuple (answer, chart) where answer is string and chart is plotly figure or None
    """
    if not query or not query.strip():
        return "Please enter a question about the waste management data.", None
    
    query_lower = query.lower().strip()
    
    # Create combined DataFrame with historical and forecast data
    combined_df = create_combined_dataframe(df)
    
    try:
        # Extract year if mentioned
        year = None
        for y in range(2020, 2031):
            if str(y) in query:
                year = y
                break
        
        # Check for forecast keywords
        forecast_keywords = ['will', 'forecast', 'predict', 'future', 'by 2030', 'until 2030', 'projected']
        is_forecast_query = any(keyword in query_lower for keyword in forecast_keywords) or (year and year >= 2024)
        
        # Extract states mentioned
        states = combined_df['State'].unique()
        mentioned_states = [state for state in states if state.lower() in query_lower]
        
        # Create combined chart from DataFrame
        def create_combined_chart(state, metric, title_suffix=""):
            state_data = combined_df[combined_df['State'] == state].sort_values('Year')
            if state_data.empty:
                return None
            
            fig = go.Figure()
            
            # Historical data
            hist_data = state_data[state_data['isForecast'] == False]
            if not hist_data.empty:
                fig.add_trace(go.Scatter(
                    x=hist_data['Year'], y=hist_data[metric],
                    mode='lines+markers',
                    name='Historical (2020-2023)',
                    line=dict(color='#2E86AB', width=3),
                    marker=dict(size=8)
                ))
            
            # Forecast data
            forecast_data = state_data[state_data['isForecast'] == True]
            if not forecast_data.empty:
                # Connect to last historical point if available
                if not hist_data.empty:
                    last_hist = hist_data.iloc[-1]
                    connection_x = [last_hist['Year']] + list(forecast_data['Year'])
                    connection_y = [last_hist[metric]] + list(forecast_data[metric])
                else:
                    connection_x = list(forecast_data['Year'])
                    connection_y = list(forecast_data[metric])
                
                fig.add_trace(go.Scatter(
                    x=connection_x, y=connection_y,
                    mode='lines+markers',
                    name='Forecast (2024-2030)',
                    line=dict(color='#F18F01', width=3, dash='dash'),
                    marker=dict(size=8, symbol='diamond')
                ))
            
            metric_display = metric.replace('_', ' ').title()
            fig.update_layout(
                title=f'{metric_display} - {state} {title_suffix}',
                xaxis_title='Year',
                yaxis_title=metric_display,
                showlegend=True
            )
            
            # Apply theme
            if st.session_state.dark_mode:
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='#fafafa',
                    title_font_color='#64ffda'
                )
            
            return fig
        
        # Highest/lowest recycling rate queries
        if 'highest' in query_lower and 'recycling' in query_lower:
            if year:
                data = combined_df[combined_df['Year'] == year]
            else:
                # Use latest available year
                latest_year = combined_df['Year'].max()
                data = combined_df[combined_df['Year'] == latest_year]
                year = latest_year
            
            if not data.empty:
                best = data.loc[data['Recycling_Rate'].idxmax()]
                is_forecast = best['isForecast']
                data_type = "forecasted" if is_forecast else "historical"
                verb = "is projected to have" if is_forecast else "had"
                
                answer = f"**{best['State']}** {verb} the highest recycling rate in **{year}** at **{best['Recycling_Rate']:.1f}%** ({data_type})."
                
                fig = px.bar(data.sort_values('Recycling_Rate', ascending=False), 
                            x='State', y='Recycling_Rate', 
                            title=f'Recycling Rates in {year}',
                            color='Recycling_Rate', color_continuous_scale='Greens')
                if st.session_state.dark_mode:
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#fafafa',
                        title_font_color='#64ffda'
                    )
                return answer, fig
            else:
                return "No data or answer available for this query.", None
        
        elif 'lowest' in query_lower and 'recycling' in query_lower:
            if year:
                data = combined_df[combined_df['Year'] == year]
            else:
                latest_year = combined_df['Year'].max()
                data = combined_df[combined_df['Year'] == latest_year]
                year = latest_year
            
            if not data.empty:
                worst = data.loc[data['Recycling_Rate'].idxmin()]
                is_forecast = worst['isForecast']
                data_type = "forecasted" if is_forecast else "historical"
                verb = "is projected to have" if is_forecast else "had"
                
                answer = f"**{worst['State']}** {verb} the lowest recycling rate in **{year}** at **{worst['Recycling_Rate']:.1f}%** ({data_type})."
                
                fig = px.bar(data.sort_values('Recycling_Rate'), 
                            x='State', y='Recycling_Rate', 
                            title=f'Recycling Rates in {year}',
                            color='Recycling_Rate', color_continuous_scale='Reds')
                if st.session_state.dark_mode:
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#fafafa',
                        title_font_color='#64ffda'
                    )
                return answer, fig
            else:
                return "No data or answer available for this query.", None
        
        # Trend queries (including "until 2030")
        elif ('trend' in query_lower or 'until' in query_lower) and mentioned_states:
            state = mentioned_states[0]
            state_data = combined_df[combined_df['State'] == state].sort_values('Year')
            
            if 'plastic' in query_lower:
                answer = f"**Plastic waste trend for {state}:**\n\n"
                
                # Historical data
                hist_data = state_data[state_data['isForecast'] == False]
                if not hist_data.empty:
                    answer += "**Historical (2020-2023):**\n"
                    for _, row in hist_data.iterrows():
                        answer += f"- {row['Year']}: {row['Plastic']:,.0f} tons\n"
                
                # Forecast data
                forecast_data = state_data[state_data['isForecast'] == True]
                if not forecast_data.empty and ('until' in query_lower or is_forecast_query):
                    answer += "\n**Projected (2024-2030):**\n"
                    for _, row in forecast_data.iterrows():
                        answer += f"- {row['Year']}: {row['Plastic']:,.0f} tons (forecasted)\n"
                
                fig = create_combined_chart(state, 'Plastic', '(Historical + Forecast)')
                return answer, fig
            
            elif 'recycling' in query_lower:
                answer = f"**Recycling rate trend for {state}:**\n\n"
                
                # Historical data
                hist_data = state_data[state_data['isForecast'] == False]
                if not hist_data.empty:
                    answer += "**Historical (2020-2023):**\n"
                    for _, row in hist_data.iterrows():
                        answer += f"- {row['Year']}: {row['Recycling_Rate']:.1f}%\n"
                
                # Forecast data
                forecast_data = state_data[state_data['isForecast'] == True]
                if not forecast_data.empty and ('until' in query_lower or is_forecast_query):
                    answer += "\n**Projected (2024-2030):**\n"
                    for _, row in forecast_data.iterrows():
                        answer += f"- {row['Year']}: {row['Recycling_Rate']:.1f}% (forecasted)\n"
                
                fig = create_combined_chart(state, 'Recycling_Rate', '(Historical + Forecast)')
                return answer, fig
        
        # Comparison queries
        elif 'compare' in query_lower and len(mentioned_states) >= 2:
            state1, state2 = mentioned_states[:2]
            
            if year:
                # Specific year comparison
                data1 = combined_df[(combined_df['State'] == state1) & (combined_df['Year'] == year)]
                data2 = combined_df[(combined_df['State'] == state2) & (combined_df['Year'] == year)]
                
                if not data1.empty and not data2.empty:
                    row1, row2 = data1.iloc[0], data2.iloc[0]
                    is_forecast = row1['isForecast']
                    data_type = "Forecasted" if is_forecast else "Historical"
                    
                    if 'recycling' in query_lower:
                        rate1, rate2 = row1['Recycling_Rate'], row2['Recycling_Rate']
                        answer = f"**Recycling Rate Comparison for {year} ({data_type}):**\n"
                        answer += f"- **{state1}**: {rate1:.1f}%\n"
                        answer += f"- **{state2}**: {rate2:.1f}%\n"
                        
                        if rate1 > rate2:
                            answer += f"\n{state1} {'is projected to perform' if is_forecast else 'performed'} {rate1-rate2:.1f} percentage points better than {state2}."
                        else:
                            answer += f"\n{state2} {'is projected to perform' if is_forecast else 'performed'} {rate2-rate1:.1f} percentage points better than {state1}."
                    
                    elif 'waste' in query_lower:
                        waste1, waste2 = row1['Total_Waste'], row2['Total_Waste']
                        answer = f"**Total Waste Comparison for {year} ({data_type}):**\n"
                        answer += f"- **{state1}**: {waste1:,.0f} tons\n"
                        answer += f"- **{state2}**: {waste2:,.0f} tons\n"
                        
                        if waste1 > waste2:
                            answer += f"\n{state1} {'is projected to generate' if is_forecast else 'generated'} {waste1-waste2:,.0f} tons more than {state2}."
                        else:
                            answer += f"\n{state2} {'is projected to generate' if is_forecast else 'generated'} {waste2-waste1:,.0f} tons more than {state1}."
                    
                    # Create comparison chart with combined data
                    comp_data = combined_df[combined_df['State'].isin([state1, state2])]
                    metric = 'Recycling_Rate' if 'recycling' in query_lower else 'Total_Waste'
                    
                    fig = px.line(comp_data, x='Year', y=metric, color='State',
                                 title=f'{metric.replace("_", " ")} Comparison: {state1} vs {state2}', 
                                 markers=True, line_dash='isForecast')
                    
                    if st.session_state.dark_mode:
                        fig.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color='#fafafa',
                            title_font_color='#64ffda'
                        )
                    return answer, fig
                else:
                    return "No data or answer available for this query.", None
            else:
                return "Please specify a year for comparison.", None
        
        # Total waste queries
        elif 'total waste' in query_lower or 'waste generation' in query_lower:
            if year:
                data = combined_df[combined_df['Year'] == year]
            else:
                latest_year = combined_df['Year'].max()
                data = combined_df[combined_df['Year'] == latest_year]
                year = latest_year
            
            if not data.empty:
                is_forecast = data.iloc[0]['isForecast']
                data_type = "forecasted" if is_forecast else "historical"
                
                if mentioned_states:
                    state = mentioned_states[0]
                    state_data = data[data['State'] == state]
                    if not state_data.empty:
                        waste = state_data.iloc[0]['Total_Waste']
                        verb = "is projected to generate" if is_forecast else "generated"
                        answer = f"**{state}** {verb} **{waste:,.0f} tons** of total waste in **{year}** ({data_type})."
                    else:
                        answer = "No data or answer available for this query."
                else:
                    total = data['Total_Waste'].sum()
                    verb = "projected" if is_forecast else "actual"
                    answer = f"**Total {verb} waste generation** across all states in **{year}**: **{total:,.0f} tons** ({data_type})."
                
                fig = px.bar(data.sort_values('Total_Waste', ascending=False), 
                            x='State', y='Total_Waste', 
                            title=f'Total Waste Generation in {year}',
                            color='Total_Waste', color_continuous_scale='Oranges')
                if st.session_state.dark_mode:
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#fafafa',
                        title_font_color='#64ffda'
                    )
                return answer, fig
            else:
                return "No data or answer available for this query.", None
        
        else:
            return "I can help you analyze both historical (2020-2023) and forecasted (2024-2030) data. Try asking about recycling rates, waste trends, state comparisons, or future projections.", None
            
    except Exception as e:
        return "No data or answer available for this query.", None

def main():
    # Metric mapping for readable labels
    metric_mapping = {
        'Total Waste': 'Total_Waste',
        'Recycling Rate': 'Recycling_Rate', 
        'Waste Per Capita': 'Waste_Per_Capita',
        'E-Waste': 'E_Waste'
    }
    
    # Reverse mapping for display
    display_mapping = {v: k for k, v in metric_mapping.items()}
    
    # Header
    st.markdown('<div class="main-header">🌍 ECOTRACK</div>', unsafe_allow_html=True)
    
    subtitle_color = "#64ffda" if st.session_state.dark_mode else "#28a745"
    context_color = "#fafafa" if st.session_state.dark_mode else "#6c757d"
    
    st.markdown(f'<p style="text-align: center; font-size: 1.3rem; color: {subtitle_color}; margin-bottom: 1rem; font-weight: 600;">Transform waste data into environmental action</p>', unsafe_allow_html=True)
    st.markdown(f'<p style="text-align: center; font-size: 1rem; color: {context_color}; font-style: italic; margin-bottom: 2rem;">Analyzing waste management across 15 major Indian states</p>', unsafe_allow_html=True)
    
    # Load data
    df = load_data()
    if df is None:
        st.stop()
    
    # Key metrics
    try:
        latest = df[df['Year'] == df['Year'].max()]
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_waste = latest['Total_Waste'].sum() / 1e6
            st.markdown(f"""
            <div class="metric-card">
                <h3>{total_waste:.1f}M</h3>
                <p>Total Waste (tons)</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col2:
            avg_recycling = latest['Recycling_Rate'].mean()
            st.markdown(f"""
            <div class="metric-card">
                <h3>{avg_recycling:.1f}%</h3>
                <p>Avg Recycling Rate</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col3:
            total_pop = latest['Population'].sum() / 1e6
            st.markdown(f"""
            <div class="metric-card">
                <h3>{total_pop:.0f}M</h3>
                <p>Total Population</p>
            </div>
            """, unsafe_allow_html=True)
        
        with col4:
            avg_per_capita = latest['Waste_Per_Capita'].mean()
            st.markdown(f"""
            <div class="metric-card">
                <h3>{avg_per_capita:.3f}</h3>
                <p>Waste per Capita</p>
            </div>
            """, unsafe_allow_html=True)
    except Exception as e:
        st.error(f"Error displaying metrics: {str(e)}")
    
    st.divider()
    
    # Sidebar controls
    st.sidebar.header("🎛️ Analytics Controls")
    st.sidebar.markdown("**Configure your analysis**")
    
    # Data filtering section
    st.sidebar.subheader("📊 Data Filters")
    
    # Year range selector
    year_range = st.sidebar.slider(
        "Select Year Range",
        min_value=int(df['Year'].min()),
        max_value=int(df['Year'].max()),
        value=(int(df['Year'].min()), int(df['Year'].max())),
        help="Filter data by year range"
    )
    
    # Metric filter
    metric_filter = st.sidebar.selectbox(
        "Focus Metric",
        ['All Metrics', 'High Recycling (>35%)', 'Low Recycling (<25%)', 'High Waste (>25M tons)'],
        help="Filter states by performance criteria"
    )
    
    try:
        # Apply filters
        filtered_df = df[(df['Year'] >= year_range[0]) & (df['Year'] <= year_range[1])]
        
        if metric_filter == 'High Recycling (>35%)':
            latest_year = filtered_df['Year'].max()
            high_recycling_states = filtered_df[filtered_df['Year'] == latest_year]
            high_recycling_states = high_recycling_states[high_recycling_states['Recycling_Rate'] > 35]['State'].tolist()
            available_states = high_recycling_states
        elif metric_filter == 'Low Recycling (<25%)':
            latest_year = filtered_df['Year'].max()
            low_recycling_states = filtered_df[filtered_df['Year'] == latest_year]
            low_recycling_states = low_recycling_states[low_recycling_states['Recycling_Rate'] < 25]['State'].tolist()
            available_states = low_recycling_states
        elif metric_filter == 'High Waste (>25M tons)':
            latest_year = filtered_df['Year'].max()
            high_waste_states = filtered_df[filtered_df['Year'] == latest_year]
            high_waste_states = high_waste_states[high_waste_states['Total_Waste'] > 25000000]['State'].tolist()
            available_states = high_waste_states
        else:
            available_states = filtered_df['State'].unique().tolist()
        
        selected_states = st.sidebar.multiselect(
            "Select Indian States", 
            available_states, 
            default=available_states[:3] if len(available_states) >= 3 else available_states,
            help="Choose states for comparative analysis"
        )
        
        # Update df to use filtered data
        df = filtered_df
        
    except Exception as e:
        st.sidebar.error(f"Error loading states: {str(e)}")
        selected_states = []
    
    # Export section
    st.sidebar.subheader("📥 Export Options")
    
    if selected_states and len(selected_states) > 0:
        if st.sidebar.button("📊 Export Comparison Table", use_container_width=True):
            try:
                latest_year = df['Year'].max()
                comparison_table = create_comparison_table(df, selected_states, latest_year)
                csv = comparison_table.to_csv(index=False)
                st.sidebar.download_button(
                    label="💾 Download CSV",
                    data=csv,
                    file_name=f"waste_comparison_{latest_year}.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            except Exception as e:
                st.sidebar.error("Export failed")
    
    # Main tabs
    tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
        "📊 Overview", "📈 Trends", "🥧 Composition", "🧠 Smart Insights", "💬 Ask Analytics", "🔮 Forecasting"
    ])
    
    with tab1:
        st.header("📊 Performance Overview")
        
        if df is not None and not df.empty:
            col1, col2 = st.columns(2)
            
            with col1:
                try:
                    waste_chart = create_waste_chart(df)
                    if waste_chart:
                        st.plotly_chart(waste_chart, use_container_width=True)
                    else:
                        st.error("Unable to create waste chart")
                except Exception as e:
                    st.error(f"Error creating waste chart: {str(e)}")
            
            with col2:
                try:
                    recycling_chart = create_recycling_chart(df)
                    if recycling_chart:
                        st.plotly_chart(recycling_chart, use_container_width=True)
                    else:
                        st.error("Unable to create recycling chart")
                except Exception as e:
                    st.error(f"Error creating recycling chart: {str(e)}")
            
            # Matplotlib comparison
            st.subheader("📈 Detailed Analysis")
            try:
                matplotlib_chart = create_matplotlib_chart(df)
                if matplotlib_chart:
                    st.image(matplotlib_chart, use_container_width=True)
                else:
                    st.info("Detailed analysis chart not available")
            except Exception as e:
                st.error(f"Error creating detailed chart: {str(e)}")
        else:
            st.error("No data available for performance overview")
    
    with tab2:
        st.header("📈 Trend & Comparative Analysis")
        
        # Analysis type selector
        analysis_type = st.radio(
            "Select Analysis Type:",
            ["📈 Time Series Trends", "📊 State Comparisons", "🔄 Multi-Metric Analysis"],
            horizontal=True,
            key="trends analysis type radio"
        )
        
        if analysis_type == "📈 Time Series Trends":
            st.subheader("Time Series Analysis (2020-2023)")
            
            col1, col2, col3 = st.columns([2, 1, 1])
            with col1:
                trend_metric = st.selectbox(
                    "Select Metric", 
                    ['Total Waste', 'Recycling Rate', 'Waste Per Capita', 'Plastic', 'Paper', 'Organic', 'E-Waste'],
                    help="Choose metric for trend analysis",
                    key="trend metric selectbox"
                )
            with col2:
                trend_states = st.multiselect(
                    "Select States", 
                    df['State'].unique(),
                    default=selected_states[:3] if selected_states else df['State'].unique()[:3],
                    key="trend states multiselect"
                )
            with col3:
                show_growth = st.checkbox("Show Growth Rate", value=False, key="trend show growth checkbox")
            
            if trend_states:
                # Map display name to column name
                actual_metric = metric_mapping.get(trend_metric, trend_metric)
                trend_data = df[df['State'].isin(trend_states)]
                
                # Create trend chart
                fig = px.line(trend_data, x='Year', y=actual_metric, color='State',
                             title=f'{trend_metric} Trends (2020-2023)',
                             markers=True, line_shape='spline')
                
                # Apply theme
                if st.session_state.dark_mode:
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#fafafa',
                        title_font_color='#64ffda'
                    )
                
                fig.update_traces(line=dict(width=3), marker=dict(size=8))
                st.plotly_chart(fig, use_container_width=True)
                
                # Growth rate analysis
                if show_growth:
                    st.subheader("📊 Growth Rate Analysis")
                    growth_data = []
                    for state in trend_states:
                        state_data = trend_data[trend_data['State'] == state].sort_values('Year')
                        if len(state_data) >= 2:
                            first_val = state_data.iloc[0][actual_metric]
                            last_val = state_data.iloc[-1][actual_metric]
                            growth_rate = ((last_val - first_val) / first_val) * 100
                            growth_data.append({'State': state, 'Growth Rate (%)': f"{growth_rate:.1f}%"})
                    
                    if growth_data:
                        growth_df = pd.DataFrame(growth_data)
                        st.dataframe(growth_df, use_container_width=True, hide_index=True)
        
        elif analysis_type == "📊 State Comparisons":
            st.subheader("State-wise Comparative Analysis")
            
            col1, col2, col3 = st.columns(3)
            with col1:
                comp_year = st.selectbox("Select Year", sorted(df['Year'].unique(), reverse=True), key="comparison year selectbox")
            with col2:
                comp_metric = st.selectbox(
                    "Comparison Metric", 
                    ['Total Waste', 'Recycling Rate', 'Waste Per Capita'],
                    help="Choose metric for state comparison",
                    key="comparison metric selectbox"
                )
            with col3:
                chart_type = st.selectbox("Chart Type", ["Bar Chart", "Column Chart"], key="comparison chart type selectbox")
            
            # Map display name to column name
            actual_comp_metric = metric_mapping.get(comp_metric, comp_metric)
            comp_data = df[df['Year'] == comp_year].sort_values(actual_comp_metric, ascending=False)
            
            # Create comparison chart
            if chart_type == "Bar Chart":
                fig = px.bar(comp_data, x=actual_comp_metric, y='State', 
                           title=f'{comp_metric} by State ({comp_year})',
                           color=actual_comp_metric, color_continuous_scale='Viridis', orientation='h')
            else:
                fig = px.bar(comp_data, x='State', y=actual_comp_metric,
                           title=f'{comp_metric} by State ({comp_year})',
                           color=actual_comp_metric, color_continuous_scale='Viridis')
                fig.update_layout(xaxis_tickangle=-45)
            
            # Apply theme
            if st.session_state.dark_mode:
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='#fafafa',
                    title_font_color='#64ffda'
                )
            
            st.plotly_chart(fig, use_container_width=True)
            
            # Top performers table with performance indicators
            st.subheader("🏆 Performance Rankings")
            try:
                if 'Recycling_Status' in comp_data.columns:
                    ranking_df = comp_data[['State', actual_comp_metric, 'Recycling_Status']].copy()
                    ranking_df['Rank'] = range(1, len(ranking_df) + 1)
                    ranking_df = ranking_df[['Rank', 'State', actual_comp_metric, 'Recycling_Status']]
                    ranking_df.columns = ['Rank', 'State', comp_metric, 'Performance Status']
                else:
                    ranking_df = comp_data[['State', actual_comp_metric]].copy()
                    ranking_df['Rank'] = range(1, len(ranking_df) + 1)
                    ranking_df = ranking_df[['Rank', 'State', actual_comp_metric]]
                    ranking_df.columns = ['Rank', 'State', comp_metric]
                st.dataframe(ranking_df, use_container_width=True, hide_index=True)
            except:
                st.info("Rankings table not available")
            
            # Side-by-side comparison table
            if selected_states and len(selected_states) >= 2:
                st.subheader("📊 Side-by-Side Comparison")
                try:
                    comparison_table = create_comparison_table(df, selected_states[:4], comp_year)
                    st.dataframe(comparison_table, use_container_width=True, hide_index=True)
                except:
                    st.info("Comparison table not available for selected data")
        
        elif analysis_type == "🔄 Multi-Metric Analysis":
            st.subheader("Multi-Metric Comparative Dashboard")
            
            if selected_states:
                multi_year = st.selectbox("Select Year for Analysis", sorted(df['Year'].unique(), reverse=True), key="multi metric year selectbox")
                multi_data = df[(df['Year'] == multi_year) & (df['State'].isin(selected_states))]
                
                # Create subplot with multiple metrics
                col1, col2 = st.columns(2)
                
                with col1:
                    # Waste vs Recycling scatter
                    fig1 = px.scatter(multi_data, x='Total_Waste', y='Recycling_Rate', 
                                    color='State', size='Population',
                                    title=f'Waste vs Recycling Performance ({multi_year})',
                                    hover_data=['Waste_Per_Capita'])
                    
                    if st.session_state.dark_mode:
                        fig1.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color='#fafafa',
                            title_font_color='#64ffda'
                        )
                    
                    st.plotly_chart(fig1, use_container_width=True)
                
                with col2:
                    # Waste composition stacked bar
                    waste_types = ['Plastic', 'Paper', 'Organic', 'E_Waste']
                    fig2 = px.bar(multi_data, x='State', y=waste_types,
                                title=f'Waste Composition by State ({multi_year})',
                                color_discrete_sequence=px.colors.qualitative.Set3)
                    
                    if st.session_state.dark_mode:
                        fig2.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color='#fafafa',
                            title_font_color='#64ffda'
                        )
                    
                    fig2.update_layout(xaxis_tickangle=-45)
                    st.plotly_chart(fig2, use_container_width=True)
                
                # Summary metrics table
                st.subheader("📋 Summary Metrics")
                summary_cols = ['State', 'Total_Waste', 'Recycling_Rate', 'Waste_Per_Capita']
                summary_df = multi_data[summary_cols].copy()
                summary_df['Total_Waste'] = summary_df['Total_Waste'].apply(lambda x: f"{x:,.0f}")
                summary_df['Recycling_Rate'] = summary_df['Recycling_Rate'].apply(lambda x: f"{x:.1f}%")
                summary_df['Waste_Per_Capita'] = summary_df['Waste_Per_Capita'].apply(lambda x: f"{x:.3f}")
                st.dataframe(summary_df, use_container_width=True, hide_index=True)
            else:
                st.warning("⚠️ Please select states in the sidebar for multi-metric analysis.")
    
    with tab3:
        st.header("🥧 Waste Composition Analysis")
        
        # Composition analysis type selector
        comp_analysis = st.radio(
            "Select Analysis Type:",
            ["🥧 Single State Breakdown", "🔄 Multi-State Comparison", "📈 Composition Trends"],
            horizontal=True,
            key="composition analysis type radio"
        )
        
        if comp_analysis == "🥧 Single State Breakdown":
            col1, col2 = st.columns([1, 1])
            
            with col1:
                composition_state = st.selectbox("Select State", df['State'].unique(), key="composition state selectbox")
                composition_year = st.selectbox("Select Year", sorted(df['Year'].unique(), reverse=True), key="composition year selectbox")
            
            with col2:
                chart_style = st.selectbox("Chart Style", ["Pie Chart", "Donut Chart", "Bar Chart"], key="composition chart style selectbox")
            
            state_data = df[(df['State'] == composition_state) & (df['Year'] == composition_year)]
            
            if not state_data.empty:
                data = state_data.iloc[0]
                waste_types = ['Plastic', 'Paper', 'Organic', 'E_Waste']
                values = [data[wtype] for wtype in waste_types]
                labels = ['Plastic', 'Paper', 'Organic', 'E-Waste']
                
                col1, col2 = st.columns(2)
                
                with col1:
                    if chart_style == "Pie Chart":
                        fig = px.pie(values=values, names=labels,
                                   title=f'Waste Composition - {composition_state} ({composition_year})',
                                   color_discrete_sequence=px.colors.qualitative.Set3)
                    elif chart_style == "Donut Chart":
                        fig = px.pie(values=values, names=labels,
                                   title=f'Waste Composition - {composition_state} ({composition_year})',
                                   color_discrete_sequence=px.colors.qualitative.Set3,
                                   hole=0.4)
                    else:  # Bar Chart
                        comp_df = pd.DataFrame({'Waste Type': labels, 'Amount': values})
                        fig = px.bar(comp_df, x='Waste Type', y='Amount',
                                   title=f'Waste Composition - {composition_state} ({composition_year})',
                                   color='Waste Type', color_discrete_sequence=px.colors.qualitative.Set3)
                    
                    # Apply theme
                    if st.session_state.dark_mode:
                        fig.update_layout(
                            plot_bgcolor='rgba(0,0,0,0)',
                            paper_bgcolor='rgba(0,0,0,0)',
                            font_color='#fafafa',
                            title_font_color='#64ffda'
                        )
                    
                    st.plotly_chart(fig, use_container_width=True)
                
                with col2:
                    st.subheader(f"📊 Detailed Breakdown")
                    composition_df = pd.DataFrame({
                        'Waste Type': labels,
                        'Amount (tons)': [f"{val:,.0f}" for val in values],
                        'Percentage': [f"{(val/sum(values)*100):.1f}%" for val in values]
                    })
                    st.dataframe(composition_df, use_container_width=True, hide_index=True)
                    
                    # Key insights
                    max_waste = max(values)
                    max_type = labels[values.index(max_waste)]
                    st.info(f"📊 **Dominant waste type:** {max_type} ({(max_waste/sum(values)*100):.1f}%)")
        
        elif comp_analysis == "🔄 Multi-State Comparison":
            st.subheader("Cross-State Composition Comparison")
            
            col1, col2 = st.columns([2, 1])
            with col1:
                comp_states = st.multiselect(
                    "Select States for Comparison",
                    df['State'].unique(),
                    default=selected_states[:4] if selected_states else df['State'].unique()[:4],
                    key="composition comparison states multiselect"
                )
            with col2:
                comp_year_multi = st.selectbox("Year", sorted(df['Year'].unique(), reverse=True), key="composition multi year selectbox")
            
            if comp_states:
                multi_comp_data = df[(df['State'].isin(comp_states)) & (df['Year'] == comp_year_multi)]
                
                # Stacked bar chart
                waste_categories = ['Plastic', 'Paper', 'Organic', 'E_Waste']
                fig = px.bar(multi_comp_data, x='State', y=waste_categories,
                           title=f'Waste Composition Comparison ({comp_year_multi})',
                           color_discrete_sequence=px.colors.qualitative.Set3)
                
                # Apply theme
                if st.session_state.dark_mode:
                    fig.update_layout(
                        plot_bgcolor='rgba(0,0,0,0)',
                        paper_bgcolor='rgba(0,0,0,0)',
                        font_color='#fafafa',
                        title_font_color='#64ffda'
                    )
                
                fig.update_layout(xaxis_tickangle=-45)
                st.plotly_chart(fig, use_container_width=True)
                
                # Percentage comparison table
                st.subheader("📊 Percentage Breakdown by State")
                pct_data = []
                for _, row in multi_comp_data.iterrows():
                    total = row['Total_Waste']
                    pct_data.append({
                        'State': row['State'],
                        'Plastic %': f"{(row['Plastic']/total*100):.1f}%",
                        'Paper %': f"{(row['Paper']/total*100):.1f}%",
                        'Organic %': f"{(row['Organic']/total*100):.1f}%",
                        'E-Waste %': f"{(row['E_Waste']/total*100):.1f}%"
                    })
                
                pct_df = pd.DataFrame(pct_data)
                st.dataframe(pct_df, use_container_width=True, hide_index=True)
        
        elif comp_analysis == "📈 Composition Trends":
            st.subheader("Waste Category Trends Over Time")
            
            col1, col2 = st.columns(2)
            with col1:
                trend_state = st.selectbox("Select State", df['State'].unique(), key="composition trend state selectbox")
            with col2:
                waste_category = st.selectbox("Waste Category", ['Plastic', 'Paper', 'Organic', 'E-Waste'], key="composition waste category selectbox")
            
            trend_data = df[df['State'] == trend_state]
            
            # Map display name to column name for waste category
            actual_waste_category = metric_mapping.get(waste_category, waste_category)
            
            # Line chart for category trend
            fig = px.line(trend_data, x='Year', y=actual_waste_category,
                         title=f'{waste_category} Waste Trend - {trend_state} (2020-2023)',
                         markers=True, line_shape='spline')
            
            # Apply theme
            if st.session_state.dark_mode:
                fig.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='#fafafa',
                    title_font_color='#64ffda'
                )
            
            fig.update_traces(line=dict(width=4, color='#ff6b6b'), marker=dict(size=10))
            st.plotly_chart(fig, use_container_width=True)
            
            # All categories trend
            st.subheader("🔄 All Categories Trend")
            
            # Melt data for multi-line chart
            trend_melted = trend_data.melt(
                id_vars=['Year'], 
                value_vars=['Plastic', 'Paper', 'Organic', 'E_Waste'],
                var_name='Waste Type', 
                value_name='Amount'
            )
            
            fig2 = px.line(trend_melted, x='Year', y='Amount', color='Waste Type',
                          title=f'All Waste Categories Trend - {trend_state}',
                          markers=True)
            
            # Apply theme
            if st.session_state.dark_mode:
                fig2.update_layout(
                    plot_bgcolor='rgba(0,0,0,0)',
                    paper_bgcolor='rgba(0,0,0,0)',
                    font_color='#fafafa',
                    title_font_color='#64ffda'
                )
            
            fig2.update_traces(line=dict(width=3), marker=dict(size=8))
            st.plotly_chart(fig2, use_container_width=True)
    
    with tab4:
        st.header("🧠 Smart Summaries & Insights")
        
        col1, col2, col3 = st.columns([1, 2, 1])
        with col2:
            if st.button("🚀 Generate Executive Summary", use_container_width=True, type="primary", key="generate insights button"):
                with st.spinner("Analyzing data and generating insights..."):
                    display_insights_section(df)
            else:
                st.info("📊 Click the button above to generate intelligent insights from your waste management data.")
        
    
    with tab5:
        st.header("💬 Conversational Analytics")
        st.markdown("Ask questions about both **historical data (2020-2023)** and **forecasted data (2024-2030)**")
        
        # Query input
        user_query = st.text_input(
            "📝 Your Question:",
            placeholder="e.g., Which state will have the highest recycling rate in 2027?",
            help="Ask about historical data (2020-2023) or forecasted data (2024-2030)",
            key="conversational query input"
        )
        
        if user_query:
            with st.spinner("Analyzing your question..."):
                answer, chart = process_natural_query(df, user_query)
                
                # Display answer
                if st.session_state.dark_mode:
                    answer_bg = "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)"
                    answer_color = "#fafafa"
                    answer_border = "2px solid #64ffda"
                else:
                    answer_bg = "linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%)"
                    answer_color = "#1b5e20"
                    answer_border = "2px solid #4caf50"
                
                st.markdown(f"""
                <div style='background: {answer_bg}; color: {answer_color}; 
                            padding: 1.5rem; border-radius: 10px; 
                            border: {answer_border}; margin: 1rem 0;'>
                    <h4>🤖 Answer:</h4>
                    <p style='margin: 0; font-size: 1.1rem;'>{answer}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Display supporting chart if available
                if chart:
                    st.plotly_chart(chart, use_container_width=True)
        
        # Example queries
        st.markdown("---")
        st.markdown("**💡 Try these example questions:**")
        st.markdown("*Ask about both historical (2020-2023) and forecasted (2024-2030) data*")
        
        example_queries = [
            "Which state had the highest recycling rate in 2023?",
            "Show me the trend of plastic waste in Tamil Nadu until 2030",
            "Compare total waste in Maharashtra and Gujarat for 2025",
            "Which state generated the most plastic waste in 2022?",
            "Show recycling trends for Karnataka with forecasts",
            "Which state will produce the highest e-waste in 2026?",
            "Plot the paper waste trend for West Bengal until 2030",
            "Predict total waste for Uttar Pradesh in 2028"
        ]
        
        cols = st.columns(2)
        for i, example in enumerate(example_queries):
            with cols[i % 2]:
                if st.button(f"📝 {example}", key=f"example_{i}", use_container_width=True):
                    # Set the query and trigger processing
                    st.session_state['conversational_query'] = example
                    st.rerun()
        
        # Process example query if set
        if 'conversational_query' in st.session_state:
            example_query = st.session_state['conversational_query']
            del st.session_state['conversational_query']  # Clear after use
            
            with st.spinner("Analyzing your question..."):
                answer, chart = process_natural_query(df, example_query)
                
                # Display answer
                if st.session_state.dark_mode:
                    answer_bg = "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)"
                    answer_color = "#fafafa"
                    answer_border = "2px solid #64ffda"
                else:
                    answer_bg = "linear-gradient(135deg, #e8f5e8 0%, #c8e6c9 100%)"
                    answer_color = "#1b5e20"
                    answer_border = "2px solid #4caf50"
                
                st.markdown(f"""
                <div style='background: {answer_bg}; color: {answer_color}; 
                            padding: 1.5rem; border-radius: 10px; 
                            border: {answer_border}; margin: 1rem 0;'>
                    <h4>🤖 Answer:</h4>
                    <p style='margin: 0; font-size: 1.1rem;'>{answer}</p>
                </div>
                """, unsafe_allow_html=True)
                
                # Display supporting chart if available
                if chart:
                    st.plotly_chart(chart, use_container_width=True)
    
    with tab6:
        st.header("🔮 Forecasting & Predictions")
        st.markdown("Adaptive forecasting system that works with available historical data to predict future trends.")
        
        # Simplified controls
        col1, col2, col3 = st.columns([2, 1, 1])
        
        with col1:
            forecast_states = st.multiselect(
                "Select States for Forecasting",
                df['State'].unique(),
                default=selected_states[:3] if selected_states else df['State'].unique()[:3],
                key="adaptive forecast states multiselect"
            )
        
        with col2:
            forecast_metric = st.selectbox(
                "Forecast Metric",
                ['Total Waste', 'Recycling Rate'],
                key="adaptive forecast metric selectbox"
            )
        
        with col3:
            single_state_view = st.selectbox(
                "Focus on State",
                ['All States'] + list(df['State'].unique()),
                key="adaptive single state selectbox"
            )
        
        if forecast_states:
            # Generate forecasts section
            st.subheader("📊 Adaptive Forecast Summaries")
            
            # Display forecast summaries in cards
            if st.session_state.dark_mode:
                card_bg = "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)"
                card_color = "#fafafa"
                card_border = "2px solid #64ffda"
                shadow = "0 0 20px rgba(100, 255, 218, 0.3)"
            else:
                card_bg = "linear-gradient(135deg, #e8f4fd 0%, #c3e9ff 100%)"
                card_color = "#1565c0"
                card_border = "2px solid #2196f3"
                shadow = "0 4px 12px rgba(33, 150, 243, 0.2)"
            
            cols = st.columns(min(len(forecast_states), 3))
            for i, state in enumerate(forecast_states):
                with cols[i % len(cols)]:
                    summary = generate_adaptive_summary(df, state)
                    st.markdown(f"""
                    <div style='background: {card_bg}; color: {card_color}; 
                                padding: 1.5rem; border-radius: 10px; 
                                border: {card_border}; box-shadow: {shadow}; 
                                margin-bottom: 1rem; min-height: 120px;'>
                        <h4 style='margin-bottom: 0.5rem;'>🔮 {state}</h4>
                        <p style='margin: 0; font-size: 0.9rem; line-height: 1.4;'>{summary}</p>
                    </div>
                    """, unsafe_allow_html=True)
            
            # Forecast charts section
            st.subheader("📈 Adaptive Forecast Visualizations")
            
            actual_forecast_metric = metric_mapping.get(forecast_metric, forecast_metric)
            
            if single_state_view != 'All States':
                # Single state detailed view
                st.subheader(f"🔍 Detailed Forecast - {single_state_view}")
                adaptive_chart = create_adaptive_forecast_chart(df, single_state_view, actual_forecast_metric)
                if adaptive_chart:
                    st.plotly_chart(adaptive_chart, use_container_width=True)
                else:
                    st.info(f"📊 No historical data available for {single_state_view} to generate forecast.")
            else:
                # All states view
                for state in forecast_states:
                    adaptive_chart = create_adaptive_forecast_chart(df, state, actual_forecast_metric)
                    if adaptive_chart:
                        st.plotly_chart(adaptive_chart, use_container_width=True)
                    # No warning - chart will show whatever data is available
            

            
            # Adaptive insights
            st.subheader("💡 Adaptive Forecast Insights")
            
            insights = []
            
            for state in forecast_states:
                # Get adaptive forecasts
                waste_hist, waste_vals, waste_forecast = create_adaptive_forecast(df, state, 'Total_Waste')
                recycling_hist, recycling_vals, recycling_forecast = create_adaptive_forecast(df, state, 'Recycling_Rate')
                
                if waste_hist is not None and recycling_hist is not None:
                    # Get current values
                    current_waste = waste_vals[-1] if len(waste_vals) > 0 else 0
                    current_recycling = recycling_vals[-1] if len(recycling_vals) > 0 else 0
                    
                    # Analyze forecasts if available
                    if waste_forecast and recycling_forecast:
                        waste_years, waste_values = waste_forecast
                        recycling_years, recycling_values = recycling_forecast
                        
                        if len(waste_values) > 0 and len(recycling_values) > 0:
                            # Get end projections
                            end_waste = waste_values[-1]
                            end_recycling = recycling_values[-1]
                            end_year = max(waste_years[-1], recycling_years[-1])
                            
                            # Calculate changes
                            if current_waste > 0:
                                waste_change = ((end_waste - current_waste) / current_waste) * 100
                                if abs(waste_change) > 8:
                                    direction = "increase" if waste_change > 0 else "decrease"
                                    insights.append(f"📈 **{state}** waste generation projected to {direction} by {abs(waste_change):.1f}% by {int(end_year)}.")
                            
                            recycling_change = end_recycling - current_recycling
                            if abs(recycling_change) > 3:
                                direction = "improve" if recycling_change > 0 else "decline"
                                insights.append(f"♻️ **{state}** recycling rate expected to {direction} by {abs(recycling_change):.1f} percentage points.")
                            
                            # Environmental benchmarks
                            if end_recycling > 70:
                                insights.append(f"🌱 **{state}** projected to achieve excellent recycling performance ({end_recycling:.1f}%) by {int(end_year)}.")
                            elif waste_change > 40:
                                insights.append(f"⚠️ **{state}** may face waste management challenges with {waste_change:.1f}% growth.")
                    
                    # Data availability insights
                    data_years = len(waste_hist) if waste_hist is not None else 0
                    if data_years == 1:
                        insights.append(f"📊 **{state}** forecast based on limited data - projections are conservative estimates.")
                    elif data_years >= 3:
                        insights.append(f"📈 **{state}** forecast based on {data_years} years of data - high confidence projections.")
            
            if insights:
                for insight in insights:
                    st.info(insight)
            else:
                st.info("📊 Adaptive forecasting system ready - forecasts will adjust based on available data for each state.")
        
        else:
            st.warning("⚠️ Please select at least one state for adaptive forecasting analysis.")
    
    # Footer
    if st.session_state.dark_mode:
        footer_bg = "linear-gradient(135deg, #1a1a2e 0%, #16213e 100%)"
        footer_color = "#64ffda"
        footer_border = "2px solid #64ffda"
    else:
        footer_bg = "linear-gradient(135deg, #e3f2fd 0%, #bbdefb 100%)"
        footer_color = "#1565c0"
        footer_border = "2px solid #2196f3"
    
    st.divider()
    st.markdown(f"""
    <div style='text-align: center; background: {footer_bg}; 
                color: {footer_color}; padding: 2rem; border-radius: 15px; 
                margin-top: 2rem; border: {footer_border};
                box-shadow: 0 4px 12px rgba(0,0,0,0.1);'>
        <h3>🌍 ECOTRACK - Environmental Intelligence for India</h3>
        <p><strong>Transform environmental data into environmental action</strong></p>
        <p>Analyzing waste management across 15 major Indian states</p>
        <p><em>Built with Streamlit • Matplotlib • NumPy • Plotly</em></p>
    </div>
    """, unsafe_allow_html=True)

if __name__ == "__main__":
    main()