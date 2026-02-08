"""
NYC Congestion Pricing Audit - Main Pipeline
Orchestrates the complete ETL and analysis workflow

Author: [Your Name]
Date: February 2026
Course: [Your Course]
"""

import sys
from pathlib import Path
import logging
import pandas as pd
import dask.dataframe as dd
from datetime import datetime

# Add modules to path
sys.path.insert(0, str(Path(__file__).parent / 'modules'))

from scraper import TLCDataScraper
from data_loader import TLCDataLoader
from ghost_detector import GhostTripDetector
from zone_mapper import CongestionZoneMapper
from weather_api import WeatherDataFetcher
from visualizations import CongestionVisualizer

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('pipeline.log'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)


class CongestionPricingPipeline:
    """Main pipeline for congestion pricing analysis"""
    
    def __init__(self, data_dir='data', output_dir='outputs'):
        self.data_dir = Path(data_dir)
        self.output_dir = Path(output_dir)
        
        # Create directories
        (self.data_dir / 'raw').mkdir(parents=True, exist_ok=True)
        (self.data_dir / 'processed').mkdir(parents=True, exist_ok=True)
        (self.output_dir / 'figures').mkdir(parents=True, exist_ok=True)
        
        # Initialize modules
        self.scraper = TLCDataScraper(data_dir=self.data_dir / 'raw')
        self.loader = TLCDataLoader(data_dir=self.data_dir / 'raw')
        self.ghost_detector = GhostTripDetector()
        self.zone_mapper = CongestionZoneMapper()
        self.weather_fetcher = WeatherDataFetcher()
        self.visualizer = CongestionVisualizer(output_dir=self.output_dir / 'figures')
        
        # Results storage
        self.results = {}
        
    def phase_1_data_acquisition(self):
        """Phase 1: Download and load data"""
        
        logger.info("="*80)
        logger.info("PHASE 1: DATA ACQUISITION")
        logger.info("="*80)
        
        # Step 1.1: Download data
        logger.info("\n[1.1] Downloading TLC data...")
        download_results = self.scraper.download_year_data(year=2025)
        
        # Also download 2024 for comparison
        logger.info("\n[1.2] Downloading 2024 comparison data...")
        self.scraper.download_year_data(year=2024, months=range(1, 4))  # Q1 only
        
        # Download 2023 December for imputation
        logger.info("\n[1.3] Downloading 2023 December for imputation...")
        self.scraper.download_year_data(year=2023, months=[12])
        
        self.results['download'] = download_results
        
        logger.info("\n✓ Phase 1 Complete: Data acquisition finished")
        
    def phase_2_data_loading(self):
        """Phase 2: Load and unify schemas"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 2: DATA LOADING & SCHEMA UNIFICATION")
        logger.info("="*80)
        
        # Load 2025 data with imputation
        logger.info("\n[2.1] Loading 2025 data...")
        self.df_2025, missing_2025 = self.loader.load_all_data(year=2025, with_imputation=True)
        
        # Load 2024 Q1 for comparison
        logger.info("\n[2.2] Loading 2024 Q1 data...")
        self.df_2024_q1, _ = self.loader.load_year_data(year=2024, months=[1, 2, 3])
        
        logger.info("\n✓ Phase 2 Complete: Data loaded successfully")
        
    def phase_3_ghost_detection(self):
        """Phase 3: Detect and filter ghost trips"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 3: GHOST TRIP DETECTION")
        logger.info("="*80)
        
        # Filter 2025 data
        logger.info("\n[3.1] Filtering 2025 ghost trips...")
        self.df_2025_clean, self.ghost_log = self.ghost_detector.filter_ghost_trips(self.df_2025)
        
        # Get vendor fraud stats
        logger.info("\n[3.2] Analyzing vendor fraud patterns...")
        self.vendor_fraud_stats = self.ghost_detector.get_vendor_fraud_stats(self.ghost_log)
        
        # Save audit log
        logger.info("\n[3.3] Saving ghost trip audit log...")
        ghost_log_path = self.data_dir / 'processed' / 'ghost_trips_audit.parquet'
        self.ghost_log.to_parquet(str(ghost_log_path), engine='pyarrow')
        
        self.results['ghost_trips'] = {
            'total_ghosts': len(self.ghost_log),
            'vendor_stats': self.vendor_fraud_stats
        }
        
        logger.info("\n✓ Phase 3 Complete: Ghost trips filtered")
        
    def phase_4_zone_analysis(self):
        """Phase 4: Congestion zone impact analysis"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 4: CONGESTION ZONE ANALYSIS")
        logger.info("="*80)
        
        # Classify trips
        logger.info("\n[4.1] Classifying trips by zone...")
        self.df_2025_clean = self.zone_mapper.classify_trip(self.df_2025_clean)
        self.df_2024_q1 = self.zone_mapper.classify_trip(self.df_2024_q1)
        
        # Get zone statistics
        logger.info("\n[4.2] Calculating zone statistics...")
        zone_stats = self.zone_mapper.get_zone_statistics(self.df_2025_clean)
        self.results['zone_stats'] = zone_stats
        
        # Surcharge compliance analysis
        logger.info("\n[4.3] Analyzing surcharge compliance...")
        compliance = self.zone_mapper.analyze_surcharge_compliance(
            self.df_2025_clean,
            implementation_date='2025-01-05'
        )
        self.results['compliance'] = compliance
        
        # Border effect
        logger.info("\n[4.4] Calculating border effect...")
        self.border_effect = self.zone_mapper.calculate_border_effect(
            self.df_2024_q1,
            self.df_2025_clean
        )
        self.results['border_effect'] = self.border_effect
        
        logger.info("\n✓ Phase 4 Complete: Zone analysis finished")
        
    def phase_5_aggregations(self):
        """Phase 5: Perform all aggregations (BEFORE visualization)"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 5: DATA AGGREGATION FOR VISUALIZATION")
        logger.info("="*80)
        
        # Extract Q1 data (Jan, Feb, Mar)
        self.df_2025_clean['month'] = self.df_2025_clean['pickup_time'].dt.month
        self.df_2025_q1 = self.df_2025_clean[self.df_2025_clean['month'].isin([1, 2, 3])]
        
        # 5.1: Velocity heatmap data (Q1 2024 vs Q1 2025)
        logger.info("\n[5.1] Aggregating speed data for heatmaps...")
        
        # Filter to congestion zone only
        df_2024_zone = self.df_2024_q1[self.df_2024_q1['ends_in_zone']]
        df_2025_zone = self.df_2025_q1[self.df_2025_q1['ends_in_zone']]
        
        # Add hour and day of week
        df_2024_zone['hour'] = df_2024_zone['pickup_time'].dt.hour
        df_2024_zone['dow'] = df_2024_zone['pickup_time'].dt.day_name()
        df_2025_zone['hour'] = df_2025_zone['pickup_time'].dt.hour
        df_2025_zone['dow'] = df_2025_zone['pickup_time'].dt.day_name()
        
        # Aggregate average speed
        speed_2024 = df_2024_zone.groupby(['dow', 'hour'])['avg_speed_mph'].mean().compute()
        speed_2025 = df_2025_zone.groupby(['dow', 'hour'])['avg_speed_mph'].mean().compute()
        
        # Pivot to heatmap format
        days_order = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']
        
        self.speed_heatmap_2024 = speed_2024.unstack(fill_value=0).reindex(days_order, fill_value=0)
        self.speed_heatmap_2025 = speed_2025.unstack(fill_value=0).reindex(days_order, fill_value=0)
        
        # 5.2: Monthly tip and surcharge data
        logger.info("\n[5.2] Aggregating tip and surcharge data...")
        
        monthly_agg = self.df_2025_clean.groupby('month').agg({
            'congestion_surcharge': 'mean',
            'tip_amount': 'mean',
            'total_amount': 'mean',
            'fare': 'mean'
        }).compute()
        
        monthly_agg['avg_tip_pct'] = (monthly_agg['tip_amount'] / monthly_agg['fare'] * 100).fillna(0)
        monthly_agg['avg_surcharge'] = monthly_agg['congestion_surcharge'].fillna(0)
        
        self.monthly_tip_surcharge = monthly_agg.reset_index()
        self.monthly_tip_surcharge['month'] = self.monthly_tip_surcharge['month'].map({
            1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
        })
        
        # 5.3: Revenue calculation
        logger.info("\n[5.3] Calculating total surcharge revenue...")
        
        monthly_revenue = self.df_2025_clean.groupby('month').agg({
            'congestion_surcharge': 'sum'
        }).compute()
        
        monthly_revenue.columns = ['total_revenue']
        monthly_revenue['total_revenue'] = monthly_revenue['total_revenue'] / 1e6  # Convert to millions
        
        self.monthly_revenue = monthly_revenue.reset_index()
        self.monthly_revenue['month'] = self.monthly_revenue['month'].map({
            1: 'Jan', 2: 'Feb', 3: 'Mar', 4: 'Apr', 5: 'May', 6: 'Jun',
            7: 'Jul', 8: 'Aug', 9: 'Sep', 10: 'Oct', 11: 'Nov', 12: 'Dec'
        })
        
        total_revenue = monthly_revenue['total_revenue'].sum()
        self.results['total_revenue_millions'] = total_revenue
        logger.info(f"  Total 2025 Surcharge Revenue: ${total_revenue:.2f} million")
        
        # 5.4: Yellow vs Green comparison
        logger.info("\n[5.4] Comparing Yellow vs Green taxis...")
        
        yellow_2024 = len(self.df_2024_q1[
            (self.df_2024_q1['taxi_type'] == 'yellow') & 
            (self.df_2024_q1['ends_in_zone'])
        ])
        
        green_2024 = len(self.df_2024_q1[
            (self.df_2024_q1['taxi_type'] == 'green') & 
            (self.df_2024_q1['ends_in_zone'])
        ])
        
        yellow_2025 = len(self.df_2025_q1[
            (self.df_2025_q1['taxi_type'] == 'yellow') & 
            (self.df_2025_q1['ends_in_zone'])
        ])
        
        green_2025 = len(self.df_2025_q1[
            (self.df_2025_q1['taxi_type'] == 'green') & 
            (self.df_2025_q1['ends_in_zone'])
        ])
        
        self.yellow_green_comparison = {
            'yellow_2024': yellow_2024,
            'green_2024': green_2024,
            'yellow_2025': yellow_2025,
            'green_2025': green_2025
        }
        
        logger.info("\n✓ Phase 5 Complete: All aggregations finished")
        
    def phase_6_weather_analysis(self):
        """Phase 6: Weather data and rain elasticity"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 6: WEATHER & RAIN ELASTICITY ANALYSIS")
        logger.info("="*80)
        
        # Fetch weather data
        logger.info("\n[6.1] Fetching 2025 weather data...")
        self.weather_df = self.weather_fetcher.fetch_year_precipitation(year=2025)
        
        # Find wettest month
        logger.info("\n[6.2] Identifying wettest month...")
        wettest_month, wettest_name, _ = self.weather_fetcher.get_wettest_month(self.weather_df)
        self.results['wettest_month'] = wettest_name
        
        # Merge with trip data
        logger.info("\n[6.3] Merging weather with trip counts...")
        self.weather_trip_merged = self.weather_fetcher.merge_with_trip_data(
            self.df_2025_clean,
            self.weather_df
        )
        
        # Calculate elasticity
        logger.info("\n[6.4] Calculating rain elasticity...")
        self.rain_elasticity = self.weather_fetcher.calculate_rain_elasticity(
            self.weather_trip_merged
        )
        self.results['rain_elasticity'] = self.rain_elasticity
        
        # Save weather data
        weather_path = self.data_dir / 'processed' / 'weather_2025.csv'
        self.weather_df.to_csv(weather_path, index=False)
        
        logger.info("\n✓ Phase 6 Complete: Weather analysis finished")
        
    def phase_7_visualizations(self):
        """Phase 7: Create all visualizations"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 7: GENERATING VISUALIZATIONS")
        logger.info("="*80)
        
        # Border effect map
        logger.info("\n[7.1] Creating border effect choropleth...")
        self.visualizer.plot_border_effect_choropleth(self.border_effect)
        
        # Velocity heatmaps
        logger.info("\n[7.2] Creating velocity heatmaps...")
        self.visualizer.plot_velocity_heatmap(
            self.speed_heatmap_2024,
            self.speed_heatmap_2025
        )
        
        # Tip crowding analysis
        logger.info("\n[7.3] Creating tip crowding analysis...")
        self.visualizer.plot_tip_crowding_analysis(self.monthly_tip_surcharge)
        
        # Rain elasticity
        logger.info("\n[7.4] Creating rain elasticity plot...")
        wettest_month_num = list(self.weather_df.groupby(
            self.weather_df['date'].dt.month
        )['precipitation_mm'].sum().idxmax())[0] if hasattr(self.weather_df, 'groupby') else 4
        
        self.visualizer.plot_rain_elasticity(
            self.weather_trip_merged,
            wettest_month_num
        )
        
        # Revenue timeline
        logger.info("\n[7.5] Creating revenue timeline...")
        self.visualizer.plot_revenue_timeline(self.monthly_revenue)
        
        # Yellow vs Green
        logger.info("\n[7.6] Creating Yellow vs Green comparison...")
        self.visualizer.plot_yellow_vs_green_decline(self.yellow_green_comparison)
        
        logger.info("\n✓ Phase 7 Complete: All visualizations created")
        
    def phase_8_reporting(self):
        """Phase 8: Generate final report"""
        
        logger.info("\n" + "="*80)
        logger.info("PHASE 8: GENERATING AUDIT REPORT")
        logger.info("="*80)
        
        # Create summary statistics
        summary = {
            'Total 2025 Surcharge Revenue': f"${self.results['total_revenue_millions']:.2f}M",
            'Rain Elasticity Score': f"{self.rain_elasticity['elasticity']:.4f}",
            'Elasticity Interpretation': self.rain_elasticity['interpretation'],
            'Wettest Month': self.results['wettest_month'],
            'Compliance Rate': f"{self.results['compliance']['compliance_rate']:.2f}%",
            'Total Ghost Trips': f"{self.results['ghost_trips']['total_ghosts']:,}",
            'Top Suspicious Vendor': self.vendor_fraud_stats.index[0] if len(self.vendor_fraud_stats) > 0 else 'N/A'
        }
        
        logger.info("\n" + "="*80)
        logger.info("EXECUTIVE SUMMARY")
        logger.info("="*80)
        for key, value in summary.items():
            logger.info(f"  {key}: {value}")
        logger.info("="*80)
        
        # Save summary to file
        summary_path = self.output_dir / 'executive_summary.txt'
        with open(summary_path, 'w') as f:
            f.write("NYC CONGESTION PRICING AUDIT - EXECUTIVE SUMMARY\n")
            f.write("="*80 + "\n\n")
            for key, value in summary.items():
                f.write(f"{key}: {value}\n")
        
        logger.info(f"\n✓ Executive summary saved: {summary_path}")
        logger.info("\n✓ Phase 8 Complete: Report generated")
        
        self.results['summary'] = summary
        
    def run_full_pipeline(self):
        """Execute the complete pipeline"""
        
        start_time = datetime.now()
        
        logger.info("\n" + "="*80)
        logger.info("NYC CONGESTION PRICING AUDIT PIPELINE")
        logger.info(f"Started: {start_time}")
        logger.info("="*80)
        
        try:
            self.phase_1_data_acquisition()
            self.phase_2_data_loading()
            self.phase_3_ghost_detection()
            self.phase_4_zone_analysis()
            self.phase_5_aggregations()
            self.phase_6_weather_analysis()
            self.phase_7_visualizations()
            self.phase_8_reporting()
            
            end_time = datetime.now()
            duration = end_time - start_time
            
            logger.info("\n" + "="*80)
            logger.info("PIPELINE COMPLETE!")
            logger.info(f"Duration: {duration}")
            logger.info("="*80)
            
            return self.results
            
        except Exception as e:
            logger.error(f"\n✗ Pipeline failed: {e}", exc_info=True)
            raise


def main():
    """Main execution"""
    
    # Initialize and run pipeline
    pipeline = CongestionPricingPipeline(
        data_dir='data',
        output_dir='outputs'
    )
    
    results = pipeline.run_full_pipeline()
    
    return results


if __name__ == "__main__":
    results = main()
