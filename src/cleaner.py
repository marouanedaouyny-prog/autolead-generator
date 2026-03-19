import pandas as pd
import re
import json
import os
from datetime import datetime


class LeadDataCleaner:
    """
    Data cleaning and processing class for lead data.
    
    This class handles:
    - Loading data from JSON/CSV files
    - Removing duplicates
    - Data validation and standardization
    - Filtering based on criteria
    - Exporting to CSV/Excel
    """
    
    def __init__(self, input_file=None, output_file=None):
        """
        Initialize the cleaner.
        
        Args:
            input_file: Path to input JSON file
            output_file: Path to output CSV file
        """
        self.input_file = input_file
        self.output_file = output_file
        self.df = None
        
    def load_json(self, filepath=None):
        """Load data from JSON file."""
        filepath = filepath or self.input_file
        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        self.df = pd.DataFrame(data)
        print(f"Loaded {len(self.df)} records from {filepath}")
        return self.df
    
    def load_csv(self, filepath=None):
        """Load data from CSV file."""
        filepath = filepath or self.input_file
        if not filepath or not os.path.exists(filepath):
            raise FileNotFoundError(f"File not found: {filepath}")
        
        self.df = pd.read_csv(filepath, encoding='utf-8')
        print(f"Loaded {len(self.df)} records from {filepath}")
        return self.df
    
    def remove_duplicates(self, subset=None):
        """Remove duplicate records."""
        if self.df is None or self.df.empty:
            print("No data to process")
            return self.df
        
        initial_count = len(self.df)
        self.df = self.df.drop_duplicates(subset=subset)
        removed = initial_count - len(self.df)
        print(f"Removed {removed} duplicate records")
        return self.df
    
    def clean_names(self, column='name'):
        """Clean and standardize business names."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        self.df[column] = self.df[column].apply(
            lambda x: re.sub(r'\s+', ' ', str(x).strip()) if pd.notna(x) else ''
        )
        return self.df
    
    def clean_addresses(self, column='address'):
        """Clean and standardize addresses."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        self.df[column] = self.df[column].apply(
            lambda x: re.sub(r'\s+', ' ', str(x).strip()) if pd.notna(x) else ''
        )
        return self.df
    
    def extract_postal_code(self, address_column='address', output_column='postal_code'):
        """Extract postal code from address."""
        if self.df is None or address_column not in self.df.columns:
            return self.df
        
        self.df[output_column] = self.df[address_column].apply(
            lambda x: re.search(r'\b(\d{5})\b', str(x)).group(1) 
            if re.search(r'\b(\d{5})\b', str(x)) else ''
        )
        return self.df
    
    def extract_city(self, address_column='address', city_column='city'):
        """Extract city from address."""
        if self.df is None or address_column not in self.df.columns:
            return self.df
        
        # Common French cities pattern
        def extract_city_from_address(addr):
            if pd.isna(addr):
                return ''
            addr = str(addr)
            # Try to find city name after postal code or at the end
            match = re.search(r'\d{5}\s+([A-Za-zÀ-ÿ\s\-]+)$', addr)
            if match:
                return match.group(1).strip()
            return ''
        
        self.df[city_column] = self.df[address_column].apply(extract_city_from_address)
        return self.df
    
    def clean_phone_numbers(self, column='phone'):
        """Clean and standardize phone numbers."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        def clean_phone(phone):
            if pd.isna(phone):
                return ''
            # Keep only digits, plus sign, and spaces
            phone = re.sub(r'[^\d+\s]', '', str(phone))
            return phone.strip()
        
        self.df[column] = self.df[column].apply(clean_phone)
        return self.df
    
    def convert_ratings(self, column='rating'):
        """Convert ratings to float."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        self.df[column] = pd.to_numeric(self.df[column], errors='coerce')
        return self.df
    
    def filter_by_rating(self, column='rating', min_rating=None, max_rating=None):
        """Filter records by rating."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        if min_rating is not None:
            self.df = self.df[self.df[column] >= min_rating]
            print(f"Filtered to {len(self.df)} records with rating >= {min_rating}")
        
        if max_rating is not None:
            self.df = self.df[self.df[column] <= max_rating]
            print(f"Filtered to {len(self.df)} records with rating <= {max_rating}")
        
        return self.df
    
    def filter_by_postal_code(self, column='postal_code', prefix=None):
        """Filter records by postal code prefix (region)."""
        if self.df is None or column not in self.df.columns:
            return self.df
        
        if prefix:
            self.df = self.df[self.df[column].astype(str).str.startswith(prefix)]
            print(f"Filtered to {len(self.df)} records with postal code starting with {prefix}")
        
        return self.df
    
    def add_metadata(self):
        """Add metadata columns."""
        if self.df is None:
            return self.df
        
        self.df['processed_date'] = datetime.now().strftime('%Y-%m-%d')
        self.df['record_id'] = range(1, len(self.df) + 1)
        
        return self.df
    
    def export_csv(self, filepath=None):
        """Export data to CSV."""
        filepath = filepath or self.output_file
        if self.df is None:
            print("No data to export")
            return
        
        if not filepath:
            raise ValueError("No output file specified")
        
        self.df.to_csv(filepath, index=False, encoding='utf-8')
        print(f"Exported {len(self.df)} records to {filepath}")
        return filepath
    
    def export_excel(self, filepath=None):
        """Export data to Excel."""
        filepath = filepath or self.output_file
        if self.df is None:
            print("No data to export")
            return
        
        if not filepath:
            raise ValueError("No output file specified")
        
        # Change extension to .xlsx if needed
        if not filepath.endswith('.xlsx'):
            filepath = filepath.replace('.csv', '.xlsx')
        
        self.df.to_excel(filepath, index=False, engine='openpyxl')
        print(f"Exported {len(self.df)} records to {filepath}")
        return filepath
    
    def get_summary(self):
        """Get summary statistics of the data."""
        if self.df is None or self.df.empty:
            return {}
        
        summary = {
            'total_records': len(self.df),
            'columns': list(self.df.columns),
            'duplicate_count': self.df.duplicated().sum(),
        }
        
        # Rating statistics
        if 'rating' in self.df.columns:
            summary['rating_stats'] = {
                'mean': self.df['rating'].mean(),
                'min': self.df['rating'].min(),
                'max': self.df['rating'].max(),
                'count': self.df['rating'].count(),
            }
        
        # Postal code distribution
        if 'postal_code' in self.df.columns:
            summary['postal_codes'] = self.df['postal_code'].value_counts().head(10).to_dict()
        
        return summary
    
    def full_clean(self, input_file, output_file, min_rating=None):
        """
        Run full cleaning pipeline.
        
        Args:
            input_file: Path to input JSON file
            output_file: Path to output CSV file
            min_rating: Minimum rating filter (optional)
        """
        print(f"\n{'='*50}")
        print("Starting full cleaning pipeline")
        print(f"{'='*50}\n")
        
        # Load data
        self.load_json(input_file)
        
        # Basic cleaning
        self.remove_duplicates(subset=['name', 'address'])
        self.clean_names()
        self.clean_addresses()
        self.clean_phone_numbers()
        self.convert_ratings()
        
        # Extract additional fields
        self.extract_postal_code()
        self.extract_city()
        
        # Add metadata
        self.add_metadata()
        
        # Filter by rating if specified
        if min_rating:
            self.filter_by_rating(min_rating=min_rating)
        
        # Reorder columns
        column_order = [
            'record_id', 'name', 'address', 'postal_code', 'city',
            'phone', 'email', 'website', 'rating', 'reviews',
            'source', 'scraped_date', 'processed_date'
        ]
        existing_cols = [c for c in column_order if c in self.df.columns]
        self.df = self.df[existing_cols]
        
        # Export
        self.output_file = output_file
        self.export_csv()
        
        # Print summary
        print(f"\n{'='*50}")
        print("Cleaning Complete!")
        print(f"{'='*50}")
        summary = self.get_summary()
        print(f"Total records: {summary.get('total_records', 0)}")
        
        return self.df


def clean_data(input_file, output_file, min_rating=None):
    """
    Convenience function to clean data.
    
    Args:
        input_file: Path to input JSON file
        output_file: Path to output CSV file
        min_rating: Minimum rating filter (optional)
    """
    cleaner = LeadDataCleaner()
    return cleaner.full_clean(input_file, output_file, min_rating)


if __name__ == '__main__':
    import sys
    
    if len(sys.argv) < 3:
        print("Usage: python cleaner.py <input.json> <output.csv> [min_rating]")
        sys.exit(1)
    
    input_file = sys.argv[1]
    output_file = sys.argv[2]
    min_rating = float(sys.argv[3]) if len(sys.argv) > 3 else None
    
    clean_data(input_file, output_file, min_rating)
