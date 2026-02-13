"""File operations tools for agent."""
from pathlib import Path
from pydantic import BaseModel, Field


class FileReadInput(BaseModel):
    """Input parameters for file read operation."""
    path: str = Field(description="Path to file to read")


class FileReadOutput(BaseModel):
    """Output from file read operation."""
    content: str = Field(description="File contents")
    success: bool = Field(description="Whether read succeeded")
    error: str | None = Field(default=None, description="Error message if failed")


class FileWriteInput(BaseModel):
    """Input parameters for file write operation."""
    path: str = Field(description="Path to file to write")
    content: str = Field(description="Content to write to file")


class FileWriteOutput(BaseModel):
    """Output from file write operation."""
    success: bool = Field(description="Whether write succeeded")
    bytes_written: int = Field(description="Number of bytes written")
    error: str | None = Field(default=None, description="Error message if failed")


def read_file(path: str) -> FileReadOutput:
    """Read contents of a file from the filesystem.

    Args:
        path: Path to file to read

    Returns:
        FileReadOutput with file contents or error
    """
    try:
        file_path = Path(path)
        content = file_path.read_text()
        return FileReadOutput(
            content=content,
            success=True
        )
    except FileNotFoundError:
        return FileReadOutput(
            content="",
            success=False,
            error=f"File not found: {path}"
        )
    except PermissionError:
        return FileReadOutput(
            content="",
            success=False,
            error=f"Permission denied: {path}"
        )
    except Exception as e:
        return FileReadOutput(
            content="",
            success=False,
            error=f"Error reading file: {str(e)}"
        )


def write_file(path: str, content: str) -> FileWriteOutput:
    """Write content to a file.

    Args:
        path: Path to file to write
        content: Content to write

    Returns:
        FileWriteOutput with success status and bytes written
    """
    try:
        file_path = Path(path)
        # Create parent directories if they don't exist
        file_path.parent.mkdir(parents=True, exist_ok=True)

        bytes_written = file_path.write_text(content)
        return FileWriteOutput(
            success=True,
            bytes_written=bytes_written
        )
    except PermissionError:
        return FileWriteOutput(
            success=False,
            bytes_written=0,
            error=f"Permission denied: {path}"
        )
    except Exception as e:
        return FileWriteOutput(
            success=False,
            bytes_written=0,
            error=f"Error writing file: {str(e)}"
        )
