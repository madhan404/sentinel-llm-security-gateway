import re
import math
from collections import Counter
from typing import Tuple, Dict, Optional

# Standard Structural Secret & PII Patterns
# Listed in order of specificity to avoid sub-pattern collisions
STRUCTURAL_PATTERNS = {
    # Modern Google Gemini Studio Keys & Legacy GCP AIza Keys
    "[API_KEY]": r'\b(?:AQ\.[a-zA-Z0-9_\-]{40,}|AIza[0-9A-Za-z\-_]{35})\b',
    # OpenRouter API Keys
    "[OPENROUTER_KEY]": r'\bsk-or-v1-[a-zA-Z0-9]{64}\b',
    # Anthropic Keys
    "[ANTHROPIC_KEY]": r'\bsk-ant-[a-zA-Z0-9_\-]{20,}\b',
    # OpenAI & Standard LLM Keys
    "[OPENAI_KEY]": r'\bsk-[a-zA-Z0-9_\-]{20,}\b',
    # Hugging Face Tokens
    "[HUGGINGFACE_KEY]": r'\bhf_[a-zA-Z0-9]{20,}\b',
    # GitHub Personal Access Tokens (Legacy & Fine-grained)
    "[GITHUB_TOKEN]": r'\b(?:ghp_[a-zA-Z0-9]{30,}|github_pat_[a-zA-Z0-9_]{22,})\b',
    # AWS Access Key IDs
    "[AWS_ACCESS_KEY]": r'\bAKIA[0-9A-Z]{16}\b',
    # Database Connection URIs (must precede standalone IP addresses to prevent partial redaction)
    "[DB_URI]": r'\b[a-zA-Z0-9\+\.-]+://[a-zA-Z0-9_%+-]+:[^@\s]+@[a-zA-Z0-9.-]+:[0-9]+/[a-zA-Z0-9_.-]+\b',
    # IPv4 and IPv6 Addresses
    "[IP_ADDRESS]": (
        r'\b(?:(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\.){3}(?:25[0-5]|2[0-4][0-9]|[01]?[0-9][0-9]?)\b|'
        r'\b(?:[0-9a-fA-F]{1,4}:){7}[0-9a-fA-F]{1,4}\b|'
        r'\b(?:[0-9a-fA-F]{1,4}:){1,7}:[0-9a-fA-F]{1,4}\b|'
        r'\b::(?:[0-9a-fA-F]{1,4}:){0,6}[0-9a-fA-F]{1,4}\b'
    ),
    # Generic Private Keys (RSA, OpenSSH, EC, PGP, etc.)
    "[PRIVATE_KEY]": r'-----BEGIN [A-Z ]+ PRIVATE KEY-----[\s\S]*?-----END [A-Z ]+ PRIVATE KEY-----|-----BEGIN [A-Z ]+ PRIVATE KEY-----',
    # Bearer Tokens & JSON Web Tokens (JWT)
    "[JWT_TOKEN]": r'\bey[A-Za-z0-9-_=]+\.[A-Za-z0-9-_=]+\.?[A-Za-z0-9-_.+/=]*',
    # Indian Permanent Account Number (PAN Card)
    "[PAN_CARD]": r'\b[A-Z]{5}[0-9]{4}[A-Z]{1}\b',
    # Credit, Debit & ATM Cards
    "[ATM_CARD]": r'\b(?:\d[ -]*?){13,16}\b',
    # Generic Prefixed API Keys
    "[GENERIC_API_KEY]": r'\b(?:key-|token-)[a-zA-Z0-9_\-]{16,}\b',
    # Email Addresses
    "[EMAIL]": r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b',
}

# Context Keywords for Disambiguating Numeric Entities
BANK_KEYWORDS_REGEX = (
    r'\b(?:account|acc|ac no|ac\. no|a/c|bank|transfer|savings|checking|iban|routing|deposit|wire)\b'
)

