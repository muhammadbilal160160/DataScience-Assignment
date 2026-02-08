"""
Visualization Module
Creates all required plots and charts for the audit report
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import folium
from folium import plugins
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Set style
sns.set_style("whitegrid")
plt.rcParams['figure.figsize'] = (12, 6)


class CongestionVisualizer:
    """Create all visualizations for the congestion pricing audit"""
    
    def __init__(self, output_dir='outputs/figures'):
        from pathlib import Path
        self.output_dir = Path(output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
    def plot_border_effect_choropleth(self, border_comparison_df, zone_coordinates=None):
        """
        Create choropleth map showing % change in dropoffs at border zones
        """
        
        logger.info("Creating Border Effect Choropleth...")
        
        # Create Folium map centered on Manhattan
        m = folium.Map(
            location=[40.7589, -73.9851],  # Midtown Manhattan
            zoom_start=12,
            tiles='OpenStreetMap'
        )
        
        # Add markers for each border zone
        for idx, row in border_comparison_df.iterrows():
            location_id = idx
            pct_change = row['pct_change']
            
            # Color based on change (red = increase, blue = decrease)
            if pct_change > 0:
                color = 'red'
                icon = 'arrow-up'
            else:
                color = 'blue'
                icon = 'arrow-down'
            
            # Approximate coordinates (you'd get real ones from taxi zone shapefile)
            # For demo, using random coordinates near 60th street
            lat = 40.76 + np.random.uniform(-0.01, 0.01)
            lon = -73.97 + np.random.uniform(-0.02, 0.02)
            
            folium.Marker(
                location=[lat, lon],
                popup=f"Zone {location_id}<br>Change: {pct_change:.1f}%<br>2024: {row['2024_dropoffs']:.0f}<br>2025: {row['2025_dropoffs']:.0f}",
                icon=folium.Icon(color=color, icon=icon),
                tooltip=f"Zone {location_id}: {pct_change:+.1f}%"
            ).add_to(m)
        
        # Add legend
        legend_html = '''
        <div style="position: fixed; bottom: 50px; left: 50px; width: 200px; height: 90px; 
        background-color: white; border:2px solid grey; z-index:9999; font-size:14px;
        padding: 10px">
        <b>Border Effect</b><br>
        <i class="fa fa-arrow-up" style="color:red"></i> Increase in dropoffs<br>
        <i class="fa fa-arrow-down" style="color:blue"></i> Decrease in dropoffs
        </div>
        '''
        m.get_root().html.add_child(folium.Element(legend_html))
        
        # Save map
        map_path = self.output_dir / 'border_effect_map.html'
        m.save(str(map_path))
        logger.info(f"✓ Border effect map saved: {map_path}")
        
        return m
    
    def plot_velocity_heatmap(self, speed_data_2024, speed_data_2025):
        """
        Create side-by-side heatmaps of average trip speed
        Axes: Hour of Day (X) vs Day of Week (Y)
        """
        
        logger.info("Creating Congestion Velocity Heatmaps...")
        
        # Create subplots
        fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(16, 6))
        
        # 2024 Heatmap
        sns.heatmap(
            speed_data_2024,
            ax=ax1,
            cmap='RdYlGn',
            annot=True,
            fmt='.1f',
            cbar_kws={'label': 'Avg Speed (MPH)'},
            vmin=5,
            vmax=25
        )
        ax1.set_title('Q1 2024 - Average Trip Speed', fontsize=14, fontweight='bold')
        ax1.set_xlabel('Hour of Day')
        ax1.set_ylabel('Day of Week')
        
        # 2025 Heatmap
        sns.heatmap(
            speed_data_2025,
            ax=ax2,
            cmap='RdYlGn',
            annot=True,
            fmt='.1f',
            cbar_kws={'label': 'Avg Speed (MPH)'},
            vmin=5,
            vmax=25
        )
        ax2.set_title('Q1 2025 - Average Trip Speed (Post-Toll)', fontsize=14, fontweight='bold')
        ax2.set_xlabel('Hour of Day')
        ax2.set_ylabel('Day of Week')
        
        plt.tight_layout()
        
        filepath = self.output_dir / 'velocity_heatmaps.png'
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        logger.info(f"✓ Velocity heatmaps saved: {filepath}")
        
        plt.close()
        
        return fig
    
    def plot_tip_crowding_analysis(self, monthly_data):
        """
        Dual-axis chart: Bar (avg surcharge) + Line (avg tip %)
        """
        
        logger.info("Creating Tip Crowding Out Analysis...")
        
        fig = make_subplots(specs=[[{"secondary_y": True}]])
        
        # Bar chart - Average surcharge
        fig.add_trace(
            go.Bar(
                x=monthly_data['month'],
                y=monthly_data['avg_surcharge'],
                name='Avg Congestion Surcharge',
                marker_color='indianred'
            ),
            secondary_y=False
        )
        
        # Line chart - Tip percentage
        fig.add_trace(
            go.Scatter(
                x=monthly_data['month'],
                y=monthly_data['avg_tip_pct'],
                name='Avg Tip %',
                mode='lines+markers',
                marker=dict(size=8),
                line=dict(color='royalblue', width=3)
            ),
            secondary_y=True
        )
        
        # Add vertical line for implementation date (January 5)
        fig.add_vline(
            x=0.5,  # Between Dec and Jan
            line_dash="dash",
            line_color="green",
            annotation_text="Toll Implemented (Jan 5)",
            annotation_position="top"
        )
        
        fig.update_xaxes(title_text="Month (2025)")
        fig.update_yaxes(title_text="Average Surcharge ($)", secondary_y=False)
        fig.update_yaxes(title_text="Average Tip (%)", secondary_y=True)
        
        fig.update_layout(
            title_text="Tip Crowding Out Analysis: Surcharge vs Tip Percentage",
            title_font_size=16,
            height=500,
            hovermode='x unified'
        )
        
        filepath = self.output_dir / 'tip_crowding_analysis.html'
        fig.write_html(str(filepath))
        logger.info(f"✓ Tip crowding analysis saved: {filepath}")
        
        return fig
    
    def plot_rain_elasticity(self, weather_trip_data, wettest_month_num):
        """
        Scatter plot: Daily trip count vs precipitation for wettest month
        """
        
        logger.info("Creating Rain Elasticity Plot...")
        
        # Filter to wettest month
        wettest_data = weather_trip_data[
            pd.to_datetime(weather_trip_data['date']).dt.month == wettest_month_num
        ].copy()
        
        # Create scatter plot
        fig = px.scatter(
            wettest_data,
            x='precipitation_mm',
            y='trip_count',
            trendline='ols',
            title=f'Rain Elasticity of Demand - Wettest Month (Month {wettest_month_num})',
            labels={
                'precipitation_mm': 'Daily Precipitation (mm)',
                'trip_count': 'Daily Trip Count'
            },
            hover_data=['date']
        )
        
        fig.update_traces(marker=dict(size=10, opacity=0.6))
        
        fig.update_layout(
            height=500,
            font=dict(size=12),
            title_font_size=16
        )
        
        filepath = self.output_dir / 'rain_elasticity_scatter.html'
        fig.write_html(str(filepath))
        logger.info(f"✓ Rain elasticity plot saved: {filepath}")
        
        return fig
    
    def plot_revenue_timeline(self, monthly_revenue):
        """
        Plot estimated surcharge revenue over time
        """
        
        logger.info("Creating Revenue Timeline...")
        
        fig = go.Figure()
        
        fig.add_trace(go.Scatter(
            x=monthly_revenue['month'],
            y=monthly_revenue['total_revenue'],
            mode='lines+markers',
            name='Monthly Revenue',
            line=dict(color='green', width=3),
            marker=dict(size=10),
            fill='tozeroy'
        ))
        
        fig.update_layout(
            title='Estimated Congestion Surcharge Revenue - 2025',
            xaxis_title='Month',
            yaxis_title='Revenue ($ Millions)',
            height=400,
            hovermode='x'
        )
        
        filepath = self.output_dir / 'revenue_timeline.html'
        fig.write_html(str(filepath))
        logger.info(f"✓ Revenue timeline saved: {filepath}")
        
        return fig
    
    def plot_yellow_vs_green_decline(self, comparison_data):
        """
        Compare Q1 2024 vs Q1 2025 trip volumes for Yellow vs Green taxis
        """
        
        logger.info("Creating Yellow vs Green Comparison...")
        
        fig = go.Figure()
        
        taxi_types = ['Yellow', 'Green']
        q1_2024 = [comparison_data['yellow_2024'], comparison_data['green_2024']]
        q1_2025 = [comparison_data['yellow_2025'], comparison_data['green_2025']]
        
        fig.add_trace(go.Bar(
            name='Q1 2024',
            x=taxi_types,
            y=q1_2024,
            marker_color='lightblue'
        ))
        
        fig.add_trace(go.Bar(
            name='Q1 2025',
            x=taxi_types,
            y=q1_2025,
            marker_color='darkblue'
        ))
        
        fig.update_layout(
            title='Yellow vs Green Taxi: Q1 Volume Comparison (Entering Congestion Zone)',
            xaxis_title='Taxi Type',
            yaxis_title='Trip Count (Entering Zone)',
            barmode='group',
            height=400
        )
        
        filepath = self.output_dir / 'yellow_vs_green.html'
        fig.write_html(str(filepath))
        logger.info(f"✓ Yellow vs Green comparison saved: {filepath}")
        
        return fig
    
    def create_dashboard_summary(self):
        """
        Create a summary statistics card for the dashboard
        """
        
        logger.info("Dashboard visualizations created successfully")
        
        return {
            'border_effect_map': 'border_effect_map.html',
            'velocity_heatmaps': 'velocity_heatmaps.png',
            'tip_crowding': 'tip_crowding_analysis.html',
            'rain_elasticity': 'rain_elasticity_scatter.html',
            'revenue_timeline': 'revenue_timeline.html',
            'yellow_vs_green': 'yellow_vs_green.html'
        }


def main():
    """Test visualizations with sample data"""
    
    viz = CongestionVisualizer()
    
    # Sample data for testing
    days = ['Mon', 'Tue', 'Wed', 'Thu', 'Fri', 'Sat', 'Sun']
    hours = list(range(24))
    
    # Random speed data
    speed_2024 = pd.DataFrame(
        np.random.uniform(8, 20, (7, 24)),
        index=days,
        columns=hours
    )
    
    speed_2025 = pd.DataFrame(
        np.random.uniform(10, 22, (7, 24)),
        index=days,
        columns=hours
    )
    
    viz.plot_velocity_heatmap(speed_2024, speed_2025)
    
    logger.info("✓ Test visualizations created")


if __name__ == "__main__":
    main()
