"""
TLC Data Scraper Module
Automatically downloads Yellow and Green taxi data from NYC TLC
"""

import requests
from bs4 import BeautifulSoup
import os
from pathlib import Path
from tqdm import tqdm
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


class TLCDataScraper:
    """Automated scraper for NYC TLC trip data"""
    
    def __init__(self, data_dir='data'):
        self.base_url = "https://d37ci6vzurychx.cloudfront.net/trip-data"
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
    def generate_urls(self, year, months, taxi_types=['yellow', 'green']):
        """Generate download URLs for specified months and taxi types"""
        urls = []
        for taxi_type in taxi_types:
            for month in months:
                month_str = f"{month:02d}"
                filename = f"{taxi_type}_tripdata_{year}-{month_str}.parquet"
                url = f"{self.base_url}/{filename}"
                urls.append({
                    'url': url,
                    'filename': filename,
                    'taxi_type': taxi_type,
                    'year': year,
                    'month': month
                })
        return urls
    
    def download_file(self, url, filepath):
        """Download a single file with progress bar"""
        try:
            response = requests.get(url, stream=True)
            response.raise_for_status()
            
            total_size = int(response.headers.get('content-length', 0))
            
            with open(filepath, 'wb') as f, tqdm(
                desc=filepath.name,
                total=total_size,
                unit='iB',
                unit_scale=True,
                unit_divisor=1024,
            ) as pbar:
                for chunk in response.iter_content(chunk_size=8192):
                    size = f.write(chunk)
                    pbar.update(size)
            
            logger.info(f"✓ Downloaded: {filepath.name}")
            return True
            
        except requests.exceptions.HTTPError as e:
            if e.response.status_code == 404:
                logger.warning(f"✗ File not found (404): {filepath.name}")
                return False
            else:
                logger.error(f"✗ HTTP Error downloading {filepath.name}: {e}")
                return False
        except Exception as e:
            logger.error(f"✗ Error downloading {filepath.name}: {e}")
            return False
    
    def download_year_data(self, year=2025, months=range(1, 13)):
        """Download all available data for specified year"""
        urls = self.generate_urls(year, months)
        
        downloaded = []
        missing = []
        
        logger.info(f"Starting download for {year} data...")
        logger.info(f"Target: {len(urls)} files")
        
        for url_info in urls:
            filepath = self.data_dir / url_info['filename']
            
            # Skip if already exists
            if filepath.exists():
                logger.info(f"⊙ Already exists: {url_info['filename']}")
                downloaded.append(url_info)
                continue
            
            # Attempt download
            success = self.download_file(url_info['url'], filepath)
            
            if success:
                downloaded.append(url_info)
            else:
                missing.append(url_info)
        
        logger.info(f"\n{'='*60}")
        logger.info(f"Download Summary:")
        logger.info(f"  Downloaded/Existing: {len(downloaded)}/{len(urls)}")
        logger.info(f"  Missing: {len(missing)}/{len(urls)}")
        
        if missing:
            logger.info(f"\nMissing files:")
            for m in missing:
                logger.info(f"  - {m['filename']}")
        
        return {
            'downloaded': downloaded,
            'missing': missing,
            'total': len(urls)
        }
    
    def download_comparison_data(self, comparison_year=2024, months=range(1, 13)):
        """Download comparison year data (for trend analysis)"""
        logger.info(f"\nDownloading comparison data for {comparison_year}...")
        return self.download_year_data(comparison_year, months)


def main():
    """Main execution function"""
    scraper = TLCDataScraper(data_dir='data/raw')
    
    # Download 2025 data (primary analysis year)
    logger.info("="*60)
    logger.info("PHASE 1: Downloading 2025 Data")
    logger.info("="*60)
    result_2025 = scraper.download_year_data(year=2025, months=range(1, 13))
    
    # Download 2024 data (for comparison)
    logger.info("\n" + "="*60)
    logger.info("PHASE 2: Downloading 2024 Data (Comparison)")
    logger.info("="*60)
    result_2024 = scraper.download_year_data(year=2024, months=range(1, 13))
    
    # Download 2023 December (for imputation if needed)
    logger.info("\n" + "="*60)
    logger.info("PHASE 3: Downloading 2023 December (Imputation)")
    logger.info("="*60)
    result_2023 = scraper.download_year_data(year=2023, months=[12])
    
    logger.info("\n" + "="*60)
    logger.info("SCRAPING COMPLETE!")
    logger.info("="*60)
    
    return {
        '2025': result_2025,
        '2024': result_2024,
        '2023_dec': result_2023
    }


if __name__ == "__main__":
    results = main()