PHONE_KEYWORDS_REGEX = (
    r'\b(?:call|phone|mobile|reach me at|reach out at|whatsapp|tel|cell|contact|sms|ring|dial)\b'
)

# Number sequence pattern: captures 7 to 18 digit sequences, optional +, (), or dashes
CANDIDATE_NUMBER_PATTERN = (
    r'(?:\+\d{1,4}[\s-]?)?(?:\(?\d{2,5}\)?[\s-]?)?\b\d{3,4}[\s-]?\d{3,4}\b|\b\d{8,18}\b'
)

# Natural Language Password & Secret Patterns
NATURAL_PASSWORD_PATTERNS = [
    # Match: "madh'.hjy is myaws db pass", "secret123 is my database password"
    r'(?i)(\S+)\s+(?:is|as|=|:)\s+(?:[a-z0-9_-]+\s+){1,3}(?:pass(?:word)?|pwd|secret)\b',
    # Match: "password: xyz", "pwd = secret", "db pass is admin123", "db_pass = rootPass123"
    r'(?i)\b(?:[a-z0-9_-]+\s+)?(?:pass(?:word)?|pwd|secret|db_pass|db_password)\s*(?:is|=|:)\s*[\'"]?([^\s,;]+)[\'"]?',
]

# Common non-secret extensions and protocols to avoid false entropy positives
URL_AND_PATH_INDICATORS = (
    "http://", "https://", "www.", ".com", ".org", ".net", ".io",
    ".json", ".html", ".css", ".js", ".py", ".md", ".txt", ".png", ".jpg"
)

# Optional Presidio Engine Cache
_presidio_analyzer = None
_presidio_checked = False


def get_presidio_analyzer():
    """
    Safely initialize and retrieve Presidio AnalyzerEngine if presidio-analyzer and model weights are installed.
    Gracefully falls back to None if model weights (e.g., en_core_web_sm) are not pre-downloaded,
    preventing blocking network downloads.
    """
    global _presidio_analyzer, _presidio_checked
    if _presidio_checked:
        return _presidio_analyzer

    _presidio_checked = True
    try:
        import spacy
        # Check if pre-downloaded spacy pipeline model is available
        if not (spacy.util.is_package("en_core_web_sm") or spacy.util.is_package("en_core_web_lg")):
            return None
        from presidio_analyzer import AnalyzerEngine
        _presidio_analyzer = AnalyzerEngine()
        return _presidio_analyzer
    except Exception:
        return None


def calculate_shannon_entropy(token: str) -> float:
    """
    Calculate the Shannon entropy of a string.
    Higher values (> 4.2) indicate random, high-information cryptographic keys/secrets.
    """
    if not token:
        return 0.0
    counts = Counter(token)
    length = len(token)
    return -sum((count / length) * math.log2(count / length) for count in counts.values())


