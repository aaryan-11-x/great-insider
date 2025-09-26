"""Reader for the IP Insights sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class IPInsightsReader(BaseExcelReader):
    """Reader for the IP Insights sheet."""
    
    def __init__(self):
        """Initialize the reader with the IP Insights sheet name."""
        super().__init__("3.1 IP Insights")
    
    def read_sheet(self, excel_path):
        """
        Read the IP Insights sheet with specific parameters.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the IP Insights data
        """
        # Let pandas handle the header row automatically
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=12,   # Skip first 12 rows → start at Row 13 where header is
            usecols="A:K"  # Read columns A to K
            # No need for header=None → let pandas take row 13 as header automatically
        )
        
        # Drop fully empty rows
        df = df.dropna(how='all')
        
        # Clean column names (lowercase, underscores)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert IP Insights DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the IP Insights JSON data
        """
        if df is None:
            return None
        return {"ip_insights": df.to_dict(orient="records")} 