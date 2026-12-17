<div align="center">

# 🛡️ காவலன் (Kaavalan) — Sentinel-LLM Security Gateway

**An Enterprise-Grade Local PII/Secret Interceptor, Token Optimizer & Human-In-The-Loop Agentic CLI (`sentinel-cli`)**

[![Python 3.9+](https://img.shields.io/badge/python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Textual TUI](https://img.shields.io/badge/Textual-TUI-00A8E8?style=for-the-badge)](https://textual.textualize.io/)
[![Multi-LLM](https://img.shields.io/badge/Multi--LLM-Gemini%20%7C%20OpenRouter%20%7C%20OpenAI-8E75B2?style=for-the-badge)](https://ai.google.dev/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

</div>

> **Protect your proprietary codebase, API keys, server IPs, bank accounts, and database credentials from leaking to cloud AI providers — while running a full OpenCode-style agentic TUI in your terminal.**

---

## 💡 What is காவலன் (Kaavalan) / Sentinel-LLM Security Gateway?

When developers paste logs, database URIs, config files, or debugging prompts into Cloud LLMs (Gemini, ChatGPT, Claude, OpenRouter models), sensitive secrets—such as API keys, server IP addresses, financial account numbers, and passwords—are often transmitted in plaintext to external servers.

**காவலன் (Kaavalan) / `sentinel-cli`** runs locally on your machine as a **Zero-Leak Security Gateway + Agentic Coding Terminal UI**:

1. **Pre-Flight Secret & PII Scrubber (`sentinel_cli/scrubber.py`)**: Intercepts secrets *before* they are rendered to the chat log or transmitted over the network, mapping them into a strictly local vault (`[API_KEY_1]`, `[DB_URI_1]`, `[IP_ADDRESS_1]`, `[BANK_ACCOUNT_1]`, `[HIGH_ENTROPY_SECRET_1]`).
2. **Token Optimization (`sentinel_cli/optimizer.py`)**: Strips conversational filler to reduce token consumption and cloud API costs.
3. **Human-In-The-Loop (HITL) Agentic Engine (`sentinel_cli/tools/`, `sentinel_cli/llm.py`)**: Enables Gemini tool calling (`execute_shell_command`, `read_file`, `write_file`, `list_directory`) guarded by destructive-command blacklists, workspace path-traversal locks, Git-style unified diff previews, and an interactive TUI **Approval Modal (`[ALLOW]` / `[EDIT]` / `[REJECT]`)**.
4. **Local Vault Re-Hydration**: Restores original secrets locally into the AI's final output so your workflow stays seamless without cloud providers ever seeing raw credentials.

---

## 🏗️ Security & Agentic Pipeline

```text
[ Developer Prompt / @file Context ]
               │
               ▼
 🛡️  Local Interceptor (Regex + Shannon Entropy + Context Disambiguation + Presidio Fallback)
               │ ──► [ Local Vault stores raw secrets; NEVER leaves machine ]
               ▼
 ⚡  Prompt Optimizer (Filler Removal & Token Savings Metrics)
               │
               ▼
 🤖  Multi-LLM Gateway (Google Gemini w/ Tool Calling · OpenRouter · OpenAI)
               │
       ┌───────┴──────────────────────────────────┐
       │ Agent requests shell command / file edit │
       ▼                                          │
 ⚠️  HITL Approval Modal ([y] Allow · [e] Edit · [n] Reject)
       │ ──► Guardrails block destructive cmds & path traversal;
       │     stdout/stderr scrubbed before returning to LLM
       ▼
 🛡️  Local Vault Re-hydration Engine
               │ ──► [ Restores placeholders cleanly on local terminal ]
               ▼
[ Final Verified Output in Textual TUI ]
```

---

## ✨ Key Features

- 🖥️ **Modern Split-Pane Textual TUI (`sentinel_cli/tui.py`)**:
  - **70% Chat Workspace**: Scrollable conversation view, `@file` context attachment, Markdown rendering, and non-blocking async LLM workers.
  - **30% Live Security Shield Sidebar**: Real-time counters for `Total Shielded`, `Database URIs`, `API & Auth Keys`, `IP Addresses`, `Financial / Bank Accounts`, `Passwords`, `PII`, `Token Efficiency`, and a live `Local Redaction Vault` table.
  - **Keyboard Shortcuts**: `Ctrl+P` (Command Palette), `Ctrl+M` (Switch Model), `Ctrl+K` (API Key Setup), `Ctrl+D` (Toggle Dry-Run), `Ctrl+L` (Clear Screen & Memory), `Ctrl+C` (Quit).
- 🔐 **Hardened Multi-Layer Secret Detection**:
  - **API & Auth Keys**: Modern Google Gemini Studio keys (`AQ.`), legacy GCP keys (`AIza`), OpenRouter (`sk-or-v1-`), Anthropic (`sk-ant-`), OpenAI (`sk-`), Hugging Face (`hf_`), GitHub PATs (`ghp_`, `github_pat_`), AWS (`AKIA...`), JWTs, and PEM Private Keys.
  - **Shannon Entropy Heuristics**: Scans tokens > 20 chars (`entropy > 4.2`) to catch unlabeled cryptographic secrets while filtering URLs, file paths, and dictionary words.
  - **IPv4 & IPv6 Recognizers**: Redacts internal and public server IPs (`[IP_ADDRESS_X]`).
  - **Context-Aware Numeric Disambiguation**: Inspects surrounding context keywords to distinguish `[BANK_ACCOUNT_X]` (`account`, `acc`, `bank`, `savings`, `transfer`) from `[PHONE_NUMBER_X]` (`call`, `phone`, `mobile`, `whatsapp`, `tel`).
  - **Presidio Analyzer Support**: Integrates `presidio-analyzer` with a non-blocking fallback to lightweight local recognizers when spaCy weights are not pre-downloaded.
- 🛠️ **Agentic Tool Calling with Strict Guardrails**:
  - **Command Runner (`sentinel_cli/tools/runner.py`)**: Runs workspace commands with a 30s timeout, blocks destructive patterns (`rm -rf /`, `rm -rf ~`, `mkfs`, fork bombs `:(){ :|:& };:`, `dd if=/dev/zero`, raw block writes, `shutdown`), and scrubs all `stdout`/`stderr` before returning to the LLM.
  - **Safe File Operations (`sentinel_cli/tools/file_ops.py`)**: `read_file`, `write_file`, and `list_directory` enforce workspace boundaries (blocking `/etc/passwd`, `~/.ssh/`, `../` escapes) and generate Git-style unified diffs prior to writes.
  - **HITL Approval Modal (`ToolApprovalModal`)**: Pauses execution for explicit `y` (Allow), `e` (Edit inline), or `n`/`Esc` (Reject) decisions.
- 🌐 **Multi-Provider Support & Persistent Config**:
  - Supports **Google Gemini**, **OpenRouter**, and **OpenAI**, configured interactively in-app or via `~/.sentinel/config.json` (plus `GEMINI_API_KEY`, `OPENROUTER_API_KEY`, `OPENAI_API_KEY` env vars).

---

## 📁 Project Structure

```text
sentinel-llm-security-gateway/
├── pyproject.toml                 # Package metadata & CLI entrypoints (sentinel, kaavalan)
├── readme.md                      # Project documentation
├── LICENSE                        # MIT License
├── sentinel_cli/
│   ├── __init__.py
│   ├── cli.py                     # CLI argument routing, single-shot & legacy Rich UI fallback
│   ├── tui.py                     # Textual split-pane TUI, live vault sidebar & HITL modals
│   ├── scrubber.py                # Regex, Shannon entropy, IP/Bank/Phone context & Presidio engine
│   ├── optimizer.py               # Filler-phrase prompt compressor & token savings estimator
│   ├── llm.py                     # Gemini tool-calling agent loop, OpenRouter & OpenAI clients
│   ├── config.py                  # Persistent provider, model & stats config (~/.sentinel/config.json)
│   ├── memory.py                  # Multi-turn session conversation memory
│   ├── file_selector.py           # @file workspace file picker & context injector
│   ├── file_editor.py             # Agentic code-block file edit handler
│   ├── mcp_manager.py             # MCP server preset & custom registry (~/.sentinel/mcp_servers.json)
│   └── tools/
│       ├── __init__.py
│       ├── runner.py              # Sandboxed shell runner with destructive cmd guardrails & output scrubbing
│       └── file_ops.py            # Workspace-locked read/write/list & unified diff generator
└── tests/
    ├── test_scrubber.py           # Unit & TUI integration tests for PII, IP, bank/phone & entropy
    └── test_tools.py              # Unit & modal tests for guardrails, path traversal & HITL approval
```

---

## 🚀 Installation & Usage

### 1. Local Editable Install

```bash
pip install -e .
```

### 2. Launch Interactive TUI

Run either command from your terminal:

```bash
sentinel
# or
kaavalan
# or explicitly
sentinel tui
```

### 3. Single-Shot & Dry-Run CLI Modes

```bash
# Inspect redacted payload & token savings locally without sending to any cloud API
sentinel "Review postgres://admin:secret456@127.0.0.1:5432/users on 192.168.1.50" --dry-run

# Launch previous Rich fallback CLI
sentinel --legacy
```

---

## 🧪 Running Tests

Run the full automated unit and Textual integration test suite:

```bash
python -m unittest discover tests
```

---

### A Thought from Thirukkural 📜

```text
அறத்தான் வருவதே இன்பம் மற்றெல்லாம்
புறத்த புகழும் இல.
```

> *True joy comes only from actions rooted in integrity; all else is mere outward show without lasting honor.* — **Thirukkural 39**

---

## 📜 License

Distributed under the MIT License. See [`LICENSE`](LICENSE) for details.

Developed by **Madhanraj S**
