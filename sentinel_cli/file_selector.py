import os
import re
from pathlib import Path
from typing import Tuple, List
import questionary

IGNORE_DIRS = {".git", ".venv", "__pycache__", "node_modules", ".gemini", "dist", "build", ".egg-info"}

def list_workspace_files(max_files: int = 100) -> List[str]:
    """List all workspace files in current working directory."""
    files_list = []
    cwd = Path.cwd()
    
    for root, dirs, files in os.walk(cwd):
        # Filter out ignored directories
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.endswith(".egg-info")]
        
        for file in files:
            if file.startswith(".") or file.endswith(".pyc"):
                continue
            full_path = Path(root) / file
            rel_path = full_path.relative_to(cwd)
            files_list.append(str(rel_path))
            if len(files_list) >= max_files:
                break
        if len(files_list) >= max_files:
            break
            
    return sorted(files_list)

def interactive_file_picker() -> str:
    """Present interactive arrow-key file selector modal for @ completion."""
    files = list_workspace_files()
    if not files:
        return ""

    selected = questionary.select(
        "📂 Select file to attach context (Use ▲/▼ Arrow Keys & Enter):",
        choices=files
    ).ask()

    return selected if selected else ""

def inject_file_context(prompt: str) -> Tuple[str, List[str]]:
    """
    Detect @filename mentions in prompt, read target file contents,
    and attach them to the prompt payload.
    """
    matches = re.findall(r'@([a-zA-Z0-9_\-./]+\.[a-zA-Z0-9]+)', prompt)
    if not matches:
        return prompt, []

    attached_files = []
    file_context_blocks = []

    for file_path_str in matches:
        p = Path(file_path_str).expanduser().resolve()
        if p.exists() and p.is_file():
            try:
                with open(p, "r", encoding="utf-8", errors="ignore") as f:
                    content = f.read()
                file_context_blocks.append(f"--- ATTACHED FILE CONTEXT: {file_path_str} ---\n```\n{content}\n```")
                attached_files.append(file_path_str)
            except Exception:
                pass

    if file_context_blocks:
        merged_prompt = f"{prompt}\n\n" + "\n\n".join(file_context_blocks)
        return merged_prompt, attached_files

    return prompt, []
