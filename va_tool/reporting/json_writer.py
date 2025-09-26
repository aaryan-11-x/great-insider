"""JSON writer functionality for report generation."""

import os
import json
import datetime

from va_tool.utils import get_logger, format_datetime, ensure_dir_exists
from va_tool.reporting.excel_readers import (
    RiskSummaryReader, 
    VulnerabilityClusteringReader,
    IPInsightsReader,
    MostExploitableReader,
    AgeingOfVulnerabilityReader,
    HostSummaryReader,
    PrioritizationInsightsReader,
    CVESummaryReader,
    EOLComponentsReader,
    EOLIPReader,
    EOLVersionsReader,
    ExploitabilityScoringReader,
    UniqueAssetsReader,
    UniqueVulnerabilitiesReader,
    MTTMBySeverityReader,
    PatchDetailsReader,
    RemediationToUniqueVulnerabilitiesReader,
    RemediationInsightsReader
)

logger = get_logger()


def write_json_report(results_data, output_dir, filename="results"):
    """
    Write analysis results to a JSON file in the new format.
    
    Args:
        results_data: Dictionary with analysis results
        output_dir: Directory to save the JSON file
        filename: Base filename
    
    Returns:
        Path to the saved JSON file
    """
    logger.info("Creating JSON report (new format)")

    # Define the required top-level keys as per newFormat.json
    required_keys = [
        "ip_insights",
        "most_exploitable",
        "ageing_of_vulnerability",
        "host_summary",
        "mttm_by_severity",
        "prioritization_insights",
        "cve_summary",
        "eol_components",
        "eol_ip",
        "eol_versions",
        "exploitability_scoring",
        "patch_availability",
        "patch_details",
        "risk_summary",
        "remediation_insights",
        "remediation_to_unique_vulnerabilities",
        "unique_assets",
        "unique_vulnerabilities",
        "vulnerability_clustering"
    ]

    # Build the output dict in the correct order
    output_data = {}
    for key in required_keys:
        value = results_data.get(key)
        if value is None:
            logger.warning(f"Section '{key}' missing from results_data. Adding as empty list.")
            output_data[key] = []
        else:
            output_data[key] = value

    # Create timestamp
    timestamp = format_datetime(datetime.datetime.now())
    
    # Create directory if it doesn't exist
    ensure_dir_exists(output_dir)
    
    # Create file path
    output_path = os.path.join(output_dir, f"{filename}_{timestamp}.json")
    
    try:
        with open(output_path, "w") as f:
            json.dump(output_data, f, indent=2)
        logger.info(f"JSON report saved to {output_path}")
        return output_path
    except Exception as e:
        logger.error(f"Error saving JSON report: {str(e)}")
        return None


