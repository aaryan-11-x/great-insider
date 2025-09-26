import os
import shutil
import tempfile
import asyncio
import logging
from fastapi import FastAPI, UploadFile, File, HTTPException, BackgroundTasks, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, RedirectResponse, StreamingResponse
import uvicorn
import json
import time
from datetime import datetime
import sys
from io import StringIO
from db_operations.operations.ip_insights_ops import IPInsightsOperations
from db_operations.operations.most_exploitable_ops import MostExploitableOperations
from db_operations.operations.ageing_of_vulnerability_ops import AgeingOfVulnerabilityOperations
from db_operations.operations.host_summary_ops import HostSummaryOperations
from db_operations.operations.mttm_by_severity_ops import MTTMBySeverityOperations
from db_operations.operations.prioritization_insights_ops import PrioritizationInsightsOperations
from db_operations.operations.cve_summary_ops import CVESummaryOperations
from db_operations.operations.eol_components_ops import EOLComponentsOperations
from db_operations.operations.eol_ip_ops import EOLIPOperations
from db_operations.operations.eol_versions_ops import EOLVersionsOperations
from db_operations.operations.exploitability_scoring_ops import ExploitabilityScoringOperations
from db_operations.operations.patch_availability_ops import PatchAvailabilityOperations
from db_operations.operations.patch_details_ops import PatchDetailsOperations
from db_operations.operations.remediation_insights_ops import RemediationInsightsOperations
from db_operations.operations.remediation_to_unique_vulnerabilities_ops import RemediationToUniqueVulnerabilitiesOperations
from db_operations.operations.unique_assets_ops import UniqueAssetsOperations
from db_operations.operations.unique_vulnerabilities_ops import UniqueVulnerabilitiesOperations
from db_operations.operations.vulnerability_clustering_ops import VulnerabilityClusteringOperations
from db_operations.operations.risk_summary_ops import RiskSummaryOperations
from db_operations.operations.runs_ops import RunsOperations
from db_operations.operations.storage_ops import StorageOperations
from db_operations.operations.sheet_download_ops import SheetDownloadOperations

# Import the same modules used in main.py
from va_tool import __version__
from va_tool.utils import setup_logging, get_logger, DEFAULT_OUTPUT_DIR, KEV_FILE_PATH
from va_tool.data import load_vulnerability_file, load_kev_file
from va_tool.processing import process_vulnerability_data
from va_tool.reporting import ReportEngine

app = FastAPI(title="Insight Shield API")

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # In production, replace with your frontend domain
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Constants
OUTPUT_DIR = DEFAULT_OUTPUT_DIR  # Directory for storing results

class StreamToLogger:
    def __init__(self, logger, level):
        self.logger = logger
        self.level = level
        self.linebuf = ''

    def write(self, buf):
        for line in buf.rstrip().splitlines():
            self.logger.log(self.level, line.rstrip())

    def flush(self):
        pass

def print_banner():
    """Print a banner with version and start time."""
    return f"""------------------------------------------
Enhanced Vulnerability Analysis Tool v1.0.7
------------------------------------------
Starting analysis at {datetime.now()}"""

def print_summary(results, excel_file, json_file, enhanced_excel):
    """Print a summary of the analysis results."""
    summary = "\nSummary of findings:\n-------------------\n"
    
    # Print risk summary if available
    risk_counts = results.get("risk_counts", [])
    if risk_counts:
        summary += "\nRisk Summary:\n"
        for item in risk_counts:
            summary += f"  {item['Risk Level']}: {item['Count']} vulnerabilities\n"
    
    # Print critical vulnerabilities count
    critical_vulns = len(results.get("common_critical", []))
    summary += f"\nCommon Critical Vulnerabilities: {critical_vulns}\n"
    
    # Print output file paths
    summary += "\nOutput files:\n"
    summary += f"- Standard report: {excel_file}\n"
    summary += f"- Enhanced workbook: {enhanced_excel}\n"
    summary += f"- JSON results: {json_file}\n"
    
    return summary

