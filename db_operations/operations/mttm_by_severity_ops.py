from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.mttm_by_severity import MTTMBySeverity

class MTTMBySeverityOperations:
    def __init__(self):
        self.db = DatabaseConnection.get_client()
        self.table_name = "mttm_by_severity"
        self.json_manager = JSONDataManager.get_instance()
        
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "run_id": run_id,
            "instance_id": instance_id,
            "risk_severity": data.get("risk_severity"),
            "vulnerability_count": data.get("vulnerability_count", 0),
            "average_mttm_days": data.get("average_mttm_days", 0.0)
        }
        
    def insert_data(self, data: Dict[str, Any]) -> None:
        """Insert a single record into the mttm_by_severity table."""
        try:
            validated_data = MTTMBySeverity(**data)
            self.db.table(self.table_name).insert(validated_data.model_dump()).execute()
        except Exception as e:
            print(f"Error inserting data into {self.table_name}: {str(e)}")
            
    def insert_bulk_data(self, data_list: List[Dict[str, Any]]) -> None:
        """Insert multiple records into the mttm_by_severity table."""
        try:
            validated_data = [MTTMBySeverity(**data).model_dump() for data in data_list]
            self.db.table(self.table_name).insert(validated_data).execute()
        except Exception as e:
            print(f"Error inserting bulk data into {self.table_name}: {str(e)}")
            
    def get_all_records(self) -> List[Dict[str, Any]]:
        """Retrieve all records from the mttm_by_severity table."""
        try:
            response = self.db.table(self.table_name).select("*").execute()
            return response.data
        except Exception as e:
            print(f"Error retrieving data from {self.table_name}: {str(e)}")
            return []
            
    def get_record_by_severity(self, risk_severity: str) -> Dict[str, Any]:
        """Retrieve a record by risk severity."""
        try:
            response = self.db.table(self.table_name).select("*").eq("risk_severity", risk_severity).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error retrieving record for severity {risk_severity}: {str(e)}")
            return None
            
    def update_record(self, risk_severity: str, data: Dict[str, Any]) -> None:
        """Update a record for a specific risk severity."""
        try:
            validated_data = MTTMBySeverity(**data)
            self.db.table(self.table_name).update(validated_data.model_dump()).eq("risk_severity", risk_severity).execute()
        except Exception as e:
            print(f"Error updating record for severity {risk_severity}: {str(e)}")
            
    def delete_record(self, risk_severity: str) -> None:
        """Delete a record for a specific risk severity."""
        try:
            self.db.table(self.table_name).delete().eq("risk_severity", risk_severity).execute()
        except Exception as e:
            print(f"Error deleting record for severity {risk_severity}: {str(e)}")
            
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
        
        # Process the data
        records = []
        if isinstance(data, dict) and 'mttm_by_severity' in data:
            items = data['mttm_by_severity']
            print(f"Found mttm_by_severity key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            try:
                transformed_data = self._transform_data(item, instance_id, run_id)
                validated_data = MTTMBySeverity(**transformed_data)
                records.append(validated_data.model_dump())
            except Exception as e:
                print(f"Error validating data for item {item}: {str(e)}")
                continue
        
        print(f"Total records to insert: {len(records)}")
        
        # Insert the data into the database
        if records:
            result = self.db.table(self.table_name).insert(records).execute()
            return result.data
        
        return [] 