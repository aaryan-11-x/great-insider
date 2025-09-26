from typing import Optional
from ..base import DatabaseConnection
import os

class StorageOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.bucket_name = "insight-shield-files"
    
    def upload_enhanced_excel(self, file_path: str, instance_id: str, run_id: str) -> Optional[str]:
        """
        Upload an enhanced Excel file to Supabase storage.
        
        Args:
            file_path: Path to the Excel file to upload
            instance_id: The instance ID to use in the storage path
            run_id: The run ID to use in the storage path
            
        Returns:
            The storage path if successful, None if failed
        """
        try:
            # Create the storage path: insight-shield-files/{instance_id}/{run_id}/{filename}
            storage_path = f"{instance_id}/{run_id}/{os.path.basename(file_path)}"
            
            # Read the file content
            with open(file_path, 'rb') as f:
                file_content = f.read()
            
            # Upload to Supabase storage
            result = self.client.storage.from_(self.bucket_name).upload(
                path=storage_path,
                file=file_content,
                file_options={"content-type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"}
            )
            
            print(f"Successfully uploaded file to: {storage_path}")
            return storage_path
            
        except Exception as e:
            print(f"Error uploading file to Supabase storage: {str(e)}")
            return None
    
    def get_file_url(self, storage_path: str) -> Optional[str]:
        """
        Get the public URL for a file in storage.
        
        Args:
            storage_path: The path of the file in storage
            
        Returns:
            The public URL if successful, None if failed
        """
        try:
            return self.client.storage.from_(self.bucket_name).get_public_url(storage_path, {"download": True})
        except Exception as e:
            print(f"Error getting file URL: {str(e)}")
            return None 