import os
import difflib
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple
from sentinel_cli.scrubber import scrub_sensitive_data


def get_workspace_root() -> Path:
    """
    Get the active project workspace root path.
    Defaults to the current working directory.
    """
    return Path.cwd().resolve()


def resolve_safe_path(
    path_str: str,
    workspace_root: Optional[Path] = None
) -> Tuple[bool, Optional[Path], str]:
    """
    Safely resolve a path relative to the workspace root and verify that
    it does not escape workspace boundaries (prevents directory traversal).
    """
    root = (workspace_root or get_workspace_root()).resolve()
    try:
        raw_path = Path(path_str).expanduser()
        if raw_path.is_absolute():
            resolved = raw_path.resolve()
        else:
            resolved = (root / raw_path).resolve()

        # Check if resolved path is within workspace root
        if resolved == root or root in resolved.parents:
            return True, resolved, ""
        else:
            return (
                False,
                None,
                f"Path traversal blocked: '{path_str}' is outside workspace boundary ({root}).",
            )
    except Exception as e:
        return False, None, f"Invalid path '{path_str}': {str(e)}"


def generate_file_diff(
    path_str: str,
    new_content: str,
    workspace_root: Optional[Path] = None
) -> str:
    """
    Generate a Git-style unified diff comparing existing content on disk vs new_content.
    """
    is_safe, resolved, _ = resolve_safe_path(path_str, workspace_root)
    if is_safe and resolved and resolved.exists() and resolved.is_file():
        try:
            old_content = resolved.read_text(encoding="utf-8", errors="ignore")
        except Exception:
            old_content = ""
    else:
        old_content = ""

    old_lines = old_content.splitlines(keepends=True)
    new_lines = new_content.splitlines(keepends=True)

    diff = list(
        difflib.unified_diff(
            old_lines,
            new_lines,
            fromfile=f"a/{path_str}",
            tofile=f"b/{path_str}",
        )
    )
    return "".join(diff) if diff else "(No changes)"


def read_file(
    path: str,
    max_lines: int = 500,
    workspace_root: Optional[Path] = None
) -> Dict[str, Any]:
    """
    Read file content from the workspace up to max_lines.
    Sanitizes output through scrubber to prevent secret leakage.
    """
    is_safe, resolved, err = resolve_safe_path(path, workspace_root)
    if not is_safe or not resolved:
        return {
            "success": False,
            "path": path,
            "content": "",
            "error": err,
            "vault": {},
        }

    if not resolved.exists():
        return {
            "success": False,
            "path": path,
            "content": "",
            "error": f"File does not exist: {path}",
            "vault": {},
        }

    if not resolved.is_file():
        return {
            "success": False,
            "path": path,
            "content": "",
            "error": f"Target is not a regular file: {path}",
            "vault": {},
        }

    try:
        with open(resolved, "r", encoding="utf-8", errors="ignore") as f:
            lines = [f.readline() for _ in range(max_lines)]
            truncated = bool(f.readline())
        raw_content = "".join(lines)
    except Exception as e:
        return {
            "success": False,
            "path": path,
            "content": "",
            "error": f"Failed to read file: {str(e)}",
            "vault": {},
        }

    scrubbed_content, vault = scrub_sensitive_data(raw_content)

    return {
        "success": True,
        "path": str(resolved),
        "content": scrubbed_content,
        "lines_read": len(lines),
        "truncated": truncated,
        "vault": vault,
    }


def write_file(
    path: str,
    content: str,
    workspace_root: Optional[Path] = None
) -> Dict[str, Any]:
    """
    Write or overwrite file inside project workspace.
    Generates unified diff before applying changes.
    Blocks any attempts to modify files outside workspace boundaries.
    """
    is_safe, resolved, err = resolve_safe_path(path, workspace_root)
    if not is_safe or not resolved:
        return {
            "success": False,
            "path": path,
            "diff": "",
            "error": err,
        }

    # Generate unified diff before writing
    diff = generate_file_diff(path, content, workspace_root)

    try:
        resolved.parent.mkdir(parents=True, exist_ok=True)
        resolved.write_text(content, encoding="utf-8")
        return {
            "success": True,
            "path": str(resolved),
            "diff": diff,
            "bytes_written": len(content),
            "message": f"Successfully wrote {len(content)} bytes to {path}.",
        }
    except Exception as e:
        return {
            "success": False,
            "path": path,
            "diff": diff,
            "error": f"Failed to write file: {str(e)}",
        }


def list_directory(
    path: str = ".",
    workspace_root: Optional[Path] = None
) -> Dict[str, Any]:
    """
    List contents of a directory in the workspace.
    """
    is_safe, resolved, err = resolve_safe_path(path, workspace_root)
    if not is_safe or not resolved:
        return {
            "success": False,
            "path": path,
            "entries": [],
            "error": err,
        }

    if not resolved.exists():
        return {
            "success": False,
            "path": path,
            "entries": [],
            "error": f"Directory does not exist: {path}",
        }

    if not resolved.is_dir():
        return {
            "success": False,
            "path": path,
            "entries": [],
            "error": f"Target is not a directory: {path}",
        }

    try:
        entries = []
        for item in sorted(resolved.iterdir(), key=lambda p: (not p.is_dir(), p.name.lower())):
            suffix = "/" if item.is_dir() else ""
            entries.append(f"{item.name}{suffix}")
        return {
            "success": True,
            "path": str(resolved),
            "entries": entries,
            "count": len(entries),
        }
    except Exception as e:
        return {
            "success": False,
            "path": path,
            "entries": [],
            "error": f"Failed to list directory: {str(e)}",
        }