async def process_file(file_path: str, output_dir: str, current_instance_id: str, current_run_id: str):
    """Process the file and yield logs in real-time."""
    start_time = time.time()
    
    # Create a string buffer to capture all output
    log_buffer = StringIO()
    
    # Setup logging to capture all output
    logger = logging.getLogger("va_tool")
    logger.setLevel(logging.INFO)
    
    # Add a handler that writes to our buffer
    buffer_handler = logging.StreamHandler(log_buffer)
    buffer_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(buffer_handler)
    
    # Also keep console output
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setFormatter(logging.Formatter('%(asctime)s - %(name)s - %(levelname)s - %(message)s'))
    logger.addHandler(console_handler)
    
    try:
        # Print banner
        yield print_banner() + "\n"
        
        # Validate input files
        if not os.path.exists(file_path):
            logger.error(f"Vulnerability file not found: {file_path}")
            yield f"Error: Vulnerability file not found: {file_path}\n"
            return
        
        if not os.path.exists(KEV_FILE_PATH):
            logger.error(f"KEV file not found: {KEV_FILE_PATH}")
            yield f"Error: KEV file not found: {KEV_FILE_PATH}\n"
            return
        
        logger.info(f"Analyzing vulnerability data from {file_path}")
        logger.info(f"Using KEV data from {KEV_FILE_PATH}")
        logger.info(f"Results will be saved to {output_dir}")
        
        # Load input data
        vuln_df = load_vulnerability_file(file_path)
        if vuln_df is None:
            logger.error("Failed to load vulnerability data")
            yield "Error: Failed to load vulnerability data\n"
            return
        
        kev_set = load_kev_file(KEV_FILE_PATH)
        if not kev_set:
            logger.warning("No KEV data loaded or empty KEV set")
        
        # Process vulnerability data
        try:
            original_df, processed_df, check_needed_df, analyzed_df, results_data, excluded_df, patch_df = process_vulnerability_data(
                vuln_df, kev_set, output_dir
            )
            
            # Generate reports
            report_engine = ReportEngine(output_dir)
            excel_file, json_file, enhanced_excel, *_ = report_engine.generate_all_reports(
                original_df, processed_df, check_needed_df, analyzed_df, results_data, patch_df, excluded_df, run_id=current_run_id
            )
            
            # Print summary
            if excel_file and json_file and enhanced_excel:
                # Get the current buffer content
                current_logs = log_buffer.getvalue()
                yield current_logs
                
                # Force flush any remaining logs
                buffer_handler.flush()
                console_handler.flush()
                
                # Add a small delay to ensure all logs are processed
                await asyncio.sleep(0.1)
                
                # Yield the summary
                summary = print_summary(results_data, excel_file, json_file, enhanced_excel)
                print(summary + "\n")
                
                # Display elapsed time
                elapsed_time = time.time() - start_time
                print(f"Analysis completed in {elapsed_time:.2f} seconds\n")
                
                # Upload enhanced Excel file to Supabase storage
                try:
                    print(f"Uploading {enhanced_excel} to Supabase storage...")
                    storage_ops = StorageOperations()
                    storage_path = storage_ops.upload_enhanced_excel(
                        file_path=enhanced_excel,
                        instance_id=current_instance_id,
                        run_id=current_run_id
                    )
                    
                    if storage_path:
                        file_url = storage_ops.get_file_url(storage_path)
                        print(f"File available at: {file_url}")
                        
                        # Update the runs table with the file URL
                        runs_ops = RunsOperations()
                        if runs_ops.update_excel_file_url(current_run_id, current_instance_id, file_url):
                            print(f"Successfully updated runs table with file URL")
                        else:
                            print(f"Failed to update runs table with file URL")
                except Exception as e:
                    print(f"Error in storage operations: {str(e)}")
                
                # Insert data into database
                try:
                    print(f"Starting database insertion...")
                    db_ops = IPInsightsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = MostExploitableOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = AgeingOfVulnerabilityOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = HostSummaryOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = MTTMBySeverityOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = PrioritizationInsightsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = CVESummaryOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = EOLComponentsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = EOLIPOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = EOLVersionsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = ExploitabilityScoringOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = PatchAvailabilityOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = PatchDetailsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = RemediationInsightsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = RemediationToUniqueVulnerabilitiesOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = UniqueAssetsOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = UniqueVulnerabilitiesOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = VulnerabilityClusteringOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)

                    db_ops = RiskSummaryOperations()
                    inserted_count = db_ops.insert_from_json(current_instance_id, current_run_id, output_dir, json_file=json_file)
                except Exception as e:
                    print(f"Error inserting data into database: {str(e)}")
                
                print("Analysis complete!")
                
                # Return the output files
                yield json.dumps({
                    "status": "success",
                    "redirect": True,
                    "output_files": {
                        "standard_report": excel_file,
                        "enhanced_workbook": enhanced_excel,
                        "json_results": json_file
                    }
                }) + "\n"
            else:
                logger.error("Failed to generate reports")
                yield "Error: Failed to generate reports\n"
                return
        
        except Exception as e:
            logger.exception(f"Error during processing: {str(e)}")
            yield f"Analysis failed. Error: {str(e)}\n"
            return
            
    finally:
        # Clean up logging handlers
        logger.removeHandler(buffer_handler)
        logger.removeHandler(console_handler)

