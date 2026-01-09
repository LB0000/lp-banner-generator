"""
Storage management for Google Drive and Sheets
"""

import logging
from pathlib import Path
from typing import Optional, Dict, List
from datetime import datetime

from .schema import BannerSpec, RunMetadata
from .utils import get_optional_env

logger = logging.getLogger(__name__)


class StorageManager:
    """Manages uploads to Google Drive and Sheets"""

    def __init__(
        self,
        drive_folder_id: Optional[str] = None,
        sheets_id: Optional[str] = None
    ):
        """
        Initialize storage manager

        Args:
            drive_folder_id: Google Drive folder ID (if None, loads from env)
            sheets_id: Google Sheets ID (if None, loads from env)
        """
        self.drive_folder_id = drive_folder_id or get_optional_env("GOOGLE_DRIVE_FOLDER_ID")
        self.sheets_id = sheets_id or get_optional_env("GOOGLE_SHEETS_ID")

        self.drive_service = None
        self.sheets_service = None

        # Only initialize if credentials are available
        if self.drive_folder_id or self.sheets_id:
            self._initialize_services()

    def _initialize_services(self):
        """Initialize Google API services"""
        try:
            from google.oauth2 import service_account
            from googleapiclient.discovery import build

            # Try to load credentials
            creds_path = Path(__file__).parent.parent / "credentials.json"

            if not creds_path.exists():
                logger.warning("No credentials.json found, Drive/Sheets upload disabled")
                return

            SCOPES = [
                'https://www.googleapis.com/auth/drive.file',
                'https://www.googleapis.com/auth/spreadsheets'
            ]

            creds = service_account.Credentials.from_service_account_file(
                str(creds_path),
                scopes=SCOPES
            )

            self.drive_service = build('drive', 'v3', credentials=creds)
            self.sheets_service = build('sheets', 'v4', credentials=creds)

            logger.info("Google API services initialized")

        except ImportError:
            logger.warning("Google API libraries not installed, Drive/Sheets upload disabled")
        except Exception as e:
            logger.error(f"Failed to initialize Google services: {e}")

    def upload_to_drive(
        self,
        file_path: Path,
        run_id: str,
        size_folder: str
    ) -> Optional[str]:
        """
        Upload file to Google Drive

        Args:
            file_path: Local file path
            run_id: Run ID for folder organization
            size_folder: Size folder (1080x1080, 1080x1920, 1080x1350)

        Returns:
            Drive file URL or None if upload disabled/failed
        """
        if not self.drive_service or not self.drive_folder_id:
            logger.info("Drive upload disabled")
            return None

        try:
            from googleapiclient.http import MediaFileUpload

            # Create run folder if needed
            run_folder_id = self._get_or_create_folder(run_id, self.drive_folder_id)

            # Create size folder
            size_folder_id = self._get_or_create_folder(size_folder, run_folder_id)

            # Upload file
            file_metadata = {
                'name': file_path.name,
                'parents': [size_folder_id]
            }

            media = MediaFileUpload(
                str(file_path),
                mimetype='image/png',
                resumable=True
            )

            file = self.drive_service.files().create(
                body=file_metadata,
                media_body=media,
                fields='id,webViewLink'
            ).execute()

            file_url = file.get('webViewLink', '')
            logger.info(f"Uploaded to Drive: {file_url}")

            return file_url

        except Exception as e:
            logger.error(f"Failed to upload to Drive: {e}")
            return None

    def _get_or_create_folder(self, folder_name: str, parent_id: str) -> str:
        """Get or create folder in Drive"""

        # Search for existing folder
        query = f"name='{folder_name}' and '{parent_id}' in parents and mimeType='application/vnd.google-apps.folder' and trashed=false"

        results = self.drive_service.files().list(
            q=query,
            spaces='drive',
            fields='files(id, name)'
        ).execute()

        folders = results.get('files', [])

        if folders:
            return folders[0]['id']

        # Create new folder
        file_metadata = {
            'name': folder_name,
            'mimeType': 'application/vnd.google-apps.folder',
            'parents': [parent_id]
        }

        folder = self.drive_service.files().create(
            body=file_metadata,
            fields='id'
        ).execute()

        return folder['id']

    def append_to_sheet(
        self,
        run_metadata: RunMetadata,
        spec: BannerSpec,
        drive_file_url: Optional[str] = None,
        spec_json_url: Optional[str] = None
    ) -> bool:
        """
        Append banner record to Google Sheets

        Args:
            run_metadata: Run metadata
            spec: BannerSpec
            drive_file_url: URL to Drive file
            spec_json_url: URL to spec JSON

        Returns:
            True if successful, False otherwise
        """
        if not self.sheets_service or not self.sheets_id:
            logger.info("Sheets append disabled")
            return False

        try:
            # Prepare row data
            total_score = spec.total_score if spec.scores else None
            scores = spec.scores or {}

            row = [
                run_metadata.run_id,
                run_metadata.timestamp,
                run_metadata.operator,
                run_metadata.lp_url,
                str(spec.concept_id),
                spec.template_id,
                f"{spec.width}x{spec.height}",
                spec.headline,
                spec.subcopy,
                spec.cta,
                str(scores.get('click_score', '')),
                str(scores.get('visual_score', '')),
                str(scores.get('message_score', '')),
                str(total_score or ''),
                drive_file_url or '',
                spec_json_url or '',
                run_metadata.status,
                run_metadata.error_message or ''
            ]

            # Append to sheet
            body = {
                'values': [row]
            }

            self.sheets_service.spreadsheets().values().append(
                spreadsheetId=self.sheets_id,
                range='Sheet1!A:R',  # Adjust sheet name if needed
                valueInputOption='RAW',
                body=body
            ).execute()

            logger.info(f"Appended to Sheets: {spec.template_id}")
            return True

        except Exception as e:
            logger.error(f"Failed to append to Sheets: {e}")
            return False

    def upload_banner_complete(
        self,
        run_metadata: RunMetadata,
        spec: BannerSpec,
        image_path: Path,
        spec_json_path: Optional[Path] = None
    ) -> Dict[str, Optional[str]]:
        """
        Complete upload: Drive + Sheets

        Args:
            run_metadata: Run metadata
            spec: BannerSpec
            image_path: Path to banner image
            spec_json_path: Optional path to spec JSON

        Returns:
            Dictionary with 'image_url' and 'spec_url'
        """
        # Determine size folder
        size_folder = f"{spec.width}x{spec.height}"

        # Upload image
        image_url = self.upload_to_drive(image_path, spec.run_id, size_folder)

        # Upload spec JSON if provided
        spec_url = None
        if spec_json_path and spec_json_path.exists():
            spec_url = self.upload_to_drive(spec_json_path, spec.run_id, "spec")

        # Append to sheets
        self.append_to_sheet(run_metadata, spec, image_url, spec_url)

        return {
            'image_url': image_url,
            'spec_url': spec_url
        }

    def is_enabled(self) -> bool:
        """Check if storage is enabled"""
        return bool(self.drive_service and self.sheets_service)


# Module-level convenience functions

_storage_manager = None


def get_storage_manager() -> StorageManager:
    """Get singleton storage manager"""
    global _storage_manager
    if _storage_manager is None:
        _storage_manager = StorageManager()
    return _storage_manager


def upload_banner(
    run_metadata: RunMetadata,
    spec: BannerSpec,
    image_path: Path,
    spec_json_path: Optional[Path] = None
) -> Dict[str, Optional[str]]:
    """
    Upload banner to Drive and Sheets

    Args:
        run_metadata: Run metadata
        spec: BannerSpec
        image_path: Path to banner image
        spec_json_path: Optional path to spec JSON

    Returns:
        Dictionary with upload URLs
    """
    manager = get_storage_manager()
    return manager.upload_banner_complete(run_metadata, spec, image_path, spec_json_path)
