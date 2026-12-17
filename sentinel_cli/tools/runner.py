import re
import subprocess
from typing import Dict, Any, Tuple
from sentinel_cli.scrubber import scrub_sensitive_data

# Comprehensive security blacklist of destructive and malicious commands
BLOCKED_PATTERNS = [
    # Fork bombs: :(){ :|:& };: or variations
    (r':\(\)\s*\{\s*:\|:&\s*\}\s*;\s*:', "Fork bomb detected"),
    # Recursive deletion of root, home, parent, or whole disk
    (
        r'\brm\s+(?:-[a-zA-Z]*[rf][a-zA-Z]*\s+)+([/~]|\$HOME|\.\.|\*(?!\.))(?:\s|$)',
        "Destructive recursive deletion of critical directories (/ or ~ or ..)",
    ),
    (r'\brm\s+-[a-zA-Z]*r[a-zA-Z]*f[a-zA-Z]*\s+(?:/[^\s]*)?\b', "Potentially destructive rm -rf command"),
    # Direct filesystem formats
    (r'\bmkfs(?:\.[a-z0-9]+)?\b', "Raw filesystem format command (mkfs) detected"),
    # Direct disk wipes and overwrites
    (
        r'\bdd\s+if=/dev/(?:zero|urandom|random)\b',
        "Direct disk overwrite via dd detected",
    ),
    (
        r'>\s*/dev/(?:sd[a-z]|nvme[0-9]|hd[a-z]|disk|mapper)',
        "Direct write to raw block device detected",
    ),
    # Dangerous permission wipes
    (
        r'\bchmod\s+(?:-[a-zA-Z]*R[a-zA-Z]*\s+)?(?:777|000)\s+(?:/|~|\$HOME)(?:\s|$)',
        "Destructive permission change on root or home directory",
    ),
    # System shutdown and halt commands
    (r'\b(?:shutdown|reboot|poweroff|init\s+0|halt)\b', "System shutdown or reboot command detected"),
]


def is_command_safe(command: str) -> Tuple[bool, str]:
    """
    Evaluate command string against safety guardrails.
    Returns (True, '') if command is allowed, or (False, reason) if blocked.
    """
    clean_cmd = command.strip()
    if not clean_cmd:
        return False, "Empty command."

    for pattern, reason in BLOCKED_PATTERNS:
        if re.search(pattern, clean_cmd, re.IGNORECASE):
            return False, reason

    return True, ""


def execute_shell_command(command: str, timeout: int = 30) -> Dict[str, Any]:
    """
    Run a shell command locally in the workspace with safety guardrails
    and automatic output scrubbing for secrets/PII.

    Returns:
        dict: {
            "success": bool,
            "stdout": str,
            "stderr": str,
            "returncode": int,
            "blocked": bool,
            "vault": dict
        }
    """
    # 1. Security Guardrail Check
    is_safe, block_reason = is_command_safe(command)
    if not is_safe:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Command blocked by Kaaavalan Security Guardrails: {block_reason}",
            "returncode": -1,
            "blocked": True,
            "vault": {},
        }

    # 2. Subprocess Execution with Timeout
    try:
        proc = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True,
            timeout=timeout,
        )
        raw_stdout = proc.stdout
        raw_stderr = proc.stderr
        returncode = proc.returncode
    except subprocess.TimeoutExpired:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Execution timed out after {timeout} seconds.",
            "returncode": -1,
            "blocked": False,
            "vault": {},
        }
    except Exception as e:
        return {
            "success": False,
            "stdout": "",
            "stderr": f"Execution failed: {str(e)}",
            "returncode": -1,
            "blocked": False,
            "vault": {},
        }

    # 3. Output Sanitization through Scrubber
    scrubbed_stdout, vault_stdout = scrub_sensitive_data(raw_stdout)
    scrubbed_stderr, vault_stderr = scrub_sensitive_data(raw_stderr)
    combined_vault = {**vault_stdout, **vault_stderr}

    return {
        "success": returncode == 0,
        "stdout": scrubbed_stdout,
        "stderr": scrubbed_stderr,
        "returncode": returncode,
        "blocked": False,
        "vault": combined_vault,
    }
