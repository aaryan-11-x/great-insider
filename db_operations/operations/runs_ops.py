from typing import List, Dict, Any, Optional
from ..base import DatabaseConnection
from ..models.runs import Run

class RunsOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.table_name = "runs"
    
    def get_run(self, run_id: str) -> Optional[Dict[str, Any]]:
        """
        Get a specific run by its ID.
        
        Args:
            run_id: The ID of the run to get
            
        Returns:
            The run record or None if not found
        """
        try:
            result = self.client.table(self.table_name)\
                .select("*")\
                .eq("run_id", run_id)\
                .single()\
                .execute()
            return result.data if result.data else None
        except Exception as e:
            print(f"Error getting run: {str(e)}")
            return None
    
    def update_excel_file_url(self, run_id: str, instance_id: str, file_url: str) -> bool:
        """
        Update the excel_file_url for a specific run.
        
        Args:
            run_id: The ID of the run to update
            file_url: The URL of the Excel file
            
        Returns:
            True if successful, False otherwise
        """
        try:
            result = self.client.table(self.table_name)\
                .update({"excel_file_url": file_url})\
                .eq("run_id", run_id)\
                .eq("instance_id", instance_id)\
                .execute()
            return True
        except Exception as e:
            print(f"Error updating excel_file_url for run {run_id}: {str(e)}")
            return False
    
    def list_runs(self, instance_id: str) -> List[Dict[str, Any]]:
        """
        List all runs for an instance.
        
        Args:
            instance_id: The ID of the instance to list runs for
            
        Returns:
            List of run records
        """
        try:
            result = self.client.table(self.table_name)\
                .select("*")\
                .eq("instance_id", instance_id)\
                .order("created_at", desc=True)\
                .execute()
            return result.data if result.data else []
        except Exception as e:
            print(f"Error listing runs: {str(e)}")
            return [] 