"""Remediation-Unique Vuln sheet generator."""

from va_tool.reporting.sheets.base import BaseSheetGenerator
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

class RemediationUniqueVulnSheetGenerator(BaseSheetGenerator):
    """Generator for the Remediation to Unique Vulnerabilities sheet."""
    
    def __init__(self):
        super().__init__(title="2.2 Remediation-Unique Vuln")
        
        # KPMG color scheme
        self.kpmg_blue = "00338D"
        self.kpmg_light_blue = "DCE6F1"
        self.kpmg_dark_blue = "005EB8"
        self.kpmg_medium_blue = "0091DA"
        self.kpmg_accent_blue = "00A3E0"
        
        # Risk colors
        self.risk_colors = {
            "Critical": "FF7D7D",  # Darker pastel red
            "High": "FFB366",      # Darker pastel orange
            "Medium": "FFDA66",    # Darker pastel yellow
            "Low": "99CC99"        # Darker pastel green
        }

    def generate(self, wb, df=None, **kwargs):
        """
        Generate the Remediation to Unique Vulnerabilities sheet.

        Args:
            wb: Excel workbook
            df: DataFrame with columns ["Remediation","Unique Vulnerability","Risk Rating"]
        """
        self.logger.info("Generating Remediation-Unique Vulnerabilities sheet")
        ws = super().generate(wb)
        
        # Title
        self.apply_kpmg_styling(ws)
        self.add_title(
            ws, "Remediation to Unique Vulnerabilities",
            font_size=14, merge_range="A1:C1"
        )

        # Data
        if df is not None:
            # your DataFrame actually has these three columns:
            input_cols      = ["Solution", "CVE", "Risk"]
            display_headers = ["Remediation", "Unique Vulnerability", "Risk Rating"]

            # write the header row with your display names
            self.add_headers(ws, display_headers, row=2)

            # check the real column names, not the display names
            if all(col in df.columns for col in input_cols):
                # 1) filter out any rows without a CVE (null or blank)
                valid = df[df["CVE"].notna() & df["CVE"].astype(str).str.strip().astype(bool)]
                # 1a) drop repeated CVEs, keep only the first
                valid = valid.drop_duplicates(subset=["CVE"], keep="first")

                # 2) iterate only over the filtered set
                for r_idx, row in enumerate(valid[input_cols].itertuples(index=False), start=3):
                    for c_idx, (val, hdr) in enumerate(zip(row, display_headers), start=1):
                        cell = ws.cell(row=r_idx, column=c_idx, value=val)
                        cell.alignment = Alignment(wrap_text=True, vertical="top")
                        # only color-code the Risk Rating column
                        if hdr == "Risk Rating":
                            self.apply_conditional_formatting(cell, hdr, val)
            else:
                missing = [c for c in input_cols if c not in df.columns]
                ws["A3"] = f"Required columns not found: {', '.join(missing)}"
        else:
            ws["A2"] = "No remediation data available."

        return ws

    def apply_kpmg_styling(self, ws):
        """Apply KPMG styling to title row and set column widths."""
        title = ws["A1"]
        title.font = Font(size=16, bold=True, color="FFFFFF")
        title.fill = PatternFill(fill_type="solid", start_color=self.kpmg_blue, end_color=self.kpmg_blue)
        title.alignment = Alignment(horizontal="center", vertical="center")
        ws.row_dimensions[1].height = 30
        
        # Set column widths for three columns
        ws.column_dimensions["A"].width = 50  # Remediation
        ws.column_dimensions["B"].width = 20  # Unique Vulnerability
        ws.column_dimensions["C"].width = 15  # Risk Rating

    def add_headers(self, ws, headers, row=2):
        """Add header row with KPMG dark blue background."""
        for idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=row, column=idx, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(fill_type="solid", start_color=self.kpmg_dark_blue, end_color=self.kpmg_dark_blue)
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            side = Side(style="thin")
            cell.border = Border(left=side, right=side, top=side, bottom=side)

    def apply_conditional_formatting(self, cell, column, value):
        """Apply a border to every cell and color-code the Risk Rating column."""
        side = Side(style="thin")
        cell.border = Border(left=side, right=side, top=side, bottom=side)
        
        if column == "Risk Rating":
            color = self.risk_colors.get(str(value), None)
            if color:
                cell.fill = PatternFill(fill_type="solid", start_color=color, end_color=color)
                cell.font = Font(bold=True)
