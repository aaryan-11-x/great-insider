"""Reader for the EOL Versions sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class EOLVersionsReader(BaseExcelReader):
    """Reader for the EOL Versions sheet."""
    
    def __init__(self):
        """Initialize the reader with the EOL Versions sheet name."""
        super().__init__("5.3 EOL Versions")
    
    def read_sheet(self, excel_path):
        """
        Read the EOL Versions sheet with specific parameters.
        Stops reading at the first completely empty row.
        If the third column header is empty, set it to 'version'.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the EOL Versions data
        """
        # Let pandas handle the header row automatically
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=24,   # Skip first 19 rows → start at Row 20 where header is
            usecols="A:C"  # Read columns A to C
        )
        
        # If the third column header is empty, set it to 'version'
        columns = list(df.columns)
        if len(columns) >= 3 and (pd.isna(columns[2]) or str(columns[2]).strip() == "Unnamed: 2"):
            columns[2] = "version"
            df.columns = columns
        
        # Find the first row that is completely empty
        empty_row_idx = None
        for idx, row in df.iterrows():
            if row.isna().all():
                empty_row_idx = idx
                break
        
        # If we found an empty row, truncate the DataFrame at that point
        if empty_row_idx is not None:
            df = df.iloc[:empty_row_idx]
        
        # Clean column names (lowercase, underscores, remove parentheses)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        # Convert None values to empty strings for version field
        if 'version' in df.columns:
            df['version'] = df['version'].fillna('')
        
        return df
    
    def to_json(self, df):
        """
        Convert EOL Versions DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the EOL Versions JSON data
        """
        if df is None:
            return None
        return {"eol_versions": df.to_dict(orient="records")} 