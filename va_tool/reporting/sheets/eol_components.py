"""EOL Components sheet generator with consistent counting and improved software extraction."""

import pandas as pd
import os
import re
from datetime import datetime
from openpyxl.chart import BarChart, Reference, PieChart
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
from va_tool.reporting.sheets.base import BaseSheetGenerator
from va_tool.utils import get_logger


class EOLComponentsSheetGenerator(BaseSheetGenerator):
    """Generator for the EOL Components sheet with consistent counting."""
    
    def __init__(self):
        """Initialize the generator."""
        super().__init__(title="5.1 EOL Components")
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
        """Generate the EOL Components sheet."""
        self.logger.info("Generating EOL Components sheet")
        ws = super().generate(wb)
        
        # Add title
        self.add_title(
            ws, "End-of-Life Components Analysis", 
            font_size=14, merge_range='A1:F1'
        )
        
        if df is not None:
            # Filter for EOL entries using consistent logic
            eol_items = self.filter_eol_entries_consistent(df)
            
            if not eol_items.empty:
                self.logger.info(f"Found {len(eol_items)} EOL entries in dataset")
                
                # Calculate consistent statistics
                stats = self.calculate_consistent_eol_statistics(eol_items)
                
                # Write summary statistics
                current_row = self.write_summary_statistics(ws, stats)
                
                # Process data for analysis
                eol_with_duration = self.calculate_eol_duration(eol_items)
                detailed_components = self.create_consistent_components_table(eol_items)
                duration_summary = self.summarize_by_duration(eol_with_duration)
                
                # Write duration summary
                next_row = self.write_duration_summary(ws, duration_summary, current_row + 2)
                
                # Create charts
                chart_positions = self.create_visualizations(
                    ws, duration_summary, eol_with_duration, 
                    start_row=current_row + 2, end_row=next_row
                )
                
                # Write consistent detailed components
                components_start_row = chart_positions['end_row'] + 2
                self.write_consistent_components_table(ws, detailed_components, components_start_row)
                
            else:
                ws['A3'] = "No EOL components found in the vulnerability data."
                self.logger.warning("No EOL components found")
        else:
            ws['A3'] = "No vulnerability data provided."
        
        return ws
    
    def filter_eol_entries_consistent(self, df):
        """Filter entries containing EOL information with consistent patterns."""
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
    
    def calculate_consistent_eol_statistics(self, eol_df):
        """Calculate consistent EOL statistics - one count per vulnerability."""
        stats = {}
        
        # CONSISTENT DEDUPLICATION: Use Plugin ID + Name to identify unique vulnerabilities
        unique_eol_df = eol_df.drop_duplicates(subset=['Plugin ID', 'Name'])
        
        # Basic consistent counts
        stats['total_instances'] = len(eol_df)  # Total EOL vulnerability instances found
        stats['unique_vulnerabilities'] = len(unique_eol_df)  # Unique vulnerabilities
        stats['affected_hosts'] = eol_df['Host'].nunique()
        
        # CRITICAL FIX: Calculate risk distribution from ALL unique vulnerabilities
        # This ensures the risk counts represent all unique vulnerabilities, not just those with valid software
        stats['risk_distribution'] = unique_eol_df['Risk'].value_counts().to_dict()
        
        # Extract unique software components (one per unique vulnerability)
        unique_components = self.extract_unique_software_consistent(unique_eol_df)
        stats['unique_components'] = len(unique_components)
        stats['component_list'] = unique_components
        
        # Enhanced logging for verification
        self.logger.info(f"Consistent EOL Statistics:")
        self.logger.info(f"  Total EOL vulnerability instances: {stats['total_instances']}")
        self.logger.info(f"  Unique vulnerabilities: {stats['unique_vulnerabilities']}")
        self.logger.info(f"  Unique software components: {stats['unique_components']}")
        self.logger.info(f"  Affected hosts: {stats['affected_hosts']}")
        
        # Validate risk distribution totals
        total_risk_count = sum(stats['risk_distribution'].values())
        if total_risk_count != stats['unique_vulnerabilities']:
            self.logger.error(f"Risk count mismatch: {total_risk_count} vs {stats['unique_vulnerabilities']}")
        else:
            self.logger.info(f"Risk count validation: {total_risk_count} = {stats['unique_vulnerabilities']} ✓")
        
        if stats['component_list']:
            self.logger.info("Top 5 EOL software components:")
            for component in sorted(stats['component_list'])[:5]:
                self.logger.info(f"  - {component}")
        
        return stats
    
    def extract_unique_software_consistent(self, unique_eol_df):
        """Extract unique software components - one per unique vulnerability."""
        components = set()
        
        for _, row in unique_eol_df.iterrows():
            plugin_output = str(row.get('Plugin Output', '')) if pd.notna(row.get('Plugin Output')) else ""
            name = str(row.get('Name', '')) if pd.notna(row.get('Name')) else ""
            
            # Extract primary software component for this vulnerability
            software = self.extract_primary_software_component_improved(plugin_output, name)
            
            if software and self.is_valid_software_name_strict(software):
                components.add(software)
        
        return sorted(list(components))
    
    def extract_primary_software_component_improved(self, plugin_output, name):
        """Extract the primary software component with improved validation."""
        
        # Try Plugin Output first
        if plugin_output and plugin_output.strip():
            software = self.parse_software_from_plugin_output_improved(plugin_output)
            if software and software != "Unknown" and self.is_valid_software_name_strict(software):
                return software
        
        # Fall back to Name column
        if name:
            software = self.parse_software_from_vulnerability_name_improved(name)
            if software and software != "Unknown" and self.is_valid_software_name_strict(software):
                return software
        
        return "Unknown"
    
    def parse_software_from_plugin_output_improved(self, plugin_output):
        """Parse primary software from Plugin Output with improved patterns."""
        
        # Specific software patterns (most reliable)
        specific_patterns = [
            # Operating Systems
            (r'(Windows\s+Server\s+(?:20\d{2}|R2))', 'OS'),
            (r'(Windows\s+(?:11|10|8\.1|8|7|Vista|XP))', 'OS'),
            (r'(Red\s+Hat\s+Enterprise\s+Linux)', 'OS'),
            (r'(CentOS\s+Linux)', 'OS'),
            (r'(Ubuntu\s+Server)', 'OS'),
            (r'(SUSE\s+Linux\s+Enterprise)', 'OS'),
            
            # Databases
            (r'(MySQL\s+Server)', 'Database'),
            (r'(PostgreSQL)', 'Database'),
            (r'(Oracle\s+Database)', 'Database'),
            (r'(Microsoft\s+SQL\s+Server)', 'Database'),
            (r'(MongoDB)', 'Database'),
            
            # Web Servers
            (r'(Apache\s+HTTP\s+Server)', 'Web Server'),
            (r'(Apache\s+Tomcat)', 'Web Server'),
            (r'(nginx)', 'Web Server'),
            (r'(Microsoft\s+IIS)', 'Web Server'),
            
            # Applications
            (r'(Microsoft\s+Office)', 'Application'),
            (r'(Adobe\s+(?:Acrobat|Reader|Flash))', 'Application'),
            
            # Programming Languages/Runtimes
            (r'(Java\s+(?:SE\s+)?Runtime)', 'Runtime'),
            (r'(PHP)', 'Runtime'),
            (r'(Python)', 'Runtime'),
            
            # Virtualization
            (r'(VMware\s+(?:vSphere|ESXi))', 'Virtualization'),
        ]
        
        for pattern, category in specific_patterns:
            match = re.search(pattern, plugin_output, re.IGNORECASE)
            if match:
                software = match.group(1).strip()
                software = self.clean_software_name(software)
                
                if self.is_valid_software_name_strict(software):
                    return software
        
        # Fallback: Look for software + version patterns
        fallback_patterns = [
            r'([A-Z][A-Za-z0-9\s]{3,25}?)\s+(?:version\s+)?(\d+(?:\.\d+)*)',
        ]
        
        for pattern in fallback_patterns:
            match = re.search(pattern, plugin_output, re.IGNORECASE)
            if match:
                software = match.group(1).strip()
                software = self.clean_software_name(software)
                
                if (len(software) >= 3 and 
                    self.is_valid_software_name_strict(software)):
                    return software
        
        return "Unknown"
    
    def parse_software_from_vulnerability_name_improved(self, name):
        """Parse software from vulnerability name with improved validation, including SEoL patterns."""
        # Patterns for extracting software from vulnerability names
        patterns = [
            # Existing patterns
            r'Unsupported\s+Version\s+of\s+((?:Microsoft\s+)?(?:Windows|Office|SQL\s+Server)[^,\n\r]*)',
            r'Unsupported\s+Version\s+of\s+((?:Oracle\s+)?(?:Database|Java)[^,\n\r]*)',
            r'Unsupported\s+Version\s+of\s+((?:Apache\s+)?(?:HTTP\s+Server|Tomcat)[^,\n\r]*)',
            r'((?:Microsoft\s+)?(?:Windows|Office|SQL\s+Server)[^,\n\r]*)\s+.*(?:SEoL|Unsupported|EOL)',
            r'((?:Oracle\s+)?(?:Database|Java)[^,\n\r]*)\s+.*(?:SEoL|Unsupported|EOL)',
            # SEoL-specific patterns (from eol_versions.py)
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
        # Generic fallback (very restrictive)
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
    
    def create_consistent_components_table(self, eol_df):
        """Create consistent components table with unique entries, including all unique EOL vulnerabilities."""
        # Use consistent deduplication logic
        unique_eol_df = eol_df.drop_duplicates(subset=['Plugin ID', 'Name'])

        components_data = []

        for _, row in unique_eol_df.iterrows():
            plugin_output = str(row.get('Plugin Output', '')) if pd.notna(row.get('Plugin Output')) else ""
            name = str(row.get('Name', '')) if pd.notna(row.get('Name')) else ""

            # Extract primary software component
            software = self.extract_primary_software_component_improved(plugin_output, name)
            if self.is_valid_software_name_strict(software):
                extraction_status = "Extracted"
            else:
                software = "Unknown"
                extraction_status = "Unknown"

            components_data.append({
                'Plugin ID': str(row.get('Plugin ID', '')),
                'Software': software,
                'Risk': str(row.get('Risk', '')),
                'Host': str(row.get('Host', '')),
                'Vulnerability Name': name,
                'EOL Duration Days': row.get('EOL Duration Days'),
                'Software Extraction Status': extraction_status
            })

        # Convert to DataFrame
        components_df = pd.DataFrame(components_data)

        self.logger.info(f"Created consistent components table:")
        self.logger.info(f"  Unique vulnerabilities processed: {len(unique_eol_df)}")
        self.logger.info(f"  Table entries (including Unknown): {len(components_df)}")

        return components_df
    
    def calculate_eol_duration(self, eol_df):
        """Calculate EOL duration from CVE Published Date."""
        result_df = eol_df.copy()
        current_date = datetime.now().date()
        
        if 'CVE Published Date' in result_df.columns:
            def calculate_days(date_str):
                if pd.notna(date_str) and date_str:
                    try:
                        if isinstance(date_str, str):
                            for fmt in ['%Y-%m-%d', '%m/%d/%Y', '%d/%m/%Y', '%Y-%m-%d %H:%M:%S']:
                                try:
                                    date_obj = datetime.strptime(date_str, fmt).date()
                                    return (current_date - date_obj).days
                                except ValueError:
                                    continue
                        elif hasattr(date_str, 'date'):
                            return (current_date - date_str.date()).days
                    except Exception as e:
                        self.logger.warning(f"Could not parse date {date_str}: {e}")
                return None
            
            result_df['EOL Duration Days'] = result_df['CVE Published Date'].apply(calculate_days)
        else:
            result_df['EOL Duration Days'] = None
        
        return result_df
    
    def summarize_by_duration(self, eol_df):
        """Summarize EOL vulnerabilities by duration buckets."""
        def categorize_duration(days):
            if pd.isna(days):
                return "Unknown"
            elif days <= 30:
                return "< 30 days"
            elif days <= 90:
                return "30-90 days"
            elif days <= 180:
                return "90-180 days"
            elif days <= 365:
                return "180-365 days"
            else:
                return "> 365 days"
        
        # Use consistent deduplication for duration analysis
        unique_eol_df = eol_df.drop_duplicates(subset=['Plugin ID', 'Name'])
        unique_eol_df = unique_eol_df.copy()
        unique_eol_df['Duration Category'] = unique_eol_df['EOL Duration Days'].apply(categorize_duration)
        
        duration_summary = unique_eol_df['Duration Category'].value_counts().reset_index()
        duration_summary.columns = ['Duration', 'Vulnerability Count']
        
        # Set order for categories
        duration_order = ["< 30 days", "30-90 days", "90-180 days", "180-365 days", "> 365 days", "Unknown"]
        duration_summary['Order'] = duration_summary['Duration'].apply(lambda x: duration_order.index(x))
        duration_summary = duration_summary.sort_values('Order').drop('Order', axis=1)
        
        return duration_summary
    
    def write_summary_statistics(self, ws, stats):
        """Write summary statistics to worksheet."""
        row = 3
        
        # Main statistics with accurate labeling
        statistics = [
            ("Total EOL Vulnerability Instances:", stats['total_instances']),
            ("Unique EOL Vulnerabilities:", stats['unique_vulnerabilities']),
            ("Unique Software Components:", stats['unique_components']),
            ("Affected Hosts:", stats['affected_hosts']),
        ]
        
        for stat_name, stat_value in statistics:
            # Write statistic name
            stat_cell = ws.cell(row=row, column=1, value=stat_name)
            stat_cell.font = Font(bold=True)
            stat_cell.fill = PatternFill(start_color="D9E1F2", end_color="D9E1F2", fill_type="solid")
            
            # Write statistic value
            value_cell = ws.cell(row=row, column=2, value=stat_value)
            value_cell.alignment = Alignment(horizontal="center")
            
            # Special highlighting for important metrics
            if "Unique EOL Vulnerabilities" in stat_name:
                value_cell.font = Font(bold=True, size=12, color="9C0006")
                value_cell.fill = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
            elif "Unique Software Components" in stat_name:
                value_cell.font = Font(bold=True, color="0066CC")
                value_cell.fill = PatternFill(start_color="CCE5FF", end_color="CCE5FF", fill_type="solid")
            
            row += 1
        
        # Risk distribution (from ALL unique vulnerabilities)
        if stats['risk_distribution']:
            ws.cell(row=row, column=1, value="Risk Distribution (All Unique Vulnerabilities):").font = Font(bold=True)
            row += 1
            
            for risk_level, count in stats['risk_distribution'].items():
                risk_cell = ws.cell(row=row, column=1, value=f"  {risk_level}:")
                count_cell = ws.cell(row=row, column=2, value=count)
                count_cell.alignment = Alignment(horizontal="center")
                
                # Color code by risk level
                if risk_level == 'Critical':
                    risk_cell.font = Font(color="FF0000")
                    count_cell.font = Font(color="FF0000", bold=True)
                elif risk_level == 'High':
                    risk_cell.font = Font(color="FF8000")
                    count_cell.font = Font(color="FF8000")
                elif risk_level == 'Medium':
                    risk_cell.font = Font(color="FFBF00")
                    count_cell.font = Font(color="FFBF00")
                
                row += 1
        
        # Set column widths
        ws.column_dimensions['A'].width = 40
        ws.column_dimensions['B'].width = 20
        
        return row
    
    def write_duration_summary(self, ws, duration_summary, start_row):
        """Write duration summary table to worksheet."""
        # Add section title
        ws.cell(row=start_row, column=1, value="EOL Duration Analysis (Unique Vulnerabilities)")
        ws.cell(row=start_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=start_row, column=1).fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
        
        # Write headers
        header_row = start_row + 1
        headers = ["Duration Category", "Vulnerability Count"]
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Write data with alternate row coloring
        row_idx = header_row + 1
        total_count = 0
        
        for i, (_, row) in enumerate(duration_summary.iterrows()):
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            
            # Duration category
            duration_cell = ws.cell(row=row_idx, column=1, value=row['Duration'])
            duration_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Count
            count = row['Vulnerability Count']
            count_cell = ws.cell(row=row_idx, column=2, value=count)
            count_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell.alignment = Alignment(horizontal="center")
            
            total_count += count
            row_idx += 1
        
        # Total row
        total_row = row_idx
        ws.cell(row=total_row, column=1, value="Total").font = Font(bold=True)
        total_cell = ws.cell(row=total_row, column=2, value=total_count)
        total_cell.font = Font(bold=True)
        total_cell.alignment = Alignment(horizontal="center")
        
        return total_row + 1
    
    def write_consistent_components_table(self, ws, components_df, start_row):
        """Write consistent EOL components table."""
        # Add section title
        ws.cell(row=start_row, column=1, value="Unique EOL Components (Accurate Counting)")
        ws.cell(row=start_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=start_row, column=1).fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
        
        # Write headers (add new column)
        header_row = start_row + 1
        headers = ['Plugin ID', 'Software', 'Risk', 'Software Extraction Status']
        
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=header_row, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
        
        # Sort by risk level priority and then by software name
        risk_order = {'Critical': 0, 'High': 1, 'Medium': 2, 'Low': 3, 'Info': 4}
        components_df['Risk_Order'] = components_df['Risk'].map(risk_order)
        components_df = components_df.sort_values(['Risk_Order', 'Software'], na_position='last')
        components_df = components_df.drop('Risk_Order', axis=1)
        
        # Write data
        for i, (_, row) in enumerate(components_df.iterrows()):
            row_idx = header_row + 1 + i
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            
            # Plugin ID
            plugin_cell = ws.cell(row=row_idx, column=1, value=str(row.get('Plugin ID', '')))
            plugin_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Software
            software_cell = ws.cell(row=row_idx, column=2, value=str(row.get('Software', '')))
            software_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Risk with color coding
            risk_cell = ws.cell(row=row_idx, column=3, value=str(row.get('Risk', '')))
            risk_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            
            # Apply risk-based color coding
            risk = row.get('Risk', '')
            if risk == 'Critical':
                risk_cell.font = Font(color="FF0000", bold=True)
            elif risk == 'High':
                risk_cell.font = Font(color="FF8000", bold=True)
            elif risk == 'Medium':
                risk_cell.font = Font(color="FFBF00")
            elif risk == 'Low':
                risk_cell.font = Font(color="008000")

            # Software Extraction Status
            status_cell = ws.cell(row=row_idx, column=4, value=str(row.get('Software Extraction Status', '')))
            status_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            status_cell.alignment = Alignment(horizontal="center")
        
        # Set column widths
        ws.column_dimensions['A'].width = 15  # Plugin ID
        ws.column_dimensions['B'].width = 40  # Software
        ws.column_dimensions['C'].width = 12  # Risk
        ws.column_dimensions['D'].width = 22  # Software Extraction Status
        
        self.logger.info(f"Wrote accurate components table with {len(components_df)} unique entries")
        
        return header_row + 1 + len(components_df)
    
    def create_visualizations(self, ws, duration_summary, eol_df, start_row, end_row):
        """Create visualization charts."""
        # Duration bar chart
        self.create_duration_bar_chart(ws, duration_summary, "D5")
        
        # Duration pie chart
        self.create_duration_pie_chart(ws, duration_summary, "I5")
        
        # Risk distribution chart
        self.create_risk_distribution_chart(ws, eol_df, "D20")
        
        return {'end_row': end_row + 15}
    
    def create_duration_bar_chart(self, ws, duration_df, position):
        """Create duration bar chart."""
        # Write chart data
        chart_data_row = 25
        ws.cell(row=chart_data_row, column=10, value="Duration")
        ws.cell(row=chart_data_row, column=11, value="Count")
        
        for i, (_, row) in enumerate(duration_df.iterrows(), 1):
            ws.cell(row=chart_data_row+i, column=10, value=row['Duration'])
            ws.cell(row=chart_data_row+i, column=11, value=row['Vulnerability Count'])
        
        # Create chart
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "EOL Vulnerabilities by Duration"
        chart.y_axis.title = "Number of Vulnerabilities"
        chart.x_axis.title = "Duration Since EOL"
        
        data = Reference(ws, min_col=11, min_row=chart_data_row, max_row=chart_data_row+len(duration_df))
        cats = Reference(ws, min_col=10, min_row=chart_data_row+1, max_row=chart_data_row+len(duration_df))
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True
        
        chart.width = 15
        chart.height = 10
        
        ws.add_chart(chart, position)
    
    def create_duration_pie_chart(self, ws, duration_df, position):
        """Create duration pie chart."""
        chart_data_row = 25
        
        pie = PieChart()
        pie.title = "EOL Duration Distribution"
        
        labels = Reference(ws, min_col=10, min_row=chart_data_row+1, max_row=chart_data_row+len(duration_df))
        data = Reference(ws, min_col=11, min_row=chart_data_row, max_row=chart_data_row+len(duration_df))
        
        pie.add_data(data, titles_from_data=True)
        pie.set_categories(labels)
        
        pie.dataLabels = DataLabelList()
        pie.dataLabels.showPercent = True
        
        pie.width = 12
        pie.height = 10
        
        ws.add_chart(pie, position)
    
    def create_risk_distribution_chart(self, ws, eol_df, position):
        """Create risk distribution chart."""
        # Use consistent deduplication for chart data
        unique_eol_df = eol_df.drop_duplicates(subset=['Plugin ID', 'Name'])
        
        # Calculate risk distribution
        risk_counts = unique_eol_df['Risk'].value_counts().reset_index()
        risk_counts.columns = ['Risk', 'Count']
        
        # Write chart data
        chart_data_row = 40
        ws.cell(row=chart_data_row, column=10, value="Risk Level")
        ws.cell(row=chart_data_row, column=11, value="Count")
        
        for i, (_, row) in enumerate(risk_counts.iterrows(), 1):
            ws.cell(row=chart_data_row+i, column=10, value=row['Risk'])
            ws.cell(row=chart_data_row+i, column=11, value=row['Count'])
        
        # Create chart
        chart = BarChart()
        chart.type = "col"
        chart.style = 10
        chart.title = "EOL Vulnerabilities by Risk Level"
        chart.y_axis.title = "Number of Vulnerabilities"
        
        data = Reference(ws, min_col=11, min_row=chart_data_row, max_row=chart_data_row+len(risk_counts))
        cats = Reference(ws, min_col=10, min_row=chart_data_row+1, max_row=chart_data_row+len(risk_counts))
        
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True
        
        chart.width = 15
        chart.height = 10
        
        ws.add_chart(chart, position)