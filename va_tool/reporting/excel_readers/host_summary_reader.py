"""Reader for the Host Summary sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class HostSummaryReader(BaseExcelReader):
    """Reader for the Host Summary sheet."""
    
    def __init__(self):
        """Initialize the reader with the Host Summary sheet name."""
        super().__init__("4.2 Vulnerable Hosts Summary")
    
    def read_sheet(self, excel_path):
        """
        Read the Host Summary sheet with specific parameters.
        Stops reading at the first completely empty row.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Host Summary data
        """
        # Let pandas handle the header row automatically
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=2,   # Skip first 2 rows → start at Row 3 where header is
            usecols="A:G"  # Read columns A to G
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
        df.columns = [col.lower().replace(' ', '_').replace('/', '_') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert Host Summary DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Host Summary JSON data
        """
        if df is None:
            return None
        return {"host_summary": df.to_dict(orient="records")} 