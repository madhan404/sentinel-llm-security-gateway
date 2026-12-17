import json
from pathlib import Path
from typing import Dict, Any, List

MCP_FILE = Path.home() / ".sentinel" / "mcp_servers.json"

# Pre-configured Free & Open-Source MCP Servers
PRESET_MCP_SERVERS = [
    {
        "name": "StitchMCP",
        "description": "UI Mockup Generator & Design Systems (Built-in)",
        "status": "Active",
        "type": "Lazy",
        "url": "local://stitch_mcp"
    },
    {
        "name": "Web Reader & Search",
        "description": "Public URL & Web Search Context Fetcher",
        "status": "Active",
        "type": "Eager",
        "url": "https://mcp.dev/web_reader"
    },
    {
        "name": "GitHub Repository Tools",
        "description": "GitHub Repo, Commit & PR Context Inspector",
        "status": "Available",
        "type": "Eager",
        "url": "https://mcp.dev/github_tools"
    },
    {
        "name": "PostgreSQL Schema Inspector",
        "description": "Local Database Table & Schema Explorer",
        "status": "Available",
        "type": "Eager",
        "url": "localhost:5432"
    },
    {
        "name": "Workspace File Search",
        "description": "Advanced Workspace File Finder",
        "status": "Active",
        "type": "Eager",
        "url": "local://workspace"
    }
]

def load_mcp_config() -> Dict[str, Any]:
    """Load MCP server configuration."""
    if not MCP_FILE.exists():
        save_mcp_config({"servers": PRESET_MCP_SERVERS})
        return {"servers": PRESET_MCP_SERVERS.copy()}
    try:
        with open(MCP_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            if "servers" not in data or not data["servers"]:
                data["servers"] = PRESET_MCP_SERVERS.copy()
            return data
    except Exception:
        return {"servers": PRESET_MCP_SERVERS.copy()}

def save_mcp_config(data: Dict[str, Any]) -> None:
    """Save MCP server configuration."""
    MCP_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(MCP_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

def toggle_mcp_server(server_name: str) -> bool:
    """Toggle active status of an MCP server."""
    cfg = load_mcp_config()
    new_status = False
    for s in cfg["servers"]:
        if s["name"] == server_name:
            s["status"] = "Active" if s["status"] != "Active" else "Available"
            new_status = (s["status"] == "Active")
            break
    save_mcp_config(cfg)
    return new_status

def add_custom_mcp_server(name: str, url: str) -> None:
    """Add a custom MCP server connection."""
    cfg = load_mcp_config()
    cfg["servers"].append({
        "name": name,
        "description": "Custom User MCP Connection",
        "status": "Active",
        "type": "Eager",
        "url": url
    })
    save_mcp_config(cfg)
