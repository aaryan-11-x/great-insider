"""Reader for the Patch Details sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class PatchDetailsReader(BaseExcelReader):
    """Reader for the Patch Details sheet."""
    
    def __init__(self):
        """Initialize the reader with the Patch Details sheet name."""
        super().__init__("2.3 Patch Details")
    
    def read_sheet(self, excel_path):
        """
        Read the Patch Details sheet with specific parameters.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Patch Details data
        """
        # Read from row 2 (index 1), columns A to E
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=1,   # Skip first row → start at Row 2 where header is
            usecols="A:E"  # Read columns A to E
            # No need for header=None → let pandas take row 2 as header automatically
        )
        
        # Drop fully empty rows (this will stop at the first completely empty row)
        df = df.dropna(how='all')
        
        # Clean column names (lowercase, underscores, remove parentheses)
        df.columns = [col.lower().replace(' ', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert Patch Details DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Patch Details JSON data
        """
        if df is None:
            return None
        return {"patch_details": df.to_dict(orient="records")} 