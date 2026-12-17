import requests
from typing import Optional, Callable, Dict, Any, Tuple, List
from google import genai
from google.genai import errors, types

from sentinel_cli.tools.runner import execute_shell_command
from sentinel_cli.tools.file_ops import (
    read_file,
    write_file,
    list_directory,
    generate_file_diff,
)

SYSTEM_INSTRUCTION = """You are KAAVALAN AI, an enterprise security gateway CLI and agentic coding assistant.
You have access to tools that can inspect files, view directories, and run terminal commands in the local project workspace:
- `execute_shell_command(command: str)`: Run shell commands (strictly requires human approval before execution).
- `read_file(path: str, max_lines: int = 500)`: Inspect file contents in the project workspace.
- `write_file(path: str, content: str)`: Modify or write files in the project workspace (requires human approval before writing).
- `list_directory(path: str = ".")`: View directory contents in the workspace.

Guidelines:
1. When asked to inspect the project, check git status, or check files, actively invoke the appropriate tools.
2. If the user asks to edit or write files, invoke `write_file` with the complete target content.
3. If the user rejects execution of a command or file modification, acknowledge the rejection and provide alternative explanations or steps.
"""


# Tool wrapper definitions for Google Gemini declaration
def tool_execute_shell_command(command: str) -> Dict[str, Any]:
    """Execute a local shell or terminal command in the project workspace. Requires manual human approval before execution."""
    return {"command": command}


def tool_read_file(path: str, max_lines: int = 500) -> Dict[str, Any]:
    """Read the contents of a file within the project workspace up to max_lines."""
    return {"path": path, "max_lines": max_lines}


def tool_write_file(path: str, content: str) -> Dict[str, Any]:
    """Write or overwrite a file within the project workspace. Generates a diff and requires manual human approval before writing."""
    return {"path": path, "content": content}


def tool_list_directory(path: str = ".") -> Dict[str, Any]:
    """List directory contents within the project workspace."""
    return {"path": path}


GEMINI_TOOLS = [
    tool_execute_shell_command,
    tool_read_file,
    tool_write_file,
    tool_list_directory,
]


def generate_llm_response(
    prompt: str,
    api_key: str,
    provider: str = "google",
    model: str = "gemini-2.5-flash",
    approval_callback: Optional[Callable[[str, str, Dict[str, Any]], Tuple[bool, Optional[str]]]] = None,
    status_callback: Optional[Callable[[str], None]] = None,
) -> str:
    """
    Send prompt to selected provider (google, openrouter, openai).
    If google is selected, runs the full agentic tool-calling loop with HITL approval.
    """
    if not api_key:
        raise ValueError(
            f"API key for provider '{provider}' is missing. Configure it using '/key' or '/menu' in KAAVALAN AI."
        )

    provider_clean = provider.lower()
    full_prompt = f"{SYSTEM_INSTRUCTION}\n\n[USER TASK & WORKSPACE CONTEXT]\n{prompt}"

    if provider_clean == "google":
        return _call_google_gemini(
            full_prompt,
            api_key,
            model,
            approval_callback=approval_callback,
            status_callback=status_callback,
        )
    elif provider_clean == "openrouter":
        return _call_openrouter(full_prompt, api_key, model)
    elif provider_clean == "openai":
        return _call_openai(full_prompt, api_key, model)
    else:
        raise ValueError(
            f"Unsupported provider '{provider}'. Supported: google, openrouter, openai"
        )


