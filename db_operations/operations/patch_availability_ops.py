from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.patch_availability import PatchAvailability

class PatchAvailabilityOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.table_name = "patch_availability"
        self.json_manager = JSONDataManager.get_instance()
    
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "run_id": run_id,
            "instance_id": instance_id,
            "risk_severity": data.get("risk_severity", ""),
            "vulnerabilities_with_patch_available": data.get("vulnerabilities_with_patch_available", 0),
            "total_patches_to_be_applied": data.get("total_patches_to_be_applied", 0),
            "vulnerabilities_with_patch_not_available": data.get("vulnerabilities_with_patch_not_available", 0)
        }
    
    def insert_from_json(self, instance_id: str, run_id: str, output_dir: str = "output", json_file: str = None) -> List[Dict[str, Any]]:
        """
        Read the JSON file for the current run from the output directory and insert the data into the database.
        """
        if not json_file:
            json_file = get_json_file_for_run(output_dir, run_id)
            if not json_file:
                raise FileNotFoundError(f"No JSON files found in {output_dir} for run_id {run_id}")
        
        # Use JSONDataManager to load and cache the JSON data
        data = self.json_manager.load_json_data(json_file)
        
        # Transform and validate the data
        records = []
        # Check if data is a dictionary with 'patch_availability' key
        if isinstance(data, dict) and 'patch_availability' in data:
            items = data['patch_availability']
            print(f"Found patch_availability key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            transformed_data = self._transform_data(item, instance_id, run_id)
            # print(f"Transformed data: {transformed_data}")
            # Validate the data using the Pydantic model
            validated_data = PatchAvailability(**transformed_data)
            records.append(validated_data.model_dump())
        
        print(f"Total records to insert: {len(records)}")
        
        # Insert the data into the database
        if records:
            result = self.client.table(self.table_name).insert(records).execute()
            return result.data
        
        return [] 