def scrub_sensitive_data(prompt: str) -> Tuple[str, Dict[str, str]]:
    """
    Scrub sensitive credentials, PII, server IPs, bank accounts, phone numbers,
    modern Gemini/OpenRouter/OpenAI keys, natural language passwords, and high-entropy strings.
    Returns clean prompt and local vault mapping placeholders to original secrets.
    """
    vault: Dict[str, str] = {}
    clean_text = prompt

    # 1. Structural Pattern Scrubbing (API Keys, DB URIs, IPs, Emails, Private Keys, JWTs, etc.)
    for placeholder_base, pattern in STRUCTURAL_PATTERNS.items():
        matches = re.findall(pattern, clean_text)
        unique_matches = list(dict.fromkeys(matches))

        for idx, match in enumerate(unique_matches):
            tag_name = placeholder_base[:-1]  # Remove trailing ']'
            unique_tag = f"{tag_name}_{idx + 1}]"
            vault[unique_tag] = match
            clean_text = clean_text.replace(match, unique_tag)

    # 2. Context-Aware Number Classification (Bank Accounts vs Phone Numbers)
    bank_idx = 1
    phone_idx = 1
    seen_numbers = set()

    for m in re.finditer(CANDIDATE_NUMBER_PATTERN, prompt):
        num_str = m.group(0).strip()
        if not num_str or num_str in seen_numbers or num_str in vault.values():
            continue
        # Verify number still exists in clean_text and not already redacted into a placeholder
        current_start = clean_text.find(num_str)
        if current_start == -1:
            continue

        seen_numbers.add(num_str)

        # Inspect preceding context (up to 60 characters)
        raw_window = clean_text[max(0, current_start - 60):current_start].lower()
        # Strip existing tags so tag names like [BANK_ACCOUNT_1] do not bias classification
        window = re.sub(r'\[[a-z0-9_]+\]', '', raw_window)

        last_bank = -1
        for bm in re.finditer(BANK_KEYWORDS_REGEX, window, re.IGNORECASE):
            if bm.start() > last_bank:
                last_bank = bm.start()

        last_phone = -1
        for pm in re.finditer(PHONE_KEYWORDS_REGEX, window, re.IGNORECASE):
            if pm.start() > last_phone:
                last_phone = pm.start()

        if last_bank > -1 and (last_phone == -1 or last_bank > last_phone):
            unique_tag = f"[BANK_ACCOUNT_{bank_idx}]"
            bank_idx += 1
        elif last_phone > -1 and (last_bank == -1 or last_phone > last_bank):
            unique_tag = f"[PHONE_NUMBER_{phone_idx}]"
            phone_idx += 1
        else:
            unique_tag = f"[PHONE_NUMBER_{phone_idx}]"
            phone_idx += 1

        vault[unique_tag] = num_str
        clean_text = clean_text.replace(num_str, unique_tag)

    # 3. Natural Language Password Scrubbing
    password_idx = 1
    for pat in NATURAL_PASSWORD_PATTERNS:
        for match in re.finditer(pat, clean_text):
            secret_val = match.group(1).strip()
            # Ignore common non-secret words
            if secret_val.lower() in [
                "what", "how", "this", "my", "that", "which", "where", "the", "change", "is"
            ]:
                continue
            if len(secret_val) >= 3 and secret_val not in vault.values():
                unique_tag = f"[PASSWORD_{password_idx}]"
                vault[unique_tag] = secret_val
                clean_text = clean_text.replace(secret_val, unique_tag)
                password_idx += 1

    # 4. Shannon Entropy Heuristics for Unlabeled High-Entropy Secrets
    # Scan all alphanumeric / symbol words longer than 20 characters
    entropy_idx = 1
    candidate_tokens = re.findall(r'\b[A-Za-z0-9_\-\.]{21,}\b', clean_text)
    unique_candidates = list(dict.fromkeys(candidate_tokens))

    for token in unique_candidates:
        token = token.strip(".")
        if len(token) <= 20:
            continue
        # Ignore already masked vault tags
        if token.startswith("[") and token.endswith("]"):
            continue
        if token in vault.values() or token in vault:
            continue
        # Ignore common URLs and file paths
        token_lower = token.lower()
        if any(indicator in token_lower for indicator in URL_AND_PATH_INDICATORS):
            continue
        if "/" in token or "\\" in token:
            continue

        entropy = calculate_shannon_entropy(token)
        if entropy > 4.2:
            unique_tag = f"[HIGH_ENTROPY_SECRET_{entropy_idx}]"
            vault[unique_tag] = token
            clean_text = clean_text.replace(token, unique_tag)
            entropy_idx += 1

    return clean_text, vault


def reverse_scrub(response_text: str, vault: Dict[str, str]) -> str:
    """
    Re-substitute placeholders in the LLM response text with original local secrets.
    """
    final_text = response_text
    for tag, secret in vault.items():
        final_text = final_text.replace(tag, secret)
    return final_text


# Backward compatibility alias
rehydrate_response = reverse_scrub
