"""Reader for the MTTM by Severity sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class MTTMBySeverityReader(BaseExcelReader):
    """Reader for the MTTM by Severity sheet."""
    
    def __init__(self):
        """Initialize the reader with the MTTM by Severity sheet name."""
        super().__init__("2.4. MTTM by Severity")
    
    def read_sheet(self, excel_path):
        """
        Read the MTTM by Severity sheet with specific parameters.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the MTTM by Severity data
        """
        # Read from row 2 (index 1), columns A to C
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=1,   # Skip first row → start at Row 2 where header is
            usecols="A:C"  # Read columns A to C
            # No need for header=None → let pandas take row 2 as header automatically
        )
        
        # Drop fully empty rows
        df = df.dropna(how='all')
        
        # Clean column names (lowercase, underscores)
        df.columns = [col.lower().replace(' ', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert MTTM by Severity DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the MTTM by Severity JSON data
        """
        if df is None:
            return None
        return {"mttm_by_severity": df.to_dict(orient="records")} 