from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.risk_summary import RiskSummary
import logging

class RiskSummaryOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.table_name = "risk_summary"
        self.json_manager = JSONDataManager.get_instance()
    
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "instance_id": instance_id,
            "run_id": run_id,
            "severity": data.get("severity", ""),
            "count": data.get("count", 0),
            "vulnerabilities_with_cve": data.get("vulnerabilities_with_cve", 0)
        }
    
    def insert_from_json(self, instance_id: str, run_id: str, output_dir: str = "output", json_file: str = None) -> List[Dict[str, Any]]:
        """
        Read the JSON file for the current run from the output directory and insert the data into the database.
        
        Args:
            instance_id: The ID of the instance to associate with the data
            output_dir: The directory containing the JSON files
            json_file: The specific JSON file to use for the current run
            
        Returns:
            List of inserted records
        """
        if not json_file:
            json_file = get_json_file_for_run(output_dir, run_id)
            if not json_file:
                raise FileNotFoundError(f"No JSON files found in {output_dir} for run_id {run_id}")
        
        # Use JSONDataManager to load and cache the JSON data
        data = self.json_manager.load_json_data(json_file)
        
        # Transform and validate the data
        records = []
        # Check if data is a dictionary with 'risk_summary' key
        if isinstance(data, dict) and 'risk_summary' in data:
            items = data['risk_summary']
            print(f"Found risk_summary key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            transformed_data = self._transform_data(item, instance_id, run_id)
            # print(transformed_data)
            # Validate the data using the Pydantic model
            validated_data = RiskSummary(**transformed_data)
            records.append(validated_data.model_dump())
        
        print(f"Total records to insert: {len(records)}")
        
        # Insert the data into the database
        if records:
            result = self.client.table(self.table_name).insert(records).execute()
            return result.data
        
        return []

    def insert_from_json_old(self, json_file_path: str = None, instance_id: str = None):
        """Insert records from JSON file into database"""
        try:
            if json_file_path is None:
                json_file_path = get_latest_json_file()
                
            if not json_file_path:
                raise FileNotFoundError("No JSON file found")
                
            # Read JSON data
            data = self.json_manager.read_json_file(json_file_path)
            
            # Get risk summary data
            risk_summary_data = data.get("risk_summary", [])
            
            # Transform and insert each record
            for record in risk_summary_data:
                transformed_data = self._transform_data(record, instance_id)
                
                # Validate data using model
                validated_data = RiskSummary(**transformed_data)
                
                # Insert into database
                self.client.table(self.table_name).insert(validated_data.model_dump()).execute()
                
            print(f"Successfully inserted {len(risk_summary_data)} records into risk_summary table")
            
        except Exception as e:
            logging.error(f"Error inserting risk summary data: {str(e)}")
            raise 