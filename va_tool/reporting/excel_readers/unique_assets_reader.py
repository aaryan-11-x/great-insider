"""Reader for the Unique Assets sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class UniqueAssetsReader(BaseExcelReader):
    """Reader for the Unique Assets sheet."""
    
    def __init__(self):
        """Initialize the reader with the Summary sheet name."""
        super().__init__("Summary")
    
    def read_sheet(self, excel_path):
        """
        Read the Unique Assets data from the Summary sheet with specific parameters.
        Reads only rows 6 to 8 (inclusive), columns A to B.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Unique Assets data
        """
        # Read only the required rows and columns
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=4,    # Skip first 4 rows → start at Row 5 where header is
            nrows=2,       # Read 2 rows (6, 7)
            usecols="A:B"  # Read columns A to B
        )
        
        # Clean column names (lowercase, underscores, remove parentheses)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert Unique Assets DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Unique Assets JSON data
        """
        if df is None:
            return None
        return {"unique_assets": df.to_dict(orient="records")} 