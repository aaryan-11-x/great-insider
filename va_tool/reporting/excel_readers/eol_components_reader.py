"""Reader for the EOL Components sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class EOLComponentsReader(BaseExcelReader):
    """Reader for the EOL Components sheet."""
    
    def __init__(self):
        """Initialize the reader with the EOL Components sheet name."""
        super().__init__("5.1 EOL Components")
    
    def read_sheet(self, excel_path):
        """
        Read the EOL Components sheet with specific parameters.
        Stops reading at the first completely empty row.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the EOL Components data
        """
        # Let pandas handle the header row automatically
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=33,   # Skip first 33 rows → start at Row 34 where header is
            usecols="A:D"  # Read columns A to D
        )
        
        # Find the first row that is completely empty
        empty_row_idx = None
        for idx, row in df.iterrows():
            if row.isna().all():
                empty_row_idx = idx
                break
        
        # If we found an empty row, truncate the DataFrame at that point
        if empty_row_idx is not None:
            df = df.iloc[:empty_row_idx]
        
        # Clean column names (lowercase, underscores)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert EOL Components DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the EOL Components JSON data
        """
        if df is None:
            return None
        return {"eol_components": df.to_dict(orient="records")} 