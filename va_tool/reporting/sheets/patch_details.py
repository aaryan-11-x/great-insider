"""Patch Details sheet generator."""

from va_tool.reporting.sheets.base import BaseSheetGenerator
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side


class PatchDetailsSheetGenerator(BaseSheetGenerator):
    """Generator for the Ageing of Vulnerabilities sheet."""
    
    def __init__(self):
        """Initialize the generator."""
        super().__init__(title="2.3 Patch Details")
        
        # KPMG color scheme
        self.kpmg_blue = "00338D"
        self.kpmg_light_blue = "DCE6F1"
        self.kpmg_dark_blue = "005EB8"
        self.kpmg_medium_blue = "0091DA"
        self.kpmg_accent_blue = "00A3E0"
        
        # Risk colors
        self.patch_status_colors = {
            "Available": "11AE43",  # Darker pastel red
            "Not Available": "D2170D"        # Darker pastel green
        }
    
    def generate(self, wb, df=None, **kwargs):
        """
        Generate the Patch Details sheet.
        
        Args:
            wb: Excel workbook
            df: DataFrame with vulnerability data
            **kwargs: Additional arguments
        
        Returns:
            The worksheet
        """
        self.logger.info("Generating Patch Details sheet")
        ws = super().generate(wb)
        
        # Apply KPMG styling
        self.apply_kpmg_styling(ws)
        
        # Add title with enhanced styling
        self.add_title(
            ws, "Patch Details", 
            font_size=14, merge_range='A1:E1'
        )
    
        # Check if we have the data
        if df is not None:
            cols = ["CVE", "Patch Status", "Source", "URL", "Tags"]
            self.add_headers(ws, cols, row=2)
            
            if all(col in df.columns for col in cols):
                # Write each row starting at row 3
                for r_idx, (_, row) in enumerate(df[cols].iterrows(), start=3):
                    for c_idx, col in enumerate(cols, start=1):
                        val = row[col]
                        cell = ws.cell(row=r_idx, column=c_idx, value=val)
                        self.apply_conditional_formatting(cell, col, val)
            else:
                ws["A3"] = "Required columns not found in data."
        else:
            ws["A2"] = "No patch data available."

        return ws
    
    def apply_kpmg_styling(self, ws):
        """Apply KPMG styling to the worksheet."""
        # Set title row styling
        title_cell = ws['A1']
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(start_color=self.kpmg_blue, end_color=self.kpmg_blue, fill_type="solid")
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Set row heights
        ws.row_dimensions[1].height = 30
        
        # Set column widths
        ws.column_dimensions["A"].width = 15  # CVE
        ws.column_dimensions["B"].width = 15  # Patch Status
        ws.column_dimensions["C"].width = 18  # Source
        ws.column_dimensions["D"].width = 60  # URL
        ws.column_dimensions["E"].width = 30  # Tags
    
    def add_headers(self, ws, headers, row=5):
        """Add headers with enhanced KPMG styling."""
        for i, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=i, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color=self.kpmg_dark_blue, end_color=self.kpmg_dark_blue, fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            
            # Add border
            cell.border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
    
    def apply_conditional_formatting(self, cell, column, value):
        """Apply cell‐level styling for only Available vs. Not Available."""
        # 1) Always give every cell a thin border
        side = Side(style="thin")
        cell.border = Border(left=side, right=side, top=side, bottom=side)

        # 2) If this is the Patch Status column, pick one of two colors
        if column == "Patch Status" and value is not None:
            cell.fill = PatternFill(
                start_color=self.patch_status_colors[value],
                end_color=self.patch_status_colors[value],
                fill_type="solid"
            )
            cell.font = Font(bold=True)
