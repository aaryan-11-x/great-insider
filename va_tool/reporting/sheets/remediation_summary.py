"""Remediation Summary sheet generator."""

from va_tool.reporting.sheets.base import BaseSheetGenerator
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference
from openpyxl.utils import get_column_letter


class RemediationSummarySheetGenerator(BaseSheetGenerator):
    """Generator for the Patch Availability by Severity summary sheet."""
    
    def __init__(self):
        super().__init__(title="2. Remediation Insights")
        
        # KPMG colour scheme
        self.kpmg_blue = "00338D"
        self.kpmg_dark_blue = "005EB8"
    
    def generate(self, wb, df=None, **kwargs):
        """
        Generate the "Patch Availability by Severity" summary sheet.
        
        Args:
            wb: Excel workbook
            df: DataFrame with columns ['CVE','Risk','Patch Status','Source','URL','Tags']
        Returns:
            The worksheet
        """
        self.logger.info("Generating Remediation Summary sheet")
        ws = super().generate(wb)
        
        # Title styling
        self.apply_kpmg_styling(ws)
        self.add_title(
            ws,
            "Patch Availability by Severity",
            font_size=16,
            merge_range="A1:D1"
        )
        
        # Validate input
        required = {'CVE', 'Risk', 'Patch Status', 'Source', 'URL', 'Tags'}
        if df is None or not required.issubset(df.columns):
            ws["A3"] = "Required columns not found in data."
            return ws
        
        # Normalize severity
        df['Risk'] = (
            df['Risk']
            .fillna('None')
            .astype(str)
            .str.strip()
            .str.capitalize()
        )
        
        # Build summary
        levels = ['Critical', 'High', 'Medium', 'Low', 'None']
        summary = []
        for lvl in levels:
            sub = df[df['Risk'] == lvl]
            total = len(sub)
            patched = len(sub[sub['Patch Status'] == 'Available'])
            unpatched = total - patched
            summary.append({
                'Risk Severity': lvl,
                'Total Vulnerabilities': total,
                'With Patch Available': patched,
                'Without Patch Available': unpatched
            })
        
        # Headers (row 2)
        cols = [
            'Risk Severity',
            'Total Vulnerabilities',
            'With Patch Available',
            'Without Patch Available'
        ]
        self.add_headers(ws, cols, row=2)
        
        # Data rows (starting at row 3)
        thin = Side(style='thin')
        for r_idx, row in enumerate(summary, start=3):
            for c_idx, col in enumerate(cols, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=row[col])
                cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
        
        # Set all data columns to width=22 (same as original function)
        for col_idx in range(1, len(cols) + 1):
            letter = get_column_letter(col_idx)
            ws.column_dimensions[letter].width = 22
        
        # Add bar chart (same as original function)
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "Patch Availability by Severity"
        chart.x_axis.title = "Risk Severity"
        chart.y_axis.title = "# Vulnerabilities"
        chart.y_axis.majorGridlines = None
        
        data = Reference(ws, min_col=2, min_row=2, max_col=4, max_row=6)
        cats = Reference(ws, min_col=1, min_row=3, max_row=6)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        chart.width = 16
        chart.height = 8
        
        ws.add_chart(chart, "G3")
        return ws
    
    
    def apply_kpmg_styling(self, ws):
        """Apply KPMG styling to the title row."""
        title = ws['A1']
        title.font = Font(size=16, bold=True, color="FFFFFF")
        title.fill = PatternFill(
            start_color=self.kpmg_blue,
            end_color=self.kpmg_blue,
            fill_type="solid"
        )
        title.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30
    
    
    def add_headers(self, ws, headers, row=2):
        """Add header row styled in dark blue with white text."""
        side = Side(style="thin")
        for idx, h in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=idx, value=h)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color=self.kpmg_dark_blue,
                end_color=self.kpmg_dark_blue,
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = Border(left=side, right=side, top=side, bottom=side)
