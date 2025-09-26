from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.unique_vulnerabilities import UniqueVulnerability

class UniqueVulnerabilitiesOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.table_name = "unique_vulnerabilities"
        self.json_manager = JSONDataManager.get_instance()
    
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "instance_id": instance_id,
            "run_id": run_id,
            "vulnerability_name": data.get("vulnerability_name", ""),
            "severity": data.get("severity", ""),
            "cve": data.get("cve", ""),
            "affected_hosts": data.get("affected_hosts", 0),
            "instance_count": data.get("instance_count", 0),
            "kev_listed": data.get("kev_listed", False),
            "cvss_score": data.get("cvss_score", ""),
            "epss_score": data.get("epss_score", ""),
            "remediation": data.get("remediation", "")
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
        
        # Use JSONDataManager to load and cache the JSON data
        data = self.json_manager.load_json_data(json_file)
        
        # Transform and validate the data
        records = []
        # Check if data is a dictionary with 'unique_vulnerabilities' key
        if isinstance(data, dict) and 'unique_vulnerabilities' in data:
            items = data['unique_vulnerabilities']
            print(f"Found unique_vulnerabilities key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            try:
                transformed_data = self._transform_data(item, instance_id, run_id)
                validated_data = UniqueVulnerability(**transformed_data)
                records.append(validated_data.model_dump())
            except Exception as e:
                print(f"Error validating data for item {item}: {str(e)}")
                continue
        
        print(f"Total records to insert: {len(records)}")
        
        # Insert the data into the database
        if records:
            result = self.client.table(self.table_name).insert(records).execute()
            return result.data
        
        return [] 