import os
import json
from pathlib import Path
from typing import Dict, Any, Optional

CONFIG_DIR = Path.home() / ".sentinel"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULT_CONFIG: Dict[str, Any] = {
    "active_provider": "google",
    "active_model": "gemini-2.5-flash",
    "dry_run": False,
    "keys": {
        "google": "",
        "openrouter": "",
        "openai": ""
    },
    "stats": {
        "secrets_redacted": 0,
        "tokens_saved": 0,
        "total_prompts": 0
    }
}

PROVIDERS_MODELS = {
    "Google Gemini": {
        "provider": "google",
        "models": ["gemini-2.5-flash", "gemini-2.0-flash", "gemini-1.5-pro", "gemini-1.5-flash"]
    },
    "OpenRouter": {
        "provider": "openrouter",
        "models": ["openrouter/auto", "deepseek/deepseek-r1", "anthropic/claude-3.5-sonnet", "openai/gpt-4o", "meta-llama/llama-3.3-70b-instruct"]
    },
    "OpenAI": {
        "provider": "openai",
        "models": ["gpt-4o", "gpt-4o-mini", "o3-mini"]
    }
}

def ensure_config_dir():
    """Ensure ~/.sentinel directory exists."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

def load_config() -> Dict[str, Any]:
    """Load configuration from ~/.sentinel/config.json."""
    ensure_config_dir()
    if not CONFIG_FILE.exists():
        save_config(DEFAULT_CONFIG)
        return DEFAULT_CONFIG.copy()
    
    try:
        with open(CONFIG_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
            merged = DEFAULT_CONFIG.copy()
            merged.update(data)
            # Ensure nested keys exist
            if "keys" not in merged:
                merged["keys"] = DEFAULT_CONFIG["keys"].copy()
            if "stats" not in merged:
                merged["stats"] = DEFAULT_CONFIG["stats"].copy()
            return merged
    except Exception:
        return DEFAULT_CONFIG.copy()

def save_config(config_data: Dict[str, Any]) -> None:
    """Save configuration to ~/.sentinel/config.json."""
    ensure_config_dir()
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(config_data, f, indent=2)

def get_provider_key(provider: str) -> str:
    """
    Get API key for provider in priority order:
    1. Environment variable (GEMINI_API_KEY, OPENROUTER_API_KEY, OPENAI_API_KEY)
    2. Config file
    """
    env_map = {
        "google": "GEMINI_API_KEY",
        "openrouter": "OPENROUTER_API_KEY",
        "openai": "OPENAI_API_KEY"
    }
    env_var = env_map.get(provider.lower())
    if env_var and os.getenv(env_var):
        return os.getenv(env_var, "")
    
    cfg = load_config()
    return cfg.get("keys", {}).get(provider.lower(), "")

def set_provider_key(provider: str, key_value: str) -> None:
    """Set API key for a specific provider."""
    cfg = load_config()
    if "keys" not in cfg:
        cfg["keys"] = {}
    cfg["keys"][provider.lower()] = key_value
    save_config(cfg)

def set_active_model(provider: str, model: str) -> None:
    """Set current active provider and model."""
    cfg = load_config()
    cfg["active_provider"] = provider.lower()
    cfg["active_model"] = model
    save_config(cfg)

def toggle_dry_run() -> bool:
    """Toggle dry_run setting and return new state."""
    cfg = load_config()
    new_state = not cfg.get("dry_run", False)
    cfg["dry_run"] = new_state
    save_config(cfg)
    return new_state

def update_stats(secrets_count: int, tokens_saved: int) -> None:
    """Increment cumulative statistics."""
    cfg = load_config()
    stats = cfg.get("stats", {"secrets_redacted": 0, "tokens_saved": 0, "total_prompts": 0})
    stats["secrets_redacted"] = stats.get("secrets_redacted", 0) + secrets_count
    stats["tokens_saved"] = stats.get("tokens_saved", 0) + tokens_saved
    stats["total_prompts"] = stats.get("total_prompts", 0) + 1
    cfg["stats"] = stats
    save_config(cfg)