@app.post("/api/v1/analyze")
async def analyze_vulnerabilities(
    file: UploadFile = File(...),
    current_instance_id: str = Header(None, alias="X-Current-Instance-Id"),
    current_run_id: str = Header(None, alias="X-Current-Run-Id")
):
    """
    Upload a vulnerability Excel file and analyze it.
    Returns only the final JSON result.
    """
    
    if not file.filename.endswith('.xlsx'):
        raise HTTPException(status_code=400, detail="Only .xlsx files are allowed")

    if not current_instance_id:
        raise HTTPException(status_code=400, detail="Instance ID is required")
        
    if not current_run_id:
        raise HTTPException(status_code=400, detail="Run ID is required")

    # Create a temporary directory for processing
    temp_dir = tempfile.mkdtemp()
    try:
        # Save the uploaded file
        temp_file_path = os.path.join(temp_dir, file.filename)
        with open(temp_file_path, "wb") as buffer:
            shutil.copyfileobj(file.file, buffer)

        # Verify the run exists and belongs to the instance
        runs_ops = RunsOperations()
        run = runs_ops.get_run(current_run_id)
        if not run or run["instance_id"] != current_instance_id:
            raise HTTPException(status_code=400, detail="Invalid run ID")

        # Process the file and collect only the last JSON output
        final_json_result = None
        async for chunk in process_file(temp_file_path, OUTPUT_DIR, current_instance_id, current_run_id):
            # Check if the chunk looks like JSON
            chunk = chunk.strip()
            if chunk.startswith('{') and chunk.endswith('}'):
                final_json_result = json.loads(chunk)

        if final_json_result is None:
            raise HTTPException(status_code=500, detail="Analysis failed, no JSON result returned")

        # Add instance ID and run ID to the response
        final_json_result["instance_id"] = current_instance_id
        final_json_result["run_id"] = current_run_id

        # Return JSONResponse
        return JSONResponse(content=final_json_result)

    except Exception as e:
        shutil.rmtree(temp_dir)
        raise HTTPException(
            status_code=500,
            detail=f"Error during analysis: {str(e)}"
        )

@app.get("/api/v1/download/{instance_id}/{run_id}")
async def download_excel_file(instance_id: str, run_id: str):
    """
    Download the Excel file for a specific run.
    
    Args:
        instance_id: The ID of the instance
        run_id: The ID of the run
        
    Returns:
        Redirect to the file download URL
    """
    try:
        # Get the run details
        runs_ops = RunsOperations()
        run = runs_ops.get_run(run_id)
        
        # Verify the run exists and belongs to the instance
        if not run or run["instance_id"] != instance_id:
            raise HTTPException(status_code=404, detail="Run not found")
        
        # Get the file URL
        file_url = run.get("excel_file_url")
        if not file_url:
            raise HTTPException(status_code=404, detail="Excel file not found for this run")
        
        # Redirect to the file URL
        return RedirectResponse(url=file_url)
        
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error downloading file: {str(e)}"
        )

@app.get("/api/v1/download-sheet/{instance_id}/{run_id}/{sheet_name}")
async def download_sheet(
    instance_id: str,
    run_id: str,
    sheet_name: str
):
    """
    Download a specific sheet from the enhanced Excel file stored in Supabase.
    
    Args:
        instance_id: The ID of the instance
        run_id: The ID of the run
        sheet_name: Base64 URL-safe encoded sheet name
        
    Returns:
        Excel file containing only the requested sheet
    """
    sheet_ops = SheetDownloadOperations()
    return sheet_ops.download_sheet(instance_id, run_id, sheet_name)

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000) 