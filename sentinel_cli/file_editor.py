import re
from pathlib import Path
from typing import Tuple, List

def apply_agentic_file_edits(llm_response: str) -> Tuple[str, List[str]]:
    """
    Detect file modification blocks in LLM response:
      ```file_edit:filepath
      content
      ```
    or
      ```file_write:filepath
      content
      ```
    Applies edits to local disk and returns (cleaned_response, list_of_modified_files).
    """
    modified_files = []
    
    # Pattern for code blocks with target file specified
    pattern = r'```(?:file_edit|file_write|write|edit):([^\n]+)\n([\s\S]*?)```'
    
    matches = re.findall(pattern, llm_response)
    for target_path_str, new_content in matches:
        target_path_str = target_path_str.strip()
        p = Path(target_path_str).expanduser().resolve()
        try:
            p.parent.mkdir(parents=True, exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(new_content)
            modified_files.append(target_path_str)
        except Exception:
            pass

    return llm_response, modified_files
