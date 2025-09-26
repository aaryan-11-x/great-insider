"""Base class for Excel sheet readers."""

import pandas as pd
from va_tool.utils import get_logger

logger = get_logger()

class BaseExcelReader:
    """Base class for reading Excel sheets."""
    
    def __init__(self, sheet_name):
        """
        Initialize the reader.
        
        Args:
            sheet_name: Name of the Excel sheet to read
        """
        self.sheet_name = sheet_name
    
    def read_sheet(self, excel_path, **kwargs):
        """
        Read the Excel sheet.
        
        Args:
            excel_path: Path to the Excel file
            **kwargs: Additional arguments for pd.read_excel
        
        Returns:
            DataFrame with the sheet data
        """
        try:
            df = pd.read_excel(excel_path, sheet_name=self.sheet_name, **kwargs)
            # Replace spaces with underscores in column names
            df.columns = [col.lower().replace(' ', '_').replace('/', '_') for col in df.columns]
            return df
        except Exception as e:
            logger.error(f"Error reading sheet {self.sheet_name}: {str(e)}")
            return None
    
    def to_json(self, df):
        """
        Convert DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the JSON data
        """
        if df is None:
            return None
        return df.to_dict(orient='records') 