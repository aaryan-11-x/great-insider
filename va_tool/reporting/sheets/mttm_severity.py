"""MTTM by Severity sheet generator."""

import pandas as pd
from va_tool.reporting.sheets.base import BaseSheetGenerator
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

class MTTMSeveritySheetGenerator(BaseSheetGenerator):
    """Generator for the Mean Time To Mitigate (MTTM) by Severity sheet."""
    
    def __init__(self):
        super().__init__(title="2.4. MTTM by Severity")
        
        # KPMG color scheme
        self.kpmg_blue        = "00338D"
        self.kpmg_light_blue  = "DCE6F1"
        self.kpmg_dark_blue   = "005EB8"
        self.kpmg_medium_blue = "0091DA"
        self.kpmg_accent_blue = "00A3E0"
        
        # Risk colors
        self.risk_colors = {
            "Critical": "FF7D7D",  
            "High":     "FFB366",  
            "Medium":   "FFDA66",  
            "Low":      "99CC99"   
        }

    def generate(self, wb, df=None, **kwargs):
        """
        Generate the MTTM by Severity sheet.

        Args:
            wb: Excel workbook
            df: processed_df containing at least:
                "Plugin Publication Date",
                "Plugin Modification Date",
                "Risk"
        """
        self.logger.info("Generating MTTM by Severity sheet")
        ws = super().generate(wb)
        
        # Title
        self.apply_kpmg_styling(ws)
        self.add_title(
            ws, "MTTM by Severity",
            font_size=14, merge_range="A1:C1"
        )
        
        # Data
        if df is not None:
            input_cols      = ["Plugin Publication Date", "Plugin Modification Date", "Risk"]
            display_headers = ["Risk Severity", "Vulnerability Count", "Average MTTM (Days)"]
            
            if all(col in df.columns for col in input_cols):
                tmp = df[input_cols].copy()
                tmp[input_cols[0]] = pd.to_datetime(tmp[input_cols[0]], errors="coerce")
                tmp[input_cols[1]] = pd.to_datetime(tmp[input_cols[1]], errors="coerce")
                tmp["mttm_days"] = (tmp[input_cols[1]] - tmp[input_cols[0]]).dt.days
                
                valid = tmp.dropna(subset=["mttm_days", input_cols[2]])
                
                if not valid.empty:
                    summary = (
                        valid
                        .groupby(valid[input_cols[2]].astype(str).str.capitalize())["mttm_days"]
                        .agg(count="size", mean="mean")
                        .reset_index()
                    )
                    summary.columns = display_headers

                    # enforce desired order
                    order = ["Critical", "High", "Medium", "Low"]
                    summary["Risk Severity"] = pd.Categorical(
                        summary["Risk Severity"],
                        categories=order,
                        ordered=True
                    )
                    summary = summary.sort_values("Risk Severity").reset_index(drop=True)
                    
                    # Headers
                    self.add_headers(ws, display_headers, row=2)
                    
                    # Rows
                    for r_idx, row in enumerate(summary.itertuples(index=False), start=3):
                        for c_idx, value in enumerate(row, start=1):
                            header = display_headers[c_idx-1]
                            cell = ws.cell(row=r_idx, column=c_idx, value=value)
                            cell.alignment = Alignment(horizontal="center", vertical="center")
                            self.apply_conditional_formatting(cell, header, value)
                else:
                    ws["A3"] = "No valid MTTM data."
            else:
                missing = [c for c in input_cols if c not in df.columns]
                ws["A3"] = f"Missing required columns: {', '.join(missing)}"
        else:
            ws["A2"] = "No data available."
        
        return ws

    def apply_kpmg_styling(self, ws):
        """Apply KPMG styling to title row and set column widths."""
        title = ws["A1"]
        title.font      = Font(size=16, bold=True, color="FFFFFF")
        title.fill      = PatternFill(start_color=self.kpmg_blue, end_color=self.kpmg_blue, fill_type="solid")
        title.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30
        
        ws.column_dimensions["A"].width = 20  
        ws.column_dimensions["B"].width = 20  
        ws.column_dimensions["C"].width = 25  

    def add_headers(self, ws, headers, row=2):
        """Add header row with KPMG dark blue background."""
        for idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=idx, value=header)
            cell.font      = Font(bold=True, color="FFFFFF")
            cell.fill      = PatternFill(start_color=self.kpmg_dark_blue, end_color=self.kpmg_dark_blue, fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            side = Side(style="thin")
            cell.border    = Border(left=side, right=side, top=side, bottom=side)

    def apply_conditional_formatting(self, cell, column, value):
        """Apply a thin border to every cell and color-code Risk Severity."""
        side = Side(style="thin")
        cell.border = Border(left=side, right=side, top=side, bottom=side)
        
        if column == "Risk Severity":
            color = self.risk_colors.get(str(value), None)
            if color:
                cell.fill = PatternFill(fill_type="solid", start_color=color, end_color=color)
                cell.font = Font(bold=True)
