'''
Created on Aug 4, 2025

@author: etherealmech
'''

import requests
import os
from datetime import datetime, timedelta
import pandas as pd
from urllib.parse import urljoin
import time

class NSEDownloader:
    def __init__(self):
        self.base_url = "https://www.nseindia.com"
        self.session = requests.Session()
        
        # Set headers to mimic a browser request
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        self.session.headers.update(self.headers)
        
        # Create downloads directory
        self.download_dir = "nse_downloads"
        if not os.path.exists(self.download_dir):
            os.makedirs(self.download_dir)
    
    def get_session_cookies(self):
        """Get session cookies by visiting NSE homepage"""
        try:
            response = self.session.get(self.base_url)
            if response.status_code == 200:
                print("Session established successfully")
                return True
        except Exception as e:
            print(f"Error establishing session: {e}")
        return False
    
    def download_bhavcopy(self, date=None, market_type="cm"):
        """
        Download bhavcopy (daily price data) files
        Args:
            date: datetime object or None for today
            market_type: 'cm' for capital market, 'fo' for futures & options
        """
        if date is None:
            date = datetime.now()
        
        # Format date for NSE URL
        date_str = date.strftime("%d%m%Y")
        
        if market_type == "cm":
            # Capital Market Bhavcopy
            filename = f"cm{date.strftime('%d%b%Y').upper()}bhav.csv.zip"
            url = f"https://archives.nseindia.com/content/historical/EQUITIES/{date.year}/{date.strftime('%b').upper()}/{filename}"
        elif market_type == "fo":
            # F&O Bhavcopy
            filename = f"fo{date.strftime('%d%b%Y').upper()}bhav.csv.zip"
            url = f"https://archives.nseindia.com/content/historical/DERIVATIVES/{date.year}/{date.strftime('%b').upper()}/{filename}"
        else:
            print("Invalid market_type. Use 'cm' or 'fo'")
            return False
        
        return self._download_file(url, filename)
    
    def download_delivery_positions(self, date=None):
        """Download daily delivery positions"""
        if date is None:
            date = datetime.now()
        
        filename = f"MTO_{date.strftime('%d%m%Y')}.DAT"
        url = f"https://archives.nseindia.com/archives/equities/mto/{filename}"
        
        return self._download_file(url, filename)
    
    def download_index_data(self, index_name="NIFTY", date=None):
        """
        Download historical index data
        Args:
            index_name: Index name (NIFTY, BANKNIFTY, etc.)
            date: datetime object
        """
        if date is None:
            date = datetime.now()
        
        # This is for historical data - you might need to adjust based on NSE's current API
        filename = f"ind_close_all_{date.strftime('%d%m%Y')}.csv"
        url = f"https://archives.nseindia.com/content/indices/{filename}"
        
        return self._download_file(url, filename)
    
    def download_corporate_actions(self, date=None):
        """Download corporate actions data"""
        if date is None:
            date = datetime.now()
        
        filename = f"SLBM_{date.strftime('%d%m%Y')}.DAT"
        url = f"https://archives.nseindia.com/archives/equities/slb/{filename}"
        
        return self._download_file(url, filename)
    
    def download_option_chain(self, symbol="NIFTY"):
        """
        Download current option chain data
        Note: This uses NSE's API and may require session management
        """
        url = f"https://www.nseindia.com/api/option-chain-indices?symbol={symbol}"
        
        try:
            # Establish session first
            if not self.get_session_cookies():
                return False
            
            response = self.session.get(url)
            if response.status_code == 200:
                filename = f"option_chain_{symbol}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
                filepath = os.path.join(self.download_dir, filename)
                
                with open(filepath, 'w') as f:
                    f.write(response.text)
                
                print(f"Option chain downloaded: {filepath}")
                return True
            else:
                print(f"Failed to download option chain. Status code: {response.status_code}")
        except Exception as e:
            print(f"Error downloading option chain: {e}")
        
        return False
    
    def _download_file(self, url, filename):
        """Generic file download method"""
        try:
            print(f"Downloading: {filename}")
            print(f"URL: {url}")
            
            response = self.session.get(url, timeout=30)
            
            if response.status_code == 200:
                filepath = os.path.join(self.download_dir, filename)
                
                with open(filepath, 'wb') as f:
                    f.write(response.content)
                
                print(f"Successfully downloaded: {filepath}")
                print(f"File size: {len(response.content)} bytes")
                return True
            else:
                print(f"Failed to download {filename}. Status code: {response.status_code}")
                return False
                
        except requests.exceptions.RequestException as e:
            print(f"Network error downloading {filename}: {e}")
        except Exception as e:
            print(f"Error downloading {filename}: {e}")
        
        return False
    
    def download_multiple_days(self, start_date, end_date, file_type="bhavcopy", market_type="cm"):
        """Download files for multiple days"""
        current_date = start_date
        successful_downloads = 0
        
        while current_date <= end_date:
            # Skip weekends
            if current_date.weekday() < 5:  # Monday = 0, Sunday = 6
                if file_type == "bhavcopy":
                    success = self.download_bhavcopy(current_date, market_type)
                elif file_type == "delivery":
                    success = self.download_delivery_positions(current_date)
                else:
                    print(f"Unknown file type: {file_type}")
                    success = False
                
                if success:
                    successful_downloads += 1
                
                # Add delay to avoid overwhelming the server
                time.sleep(1)
            
            current_date += timedelta(days=1)
        
        print(f"\nDownload complete. Successfully downloaded {successful_downloads} files.")

def main():
    """Example usage of the NSE Downloader"""
    downloader = NSEDownloader()
    
    # Example 1: Download today's bhavcopy
    print("=== Downloading today's bhavcopy ===")
    downloader.download_bhavcopy()
    
    # Example 2: Download specific date bhavcopy
    print("\n=== Downloading specific date bhavcopy ===")
    specific_date = datetime(2024, 1, 15)  # Adjust date as needed
    downloader.download_bhavcopy(specific_date, "cm")
    
    # Example 3: Download F&O bhavcopy
    print("\n=== Downloading F&O bhavcopy ===")
    downloader.download_bhavcopy(market_type="fo")
    
    # Example 4: Download delivery positions
    print("\n=== Downloading delivery positions ===")
    downloader.download_delivery_positions()
    
    # Example 5: Download option chain (requires active session)
    print("\n=== Downloading option chain ===")
    downloader.download_option_chain("NIFTY")
    
    # Example 6: Download multiple days
    print("\n=== Downloading multiple days ===")
    start_date = datetime(2024, 1, 10)
    end_date = datetime(2024, 1, 15)
    downloader.download_multiple_days(start_date, end_date, "bhavcopy", "cm")

if __name__ == "__main__":
    main()

if __name__ == '__main__':
    pass