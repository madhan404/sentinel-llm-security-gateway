import re
from typing import Tuple, Dict, Any

FILLER_PATTERNS = [
    r'\bplease\b',
    r'\bkindly\b',
    r'\bcould you\b',
    r'\bcan you tell me\b',
    r'\bi want you to\b',
    r'\bhey ai\b',
    r'\bwould you mind\b',
    r'\bcan you please\b',
]

def compress_prompt(prompt: str) -> Tuple[str, Dict[str, Any]]:
    """
    Compress prompt by removing conversational filler phrases.
    Returns compressed prompt and metrics dictionary.
    """
    compressed = prompt
    for filler in FILLER_PATTERNS:
        compressed = re.sub(filler, '', compressed, flags=re.IGNORECASE)

    # Collapse multiple spaces and trim
    compressed = re.sub(r'\s+', ' ', compressed).strip()

    # Estimate token count (~4 characters per token heuristic)
    orig_chars = len(prompt)
    comp_chars = len(compressed)
    saved_chars = max(0, orig_chars - comp_chars)
    
    orig_tokens_est = max(1, orig_chars // 4)
    comp_tokens_est = max(1, comp_chars // 4)
    saved_tokens_est = orig_tokens_est - comp_tokens_est
    
    saved_percent = (saved_chars / orig_chars * 100) if orig_chars > 0 else 0.0

    metrics = {
        "original_chars": orig_chars,
        "compressed_chars": comp_chars,
        "saved_chars": saved_chars,
        "original_tokens_est": orig_tokens_est,
        "compressed_tokens_est": comp_tokens_est,
        "saved_tokens_est": saved_tokens_est,
        "saved_percent": round(saved_percent, 1)
    }

    return compressed, metrics
