"""Enhanced EOL Versions sheet generator with improved version extraction from Plugin Output."""

import pandas as pd
import os
import re
from openpyxl.chart import BarChart, PieChart, Reference
from openpyxl.chart.label import DataLabelList
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side

from va_tool.reporting.sheets.base import BaseSheetGenerator
from va_tool.utils import get_logger


class EOLVersionsSheetGenerator(BaseSheetGenerator):
    """Generator for the EOL Versions sheet with enhanced version extraction."""
    
    def __init__(self):
        """Initialize the generator."""
        super().__init__(title="5.3 EOL Versions")
        self.logger = get_logger()
        # Comprehensive blacklist of invalid software names
        self.invalid_software_names = {
            # Months
            'january', 'february', 'march', 'april', 'may', 'june',
            'july', 'august', 'september', 'october', 'november', 'december',
            'jan', 'feb', 'mar', 'apr', 'may', 'jun', 'jul', 'aug', 'sep', 'oct', 'nov', 'dec',
            # Common words
            'the', 'and', 'or', 'version', 'product', 'software', 'system', 'application',
            'detection', 'remote', 'local', 'multiple', 'unsupported', 'supported',
            'end', 'life', 'support', 'eol', 'seol', 'security', 'update', 'updates',
            'patch', 'vulnerability', 'cve', 'unknown', 'test', 'check', 'server',
            'service', 'services', 'component', 'components', 'tool', 'tools',
            'platform', 'framework', 'runtime', 'environment', 'module', 'library',
            'package', 'bundle', 'suite', 'edition', 'standard', 'professional',
            'enterprise', 'community', 'open', 'source', 'free', 'commercial',
            'client', 'agent', 'daemon', 'process', 'manager', 'controller',
            'plugin', 'extension', 'addon', 'utility', 'helper', 'assistant'
        }
        # Improved software patterns with better specificity and new software types
        self.known_software_patterns = [
            # Operating Systems (most specific first)
            r'(?:Microsoft\s+)?(Windows\s+Server\s+(?:20\d{2}|R2|2022|2019|2016|2012|2008))',
            r'(?:Microsoft\s+)?(Windows\s+(?:11|10|8\.1|8|7|Vista|XP))',
            r'(?:Red\s+Hat\s+Enterprise\s+Linux|RHEL)\s+(?:\d+(?:\.\d+)*)',
            r'CentOS\s+(?:Linux\s+)?(?:\d+(?:\.\d+)*)',
            r'Ubuntu\s+(?:Server\s+)?(?:\d+(?:\.\d+)*)',
            r'Debian\s+GNU/Linux\s+(?:\d+(?:\.\d+)*)',
            r'SUSE\s+Linux\s+Enterprise\s+(?:Server\s+)?(?:\d+(?:\.\d+)*)',
            # Databases (specific versions)
            r'Oracle\s+Database\s+(?:\d+[cgr]?(?:\.\d+)*)',
            r'Microsoft\s+SQL\s+Server\s+(?:20\d{2}|\d+(?:\.\d+)*)',
            r'MySQL\s+(?:Server\s+)?(?:\d+(?:\.\d+)*)',
            r'PostgreSQL\s+(?:\d+(?:\.\d+)*)',
            r'MongoDB\s+(?:\d+(?:\.\d+)*)',
            r'MariaDB\s+(?:\d+(?:\.\d+)*)',
            # Web Servers
            r'Apache\s+HTTP\s+Server\s+(?:\d+(?:\.\d+)*)',
            r'Apache\s+Tomcat\s+(?:\d+(?:\.\d+)*)',
            r'nginx\s+(?:\d+(?:\.\d+)*)',
            r'(?:Microsoft\s+)?IIS\s+(?:\d+(?:\.\d+)*)',
            # Programming Languages & Runtimes
            r'(?:Oracle\s+)?Java\s+(?:SE\s+)?(?:\d+(?:\.\d+)*)',
            r'(?:Microsoft\s+)?\.NET\s+Framework\s+(?:\d+(?:\.\d+)*)',
            r'PHP\s+(?:\d+(?:\.\d+)*)',
            r'Python\s+(?:\d+(?:\.\d+)*)',
            r'Node\.js\s+(?:\d+(?:\.\d+)*)',
            # Applications
            r'Microsoft\s+Office\s+(?:20\d{2}|\d+)',
            r'Adobe\s+(?:Acrobat|Reader|Flash|Photoshop)\s+(?:\d+(?:\.\d+)*)',
            # Virtualization
            r'VMware\s+(?:vSphere|ESXi|Workstation)\s+(?:\d+(?:\.\d+)*)',
            r'Oracle\s+VirtualBox\s+(?:\d+(?:\.\d+)*)',
            # Network & Security
            r'Cisco\s+(?:IOS|ASA)\s+(?:\d+(?:\.\d+)*)',
            r'OpenSSL\s+(?:\d+(?:\.\d+)*)',
            r'OpenSSH\s+(?:\d+(?:\.\d+)*)',
            # NEW SOFTWARE TYPES (recent additions)
            r'Fortinet\s+FortiOS\s+(?:\d+(?:\.\d+)*)',
            r'Palo\s+Alto\s+PAN-OS\s+(?:\d+(?:\.\d+)*)',
            r'Check\s+Point\s+GAiA\s+(?:\d+(?:\.\d+)*)',
            r'F5\s+BIG-IP\s+(?:\d+(?:\.\d+)*)',
            r'SonicWall\s+(?:\w+\s+)?Firmware\s+(?:\d+(?:\.\d+)*)',
            r'Juniper\s+Junos\s+(?:\d+(?:\.\d+)*)',
            r'Citrix\s+ADC\s+(?:\d+(?:\.\d+)*)',
            r'Ivanti\s+Connect\s+Secure\s+(?:\d+(?:\.\d+)*)',
            r'Ivanti\s+Pulse\s+Secure\s+(?:\d+(?:\.\d+)*)',
            r'QNAP\s+QTS\s+(?:\d+(?:\.\d+)*)',
            r'Synology\s+DSM\s+(?:\d+(?:\.\d+)*)',
            r'Veritas\s+NetBackup\s+(?:\d+(?:\.\d+)*)',
            r'Veritas\s+Backup\s+Exec\s+(?:\d+(?:\.\d+)*)',
            r'Veeam\s+Backup\s+&\s+Replication\s+(?:\d+(?:\.\d+)*)',
            r'Veeam\s+ONE\s+(?:\d+(?:\.\d+)*)',
            r'Veeam\s+Agent\s+(?:\d+(?:\.\d+)*)',
            r'Kaspersky\s+Security\s+Center\s+(?:\d+(?:\.\d+)*)',
            r'Symantec\s+Endpoint\s+Protection\s+(?:\d+(?:\.\d+)*)',
            r'McAfee\s+ePolicy\s+Orchestrator\s+(?:\d+(?:\.\d+)*)',
            r'Trend\s+Micro\s+OfficeScan\s+(?:\d+(?:\.\d+)*)',
            r'Trend\s+Micro\s+Deep\s+Security\s+(?:\d+(?:\.\d+)*)',
            r'Bitdefender\s+GravityZone\s+(?:\d+(?:\.\d+)*)',
            r'CrowdStrike\s+Falcon\s+(?:\d+(?:\.\d+)*)',
            r'FireEye\s+Endpoint\s+Security\s+(?:\d+(?:\.\d+)*)',
            r'Proofpoint\s+Protection\s+Server\s+(?:\d+(?:\.\d+)*)',
            r'Barracuda\s+Email\s+Security\s+Gateway\s+(?:\d+(?:\.\d+)*)',
            r'Zimbra\s+Collaboration\s+(?:\d+(?:\.\d+)*)',
            r'Atlassian\s+Confluence\s+(?:\d+(?:\.\d+)*)',
            r'Atlassian\s+Jira\s+(?:\d+(?:\.\d+)*)',
            r'GitLab\s+(?:\d+(?:\.\d+)*)',
            r'GitHub\s+Enterprise\s+(?:\d+(?:\.\d+)*)',
            r'Docker\s+Engine\s+(?:\d+(?:\.\d+)*)',
            r'Kubernetes\s+(?:\d+(?:\.\d+)*)',
            r'ElasticSearch\s+(?:\d+(?:\.\d+)*)',
            r'Grafana\s+(?:\d+(?:\.\d+)*)',
            r'Prometheus\s+(?:\d+(?:\.\d+)*)',
            r'RabbitMQ\s+(?:\d+(?:\.\d+)*)',
            r'Redis\s+(?:\d+(?:\.\d+)*)',
            r'Consul\s+(?:\d+(?:\.\d+)*)',
            r'Vault\s+(?:\d+(?:\.\d+)*)',
            r'HashiCorp\s+Terraform\s+(?:\d+(?:\.\d+)*)',
            r'HashiCorp\s+Vault\s+(?:\d+(?:\.\d+)*)',
            r'Ansible\s+(?:\d+(?:\.\d+)*)',
            r'Chef\s+(?:\d+(?:\.\d+)*)',
            r'Puppet\s+(?:\d+(?:\.\d+)*)',
            r'SaltStack\s+(?:\d+(?:\.\d+)*)',
        ]

    def generate(self, wb, df=None, output_dir=None, results_data=None, **kwargs):
        """Generate the EOL Versions sheet."""
        self.logger.info("Generating EOL Versions sheet")
        ws = super().generate(wb)
        
        # Add title
        self.add_title(
            ws, "Total Different Versions Identified as SEoL", 
            font_size=14, merge_range='A1:F1'
        )
        
        # Extract SEoL data from the main dataframe
        if df is not None:
            # Filter for SEoL entries
            seol_df = df[df["Name"].str.contains("SEoL", case=False, na=False)]
            
            if not seol_df.empty:
                self.logger.info(f"Found {len(seol_df)} SEoL entries")
                
                # Process the SEoL data to extract all version information 
                # without any filtering or truncation
                versions_data = self.process_versions(seol_df)
                
                # Write summary statistics
                self.write_summary_statistics(ws, versions_data)
                
                # Write software distribution with version counts
                self.write_software_distribution(ws, versions_data)
                
                # Create visualizations
                self.create_charts(ws, versions_data)
            else:
                ws['A3'] = "No SEoL data found in the vulnerability data."
        else:
            ws['A3'] = "No vulnerability data provided."
        
        return ws
    
    def process_versions(self, seol_df):
        """
        Process SEoL/EOL data to extract all software and version information, using improved logic:
        - Extract software from both Name and Plugin Output; if both yield valid, non-Unknown results and are different, include both as separate records.
        - For each software, extract version from Plugin Output first, then Name.
        - List all software/version combos found in either Name or Plugin Output, with accurate unique EOL vulnerability counts.
        - Deduplicate by (Plugin ID, Name, Software, Version) for unique EOL vulnerabilities.
        """
        all_versions = []
        for _, row in seol_df.iterrows():
            name = str(row['Name']) if pd.notna(row.get('Name')) else ""
            plugin_output = str(row.get('Plugin Output', '')) if pd.notna(row.get('Plugin Output')) else ""
            plugin_id = str(row.get('Plugin ID', ''))
            risk = str(row.get('Risk', ''))
            # Extract software from both Name and Plugin Output
            software_name = self.extract_software_type(name)
            software_plugin = self.extract_software_type(plugin_output)
            # For each valid, non-Unknown software, extract version and add record
            seen_software = set()
            for software in [software_name, software_plugin]:
                if software and software != "Unknown" and software not in seen_software:
                    version = self.extract_version_from_plugin_output(plugin_output, software)
                    if version == "Unknown":
                        version = self.extract_version_from_name(name)
                    all_versions.append({
                        'Software': software,
                        'Version': version,
                        'Plugin ID': plugin_id,
                        'Name': name,
                        'Risk': risk
                    })
                    seen_software.add(software)
        versions_df = pd.DataFrame(all_versions)
        # Deduplicate by (Plugin ID, Name, Software, Version) for unique EOL vulnerabilities
        unique_vulns = versions_df.drop_duplicates(subset=['Plugin ID', 'Name', 'Software', 'Version'])
        # Count unique EOL vulnerabilities per software+version
        version_counts = unique_vulns.groupby(['Software', 'Version']).size().reset_index(name='Unique Vulnerability Count')
        # Add Plugin ID for each software+version (take the first one found)
        plugin_id_map = unique_vulns.groupby(['Software', 'Version'])['Plugin ID'].first().reset_index()
        version_counts = pd.merge(version_counts, plugin_id_map, on=['Software', 'Version'], how='left')
        # Count unique versions per software
        unique_versions = unique_vulns.groupby('Software')['Version'].nunique().reset_index()
        unique_versions.columns = ['Software', 'Unique Versions']
        # Count unique EOL vulnerabilities per software
        software_counts = unique_vulns.groupby('Software').size().reset_index(name='Unique Vulnerability Count')
        # Merge for summary
        software_summary = pd.merge(software_counts, unique_versions, on='Software')
        total_software = len(software_counts)
        total_version_combinations = len(version_counts)
        total_unique_vulns = len(unique_vulns)
        # Store versions_df for later use in write_detailed_version_table
        self.last_versions_df = unique_vulns
        return {
            'versions_df': unique_vulns,
            'software_counts': software_counts.sort_values('Unique Vulnerability Count', ascending=False),
            'version_counts': version_counts.sort_values(['Software', 'Unique Vulnerability Count'], ascending=[True, False]),
            'software_summary': software_summary.sort_values('Unique Vulnerability Count', ascending=False),
            'total_software': total_software,
            'total_version_combinations': total_version_combinations,
            'total_unique_vulns': total_unique_vulns
        }
    
    def extract_software_and_version_enhanced(self, name, plugin_output):
        """
        Enhanced software and version extraction using both name and plugin output.
        Tries all known patterns in both Name and Plugin Output for software extraction.
        Version is always fetched from Plugin Output first, then Name if not found.
        Returns: (software_type, version)
        """
        # Try to extract software from Name first, then Plugin Output if not found
        software_type = self.extract_software_type(name)
        if software_type == "Unknown":
            software_type = self.extract_software_type(plugin_output)
        version = self.extract_version_from_plugin_output(plugin_output, software_type)
        if version == "Unknown":
            version = self.extract_version_from_name(name)
        return software_type, version
    
    def extract_software_type(self, name):
        """Extract software type from vulnerability name."""
        if pd.isna(name) or not name:
            return "Unknown"
        
        # Software extraction patterns
        software_patterns = [
            # Java patterns (group 0 = full match)
            (r'Java\s+JRE', 0),
            (r'Java\s+JDK', 0),
            (r'Java\s+SE', 0),
            (r'Oracle\s+Java', 0),
            (r'JRE', 0),
            (r'JDK', 0),
            # Existing patterns...
            (r'Microsoft\s+(Windows\s+Server\s+\d{4}(?:\s+R\d)?)', 1),
            (r'Microsoft\s+(Windows\s+\d+(?:\.\d+)?)', 1),
            (r'Microsoft\s+(Office\s+\d{4})', 1),
            (r'Microsoft\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            (r'Oracle\s+(Database\s+Server)', 1),
            (r'Oracle\s+(Java\s+[A-Z]+)', 1),
            (r'Oracle\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            (r'Apache\s+(Tomcat)', 1),
            (r'Apache\s+(HTTP\s+Server)', 1),
            (r'Apache\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            (r'VMware\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            (r'Cisco\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            (r'IBM\s+(.+?)\s+(?:Multiple|Unsupported|SEoL)', 1),
            # Generic patterns
            (r'Unsupported\s+Version\s+of\s+([\w\s\.\-\(\)]+?)(?:\s+Detection)?$', 1),
            (r'([\w\s\.\-\(\)]+?)\s+Unsupported\s+Version', 1),
            (r'([\w\s\.\-\(\)]+?)\s+SEoL', 1),
            (r'SEoL\s+([\w\s\.\-\(\)]+)', 1),
        ]
        
        # Try each pattern
        for pattern, group in software_patterns:
            match = re.search(pattern, name, re.IGNORECASE)
            if match:
                if group == 0:
                    software = match.group(0).strip()
                else:
                    software = match.group(group).strip()
                # Clean up the software name
                software = re.sub(r'\s+', ' ', software)
                software = software.replace('(', '').replace(')', '')
                return software
        
        # Fallback: extract first few words, but avoid generic or path-like labels
        words = name.split()
        if len(words) >= 2:
            candidate = ' '.join(words[:2])
            # Avoid generic or path-like labels
            if candidate.lower().startswith(('path :', 'file :', 'dir :', 'directory :', 'folder :')):
                return "Unknown"
            return candidate
        elif words:
            candidate = words[0]
            if candidate.lower() in ('path', 'file', 'dir', 'directory', 'folder'):
                return "Unknown"
            return candidate
        return "Unknown"
    
    def extract_version_from_plugin_output(self, plugin_output, software_type):
        """
        Extract version information from plugin output based on software type.
        
        Args:
            plugin_output: The plugin output text
            software_type: The identified software type
            
        Returns:
            Extracted version string or "Unknown"
        """
        if pd.isna(plugin_output) or not plugin_output:
            return "Unknown"
        
        plugin_output = str(plugin_output)
        
        # Software-specific version extraction patterns
        version_patterns = []
        
        # Windows-specific patterns
        if 'Windows' in software_type:
            version_patterns.extend([
                r'Windows\s+(Server\s+)?(\d{4}(?:\s+R\d)?)',  # Windows Server 2012 R2
                r'Windows\s+(\d+(?:\.\d+)?)',  # Windows 10, Windows 11
                r'Microsoft\s+Windows\s+Version\s+([^\s,\n]+)',
                r'OS\s+Version\s*:\s*([^\s,\n]+)',
                r'Version\s+([^\s,\n]+)',
            ])
        
        # Oracle-specific patterns
        elif 'Oracle' in software_type or 'Database' in software_type:
            version_patterns.extend([
                r'Oracle\s+Database\s+(\d+[cgr]?(?:\.\d+)*)',
                r'Version\s+(\d+[cgr]?(?:\.\d+)*)',
                r'Release\s+(\d+[cgr]?(?:\.\d+)*)',
                r'(\d+[cgr]?(?:\.\d+){2,})',  # Pattern like 19.3.0.0.0
            ])
        
        # Java-specific patterns
        elif 'Java' in software_type:
            version_patterns.extend([
                r'Java\s+(?:SE\s+)?(?:Runtime\s+)?(?:Environment\s+)?[^\d]*(\d+(?:\.\d+)*(?:_\d+)?)',
                r'JRE\s+(\d+(?:\.\d+)*(?:_\d+)?)',
                r'JDK\s+(\d+(?:\.\d+)*(?:_\d+)?)',
                r'Version\s+(\d+(?:\.\d+)*(?:_\d+)?)',
            ])
        
        # Apache-specific patterns
        elif 'Apache' in software_type:
            version_patterns.extend([
                r'Apache[^\d]*(\d+(?:\.\d+)*)',
                r'Version\s+(\d+(?:\.\d+)*)',
                r'Server\s+version\s*:\s*Apache[^\d]*(\d+(?:\.\d+)*)',
            ])
        
        # Microsoft Office patterns
        elif 'Office' in software_type:
            version_patterns.extend([
                r'Microsoft\s+Office\s+(\d{4})',
                r'Office\s+(\d{4})',
                r'Version\s+(\d+(?:\.\d+)*)',
            ])
        
        # VMware patterns
        elif 'VMware' in software_type:
            version_patterns.extend([
                r'VMware[^\d]*(\d+(?:\.\d+)*)',
                r'Version\s+(\d+(?:\.\d+)*)',
                r'Build\s+(\d+)',
            ])
        
        # Generic version patterns (fallback)
        version_patterns.extend([
            r'Version\s*:?\s*([^\s,\n\)]+)',
            r'v(\d+(?:\.\d+)*(?:[a-z]\d*)?)',
            r'(\d+(?:\.\d+){2,}(?:\.\d+)*)',  # Multi-part versions like 1.2.3.4
            r'(\d+(?:\.\d+)+)',  # Basic version like 1.2.3
            r'Build\s+(\d+(?:\.\d+)*)',
            r'Release\s+(\d+(?:\.\d+)*)',
        ])
        
        # Try each pattern
        for pattern in version_patterns:
            matches = re.findall(pattern, plugin_output, re.IGNORECASE)
            if matches:
                # Take the first match, handle tuples from groups
                version = matches[0]
                if isinstance(version, tuple):
                    # Join non-empty groups
                    version = ''.join(filter(None, version))
                
                # Clean up the version
                version = str(version).strip()
                
                # Validate version format
                if self.is_valid_version(version):
                    return version
        
        return "Unknown"
    
    def extract_version_from_name(self, name):
        """Fallback method to extract version from vulnerability name."""
        if pd.isna(name) or not name:
            return "Unknown"
        
        # Fallback version patterns from name
        version_patterns = [
            r'(\d+\.\d+\.\d+(?:\.\d+)?)',  # x.y.z.w format
            r'version\s+(\d+\.\d+(?:\.\d+)*)',  # "version X.Y.Z"
            r'v(\d+\.\d+(?:\.\d+)*)',  # "vX.Y.Z"
            r'(\d+\.\d+)\s',  # "X.Y " (with space after)
            r'Windows\s+Server\s+(\d{4}(?:\s+R\d)?)',  # Windows Server versions
            r'Windows\s+(\d+)',  # Windows versions
            r'Office\s+(\d{4})',  # Office versions
            r'(\d{4})',  # Year-based versions
        ]
        
        for pattern in version_patterns:
            match = re.search(pattern, name, re.IGNORECASE)
            if match:
                version = match.group(1).strip()
                if self.is_valid_version(version):
                    return version
        
        return "Unknown"
    
    def is_valid_version(self, version_str):
        """
        Validate if a string looks like a valid version number.
        
        Args:
            version_str: String to validate
            
        Returns:
            Boolean indicating if it's a valid version
        """
        if not version_str or version_str == "Unknown":
            return False
        
        # Basic validation patterns
        valid_patterns = [
            r'^\d+$',  # Single number
            r'^\d+\.\d+$',  # X.Y
            r'^\d+\.\d+\.\d+$',  # X.Y.Z
            r'^\d+\.\d+\.\d+\.\d+$',  # X.Y.Z.W
            r'^\d+\.\d+\.\d+_\d+$',  # X.Y.Z_BUILD
            r'^\d{4}(?:\s+R\d)?$',  # Year versions like 2019, 2016 R2
            r'^\d+[a-z]\d*$',  # Versions like 8u261
        ]
        
        for pattern in valid_patterns:
            if re.match(pattern, version_str):
                return True
        
        return False
    
    def write_summary_statistics(self, ws, versions_data):
        """Write summary statistics to the worksheet."""
        ws['A3'] = "SEoL Versions Summary"
        ws['A3'].font = ws['A3'].font.copy(bold=True)
        
        # Display summary statistics with descriptive labels
        ws['A4'] = "Total SEoL Components:"
        ws['B4'] = versions_data['total_unique_vulns']
        
        ws['A5'] = "Total Different Software Types:"
        ws['B5'] = versions_data['total_software']
        
        ws['A6'] = "Total Different Versions:"
        ws['B6'] = versions_data['total_version_combinations']
        
        # Add version extraction quality metrics
        versions_df = versions_data['versions_df']
        known_versions = len(versions_df[versions_df['Version'] != 'Unknown'])
        unknown_versions = len(versions_df[versions_df['Version'] == 'Unknown'])
        
        ws['A7'] = "Versions Successfully Extracted:"
        ws['B7'] = f"{known_versions} ({known_versions/len(versions_df)*100:.1f}%)"
        
        ws['A8'] = "Versions Requiring Manual Review:"
        ws['B8'] = f"{unknown_versions} ({unknown_versions/len(versions_df)*100:.1f}%)"
        
        # Set column widths
        ws.column_dimensions['A'].width = 35
        ws.column_dimensions['B'].width = 25
    
    def write_software_distribution(self, ws, versions_data):
        # 1. First table: Software summary
        next_row = self.write_software_summary_table(ws, versions_data['software_summary'])
        # 2. Second table: Detailed version breakdown
        self.write_detailed_version_table(ws, versions_data['version_counts'], next_row)
    
    def write_software_summary_table(self, ws, software_summary):
        ws['A10'] = "EOL Software Distribution (Unique EOL Vulnerabilities)"
        ws['A10'].font = Font(bold=True, size=12)
        ws['A10'].fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
        headers = ['Software Type', 'Unique Vulnerability Count', 'Unique Versions']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=11, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        for i, (_, row) in enumerate(software_summary.iterrows(), 0):
            row_idx = 12 + i
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            ws.cell(row=row_idx, column=1, value=row['Software']).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            ws.cell(row=row_idx, column=2, value=row['Unique Vulnerability Count']).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            ws.cell(row=row_idx, column=2).alignment = Alignment(horizontal="center")
            ws.cell(row=row_idx, column=3, value=row['Unique Versions']).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            ws.cell(row=row_idx, column=3).alignment = Alignment(horizontal="center")
        total_row = 12 + len(software_summary)
        ws.cell(row=total_row, column=1, value="Total").font = Font(bold=True)
        ws.cell(row=total_row, column=2, value=software_summary['Unique Vulnerability Count'].sum()).font = Font(bold=True)
        ws.cell(row=total_row, column=2).alignment = Alignment(horizontal="center")
        ws.cell(row=total_row, column=3, value=software_summary['Unique Versions'].sum()).font = Font(bold=True)
        ws.cell(row=total_row, column=3).alignment = Alignment(horizontal="center")
        return total_row + 3
    
    def write_detailed_version_table(self, ws, version_counts, start_row):
        ws.cell(row=start_row, column=1, value="Detailed Version Breakdown (Unique EOL Vulnerabilities)")
        ws.cell(row=start_row, column=1).font = Font(bold=True, size=12)
        ws.cell(row=start_row, column=1).fill = PatternFill(start_color="DCE6F1", end_color="DCE6F1", fill_type="solid")
        headers = ['Software Type', 'Version', 'Unique Vulnerability Count', 'Plugin ID']
        for col, header in enumerate(headers, 1):
            cell = ws.cell(row=start_row+1, column=col, value=header)
            cell.font = Font(bold=True, color="FFFFFF")
            cell.fill = PatternFill(start_color="5B9BD5", end_color="5B9BD5", fill_type="solid")
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = Border(left=Side(style='thin'), right=Side(style='thin'), top=Side(style='thin'), bottom=Side(style='thin'))
        # To get Plugin ID, we need to merge with the versions_df
        # We'll use the versions_df from versions_data
        versions_df = self.last_versions_df if hasattr(self, 'last_versions_df') else None
        plugin_id_map = {}
        if versions_df is not None:
            for _, row in versions_df.iterrows():
                key = (row['Software'], row['Version'])
                plugin_id = row['Plugin ID']
                if key not in plugin_id_map:
                    plugin_id_map[key] = plugin_id
        for i, (_, row) in enumerate(version_counts.iterrows(), 0):
            row_idx = start_row + 2 + i
            fill_color = "E9F1FB" if i % 2 == 0 else "FFFFFF"
            ws.cell(row=row_idx, column=1, value=row['Software']).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            ws.cell(row=row_idx, column=2, value=row['Version']).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell = ws.cell(row=row_idx, column=3, value=row['Unique Vulnerability Count'])
            count_cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
            count_cell.alignment = Alignment(horizontal="center")
            # Plugin ID column
            plugin_id = plugin_id_map.get((row['Software'], row['Version']), '')
            ws.cell(row=row_idx, column=4, value=plugin_id).fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type="solid")
        ws.column_dimensions['A'].width = 30
        ws.column_dimensions['B'].width = 20
        ws.column_dimensions['C'].width = 18
        ws.column_dimensions['D'].width = 18
        return start_row + 2 + len(version_counts)
    
    def create_charts(self, ws, versions_data):
        """Create charts for software and version distribution."""
        # Create software distribution chart
        self.create_software_chart(ws, versions_data['software_counts'])
        
        # Create version extraction quality chart
        self.create_extraction_quality_chart(ws, versions_data['versions_df'])
    
    def create_software_chart(self, ws, software_counts):
        """Create chart showing software distribution."""
        # Take top 10 software types
        top_software = software_counts.head(10) if len(software_counts) > 10 else software_counts
        
        # Write data for chart
        chart_data_row = 30
        ws.cell(row=chart_data_row, column=7, value="Software")
        ws.cell(row=chart_data_row, column=8, value="Instances")
        
        for i, (_, row) in enumerate(top_software.iterrows(), 1):
            ws.cell(row=chart_data_row+i, column=7, value=row['Software'])
            ws.cell(row=chart_data_row+i, column=8, value=row['Unique Vulnerability Count'])
        
        # Create chart
        chart = BarChart()
        chart.title = "Top SEoL Software by Instance Count"
        chart.y_axis.title = "Number of Instances"
        chart.x_axis.title = "Software Type"
        
        # Set data ranges
        data = Reference(ws, min_col=8, min_row=chart_data_row, max_row=chart_data_row+len(top_software))
        cats = Reference(ws, min_col=7, min_row=chart_data_row+1, max_row=chart_data_row+len(top_software))
        
        # Add data to chart
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        # Add data labels
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showVal = True
        
        # Increase chart size to avoid overlapping
        chart.width = 25
        chart.height = 14
        
        # Add chart to worksheet - position at the top right
        ws.add_chart(chart, "F3")
    
    def create_extraction_quality_chart(self, ws, versions_df):
        """Create a pie chart showing version extraction quality."""
        # Calculate extraction statistics
        known_count = len(versions_df[versions_df['Version'] != 'Unknown'])
        unknown_count = len(versions_df[versions_df['Version'] == 'Unknown'])
        
        # Write data for chart
        chart_data_row = 45
        ws.cell(row=chart_data_row, column=7, value="Extraction Status")
        ws.cell(row=chart_data_row, column=8, value="Count")
        
        ws.cell(row=chart_data_row+1, column=7, value="Successfully Extracted")
        ws.cell(row=chart_data_row+1, column=8, value=known_count)
        
        ws.cell(row=chart_data_row+2, column=7, value="Needs Manual Review")
        ws.cell(row=chart_data_row+2, column=8, value=unknown_count)
        
        # Create pie chart
        chart = PieChart()
        chart.title = "Version Extraction Quality"
        
        # Set data ranges
        data = Reference(ws, min_col=8, min_row=chart_data_row, max_row=chart_data_row+2)
        cats = Reference(ws, min_col=7, min_row=chart_data_row+1, max_row=chart_data_row+2)
        
        # Add data to chart
        chart.add_data(data, titles_from_data=True)
        chart.set_categories(cats)
        
        # Add data labels
        chart.dataLabels = DataLabelList()
        chart.dataLabels.showPercent = True
        
        # Set chart size
        chart.width = 15
        chart.height = 10
        
        # Add chart to worksheet
        ws.add_chart(chart, "F20")
