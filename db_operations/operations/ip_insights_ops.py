import json
from datetime import datetime
from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.ip_insights import IPInsight

class IPInsightsOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.table_name = "ip_insights"
        self.json_manager = JSONDataManager.get_instance()
    
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "instance_id": instance_id,
            "run_id": run_id,
            "ip_address": data.get("ip_address"),
            "hostname": data.get("hostname"),
            "total_vulnerabilities": data.get("total_vulnerabilities", 0),
            "critical": data.get("critical", 0),
            "high": data.get("high", 0),
            "medium": data.get("medium", 0),
            "low": data.get("low", 0),
            "kev_count": data.get("kev_count", 0),
            "exploitability_score": data.get("exploitability_score", 0),
            "most_common_category": data.get("most_common_category"),
            "last_scan_date": datetime.now().isoformat()
        }
    
    def insert_from_json(self, instance_id: str, run_id: str, output_dir: str = "output", json_file: str = None) -> List[Dict[str, Any]]:
        """
        Read the JSON file for the current run from the output directory and insert the data into the database.
        
        Args:
            instance_id: The ID of the instance to associate with the data
            run_id: The ID of the run to associate with the data
            output_dir: The directory containing the JSON files
            json_file: The specific JSON file to use for the current run
            
        Returns:
            List of inserted records
        """
        if not json_file:
            json_file = get_json_file_for_run(output_dir, run_id)
            if not json_file:
                raise FileNotFoundError(f"No JSON files found in {output_dir} for run_id {run_id}")
        
        print(f"Reading JSON file: {json_file}")
        
        # Use JSONDataManager to load and cache the JSON data
        data = self.json_manager.load_json_data(json_file)
        
        # Transform and validate the data
        records = []
        # Check if data is a dictionary with 'ip_insights' key
        if isinstance(data, dict) and 'ip_insights' in data:
            items = data['ip_insights']
            print(f"Found ip_insights key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            transformed_data = self._transform_data(item, instance_id, run_id)
            # Validate the data using the Pydantic model
            validated_data = IPInsight(**transformed_data)
            records.append(validated_data.model_dump())
        
        print(f"Total records to insert: {len(records)}")
        
        # Insert the data into the database
        if records:
            result = self.client.table(self.table_name).insert(records).execute()
            return result.data
        
        return [] 