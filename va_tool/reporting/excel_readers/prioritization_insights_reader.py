"""Reader for the Prioritization Insights sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class PrioritizationInsightsReader(BaseExcelReader):
    """Reader for the Prioritization Insights sheet."""
    
    def __init__(self):
        """Initialize the reader with the Prioritization Insights sheet name."""
        super().__init__("1. Prioritization Insights")
    
    def read_sheet(self, excel_path):
        """
        Read the Prioritization Insights sheet with specific parameters.
        Reads only rows 20 to 24 (inclusive), columns H to L.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Prioritization Insights data
        """
        # Read only the required rows and columns
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=19,   # Skip first 19 rows → start at Row 20 where header is
            nrows=4,       # Read 5 rows (20, 21, 22, 23, 24)
            usecols="H:L"  # Read columns H to L
        )
        
        # Clean column names (lowercase, underscores)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        return df
    
    def to_json(self, df):
        """
        Convert Prioritization Insights DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Prioritization Insights JSON data
        """
        if df is None:
            return None
        return {"prioritization_insights": df.to_dict(orient="records")} 