from supabase import create_client
from typing import Optional, Dict, Any
import sys
import json
import glob
import os
from dotenv import load_dotenv

dotenv_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), '.env')
load_dotenv(dotenv_path=dotenv_path)

class DatabaseConnection:
    _instance = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(DatabaseConnection, cls).__new__(cls)
            cls._instance._initialize()
        return cls._instance
    
    def _initialize(self):
        """Initialize the Supabase client."""
        url = os.getenv("SUPABASE_URL")
        key = os.getenv("SUPABASE_KEY")
        
        if not url or not key:
            raise ValueError(f"SUPABASE_URL and SUPABASE_KEY must be set in {sys.argv[0]}")
        
        self.client = create_client(url, key)
    
    @classmethod
    def get_client(cls):
        """Get the Supabase client instance."""
        if cls._instance is None:
            cls()
        return cls._instance.client

class JSONDataManager:
    _instance = None
    _json_data = None
    _last_file_path = None
    
    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(JSONDataManager, cls).__new__(cls)
        return cls._instance
    
    @classmethod
    def get_instance(cls):
        if cls._instance is None:
            cls()
        return cls._instance
    
    def load_json_data(self, file_path: str) -> Dict[str, Any]:
        """Load JSON data from file and cache it. Reload if file_path changes."""
        if self._json_data is None or self._last_file_path != file_path:
            try:
                with open(file_path, 'r') as f:
                    self._json_data = json.load(f)
                self._last_file_path = file_path
            except Exception as e:
                print(f"Error loading JSON file: {str(e)}")
                self._json_data = None
                self._last_file_path = None
                return {}
        return self._json_data
    
    def get_json_data(self) -> Optional[Dict[str, Any]]:
        """Get the cached JSON data."""
        return self._json_data

def get_latest_json_file(output_dir: str) -> Optional[str]:
    """Get the path of the latest JSON file in the output directory."""

    
    json_files = glob.glob(os.path.join(output_dir, "*.json"))
    if not json_files:
        return None
    
    return max(json_files, key=os.path.getctime)
    # return 'output/results_99991231_235959.json'

def get_json_file_for_run(output_dir: str, run_id: str) -> Optional[str]:
    """Get the path of the JSON file for a specific run_id in the output directory."""
    import re
    json_files = glob.glob(os.path.join(output_dir, "*.json"))
    if not json_files:
        return None
    # Look for files with the run_id in the filename
    matching_files = [f for f in json_files if run_id in os.path.basename(f)]
    if not matching_files:
        return None
    # If multiple, pick the latest by ctime
    return max(matching_files, key=os.path.getctime)