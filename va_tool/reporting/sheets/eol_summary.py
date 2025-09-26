"""Fixed EOL Summary sheet generator with consistent counting logic and improved software extraction."""

import pandas as pd
import os
import re
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from va_tool.reporting.sheets.base import BaseSheetGenerator
from va_tool.utils import get_logger


class EOLSummarySheetGenerator(BaseSheetGenerator):
    """Generator for EOL Summary sheet with consistent counting logic."""
    
    def __init__(self):
        """Initialize the generator."""
        super().__init__(title="5.0 EOL Summary")
        self.logger = get_logger()
        
        # Comprehensive blacklist to prevent month names and invalid terms
        self.invalid_software_names = {
            # Months
            'january', 'february', 'march', 'april', 'may', 'june',
            'july', 'august', 'september', 'october', 'november', 'december',
            'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec',
            
            # Common invalid words
            'the', 'and', 'or', 'version', 'product', 'software', 'system', 'application',
            'detection', 'remote', 'local', 'multiple', 'unsupported', 'supported',
            'end', 'life', 'support', 'eol', 'seol', 'security', 'update', 'updates',
            'patch', 'vulnerability', 'cve', 'unknown', 'test', 'check', 'server',
            'service', 'services', 'component', 'components', 'tool', 'tools',
            'platform', 'framework', 'runtime', 'environment', 'module', 'library'
        }
    
    def generate(self, wb, df=None, output_dir=None, results_data=None, **kwargs):
        """Generate the EOL Summary sheet."""
        self.logger.info("Generating EOL Summary sheet")
        ws = super().generate(wb)
        
        # Add title
        self.add_title(
            ws, "End of Life Components Summary", 
            font_size=16, bold=True, merge_range='A1:H1'
        )
        
        if df is not None:
            # Filter for EOL entries using consistent logic
            eol_df = self.filter_eol_entries_consistent(df)
            
            if not eol_df.empty:
                self.logger.info(f"Found {len(eol_df)} EOL entries")
                
                # Process the data with consistent counting
                summary_data = self.process_eol_data_consistent(eol_df)
                
                # Write overview metrics
                self.write_overview_metrics(ws, summary_data)
                
                # Create charts
                self.create_summary_charts(ws, summary_data)
                
            else:
                ws['A3'] = "No EOL components found in the vulnerability data."
                self.logger.warning("No EOL components found")
        else:
            ws['A3'] = "No vulnerability data provided."
        
        return ws
    
    def filter_eol_entries_consistent(self, df):
        """Filter entries containing EOL information with consistent pattern matching."""
        if 'Plugin Output' not in df.columns:
            self.logger.error("Plugin Output column not found")
            return pd.DataFrame()
        
        filtered_df = df.copy()
        filtered_df['Plugin Output'] = filtered_df['Plugin Output'].fillna('')
        filtered_df['Name'] = filtered_df['Name'].fillna('')
        
        # Standardized EOL detection patterns (same as other sheets)
        eol_patterns = [
            r'\bEOL\b',
            r'\bend\s+of\s+life\b',
            r'\bend\s+of\s+support\b',
            r'\bunsupported\s+version\b',
            r'\bno\s+longer\s+supported\b',
            r'\bdeprecated\b',
            r'\bobsolete\b',
            r'\bSEoL\b',
            r'\bend\s+of\s+security\s+updates\b',
            r'\bsupport\s+ended\b',
            r'\breached\s+end\s+of\s+life\b'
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
        
        self.logger.info(f"Consistent EOL Filter Results:")
        self.logger.info(f"  Total vulnerabilities: {len(df)}")
        self.logger.info(f"  Plugin Output matches: {plugin_mask.sum()}")
        self.logger.info(f"  Name matches: {name_mask.sum()}")
        self.logger.info(f"  Total EOL entries: {len(eol_df)}")
        
        return eol_df
    
    def process_eol_data_consistent(self, eol_df):
        """Process EOL data with consistent counting - one count per unique vulnerability, including Unknown software."""
        unique_eol_df = eol_df.drop_duplicates(subset=['Plugin ID', 'Name'])

        total_vulnerabilities = len(eol_df)
        unique_vulnerabilities = len(unique_eol_df)
        affected_hosts = eol_df['Host'].nunique()

        # Risk distribution for all unique vulnerabilities
        all_risk_counts = unique_eol_df['Risk'].value_counts().reset_index()
        all_risk_counts.columns = ['Risk', 'Count']
        all_risks = ["Critical", "High", "Medium", "Low"]
        all_risk_dict = {row['Risk']: row['Count'] for _, row in all_risk_counts.iterrows()}
        complete_all_risk_counts = []
        for risk in all_risks:
            complete_all_risk_counts.append({'Risk': risk, 'Count': all_risk_dict.get(risk, 0)})
        all_risk_counts_df = pd.DataFrame(complete_all_risk_counts)

        # Extract software for all unique vulnerabilities
        processed_data = []
        for _, row in unique_eol_df.iterrows():
            plugin_output = str(row.get('Plugin Output', '')) if pd.notna(row.get('Plugin Output')) else ""
            name = str(row['Name']) if pd.notna(row.get('Name')) else ""
            software_info = self.extract_primary_software_info_improved(plugin_output, name)
            if self.is_valid_software_name_strict(software_info['software']):
                extraction_status = "Extracted"
            else:
                software_info['software'] = "Unknown"
                extraction_status = "Unknown"
            processed_data.append({
                'Plugin ID': row.get('Plugin ID', ''),
                'Name': name,
                'Host': row.get('Host', ''),
                'Risk': row.get('Risk', ''),
                'Software': software_info['software'],
                'Version': software_info['version'],
                'Category': software_info['category'],
                'Plugin Output': plugin_output,
                'Software Extraction Status': extraction_status
            })

        processed_df = pd.DataFrame(processed_data)

        # Software distribution (including Unknown)
        software_counts = processed_df['Software'].value_counts().reset_index()
        software_counts.columns = ['Software', 'Count']

        # Category distribution (including Unknown)
        category_counts = processed_df['Category'].value_counts().reset_index()
        category_counts.columns = ['Category', 'Count']

        valid_software_vulnerabilities = (processed_df['Software'] != "Unknown").sum()
        unique_software_types = processed_df[processed_df['Software'] != "Unknown"]['Software'].nunique()
        unique_versions = len(processed_df[processed_df['Software'] != "Unknown"].groupby(['Software', 'Version']))

        return {
            'total_vulnerabilities': total_vulnerabilities,
            'unique_vulnerabilities': unique_vulnerabilities,
            'valid_software_vulnerabilities': valid_software_vulnerabilities,
            'affected_hosts': affected_hosts,
            'unique_software_types': unique_software_types,
            'unique_versions': unique_versions,
            'risk_counts': all_risk_counts_df,
            'software_counts': software_counts,
            'category_counts': category_counts,
            'detailed_data': processed_df
        }
    
    def extract_primary_software_info_improved(self, plugin_output, name):
        """Extract primary software info using the improved logic from eol_components.py."""
        # Try Plugin Output first
        if plugin_output and plugin_output.strip():
            software = self.parse_software_from_plugin_output_improved(plugin_output)
            if software and software != "Unknown" and self.is_valid_software_name_strict(software):
                return {'software': software, 'version': "Unknown", 'category': ""}
        # Fall back to Name column
        if name:
            software = self.parse_software_from_vulnerability_name_improved(name)
            if software and software != "Unknown" and self.is_valid_software_name_strict(software):
                return {'software': software, 'version': "Unknown", 'category': ""}
        return {'software': "Unknown", 'version': "Unknown", 'category': ""}

    def parse_software_from_plugin_output_improved(self, plugin_output):
        """Parse primary software from Plugin Output with improved patterns (from eol_components.py)."""
        specific_patterns = [
            (r'(Windows\s+Server\s+(?:20\d{2}|R2))', 'OS'),
            (r'(Windows\s+(?:11|10|8\.1|8|7|Vista|XP))', 'OS'),
            (r'(Red\s+Hat\s+Enterprise\s+Linux)', 'OS'),
            (r'(CentOS\s+Linux)', 'OS'),
            (r'(Ubuntu\s+Server)', 'OS'),
            (r'(SUSE\s+Linux\s+Enterprise)', 'OS'),
            (r'(MySQL\s+Server)', 'Database'),
            (r'(PostgreSQL)', 'Database'),
            (r'(Oracle\s+Database)', 'Database'),
            (r'(Microsoft\s+SQL\s+Server)', 'Database'),
            (r'(MongoDB)', 'Database'),
            (r'(Apache\s+HTTP\s+Server)', 'Web Server'),
            (r'(Apache\s+Tomcat)', 'Web Server'),
            (r'(nginx)', 'Web Server'),
            (r'(Microsoft\s+IIS)', 'Web Server'),
            (r'(Microsoft\s+Office)', 'Application'),
            (r'(Adobe\s+(?:Acrobat|Reader|Flash))', 'Application'),
            (r'(Java\s+(?:SE\s+)?Runtime)', 'Runtime'),
            (r'(PHP)', 'Runtime'),
            (r'(Python)', 'Runtime'),
            (r'(VMware\s+(?:vSphere|ESXi))', 'Virtualization'),
        ]
        for pattern, category in specific_patterns:
            match = re.search(pattern, plugin_output, re.IGNORECASE)
            if match:
                software = match.group(1).strip()
                software = self.clean_software_name(software)
                if self.is_valid_software_name_strict(software):
                    return software
        fallback_patterns = [
            r'([A-Z][A-Za-z0-9\s]{3,25}?)\s+(?:version\s+)?(\d+(?:\.\d+)*)',
        ]
        for pattern in fallback_patterns:
            match = re.search(pattern, plugin_output, re.IGNORECASE)
            if match:
                software = match.group(1).strip()
                software = self.clean_software_name(software)
                if (len(software) >= 3 and self.is_valid_software_name_strict(software)):
                    return software
        return "Unknown"

    def parse_software_from_vulnerability_name_improved(self, name):
        """Parse software from vulnerability name with improved validation, including SEoL patterns (from eol_components.py)."""
        patterns = [
            r'Unsupported\s+Version\s+of\s+((?:Microsoft\s+)?(?:Windows|Office|SQL\s+Server)[^,\n\r]*)',
            r'Unsupported\s+Version\s+of\s+((?:Oracle\s+)?(?:Database|Java)[^,\n\r]*)',
            r'Unsupported\s+Version\s+of\s+((?:Apache\s+)?(?:HTTP\s+Server|Tomcat)[^,\n\r]*)',
            r'((?:Microsoft\s+)?(?:Windows|Office|SQL\s+Server)[^,\n\r]*)\s+.*(?:SEoL|Unsupported|EOL)',
            r'((?:Oracle\s+)?(?:Database|Java)[^,\n\r]*)\s+.*(?:SEoL|Unsupported|EOL)',
            r'([\w\s\.\-\(\)]+?)\s+SEoL',
            r'SEoL\s+([\w\s\.\-\(\)]+)',
        ]
        for pattern in patterns:
            match = re.search(pattern, name, re.IGNORECASE)
            if match:
                software = match.group(1).strip()
                software = self.clean_software_name(software)
                if self.is_valid_software_name_strict(software):
                    return software
        generic_match = re.search(r'Unsupported\s+Version\s+of\s+([A-Z][A-Za-z\s]{3,15})', name, re.IGNORECASE)
        if generic_match:
            software = generic_match.group(1).strip()
            software = self.clean_software_name(software)
            if self.is_valid_software_name_strict(software):
                return software
        return "Unknown"
    
    def is_valid_software_name_strict(self, software):
        """Strict validation to prevent month names and invalid terms."""
        if not software or software == "Unknown":
            return False
        
        software_lower = software.lower().strip()
        
        # Check against comprehensive blacklist
        if software_lower in self.invalid_software_names:
            return False
        
        # Additional month name protection
        month_patterns = [
            r'\b(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\b',
            r'\b(?:january|february|march|april|may|june|july|august|september|october|november|december)\b'
        ]
        
        for pattern in month_patterns:
            if re.search(pattern, software_lower):
                return False
        
        # Check for invalid characteristics
        if (len(software_lower) <= 2 or 
            software_lower.isdigit() or
            re.match(r'^[^\w\s]', software_lower) or  # Starts with special character
            not re.search(r'[a-zA-Z]', software)):    # Must contain at least one letter
            return False
        
        # Check for invalid patterns
        invalid_patterns = [
            r'detection$', r'remote$', r'local$', r'check$', r'test$', r'scan$', r'info$'
        ]
        
        for pattern in invalid_patterns:
            if re.search(pattern, software_lower):
                return False
        
        return True
    
    def extract_version_for_software(self, text, software):
        """Extract version for a specific software from text."""
        if not text or software == "Unknown":
            return "Unknown"
        
        # Software-specific version patterns
        if 'Windows' in software:
            patterns = [
                r'Windows\s+Server\s+(\d{4}(?:\s+R\d)?)',
                r'Windows\s+(\d+(?:\.\d+)?)',
                r'Version\s+(\d+(?:\.\d+)*)',
            ]
        elif 'Oracle' in software:
            patterns = [
                r'Oracle\s+Database\s+(\d+[cgr]?(?:\.\d+)*)',
                r'(\d+[cgr]?(?:\.\d+){2,})',
                r'Version\s+(\d+[cgr]?(?:\.\d+)*)',
            ]
        elif 'Java' in software:
            patterns = [
                r'Java[^\d]*(\d+(?:\.\d+)*(?:_\d+)?)',
                r'JRE\s+(\d+(?:\.\d+)*(?:_\d+)?)',
                r'Version\s+(\d+(?:\.\d+)*(?:_\d+)?)',
            ]
        elif 'Office' in software:
            patterns = [
                r'Office\s+(\d{4})',
                r'(\d{4})',
            ]
        else:
            patterns = [
                r'Version\s+(\d+(?:\.\d+)*)',
                r'v\.?(\d+(?:\.\d+)*)',
                r'(\d+(?:\.\d+){1,3})',
            ]
        
        for pattern in patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                version = match.group(1).strip()
                if self.is_valid_version(version):
                    return version
        
        return "Unknown"
    
    def extract_version_from_text(self, text):
        """Extract version from text using common patterns."""
        if not text:
            return "Unknown"
        
        version_patterns = [
            r'version\s+(\d+(?:\.\d+)*(?:[a-z]\d*)?)',
            r'v\.?(\d+(?:\.\d+)*(?:[a-z]\d*)?)',
            r'(\d+(?:\.\d+){1,3})',
            r'(\d{4}(?:\s+R\d)?)',
        ]
        
        for pattern in version_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                version = match.group(1).strip()
                if self.is_valid_version(version):
                    return version
        
        return "Unknown"
    
    def clean_software_name(self, software):
        """Clean and standardize software names."""
        if not software:
            return "Unknown"
        
        # Remove extra whitespace and special characters
        software = re.sub(r'\s+', ' ', software).strip()
        software = re.sub(r'[\(\)\[\]]', '', software)
        
        # Standardize common names
        standardizations = {
            'Microsoft Windows Server': 'Windows Server',
            'Microsoft Windows': 'Windows',
            'Microsoft Office': 'Microsoft Office',
            'Microsoft SQL Server': 'SQL Server',
            'Oracle Database': 'Oracle Database',
            'Apache HTTP Server': 'Apache HTTP Server',
        }
        
        for pattern, replacement in standardizations.items():
            if pattern.lower() in software.lower():
                return replacement
        
        return software
    
    def is_valid_version(self, version_str):
        """Validate if a string looks like a valid version number."""
        if not version_str or version_str == "Unknown":
            return False
        
        valid_patterns = [
            r'^\d+$',
            r'^\d+\.\d+$',
            r'^\d+\.\d+\.\d+$',
            r'^\d+\.\d+\.\d+\.\d+$',
            r'^\d+\.\d+\.\d+_\d+$',
            r'^\d{4}(?:\s+R\d)?$',
            r'^\d+[a-z]\d*$',
            r'^\d+[cgr](?:\.\d+)*$',
        ]
        
        return any(re.match(pattern, version_str) for pattern in valid_patterns)
    
    def _empty_summary_data(self):
        """Return empty summary data structure."""
        return {
            'total_vulnerabilities': 0,
            'unique_vulnerabilities': 0,
            'valid_software_vulnerabilities': 0,
            'affected_hosts': 0,
            'unique_software_types': 0,
            'unique_versions': 0,
            'risk_counts': pd.DataFrame(columns=['Risk', 'Count']),
            'software_counts': pd.DataFrame(columns=['Software', 'Count']),
            'category_counts': pd.DataFrame(columns=['Category', 'Count']),
            'detailed_data': pd.DataFrame()
        }
    
    def write_overview_metrics(self, ws, summary_data):
        """Write key metrics with consistent counts."""
        # Section title
        ws['A3'] = "EOL Summary Statistics (Accurate Counting)"
        ws['A3'].font = Font(bold=True, size=12, color="FFFFFF")
        ws['A3'].fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws.merge_cells('A3:H3')
        
        # Key metrics with consistent and accurate counts
        metrics = [
            {"name": "Total EOL\nInstances", "value": summary_data['total_vulnerabilities']},
            {"name": "Unique EOL\nVulnerabilities", "value": summary_data['unique_vulnerabilities']},
            {"name": "Valid Software\nVulnerabilities", "value": summary_data['valid_software_vulnerabilities']},
            {"name": "Affected\nHosts", "value": summary_data['affected_hosts']}
        ]
        
        # Create visual metrics display
        for i, metric in enumerate(metrics, 1):
            col = i * 2 - 1  # Columns 1, 3, 5, 7
            
            # Metric name
            name_cell = ws.cell(row=4, column=col, value=metric["name"])
            name_cell.font = Font(bold=True)
            name_cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            name_cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            name_cell.border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            ws.merge_cells(start_row=4, start_column=col, end_row=4, end_column=col+1)
            
            # Metric value
            value_cell = ws.cell(row=5, column=col, value=metric["value"])
            value_cell.font = Font(bold=True, size=16)
            value_cell.alignment = Alignment(horizontal="center", vertical="center")
            value_cell.border = Border(
                left=Side(style='thin'), right=Side(style='thin'),
                top=Side(style='thin'), bottom=Side(style='thin')
            )
            
            # Special highlighting for metrics
            if i == 1:  # Total instances
                value_cell.font = Font(bold=True, size=16, color="666666")
                value_cell.fill = PatternFill(start_color="F0F0F0", end_color="F0F0F0", fill_type="solid")
            elif i == 2:  # Unique vulnerabilities (MAIN METRIC - matches risk distribution)
                value_cell.font = Font(bold=True, size=16, color="9C0006")
                value_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            elif i == 3:  # Valid software vulnerabilities
                value_cell.font = Font(bold=True, size=16, color="0066CC")
                value_cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
            
            ws.merge_cells(start_row=5, start_column=col, end_row=5, end_column=col+1)
        
        # Set row heights
        ws.row_dimensions[4].height = 40
        ws.row_dimensions[5].height = 40
        
        # Risk distribution section
        self.write_risk_distribution(ws, summary_data['risk_counts'])
    
    def write_risk_distribution(self, ws, risk_counts_df):
        """Write risk distribution section with accurate counting."""
        risk_title_row = 7
        ws.cell(row=risk_title_row, column=1, value="Risk Distribution (All Unique Vulnerabilities)")
        ws.cell(row=risk_title_row, column=1).font = Font(bold=True, size=12, color="FFFFFF")
        ws.cell(row=risk_title_row, column=1).fill = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
        ws.merge_cells(f'A{risk_title_row}:H{risk_title_row}')
        
        # Risk configuration
        risk_levels = ["Critical", "High", "Medium", "Low"]
        risk_colors = ["FFC7CE", "FFEB9C", "FFFFCC", "C6EFCE"]
        risk_fonts = ["9C0006", "9C5700", "9C8000", "006100"]
        
        border = Border(
            left=Side(style='thin'), right=Side(style='thin'),
            top=Side(style='thin'), bottom=Side(style='thin')
        )
        
        # Convert risk counts to dictionary
        risk_data = {row['Risk']: row['Count'] for _, row in risk_counts_df.iterrows()}
        total_risk_count = sum(risk_data.values())
        
        # Risk headers
        header_row = risk_title_row + 1
        for i, risk in enumerate(risk_levels, 1):
            col = i * 2 - 1
            
            header_cell = ws.cell(row=header_row, column=col, value=risk)
            header_cell.font = Font(bold=True, color=risk_fonts[i-1])
            header_cell.alignment = Alignment(horizontal="center", vertical="center")
            header_cell.fill = PatternFill(start_color=risk_colors[i-1], end_color=risk_colors[i-1], fill_type="solid")
            header_cell.border = border
            
            ws.merge_cells(start_row=header_row, start_column=col, end_row=header_row, end_column=col+1)
        
        # Risk counts
        count_row = header_row + 1
        for i, risk in enumerate(risk_levels, 1):
            col = i * 2 - 1
            
            count = risk_data.get(risk, 0)
            count_cell = ws.cell(row=count_row, column=col, value=count)
            count_cell.font = Font(bold=True, size=14)
            count_cell.alignment = Alignment(horizontal="center", vertical="center")
            count_cell.border = border
            
            ws.merge_cells(start_row=count_row, start_column=col, end_row=count_row, end_column=col+1)
        
        # Risk percentages
        percent_row = count_row + 1
        for i, risk in enumerate(risk_levels, 1):
            col = i * 2 - 1
            
            count = risk_data.get(risk, 0)
            percentage = f"{(count / total_risk_count * 100):.1f}%" if total_risk_count > 0 else "0%"
            
            percent_cell = ws.cell(row=percent_row, column=col, value=percentage)
            percent_cell.font = Font(italic=True)
            percent_cell.alignment = Alignment(horizontal="center", vertical="center")
            percent_cell.border = border
            
            ws.merge_cells(start_row=percent_row, start_column=col, end_row=percent_row, end_column=col+1)
        
        # Total row with validation note
        total_row = percent_row + 1
        
        total_label = ws.cell(row=total_row, column=1, value="Total")
        total_label.font = Font(bold=True)
        total_label.alignment = Alignment(horizontal="center", vertical="center")
        total_label.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
        total_label.border = border
        ws.merge_cells(start_row=total_row, start_column=1, end_row=total_row, end_column=4)
        
        total_count = ws.cell(row=total_row, column=5, value=total_risk_count)
        total_count.font = Font(bold=True, size=14)
        total_count.alignment = Alignment(horizontal="center", vertical="center")
        total_count.border = border
        ws.merge_cells(start_row=total_row, start_column=5, end_row=total_row, end_column=8)
        
        # Set row heights
        ws.row_dimensions[header_row].height = 25
        ws.row_dimensions[count_row].height = 30
        ws.row_dimensions[percent_row].height = 25
        ws.row_dimensions[total_row].height = 25
    
    def create_summary_charts(self, ws, summary_data):
        """Create visualization charts with consistent data."""
        chart_start_row = 13
        
        # Chart titles
        ws.cell(row=chart_start_row, column=1, value="EOL Vulnerabilities by Risk Level")
        ws.cell(row=chart_start_row, column=1).font = Font(bold=True, size=12)
        ws.merge_cells(f'A{chart_start_row}:D{chart_start_row}')
        
        ws.cell(row=chart_start_row, column=5, value="Top EOL Software Types")
        ws.cell(row=chart_start_row, column=5).font = Font(bold=True, size=12)
        ws.merge_cells(f'E{chart_start_row}:H{chart_start_row}')
        
        # Create charts
        self.create_risk_pie_chart(ws, summary_data['risk_counts'], chart_start_row + 1)
        self.create_software_bar_chart(ws, summary_data['software_counts'], chart_start_row + 1)
    
    def create_risk_pie_chart(self, ws, risk_counts, start_row):
        """Create risk pie chart with validated data."""
        chart_data = risk_counts[risk_counts['Count'] > 0]
        
        if len(chart_data) == 0:
            chart_data = risk_counts
        
        # Write chart data
        chart_data_row = 60
        ws.cell(row=chart_data_row, column=1, value="Risk")
        ws.cell(row=chart_data_row, column=2, value="Count")
        
        for i, (_, row) in enumerate(chart_data.iterrows(), 1):
            ws.cell(row=chart_data_row+i, column=1, value=row['Risk'])
            ws.cell(row=chart_data_row+i, column=2, value=row['Count'])
        
        # Create pie chart
        pie = PieChart()
        pie.title = None
        
        labels = Reference(ws, min_col=1, min_row=chart_data_row+1, max_row=chart_data_row+len(chart_data))
        data = Reference(ws, min_col=2, min_row=chart_data_row, max_row=chart_data_row+len(chart_data))
        
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(labels)
        
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        
        pie.width = 15
        pie.height = 10
        
        ws.add_chart(pie, f"A{start_row}")
    
    def create_software_bar_chart(self, ws, software_counts, start_row):
        """Create software bar chart with validated data."""
        top_software = software_counts.head(10)
        
        # Write chart data
        chart_data_row = 75
        ws.cell(row=chart_data_row, column=4, value="Software")
        ws.cell(row=chart_data_row, column=5, value="Count")
        
        for i, (_, row) in enumerate(top_software.iterrows(), 1):
            ws.cell(row=chart_data_row+i, column=4, value=row['Software'])
            ws.cell(row=chart_data_row+i, column=5, value=row['Count'])
        
        # Create bar chart
        chart = BarChart()
        chart.title = None
        chart.y_axis.title = "Count"
        chart.x_axis.title = "Software Type"
        
        data = Reference(ws, min_col=5, min_row=chart_data_row, max_row=chart_data_row+len(top_software))
        cats = Reference(ws, min_col=4, min_row=chart_data_row+1, max_row=chart_data_row+len(top_software))
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True
        
        chart.width = 20
        chart.height = 14
        
        ws.add_chart(chart, f"E{start_row}")