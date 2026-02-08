"""
Dask Data Loader Module
Handles loading and schema unification for TLC data
"""

import dask.dataframe as dd
import pandas as pd
from pathlib import Path
import logging
from datetime import datetime

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TLCDataLoader:
    """Load and unify TLC taxi data using Dask"""
    
    # Unified schema mapping
    SCHEMA_MAPPING = {
        'yellow': {
            'tpep_pickup_datetime': 'pickup_time',
            'tpep_dropoff_datetime': 'dropoff_time',
            'PULocationID': 'pickup_loc',
            'DOLocationID': 'dropoff_loc',
            'trip_distance': 'trip_distance',
            'fare_amount': 'fare',
            'total_amount': 'total_amount',
            'congestion_surcharge': 'congestion_surcharge',
            'tip_amount': 'tip_amount',
            'VendorID': 'vendor_id'
        },
        'green': {
            'lpep_pickup_datetime': 'pickup_time',
            'lpep_dropoff_datetime': 'dropoff_time',
            'PULocationID': 'pickup_loc',
            'DOLocationID': 'dropoff_loc',
            'trip_distance': 'trip_distance',
            'fare_amount': 'fare',
            'total_amount': 'total_amount',
            'congestion_surcharge': 'congestion_surcharge',
            'tip_amount': 'tip_amount',
            'VendorID': 'vendor_id'
        }
    }
    
    def __init__(self, data_dir='data/raw'):
        self.data_dir = Path(data_dir)
        
    def load_single_file(self, filepath, taxi_type):
        """Load a single parquet file with Dask"""
        try:
            # Load with Dask
            df = dd.read_parquet(filepath)
            
            # Get column mapping for this taxi type
            column_map = self.SCHEMA_MAPPING[taxi_type]
            
            # Select and rename columns
            available_cols = [col for col in column_map.keys() if col in df.columns]
            df = df[available_cols]
            df = df.rename(columns={old: column_map[old] for old in available_cols})
            
            # Add metadata
            df['taxi_type'] = taxi_type
            df['source_file'] = filepath.name
            
            logger.info(f"✓ Loaded: {filepath.name} ({len(df.columns)} columns)")
            
            return df
            
        except Exception as e:
            logger.error(f"✗ Error loading {filepath.name}: {e}")
            return None
    
    def load_month_data(self, year, month, taxi_types=['yellow', 'green']):
        """Load all taxi types for a specific month"""
        dfs = []
        
        for taxi_type in taxi_types:
            filename = f"{taxi_type}_tripdata_{year}-{month:02d}.parquet"
            filepath = self.data_dir / filename
            
            if filepath.exists():
                df = self.load_single_file(filepath, taxi_type)
                if df is not None:
                    dfs.append(df)
            else:
                logger.warning(f"Missing: {filename}")
        
        if dfs:
            # Concatenate all dataframes
            combined = dd.concat(dfs, axis=0, ignore_index=True)
            logger.info(f"✓ Combined {year}-{month:02d}: {len(dfs)} taxi types")
            return combined
        else:
            logger.warning(f"No data found for {year}-{month:02d}")
            return None
    
    def load_year_data(self, year, months=range(1, 13), taxi_types=['yellow', 'green']):
        """Load all data for a year"""
        logger.info(f"Loading data for {year}...")
        
        dfs = []
        loaded_months = []
        missing_months = []
        
        for month in months:
            df = self.load_month_data(year, month, taxi_types)
            if df is not None:
                dfs.append(df)
                loaded_months.append(month)
            else:
                missing_months.append(month)
        
        if dfs:
            # Concatenate all months
            combined = dd.concat(dfs, axis=0, ignore_index=True)
            
            logger.info(f"\n{'='*60}")
            logger.info(f"{year} Data Summary:")
            logger.info(f"  Loaded months: {loaded_months}")
            logger.info(f"  Missing months: {missing_months}")
            logger.info(f"  Total partitions: {combined.npartitions}")
            logger.info(f"{'='*60}\n")
            
            return combined, missing_months
        else:
            logger.error(f"No data loaded for {year}")
            return None, list(months)
    
    def impute_missing_december(self, year=2025):
        """
        Impute December 2025 using weighted average:
        30% December 2023 + 70% December 2024
        """
        logger.info("Checking for missing December 2025...")
        
        dec_2025_files = list(self.data_dir.glob(f"*_tripdata_{year}-12.parquet"))
        
        if len(dec_2025_files) >= 2:  # Both yellow and green exist
            logger.info("December 2025 data exists. No imputation needed.")
            return None
        
        logger.warning("December 2025 missing. Starting imputation...")
        
        # Load December 2023 (30% weight)
        df_2023 = self.load_month_data(2023, 12)
        
        # Load December 2024 (70% weight)
        df_2024 = self.load_month_data(2024, 12)
        
        if df_2023 is None or df_2024 is None:
            logger.error("Cannot impute: Missing source data for 2023 or 2024")
            return None
        
        # Sample weighted combination
        # Take 30% sample from 2023 and 70% from 2024
        df_2023_sample = df_2023.sample(frac=0.3, random_state=42)
        df_2024_sample = df_2024.sample(frac=0.7, random_state=42)
        
        # Combine
        df_imputed = dd.concat([df_2023_sample, df_2024_sample], axis=0, ignore_index=True)
        
        # Update timestamps to December 2025
        df_imputed['pickup_time'] = df_imputed['pickup_time'].map_partitions(
            lambda s: pd.to_datetime(s).map(lambda x: x.replace(year=2025) if pd.notna(x) else x),
            meta=('pickup_time', 'datetime64[ns]')
        )
        
        df_imputed['dropoff_time'] = df_imputed['dropoff_time'].map_partitions(
            lambda s: pd.to_datetime(s).map(lambda x: x.replace(year=2025) if pd.notna(x) else x),
            meta=('dropoff_time', 'datetime64[ns]')
        )
        
        df_imputed['source_file'] = 'IMPUTED_DEC_2025'
        
        logger.info("✓ December 2025 imputed successfully")
        
        return df_imputed
    
    def load_all_data(self, year=2025, with_imputation=True):
        """Load complete dataset with optional imputation"""
        # Load main year
        df_main, missing_months = self.load_year_data(year)
        
        # Check if December is missing and imputation is enabled
        if with_imputation and 12 in missing_months:
            df_imputed = self.impute_missing_december(year)
            if df_imputed is not None:
                df_main = dd.concat([df_main, df_imputed], axis=0, ignore_index=True)
                missing_months.remove(12)
        
        return df_main, missing_months


def main():
    """Test the data loader"""
    loader = TLCDataLoader(data_dir='data/raw')
    
    # Load 2025 data
    df_2025, missing = loader.load_all_data(year=2025, with_imputation=True)
    
    if df_2025 is not None:
        logger.info(f"\nDataset Info:")
        logger.info(f"  Columns: {list(df_2025.columns)}")
        logger.info(f"  Partitions: {df_2025.npartitions}")
        logger.info(f"  Memory usage: {df_2025.memory_usage(deep=True).sum().compute() / 1e9:.2f} GB")
    
    return df_2025


if __name__ == "__main__":
    df = main()
