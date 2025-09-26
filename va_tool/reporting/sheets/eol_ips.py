"""EOL IPs sheet generator with consistent and accurate vulnerability counting per IP."""

import pandas as pd
import os
import re
from openpyxl.chart import BarChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from va_tool.reporting.sheets.base import BaseSheetGenerator
from va_tool.utils import get_logger


class EOLIPsSheetGenerator(BaseSheetGenerator):
    """Generator for the EOL IPs sheet with consistent vulnerability counting."""
    
    def __init__(self):
        """Initialize the generator."""
        super().__init__(title="5.2 EOL IPs")
        self.seol_df = None
        self.all_ips_cache = None  # Cache for all IPs
    
    def generate(self, wb, df=None, output_dir=None, results_data=None, **kwargs):
        """Generate the EOL IPs sheet."""
        self.logger.info("Generating EOL IPs sheet")
        ws = super().generate(wb)
        
        # Add title
        self.add_title(
            ws, "IPs with End-of-Life Components", 
            font_size=14, merge_range='A1:F1'
        )
        
        if df is not None:
            eol_df = self.filter_eol_entries_robust(df)
            
            if not eol_df.empty:
                self.logger.info(f"Found {len(eol_df)} EOL/SEoL entries across {eol_df['Host'].nunique()} hosts")
                
                # Accurate analysis with proper vulnerability counting
                ip_summary, top_ips, all_ips = self.analyze_eol_ips_robust(eol_df)
                
                # Write statistics and tables
                self.write_ip_statistics(ws, ip_summary)
                self.write_top_ips_table(ws, top_ips)
                self.write_all_ips_table(ws, all_ips)
                
                # Create chart
                if not top_ips.empty:
                    self.create_ip_chart(ws, top_ips)
                    
                
            else:
                ws['A3'] = "No EOL components found in the vulnerability data."
                self.logger.warning("No EOL components found")
        else:
            ws['A3'] = "No vulnerability data provided."
        
        return ws
    
    def filter_eol_entries_robust(self, df):
        """Filter entries containing EOL/SEoL information with robust patterns."""
        if 'Plugin Output' not in df.columns or 'Name' not in df.columns:
            self.logger.error("Plugin Output or Name column not found")
            return pd.DataFrame()
        
        filtered_df = df.copy()
        filtered_df['Plugin Output'] = filtered_df['Plugin Output'].fillna('')
        filtered_df['Name'] = filtered_df['Name'].fillna('')
        
        # Improved and robust EOL/SEoL detection patterns
        eol_patterns = [
            r'\bEOL\b',
            r'\bSEoL\b',
            r'\bend\s*[-_ ]*of\s*[-_ ]*life\b',
            r'\bend\s*[-_ ]*of\s*[-_ ]*support\b',
            r'\bunsupported\s*[-_ ]*version\b',
            r'\bno\s*longer\s*supported\b',
            r'\bdeprecated\b',
            r'\bobsolete\b',
            r'\bend\s*[-_ ]*of\s*security\s*updates\b',
            r'\bsupport\s*ended\b',
            r'\breached\s*end\s*of\s*life\b',
            r'\bsecurity\s*end\s*of\s*life\b',
            r'\bsecurity[-_ ]*eol\b',
            r'\bseol\b',
        ]
        
        combined_pattern = '|'.join(eol_patterns)
        
        # Check Plugin Output column (primary)
        plugin_mask = filtered_df['Plugin Output'].str.contains(
            combined_pattern, case=False, na=False, regex=True
        )
        
        # Check Name column (secondary)
        name_mask = filtered_df['Name'].str.contains(
            combined_pattern, case=False, na=False, regex=True
        )
        
        # Combine both conditions
        final_mask = plugin_mask | name_mask
        eol_df = filtered_df[final_mask]
        
        self.logger.info(f"Consistent EOL Filter Results: {len(eol_df)} entries")
        
        # Validate Host column
        if not eol_df.empty:
            valid_hosts = eol_df['Host'].notna().sum()
            unique_hosts = eol_df['Host'].nunique()
            sample_hosts = eol_df['Host'].dropna().unique()[:5]
            self.logger.info(f"Host validation: {valid_hosts} valid hosts, {unique_hosts} unique")
            self.logger.info(f"Sample hosts: {list(sample_hosts)}")
        
        return eol_df
    
    def analyze_eol_ips_robust(self, eol_df):
        """Accurate analysis of IPs with EOL vulnerabilities - one count per unique (Plugin ID, Name, Host)."""
        if eol_df.empty or 'Host' not in eol_df.columns:
            self.logger.warning("No valid EOL DataFrame or Host column missing")
            return {}, pd.DataFrame(), pd.DataFrame()
        
        # Clean and validate host data
        valid_eol_df = eol_df.dropna(subset=['Host'])
        valid_eol_df = valid_eol_df[valid_eol_df['Host'].astype(str).str.strip() != '']
        
        if valid_eol_df.empty:
            self.logger.warning("No valid Host entries found")
            return {}, pd.DataFrame(), pd.DataFrame()
        
        self.logger.info(f"Analyzing {len(valid_eol_df)} valid EOL entries across IPs")
        
        # Deduplicate by Plugin ID, Name, and Host (one unique vuln per IP)
        unique_vulns_per_ip = valid_eol_df.drop_duplicates(subset=['Plugin ID', 'Name', 'Host'])
        
        # Count unique EOL vulnerabilities per IP
        ip_vuln_counts = unique_vulns_per_ip.groupby('Host').size().reset_index(name='EOL Vulnerability Count')
        ip_vuln_counts = ip_vuln_counts.sort_values('EOL Vulnerability Count', ascending=False)
        
        # Rename for consistency
        ip_vuln_counts = ip_vuln_counts.rename(columns={'Host': 'IP'})
        
        # Prepare summary
        total_ips = len(ip_vuln_counts)
        ip_summary = {
            'Total IPs with EOL Vulnerabilities': total_ips,
            'Total Unique EOL Vulnerabilities': len(unique_vulns_per_ip),
            'Average EOL Vulnerabilities per IP': round(ip_vuln_counts['EOL Vulnerability Count'].mean(), 2) if total_ips > 0 else 0,
            'Maximum EOL Vulnerabilities on Single IP': ip_vuln_counts['EOL Vulnerability Count'].max() if total_ips > 0 else 0,
            'IPs with 1 EOL Vulnerability': (ip_vuln_counts['EOL Vulnerability Count'] == 1).sum(),
            'IPs with 2-5 EOL Vulnerabilities': ((ip_vuln_counts['EOL Vulnerability Count'] > 1) & (ip_vuln_counts['EOL Vulnerability Count'] <= 5)).sum(),
            'IPs with >5 EOL Vulnerabilities': (ip_vuln_counts['EOL Vulnerability Count'] > 5).sum()
        }
        
        # Top IPs for chart (limit to 15 for readability)
        top_ips = ip_vuln_counts.head(15)
        all_ips = ip_vuln_counts.copy()
        
        # Logging for verification
        self.logger.info(f"Consistent IP Analysis Results:")
        self.logger.info(f"  Total IPs with EOL vulnerabilities: {ip_summary['Total IPs with EOL Vulnerabilities']}")
        self.logger.info(f"  Total unique EOL vulnerabilities: {ip_summary['Total Unique EOL Vulnerabilities']}")
        self.logger.info(f"  Average vulnerabilities per IP: {ip_summary['Average EOL Vulnerabilities per IP']}")
        self.logger.info(f"  Max vulnerabilities on single IP: {ip_summary['Maximum EOL Vulnerabilities on Single IP']}")
        if not top_ips.empty:
            self.logger.info('Top 5 IPs:')
            for _, row in top_ips.head(5).iterrows():
                self.logger.info(f"  {row['IP']}: {row['EOL Vulnerability Count']} vulnerabilities")
        
        return ip_summary, top_ips, all_ips
    
    def write_ip_statistics(self, ws, ip_summary):
        """Write IP statistics to worksheet with consistent labeling."""
        # Header
        ws['A3'] = "EOL IP Statistics (Consistent Counting)"
        ws['A3'].font = Font(bold=True, size=12, color="FFFFFF")
        ws['A3'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws.merge_cells('A3:B3')
        
        # Statistics with consistent labeling
        row = 4
        for stat, value in ip_summary.items():
            # Statistic name
            stat_cell = ws.cell(row=row, column=1, value=stat)
            stat_cell.font = Font(bold=True)
            stat_cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            
            # Statistic value
            value_cell = ws.cell(row=row, column=2, value=value)
            value_cell.alignment = Alignment(horizontal="center")
            
            # Special highlighting for key metrics
            if "Total IPs with EOL" in stat:
                value_cell.font = Font(bold=True, size=12, color="9C0006")
                value_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            elif "Total Unique EOL Vulnerabilities" in stat:
                value_cell.font = Font(bold=True, color="0066CC")
                value_cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
            
            row += 1
        
        # Set column widths
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 15
    
    def write_headers(self, ws, headers, row):
        """Write formatted headers."""
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
    
    def write_top_ips_table(self, ws, top_ips):
        """Write top IPs table with consistent vulnerability counting."""
        start_row = 12
        self.add_section_title(ws, "Top IPs with Most EOL Vulnerabilities (Unique Counts)", cell=f"A{start_row}")
        headers = ['IP Address', 'Unique EOL Vulnerabilities', 'Risk Level']
        self.write_headers(ws, headers, start_row + 1)
        for i, (_, row) in enumerate(top_ips.iterrows()):
            row_idx = start_row + 2 + i
            ip_value = row['IP']
            count_value = row['EOL Vulnerability Count']
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            ip_cell = ws.cell(row=row_idx, column=1, value=ip_value)
            ip_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell = ws.cell(row=row_idx, column=2, value=count_value)
            count_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell.alignment = Alignment(horizontal="center")
            risk_level, risk_color = self.get_risk_level_and_color(count_value)
            risk_cell = ws.cell(row=row_idx, column=3, value=risk_level)
            risk_cell.font = Font(color=risk_color, bold=True)
            risk_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            risk_cell.alignment = Alignment(horizontal="center")
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 22
        ws.column_dimensions['C'].width = 15
    
    def write_all_ips_table(self, ws, all_ips):
        """Write complete list of all IPs with consistent counts."""
        if all_ips.empty:
            self.logger.warning("No IPs to write to complete list")
            return
        
        start_row = 50  # Position after charts
        
        # Section title with count and clarification
        self.add_section_title(ws, f"Complete List of All IPs with EOL Vulnerabilities ({len(all_ips)} total)", cell=f"A{start_row}")
        
        # Summary count with clarification
        summary_cell = ws.cell(row=start_row+1, column=1, value=f"Total IPs Listed: {len(all_ips)} (unique vulnerabilities per IP)")
        summary_cell.font = Font(bold=True, color="0066CC")
        summary_cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
        
        # Headers - Clear labeling
        header_row = start_row + 2
        headers = ['IP Address', 'Unique EOL Vulnerabilities', 'Plugin Output Only EOL Count', 'Risk Level']
        self.write_headers(ws, headers, header_row)
        
        # Data with validation
        data_start_row = header_row + 1
        written_count = 0
        total_vulnerabilities = 0
        
        self.logger.info(f"Writing {len(all_ips)} IPs to complete list")
        
        for i, (_, row) in enumerate(all_ips.iterrows()):
            current_row = data_start_row + i
            ip_value = row['IP']
            count_value = row['EOL Vulnerability Count']
            plugin_output_count = int(row.get('Plugin Output Only EOL Count', 0))
            
            # Validate IP value
            if pd.isna(ip_value) or str(ip_value).strip() == '':
                self.logger.warning(f"Skipping invalid IP at index {i}: '{ip_value}'")
                continue
            
            # Validate count value
            if pd.isna(count_value) or count_value <= 0:
                self.logger.warning(f"Invalid count for IP {ip_value}: {count_value}")
                continue
            
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            
            # IP Address
            ip_cell = ws.cell(row=current_row, column=1, value=str(ip_value))
            ip_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Count
            count_cell = ws.cell(row=current_row, column=2, value=count_value)
            count_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell.alignment = Alignment(horizontal="center")
            
            # Plugin Output Only EOL Count
            plugin_output_cell = ws.cell(row=current_row, column=3, value=plugin_output_count)
            plugin_output_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            plugin_output_cell.alignment = Alignment(horizontal="center")
            
            # Risk level and color
            risk_level, risk_color = self.get_risk_level_and_color(count_value)
            
            risk_cell = ws.cell(row=current_row, column=4, value=risk_level)
            risk_cell.font = Font(color=risk_color, bold=True)
            risk_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            risk_cell.alignment = Alignment(horizontal="center")
            
            written_count += 1
            total_vulnerabilities += count_value
        
        # Validation summary
        if written_count != len(all_ips):
            self.logger.warning(f"IP writing mismatch: Expected {len(all_ips)}, wrote {written_count}")
        else:
            self.logger.info(f"Successfully wrote all {written_count} IPs with consistent counts")
        
        # Update summary count with validation info
        summary_cell.value = f"Total IPs Listed: {written_count} (verified - {total_vulnerabilities} total vulnerabilities)"
        
        # Set column widths
        ws.column_dimensions['A'].width = 25
        ws.column_dimensions['B'].width = 22
        ws.column_dimensions['C'].width = 22
        ws.column_dimensions['D'].width = 15
        
        # Verification footer
        footer_row = data_start_row + len(all_ips) + 2
        footer_cell = ws.cell(row=footer_row, column=1, value=f"✓ Verification: {written_count} IPs written, {total_vulnerabilities} total vulnerabilities")
        footer_cell.font = Font(italic=True, color="808080")
        
        # Log verification details
        if written_count > 0:
            self.logger.info(f"IP List Verification:")
            self.logger.info(f"  IPs written: {written_count}")
            self.logger.info(f"  Total vulnerabilities: {total_vulnerabilities}")
            self.logger.info(f"  Average per IP: {total_vulnerabilities/written_count:.2f}")
            
            # Log top and bottom entries for verification
            first_ips = all_ips.head(3)
            last_ips = all_ips.tail(3)
            self.logger.info("First 3 IPs:")
            for _, row in first_ips.iterrows():
                self.logger.info(f"  {row['IP']}: {row['EOL Vulnerability Count']} vulnerabilities")
            self.logger.info("Last 3 IPs:")
            for _, row in last_ips.iterrows():
                self.logger.info(f"  {row['IP']}: {row['EOL Vulnerability Count']} vulnerabilities")
    
    def get_risk_level_and_color(self, count_value):
        """Get risk level and color based on EOL vulnerability count."""
        if count_value > 10:
            return "Critical", "FF0000"  # Red
        elif count_value > 5:
            return "High", "FF8000"      # Orange
        elif count_value > 2:
            return "Medium", "FFBF00"    # Amber
        else:
            return "Low", "00FF00"       # Green
    
    def create_ip_chart(self, ws, top_ips):
        """Create horizontal bar chart for top IPs with accurate data."""
        # Limit to top 12 for readability and sort properly
        display_ips = top_ips.head(12).sort_values('EOL Vulnerability Count', ascending=False)
        
        # Clear and rewrite the display data (update table if needed)
        start_row = 14  # After headers
        
        # Write chart data (validate data before charting)
        chart_data_written = 0
        for i, (_, row) in enumerate(display_ips.iterrows()):
            row_idx = start_row + i
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            
            # Validate data before writing
            ip_value = row['IP']
            count_value = row['EOL Vulnerability Count']
            
            if pd.isna(ip_value) or pd.isna(count_value) or count_value <= 0:
                self.logger.warning(f"Skipping invalid chart data: IP={ip_value}, Count={count_value}")
                continue
            
            # IP Address
            ip_cell = ws.cell(row=row_idx, column=1, value=str(ip_value))
            ip_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Count
            count_cell = ws.cell(row=row_idx, column=2, value=count_value)
            count_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell.alignment = Alignment(horizontal="center")
            
            # Risk
            risk_level, risk_color = self.get_risk_level_and_color(count_value)
            risk_cell = ws.cell(row=row_idx, column=3, value=risk_level)
            risk_cell.font = Font(color=risk_color, bold=True)
            risk_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            risk_cell.alignment = Alignment(horizontal="center")
            
            chart_data_written += 1
        
        if chart_data_written == 0:
            self.logger.warning("No valid data for chart creation")
            return
        
        # Create chart with validated data
        chart = BarChart()
        chart.type = "bar"  # Horizontal bars
        chart.style = 10
        chart.title = "Top IPs by Unique EOL Vulnerability Count"
        chart.x_axis.title = "Number of Unique EOL Vulnerabilities"
        chart.y_axis.title = "IP Address"
        
        # Set data references for validated data
        data = Reference(ws, min_col=2, max_col=2, min_row=start_row, max_row=start_row+chart_data_written-1)
        cats = Reference(ws, min_col=1, max_col=1, min_row=start_row, max_row=start_row+chart_data_written-1)
        
        chart.add_data(data, titles_from_data=False)
        chart.set_categories(cats)
        
        # Add data labels
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True
        
        # Chart size and position
        chart.width = 20
        chart.height = 16
        
        # Position chart
        chart_position = f"D{start_row + chart_data_written + 1}"
        ws.add_chart(chart, chart_position)
        
        self.logger.info(f"Created IP chart with {chart_data_written} validated IPs at {chart_position}")
    
    def add_section_title(self, ws, title, cell="A1", font_size=12):
        """Add section title with styling."""
        ws[cell] = title
        ws[cell].font = Font(bold=True, size=font_size)
        ws[cell].fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")