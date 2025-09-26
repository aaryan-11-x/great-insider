import os
import base64
import tempfile
from io import BytesIO
from fastapi import HTTPException
from fastapi.responses import StreamingResponse
from openpyxl import load_workbook
from ..base import DatabaseConnection

class SheetDownloadOperations:
    def __init__(self):
        self.client = DatabaseConnection.get_client()
        self.bucket_name = "insight-shield-files"

    def decode_sheet_name(self, sheet_name: str) -> str:
        """
        Decode a base64 URL-safe encoded sheet name.
        
        Args:
            sheet_name: Base64 URL-safe encoded string
            
        Returns:
            Decoded sheet name
            
        Raises:
            HTTPException: If decoding fails
        """
        try:
            missing_padding = -len(sheet_name) % 4
            if missing_padding:
                sheet_name += '=' * missing_padding
            return base64.urlsafe_b64decode(sheet_name.encode()).decode()
        except Exception as e:
            raise HTTPException(status_code=400, detail="Invalid sheet name encoding")

    def find_enhanced_excel(self, folder_path: str, run_id: str = None) -> str:
        """
        Find the enhanced Excel file in the specified folder.
        
        Args:
            folder_path: Path to the folder in Supabase storage
            run_id: The run ID to match in the filename (optional)
            
        Returns:
            Name of the enhanced Excel file
            
        Raises:
            HTTPException: If directory not found or no enhanced Excel file found
        """
        response = self.client.storage.from_(self.bucket_name).list(folder_path)
        
        if not response:
            raise HTTPException(status_code=404, detail="Directory not found")
        
        # Prefer file with run_id in name
        if run_id:
            for file in response:
                if file['name'].startswith("Enhanced") and file['name'].endswith(".xlsx") and run_id in file['name']:
                    return file['name']
        # Fallback: pick the latest by timestamp in filename
        enhanced_files = [file['name'] for file in response if file['name'].startswith("Enhanced") and file['name'].endswith(".xlsx")]
        if enhanced_files:
            enhanced_files.sort(reverse=True)
            return enhanced_files[0]
        raise HTTPException(status_code=404, detail="Enhanced Excel file not found")

    def process_excel_file(self, excel_bytes: bytes, sheet_name: str) -> tuple[bytes, str]:
        """
        Process the Excel file to extract a specific sheet.
        
        Args:
            excel_bytes: Raw bytes of the Excel file
            sheet_name: Name of the sheet to extract
            
        Returns:
            Tuple of (processed file bytes, filename)
            
        Raises:
            HTTPException: If processing fails
        """
        try:
            # Load original workbook (with charts, styles)
            wb = load_workbook(filename=BytesIO(excel_bytes), data_only=False, keep_vba=True)

            # Set all sheets to hidden except the one you want
            for sheet in wb.sheetnames:
                wb[sheet].sheet_state = 'visible' if sheet == sheet_name else 'hidden'

            # Create a temporary file to save the workbook
            with tempfile.NamedTemporaryFile(delete=False, suffix='.xlsx') as temp_file:
                # Save the workbook to the temporary file
                wb.save(temp_file.name)
                
                # Read the file back
                with open(temp_file.name, 'rb') as f:
                    file_content = f.read()

                # Clean up the temporary file
                try:
                    os.unlink(temp_file.name)
                except:
                    pass

                filename = f"{sheet_name.replace(' ', '_')}.xlsx"
                return file_content, filename

        except Exception as e:
            raise HTTPException(status_code=500, detail=f"Error processing Excel file: {str(e)}")

    def download_sheet(self, instance_id: str, run_id: str, sheet_name: str) -> StreamingResponse:
        """
        Download a specific sheet from the enhanced Excel file stored in Supabase.
        
        Args:
            instance_id: The ID of the instance
            run_id: The ID of the run
            sheet_name: Base64 URL-safe encoded sheet name
            
        Returns:
            StreamingResponse containing the Excel file with only the requested sheet
        """
        try:
            # Decode the sheet name
            decoded_sheet_name = self.decode_sheet_name(sheet_name)

            # Find the enhanced Excel file
            folder_path = f"{instance_id}/{run_id}"
            enhanced_file = self.find_enhanced_excel(folder_path, run_id=run_id)
            
            # Get the file from Supabase
            file_path = f"{folder_path}/{enhanced_file}"
            response = self.client.storage.from_(self.bucket_name).download(file_path)
            excel_bytes = response  # Already in byte format

            # Process the Excel file
            file_content, filename = self.process_excel_file(excel_bytes, decoded_sheet_name)
            
            # Return the response
            return StreamingResponse(
                BytesIO(file_content),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={
                    "Content-Disposition": f'attachment; filename="{filename}"',
                    "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    "Content-Length": str(len(file_content))
                }
            )

        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(
                status_code=500,
                detail=f"Error downloading sheet: {str(e)}"
            ) 