def update_json_from_excel(excel_path, json_path):
    """
    Update the JSON file with data from the Enhanced Excel file.
    
    Args:
        excel_path: Path to the Enhanced Vulnerability Analysis Excel file
        json_path: Path to the JSON file to update
    
    Returns:
        bool: True if successful, False otherwise
    """
    logger.info(f"Updating JSON file with data from Enhanced Excel: {excel_path}")
    
    try:
        # Read the existing JSON file
        with open(json_path, 'r') as f:
            json_data = json.load(f)
        
        # Initialize readers
        risk_summary_reader = RiskSummaryReader()
        vuln_clustering_reader = VulnerabilityClusteringReader()
        ip_insights_reader = IPInsightsReader()
        most_exploitable_reader = MostExploitableReader()
        ageing_of_vulnerability_reader = AgeingOfVulnerabilityReader()
        host_summary_reader = HostSummaryReader()
        prioritization_insights_reader = PrioritizationInsightsReader()
        cve_summary_reader = CVESummaryReader()
        eol_components_reader = EOLComponentsReader()
        eol_ip_reader = EOLIPReader()
        eol_versions_reader = EOLVersionsReader()
        exploitability_scoring_reader = ExploitabilityScoringReader()
        unique_assets_reader = UniqueAssetsReader()
        unique_vulnerabilities_reader = UniqueVulnerabilitiesReader()
        mttm_by_severity_reader = MTTMBySeverityReader()
        patch_details_reader = PatchDetailsReader()
        remediation_to_unique_vulnerabilities_reader = RemediationToUniqueVulnerabilitiesReader()
        remediation_insights_reader = RemediationInsightsReader()
        
        # Read and update risk summary
        risk_summary_df = risk_summary_reader.read_sheet(excel_path)
        if risk_summary_df is not None:
            risk_summary_json = risk_summary_reader.to_json(risk_summary_df)
            if risk_summary_json:
                json_data.update(risk_summary_json)
        
        # Read and update vulnerability clustering
        vuln_clustering_df = vuln_clustering_reader.read_sheet(excel_path)
        if vuln_clustering_df is not None:
            vuln_clustering_json = vuln_clustering_reader.to_json(vuln_clustering_df)
            if vuln_clustering_json:
                json_data.update(vuln_clustering_json)
        
        # Read and update IP insights
        ip_insights_df = ip_insights_reader.read_sheet(excel_path)
        if ip_insights_df is not None:
            ip_insights_json = ip_insights_reader.to_json(ip_insights_df)
            if ip_insights_json:
                json_data.update(ip_insights_json)
        
        # Read and update most exploitable
        most_exploitable_df = most_exploitable_reader.read_sheet(excel_path)
        if most_exploitable_df is not None:
            most_exploitable_json = most_exploitable_reader.to_json(most_exploitable_df)
            if most_exploitable_json:
                json_data.update(most_exploitable_json)
        
        # Read and update ageing of vulnerability
        ageing_of_vulnerability_df = ageing_of_vulnerability_reader.read_sheet(excel_path)
        if ageing_of_vulnerability_df is not None:
            ageing_of_vulnerability_json = ageing_of_vulnerability_reader.to_json(ageing_of_vulnerability_df)
            if ageing_of_vulnerability_json:
                json_data.update(ageing_of_vulnerability_json)
        
        # Read and update host summary
        host_summary_df = host_summary_reader.read_sheet(excel_path)
        if host_summary_df is not None:
            host_summary_json = host_summary_reader.to_json(host_summary_df)
            if host_summary_json:
                json_data.update(host_summary_json)
        
        # Read and update prioritization insights
        prioritization_insights_df = prioritization_insights_reader.read_sheet(excel_path)
        if prioritization_insights_df is not None:
            prioritization_insights_json = prioritization_insights_reader.to_json(prioritization_insights_df)
            if prioritization_insights_json:
                json_data.update(prioritization_insights_json)
        
        # Read and update cve summary
        cve_summary_df = cve_summary_reader.read_sheet(excel_path)
        if cve_summary_df is not None:
            cve_summary_json = cve_summary_reader.to_json(cve_summary_df)
            if cve_summary_json:
                json_data.update(cve_summary_json)
        
        # Read and update eol components
        eol_components_df = eol_components_reader.read_sheet(excel_path)
        if eol_components_df is not None:
            eol_components_json = eol_components_reader.to_json(eol_components_df)
            if eol_components_json:
                json_data.update(eol_components_json)
        
        # Read and update eol ip
        eol_ip_df = eol_ip_reader.read_sheet(excel_path)
        if eol_ip_df is not None:
            eol_ip_json = eol_ip_reader.to_json(eol_ip_df)
            if eol_ip_json:
                json_data.update(eol_ip_json)
        
        # Read and update eol versions
        eol_versions_df = eol_versions_reader.read_sheet(excel_path)
        if eol_versions_df is not None:
            eol_versions_json = eol_versions_reader.to_json(eol_versions_df)
            if eol_versions_json:
                json_data.update(eol_versions_json)
        
        # Read and update exploitability scoring
        exploitability_scoring_df = exploitability_scoring_reader.read_sheet(excel_path)
        if exploitability_scoring_df is not None:
            exploitability_scoring_json = exploitability_scoring_reader.to_json(exploitability_scoring_df)
            if exploitability_scoring_json:
                json_data.update(exploitability_scoring_json)
        
        # Read and update unique assets
        unique_assets_df = unique_assets_reader.read_sheet(excel_path)
        if unique_assets_df is not None:
            unique_assets_json = unique_assets_reader.to_json(unique_assets_df)
            if unique_assets_json:
                json_data.update(unique_assets_json)
        
        # Read and update unique vulnerabilities
        unique_vulnerabilities_df = unique_vulnerabilities_reader.read_sheet(excel_path)
        if unique_vulnerabilities_df is not None:
            unique_vulnerabilities_json = unique_vulnerabilities_reader.to_json(unique_vulnerabilities_df)
            if unique_vulnerabilities_json:
                json_data.update(unique_vulnerabilities_json)
        
        # Read and update mttm by severity
        mttm_by_severity_df = mttm_by_severity_reader.read_sheet(excel_path)
        if mttm_by_severity_df is not None:
            mttm_by_severity_json = mttm_by_severity_reader.to_json(mttm_by_severity_df)
            if mttm_by_severity_json:
                json_data.update(mttm_by_severity_json)
        
        # Read and update patch details
        patch_details_df = patch_details_reader.read_sheet(excel_path)
        if patch_details_df is not None:
            patch_details_json = patch_details_reader.to_json(patch_details_df)
            if patch_details_json:
                json_data.update(patch_details_json)
        
        # Read and update remediation to unique vulnerabilities
        remediation_to_unique_vulnerabilities_df = remediation_to_unique_vulnerabilities_reader.read_sheet(excel_path)
        if remediation_to_unique_vulnerabilities_df is not None:
            remediation_to_unique_vulnerabilities_json = remediation_to_unique_vulnerabilities_reader.to_json(remediation_to_unique_vulnerabilities_df)
            if remediation_to_unique_vulnerabilities_json:
                json_data.update(remediation_to_unique_vulnerabilities_json)
        
        # Read and update remediation insights
        remediation_insights_df = remediation_insights_reader.read_sheet(excel_path)
        if remediation_insights_df is not None:
            remediation_insights_json = remediation_insights_reader.to_json(remediation_insights_df)
            if remediation_insights_json:
                json_data.update(remediation_insights_json)
        
        # Write updated data back to JSON file
        with open(json_path, 'w') as f:
            json.dump(json_data, f, indent=2)
        
        logger.info(f"Successfully updated JSON file: {json_path}")
        return True
        
    except Exception as e:
        logger.error(f"Error updating JSON file: {str(e)}")
        return False