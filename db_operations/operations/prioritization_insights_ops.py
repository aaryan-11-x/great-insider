from typing import List, Dict, Any
from ..base import DatabaseConnection, get_latest_json_file, JSONDataManager, get_json_file_for_run
from ..models.prioritization_insights import PrioritizationInsight

class PrioritizationInsightsOperations:
    def __init__(self):
        self.db = DatabaseConnection.get_client()
        self.table_name = "prioritization_insights"
        self.json_manager = JSONDataManager.get_instance()
        
    def _transform_data(self, data: Dict[str, Any], instance_id: str, run_id: str) -> Dict[str, Any]:
        """Transform the data from the JSON file to match the database schema."""
        return {
            "instance_id": instance_id,
            "run_id": run_id,
            "metric": data.get("metric"),
            "critical_count": data.get("critical_count", 0),
            "high_count": data.get("high_count", 0),
            "medium_count": data.get("medium_count", 0),
            "low_count": data.get("low_count", 0)
        }
        
    def insert_data(self, data: Dict[str, Any]) -> None:
        """Insert a single record into the prioritization_insights table."""
        try:
            validated_data = PrioritizationInsight(**data)
            self.db.table(self.table_name).insert(validated_data.model_dump()).execute()
        except Exception as e:
            print(f"Error inserting data into {self.table_name}: {str(e)}")
            
    def insert_bulk_data(self, data_list: List[Dict[str, Any]]) -> None:
        """Insert multiple records into the prioritization_insights table."""
        try:
            validated_data = [PrioritizationInsight(**data).model_dump() for data in data_list]
            self.db.table(self.table_name).insert(validated_data).execute()
        except Exception as e:
            print(f"Error inserting bulk data into {self.table_name}: {str(e)}")
            
    def get_all_records(self) -> List[Dict[str, Any]]:
        """Retrieve all records from the prioritization_insights table."""
        try:
            response = self.db.table(self.table_name).select("*").execute()
            return response.data
        except Exception as e:
            print(f"Error retrieving data from {self.table_name}: {str(e)}")
            return []
            
    def get_record_by_metric(self, metric: str) -> Dict[str, Any]:
        """Retrieve a record by metric."""
        try:
            response = self.db.table(self.table_name).select("*").eq("metric", metric).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error retrieving record for metric {metric}: {str(e)}")
            return None
            
    def update_record(self, metric: str, data: Dict[str, Any]) -> None:
        """Update a record for a specific metric."""
        try:
            validated_data = PrioritizationInsight(**data)
            self.db.table(self.table_name).update(validated_data.model_dump()).eq("metric", metric).execute()
        except Exception as e:
            print(f"Error updating record for metric {metric}: {str(e)}")
            
    def delete_record(self, metric: str) -> None:
        """Delete a record for a specific metric."""
        try:
            self.db.table(self.table_name).delete().eq("metric", metric).execute()
        except Exception as e:
            print(f"Error deleting record for metric {metric}: {str(e)}")
            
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
        if isinstance(data, dict) and 'prioritization_insights' in data:
            items = data['prioritization_insights']
            print(f"Found prioritization_insights key with {len(items)} items")
        else:
            items = data if isinstance(data, list) else []
            print(f"Using direct data with {len(items)} items")
            
        for item in items:
            try:
                transformed_data = self._transform_data(item, instance_id, run_id)
                validated_data = PrioritizationInsight(**transformed_data)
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