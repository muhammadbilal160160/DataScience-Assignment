"""
Congestion Zone Mapper Module
Identifies Manhattan Congestion Relief Zone (South of 60th Street)
"""

import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class CongestionZoneMapper:
    """Map NYC taxi zones to congestion pricing zones"""
    
    def __init__(self):
        # Manhattan Congestion Relief Zone LocationIDs
        # These are the taxi zone IDs for Manhattan south of 60th Street
        # Based on NYC TLC Taxi Zone data
        
        # Source: https://data.cityofnewyork.us/Transportation/NYC-Taxi-Zones/d3c5-ddgc
        
        self.congestion_zone_ids = [
            # Lower Manhattan
            4, 12, 13, 24, 41, 42, 43, 45, 48, 50, 68, 74, 75, 79, 87, 88, 90,
            # Midtown Core
            100, 103, 104, 105, 107, 113, 114, 116, 120, 125, 127, 128, 137, 140, 141, 142, 143, 144,
            # East Side
            148, 151, 152, 153, 158, 161, 162, 163, 164, 166, 170,
            # West Side  
            186, 194, 202, 209, 211, 224, 229, 230, 231, 232, 233, 234, 236, 237, 238, 239, 243, 244, 246, 249, 261, 262, 263
        ]
        
        # Border zones (just north of 60th Street - for "Border Effect" analysis)
        self.border_zone_ids = [
            # Upper West Side (60th-79th)
            166, 234, 249,
            # Upper East Side (60th-79th)  
            140, 141, 142, 237, 238,
            # Central Park adjacent
            43, 142, 143, 239
        ]
        
        logger.info(f"Congestion Zone: {len(self.congestion_zone_ids)} location IDs")
        logger.info(f"Border Zones: {len(self.border_zone_ids)} location IDs")
    
    def is_in_congestion_zone(self, location_id):
        """Check if a location ID is in the congestion zone"""
        return location_id in self.congestion_zone_ids
    
    def is_border_zone(self, location_id):
        """Check if a location ID is in the border zone"""
        return location_id in self.border_zone_ids
    
    def classify_trip(self, df):
        """
        Classify trips based on pickup/dropoff locations:
        - starts_in_zone: Pickup in congestion zone
        - ends_in_zone: Dropoff in congestion zone
        - crosses_boundary: Starts outside, ends inside
        - is_border_dropoff: Dropoff in border zone
        """
        
        df['starts_in_zone'] = df['pickup_loc'].isin(self.congestion_zone_ids)
        df['ends_in_zone'] = df['dropoff_loc'].isin(self.congestion_zone_ids)
        df['crosses_boundary'] = (~df['starts_in_zone']) & df['ends_in_zone']
        df['is_border_dropoff'] = df['dropoff_loc'].isin(self.border_zone_ids)
        
        logger.info("✓ Trip classification complete")
        
        return df
    
    def get_zone_statistics(self, df):
        """Get statistics about zone usage"""
        
        # Compute aggregations
        stats = {
            'total_trips': len(df),
            'starts_in_zone': df['starts_in_zone'].sum().compute(),
            'ends_in_zone': df['ends_in_zone'].sum().compute(),
            'crosses_boundary': df['crosses_boundary'].sum().compute(),
            'border_dropoffs': df['is_border_dropoff'].sum().compute()
        }
        
        logger.info("\nCongestion Zone Statistics:")
        for key, value in stats.items():
            logger.info(f"  {key}: {value:,}")
        
        return stats
    
    def get_top_pickup_locations(self, df, n=10):
        """Get top N pickup locations entering the zone"""
        
        # Filter for boundary-crossing trips
        boundary_trips = df[df['crosses_boundary']]
        
        # Group by pickup location
        top_pickups = boundary_trips.groupby('pickup_loc').agg({
            'pickup_loc': 'count'
        }).compute()
        
        top_pickups.columns = ['trip_count']
        top_pickups = top_pickups.sort_values('trip_count', ascending=False).head(n)
        
        logger.info(f"\nTop {n} Pickup Locations (Boundary Crossing):")
        logger.info(top_pickups)
        
        return top_pickups
    
    def analyze_surcharge_compliance(self, df, implementation_date='2025-01-05'):
        """
        Analyze congestion surcharge compliance for trips crossing the boundary
        after implementation date
        """
        
        import pandas as pd
        
        # Convert implementation date
        impl_date = pd.Timestamp(implementation_date)
        
        # Filter for post-implementation boundary-crossing trips
        df['pickup_time'] = df['pickup_time'].astype('datetime64[ns]')
        
        post_impl = df[
            (df['pickup_time'] >= impl_date) & 
            (df['crosses_boundary'])
        ]
        
        # Check for surcharge presence
        post_impl['has_surcharge'] = post_impl['congestion_surcharge'] > 0
        
        # Calculate compliance rate
        compliance_stats = post_impl['has_surcharge'].value_counts().compute()
        
        total_trips = len(post_impl)
        compliant_trips = compliance_stats.get(True, 0)
        non_compliant_trips = compliance_stats.get(False, 0)
        
        compliance_rate = (compliant_trips / total_trips * 100) if total_trips > 0 else 0
        
        logger.info("\n" + "="*60)
        logger.info("SURCHARGE COMPLIANCE ANALYSIS")
        logger.info("="*60)
        logger.info(f"Implementation Date: {implementation_date}")
        logger.info(f"Boundary-Crossing Trips (Post-Implementation): {total_trips:,}")
        logger.info(f"  With Surcharge: {compliant_trips:,} ({compliance_rate:.2f}%)")
        logger.info(f"  Missing Surcharge: {non_compliant_trips:,} ({100-compliance_rate:.2f}%)")
        logger.info("="*60)
        
        # Find top 3 pickup locations with missing surcharges
        non_compliant = post_impl[~post_impl['has_surcharge']]
        
        top_non_compliant = non_compliant.groupby('pickup_loc').size().compute()
        top_non_compliant = top_non_compliant.sort_values(ascending=False).head(3)
        
        logger.info("\nTop 3 Pickup Locations with Missing Surcharges:")
        for loc_id, count in top_non_compliant.items():
            logger.info(f"  Location {loc_id}: {count:,} trips")
        
        return {
            'total_trips': total_trips,
            'compliant_trips': compliant_trips,
            'non_compliant_trips': non_compliant_trips,
            'compliance_rate': compliance_rate,
            'top_non_compliant_locations': top_non_compliant
        }
    
    def calculate_border_effect(self, df_2024, df_2025):
        """
        Calculate the "Border Effect" - change in dropoffs near the zone boundary
        Compares 2024 vs 2025 for border zones
        """
        
        logger.info("\nCalculating Border Effect...")
        
        # Get border dropoffs for each year
        border_2024 = df_2024[df_2024['is_border_dropoff']].groupby('dropoff_loc').size().compute()
        border_2025 = df_2025[df_2025['is_border_dropoff']].groupby('dropoff_loc').size().compute()
        
        # Calculate percent change
        border_comparison = pd.DataFrame({
            '2024_dropoffs': border_2024,
            '2025_dropoffs': border_2025
        }).fillna(0)
        
        border_comparison['pct_change'] = (
            (border_comparison['2025_dropoffs'] - border_comparison['2024_dropoffs']) / 
            border_comparison['2024_dropoffs'] * 100
        )
        
        border_comparison = border_comparison.sort_values('pct_change', ascending=False)
        
        logger.info("\nBorder Effect Analysis (% Change in Dropoffs):")
        logger.info(border_comparison)
        
        return border_comparison


def main():
    """Test the zone mapper"""
    mapper = CongestionZoneMapper()
    
    logger.info(f"\nCongestion Zone Configuration:")
    logger.info(f"  Total zone IDs: {len(mapper.congestion_zone_ids)}")
    logger.info(f"  Border zone IDs: {len(mapper.border_zone_ids)}")
    logger.info(f"  Sample zone IDs: {mapper.congestion_zone_ids[:10]}")
    
    return mapper


if __name__ == "__main__":
    mapper = main()
