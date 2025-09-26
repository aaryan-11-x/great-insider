"""Reader for the Unique Vulnerabilities sheet."""

import pandas as pd
import numpy as np
from .base_reader import BaseExcelReader

class UniqueVulnerabilitiesReader(BaseExcelReader):
    """Reader for the Unique Vulnerabilities sheet."""
    
    def __init__(self):
        """Initialize the reader with the Unique Vulnerabilities sheet name."""
        super().__init__("3.3 Unique Vulnerabilities")
    
    def read_sheet(self, excel_path):
        """
        Read the Unique Vulnerabilities sheet with specific parameters.
        Stops reading at the first completely empty row.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Unique Vulnerabilities data
        """
        # Let pandas handle the header row automatically
        df = pd.read_excel(
            excel_path,
            sheet_name=self.sheet_name,
            skiprows=15,   # Skip first 15 rows → start at Row 16 where header is
            usecols="A:I"  # Read columns A to I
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
        
        # Clean column names (lowercase, underscores, remove parentheses)
        df.columns = [col.lower().replace(' ', '_').replace('/', '_').replace('(', '').replace(')', '') for col in df.columns]
        
        # Replace NaN values with None
        df = df.replace({np.nan: None})
        
        # Convert cvss_score and epss_score to strings
        if 'cvss_score' in df.columns:
            df['cvss_score'] = df['cvss_score'].fillna('').astype(str)
        if 'epss_score' in df.columns:
            df['epss_score'] = df['epss_score'].fillna('').astype(str)
        
        # Convert None values to empty strings for remediation field
        if 'remediation' in df.columns:
            df['remediation'] = df['remediation'].fillna('')
        
        return df
    
    def to_json(self, df):
        """
        Convert Unique Vulnerabilities DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Unique Vulnerabilities JSON data
        """
        if df is None:
            return None
        return {"unique_vulnerabilities": df.to_dict(orient="records")} 