"""File utility functions for handling uploads and cleanup."""

import aiofiles
import os
import uuid
from pathlib import Path
from fastapi import UploadFile
import logging

logger = logging.getLogger(__name__)


def generate_unique_filename(original_filename: str) -> str:
    """
    Generate a unique filename while preserving extension.
    
    Args:
        original_filename: Original filename
        
    Returns:
        Unique filename
    """
    extension = Path(original_filename).suffix
    unique_id = uuid.uuid4().hex[:12]
    return f"{unique_id}{extension}"


async def save_upload_file(upload_file: UploadFile, destination_dir: str) -> str:
    """
    Save uploaded file to destination directory.
    
    Args:
        upload_file: FastAPI UploadFile object
        destination_dir: Directory to save file
        
    Returns:
        Path to saved file
    """
    try:
        # Ensure directory exists
        Path(destination_dir).mkdir(parents=True, exist_ok=True)
        
        # Generate unique filename
        filename = generate_unique_filename(upload_file.filename or "upload")
        file_path = os.path.join(destination_dir, filename)
        
        # Save file asynchronously
        async with aiofiles.open(file_path, 'wb') as f:
            content = await upload_file.read()
            await f.write(content)
        
        logger.info(f"File saved: {file_path}")
        return file_path
        
    except Exception as e:
        logger.error(f"Error saving file: {e}")
        raise


def cleanup_file(file_path: str) -> None:
    """
    Delete a file if it exists.
    
    Args:
        file_path: Path to file to delete
    """
    try:
        if os.path.exists(file_path):
            os.remove(file_path)
            logger.info(f"File cleaned up: {file_path}")
    except Exception as e:
        logger.warning(f"Could not cleanup file {file_path}: {e}")

