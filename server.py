"""Local FastMCP server that organizes a folder by filename/extension only."""

from pathlib import Path
import shutil
from mcp.server.fastmcp import FastMCP

# Initialize the FastMCP server
mcp = FastMCP("Folder Organizer")

# Extension-to-category mapping (only inspects filenames, never file contents)
CATEGORIES: dict[str, set[str]] = {
    "Documents": {".pdf", ".docx", ".doc", ".txt", ".md", ".rtf", ".odt"},
    "Spreadsheets": {".xlsx", ".xls", ".csv", ".tsv", ".ods"},
    "Presentations": {".pptx", ".ppt", ".key", ".odp"},
    "Images": {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico"},
    "Audio_Video": {".mp3", ".wav", ".mp4", ".mkv", ".mov", ".avi", ".flac"},
    "Archives": {".zip", ".rar", ".7z", ".tar", ".gz"},
    "Code": {".py", ".js", ".ts", ".html", ".css", ".json", ".sql", ".java", ".cpp"},
    "Executables": {".exe", ".msi", ".bat", ".sh"},
}


def get_category(filename: str) -> str:
    """Return a category folder name based solely on the file extension."""
    ext = Path(filename).suffix.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Other"


@mcp.tool()
def organize_folder(folder_path: str, dry_run: bool = False) -> dict:
    """Organize files in a folder into category subfolders using filenames only.

    Does NOT open or read the contents of any file.

    Args:
        folder_path: Full path to the folder you want to organize.
        dry_run: If True, only preview the planned moves without moving files.
    """
    target = Path(folder_path).expanduser().resolve()

    if not target.exists():
        return {"error": f"Folder not found: {target}"}
    if not target.is_dir():
        return {"error": f"Path is not a directory: {target}"}

    summary: dict[str, list[str]] = {}
    moved_count = 0

    for item in target.iterdir():
        # Skip existing subfolders and hidden/system files
        if not item.is_file() or item.name.startswith("."):
            continue

        category = get_category(item.name)
        dest_dir = target / category
        dest_path = dest_dir / item.name

        if not dry_run:
            dest_dir.mkdir(exist_ok=True)
            # Avoid overwriting if a file with the same name already exists
            if dest_path.exists():
                dest_path = dest_dir / f"{item.stem}_copy{item.suffix}"
            shutil.move(str(item), str(dest_path))

        summary.setdefault(category, []).append(item.name)
        moved_count += 1

    return {
        "folder": str(target),
        "dry_run": dry_run,
        "total_files": moved_count,
        "categories": summary,
    }


def main() -> None:
    # Run FastMCP server over stdio for Claude Desktop
    mcp.run(transport="stdio")


if __name__ == "__main__":
    main()