def _call_google_gemini(
    prompt: str,
    api_key: str,
    model: str,
    approval_callback: Optional[Callable[[str, str, Dict[str, Any]], Tuple[bool, Optional[str]]]] = None,
    status_callback: Optional[Callable[[str], None]] = None,
) -> str:
    """
    Execute Gemini agentic loop with tool calls and Human-In-The-Loop approval.
    """
    try:
        client = genai.Client(api_key=api_key)
        contents: List[types.Content] = [
            types.Content(role="user", parts=[types.Part.from_text(text=prompt)])
        ]

        max_turns = 10
        turn = 0
        final_text = ""

        while turn < max_turns:
            turn += 1
            config = types.GenerateContentConfig(
                tools=GEMINI_TOOLS,
                automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
            )

            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config,
            )

            # If no tool calls requested, we have the final assistant response
            if not response.function_calls:
                return response.text if response.text else ""

            # Append model's response candidate to history
            if response.candidates and response.candidates[0].content:
                contents.append(response.candidates[0].content)

            function_responses: List[types.Part] = []

            for call in response.function_calls:
                fn_name = call.name
                fn_args = dict(call.args) if call.args else {}

                # 1. Execute Shell Command Tool
                if "execute_shell_command" in fn_name:
                    cmd = fn_args.get("command", "")
                    if approval_callback:
                        if status_callback:
                            status_callback(f"Requesting approval to execute: {cmd}")
                        approved, edited_val = approval_callback("command", cmd, {"command": cmd})
                        if not approved:
                            result = {"error": f"User rejected execution of command: {cmd}"}
                        else:
                            target_cmd = edited_val if edited_val else cmd
                            result = execute_shell_command(target_cmd)
                    else:
                        result = execute_shell_command(cmd)

                # 2. Write File Tool
                elif "write_file" in fn_name:
                    path = fn_args.get("path", "")
                    content = fn_args.get("content", "")
                    diff = generate_file_diff(path, content)
                    if approval_callback:
                        if status_callback:
                            status_callback(f"Requesting approval to modify file: {path}")
                        approved, edited_val = approval_callback(
                            "file_write",
                            diff,
                            {"path": path, "content": content, "diff": diff},
                        )
                        if not approved:
                            result = {"error": f"User rejected file modification for: {path}"}
                        else:
                            target_content = edited_val if edited_val is not None else content
                            result = write_file(path, target_content)
                    else:
                        result = write_file(path, content)

                # 3. Read File Tool
                elif "read_file" in fn_name:
                    path = fn_args.get("path", "")
                    max_lines = fn_args.get("max_lines", 500)
                    if status_callback:
                        status_callback(f"Reading file: {path}")
                    result = read_file(path, max_lines=max_lines)

                # 4. List Directory Tool
                elif "list_directory" in fn_name:
                    path = fn_args.get("path", ".")
                    if status_callback:
                        status_callback(f"Inspecting directory: {path}")
                    result = list_directory(path)

                else:
                    result = {"error": f"Unknown tool requested: {fn_name}"}

                function_responses.append(
                    types.Part.from_function_response(name=fn_name, response=result)
                )

            # Send function responses back to Gemini
            contents.append(types.Content(role="user", parts=function_responses))

        return final_text or (response.text if response and response.text else "")

    except errors.ClientError as e:
        if "403" in str(e) or "PERMISSION_DENIED" in str(e):
            raise RuntimeError(
                "Authentication Failed (403): Gemini API key is invalid or revoked. Update using '/key'."
            ) from e
        raise RuntimeError(f"Client Error: {e.message}") from e
    except errors.ServerError as e:
        raise RuntimeError(
            "Server Busy (503): Gemini API is under high demand. Please try again shortly."
        ) from e
    except Exception as e:
        raise RuntimeError(f"Gemini API Error: {str(e)}") from e


def _call_openrouter(prompt: str, api_key: str, model: str) -> str:
    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "HTTP-Referer": "https://github.com/sentinel-cli",
        "X-Title": "KAAVALAN AI Security Gateway",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        if response.status_code == 401:
            raise RuntimeError(
                "Authentication Failed (401): OpenRouter API key is invalid. Update using '/key'."
            )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"OpenRouter Error: {str(e)}") from e


def _call_openai(prompt: str, api_key: str, model: str) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
    }
    try:
        response = requests.post(url, json=payload, headers=headers, timeout=60)
        if response.status_code == 401:
            raise RuntimeError(
                "Authentication Failed (401): OpenAI API key is invalid. Update using '/key'."
            )
        response.raise_for_status()
        data = response.json()
        return data["choices"][0]["message"]["content"]
    except requests.exceptions.RequestException as e:
        raise RuntimeError(f"OpenAI Error: {str(e)}") from e
