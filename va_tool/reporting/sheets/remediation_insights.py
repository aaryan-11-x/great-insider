"""Remediation Insights sheet generator."""

from va_tool.reporting.sheets.base import BaseSheetGenerator
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.chart import BarChart, Reference


class RemediationInsightsSheetGenerator(BaseSheetGenerator):
    """Generator for the Remediation Insights sheet."""
    
    def __init__(self):
        super().__init__(title="2.1 Remediation Insights")
        
        # KPMG color scheme
        self.kpmg_blue = "00338D"
        self.kpmg_light_blue = "DCE6F1"
        self.kpmg_dark_blue = "005EB8"
        self.kpmg_medium_blue = "0091DA"
        self.kpmg_accent_blue = "00A3E0"
    
    def generate(self, wb, df=None, **kwargs):
        """
        Generate the Remediation Insights sheet.
        
        Args:
            wb: Excel workbook
            df: DataFrame with vulnerability data
        Returns:
            The worksheet
        """
        self.logger.info("Generating Remediation Insights sheet")
        ws = super().generate(wb)
        
        # Apply KPMG styling & title
        self.apply_kpmg_styling(ws)
        self.add_title(
            ws,
            "Remediation Insights",
            font_size=16,
            merge_range="A1:H1"
        )
        
        # Validate data
        if df is None or "Solution" not in df.columns:
            ws["A3"] = "No remediation data available."
            return ws
        
        valid_df = df[
            df["Solution"].notnull() &
            df["Solution"].astype(str).str.strip().ne("")
        ]
        if valid_df.empty:
            ws["A3"] = "No remediation entries with solutions."
            return ws
        
        severity_col = next(
            (c for c in df.columns if "Risk" in c or "Severity" in c),
            None
        )
        if severity_col is None:
            ws["A3"] = "No severity column found."
            return ws
        
        valid_df[severity_col] = valid_df[severity_col].fillna("None")
        
        severity_counts = (
            valid_df
            .groupby(["Solution", severity_col])
            .size()
            .unstack(fill_value=0)
        )
        for level in ["Critical", "High", "Medium", "Low", "None"]:
            if level not in severity_counts.columns:
                severity_counts[level] = 0
        
        severity_counts["Total Vulnerabilities Closed"] = severity_counts[
            ["Critical", "High", "Medium", "Low", "None"]
        ].sum(axis=1)
        
        severity_counts = severity_counts.sort_values(
            by=["Critical", "High", "Medium", "Low", "None"],
            ascending=False
        )
        
        # Prepare for writing
        severity_counts.reset_index(inplace=True)
        severity_counts.rename(columns={"Solution": "Remediation"}, inplace=True)
        severity_counts.insert(0, "Rank", range(1, len(severity_counts) + 1))
        
        # Header row
        headers = list(severity_counts.columns)
        self.add_headers(ws, headers, row=2)
        
        # Data rows
        thin = Side(style="thin")
        for r_idx, row in enumerate(severity_counts.itertuples(index=False), start=3):
            for c_idx, value in enumerate(row, start=1):
                cell = ws.cell(row=r_idx, column=c_idx, value=value)
                cell.border = Border(left=thin, right=thin, top=thin, bottom=thin)
        
        # Build bar chart (top 10 by Critical)
        last_row = min(ws.max_row, 2 + 10)
        chart = BarChart(type="bar", style=10)
        chart.title = "Top 10 Remediations by Critical Vulnerabilities Closed"
        chart.x_axis.title = "Critical Vulnerabilities Closed"
        chart.y_axis.title = "Remediation"
        chart.legend = None
        chart.y_axis.tickLblPos = "low"
        
        data = Reference(ws, min_col=3, min_row=2, max_row=last_row)
        cats = Reference(ws, min_col=2, min_row=3, max_row=last_row)
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        # Tighter size & KPMG accent fill
        chart.width, chart.height = 12, 6
        
        # Shift left: anchor at J3 instead of M3
        ws.add_chart(chart, "J3")
        return ws
    
    
    def apply_kpmg_styling(self, ws):
        """Apply KPMG styling to the worksheet title and layout."""
        title_cell = ws["A1"]
        title_cell.font = Font(size=16, bold=True, color="FFFFFF")
        title_cell.fill = PatternFill(
            start_color=self.kpmg_blue, end_color=self.kpmg_blue, fill_type="solid"
        )
        title_cell.alignment = Alignment(horizontal="center", vertical="center")
        
        ws.row_dimensions[1].height = 30
        
        # Column widths
        ws.column_dimensions["A"].width = 6    # Rank
        ws.column_dimensions["B"].width = 35   # Remediation
        for col in ["C", "D", "E", "F", "G"]:
            ws.column_dimensions[col].width = 8
        ws.column_dimensions["H"].width = 18   # Total Vulnerabilities Closed
    
    
    def add_headers(self, ws, headers, row=2):
        """Add a header row with KPMG dark-blue fill & white bold text."""
        side = Side(style="thin")
        for idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=idx, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(
                start_color=self.kpmg_dark_blue,
                end_color=self.kpmg_dark_blue,
                fill_type="solid"
            )
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = Border(left=side, right=side, top=side, bottom=side)
