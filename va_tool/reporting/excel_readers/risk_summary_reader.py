"""Reader for the Risk Summary sheet."""

from .base_reader import BaseExcelReader

class RiskSummaryReader(BaseExcelReader):
    """Reader for the Risk Summary sheet."""
    
    def __init__(self):
        """Initialize the reader with the Risk Summary sheet name."""
        super().__init__("4. Risk Summary")
    
    def read_sheet(self, excel_path):
        """
        Read the Risk Summary sheet with specific parameters.
        
        Args:
            excel_path: Path to the Excel file
        
        Returns:
            DataFrame with the Risk Summary data
        """
        return super().read_sheet(
            excel_path,
            skiprows=2,  # Skip first 2 rows → start at row 3
            nrows=4,     # Read 4 rows → rows 3 to 6
            usecols="A:C"  # Columns A to C
        )
    
    def to_json(self, df):
        """
        Convert Risk Summary DataFrame to JSON format.
        
        Args:
            df: DataFrame to convert
        
        Returns:
            Dictionary with the Risk Summary JSON data
        """
        if df is None:
            return None
        return {"risk_summary": super().to_json(df)} 