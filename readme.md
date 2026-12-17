<div align="center">

# 🛡️ காவலன் (Kaavalan) — Sentinel-LLM Security Gateway

**An Enterprise-Grade Local PII/Secret Interceptor, Token Optimizer & Human-In-The-Loop Agentic Coding CLI (`sentinel-cli`)**

[![Python Version](https://img.shields.io/badge/python-3.9%2B-blue?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Textual TUI](https://img.shields.io/badge/Textual-TUI-00A8E8?style=for-the-badge)](https://textual.textualize.io/)
[![Multi-LLM](https://img.shields.io/badge/Multi--LLM-Gemini%20%7C%20OpenRouter%20%7C%20OpenAI-8E75B2?style=for-the-badge)](https://ai.google.dev/)
[![Presidio](https://img.shields.io/badge/Presidio-Contextual%20PII-orange?style=for-the-badge)](https://microsoft.github.io/presidio/)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

</div>

---

## 📌 Overview

**காவலன் (Kaavalan) — Sentinel-LLM Security Gateway** (`sentinel-cli` v0.3.0) is an enterprise-grade local security firewall, prompt optimizer, and OpenCode-style agentic Terminal UI designed to inspect, sanitize, and redact sensitive data—such as API keys, database connection URIs, server IP addresses, bank account numbers, passwords, and PII—before prompts ever reach Cloud Large Language Models (LLMs).

Built with a responsive split-pane **Textual TUI**, multi-provider support (**Google Gemini**, **OpenRouter**, **OpenAI**), multi-layer secret detection (**Structural Regex + Shannon Entropy + Context-Aware Disambiguation + Presidio Fallback**), and a **Human-In-The-Loop (HITL) Agentic Tool Engine**, Kaavalan lets developers safely inspect codebases, run terminal commands, and edit files with AI while keeping raw credentials strictly on their local machine.

---

## ✨ Key Features

* 🔒 **Pre-Flight Secret & PII Masking:** Intercepts sensitive tokens *before* they render in chat logs or cross the network—protecting modern Gemini (`AQ.`), GCP (`AIza`), OpenRouter, Anthropic, OpenAI, Hugging Face, GitHub PATs, AWS keys, JWTs, PEM private keys, DB URIs, PAN/ATM cards, emails, and phone numbers.
* 🌐 **Server IPv4 & IPv6 Protection:** Automatically detects and redacts internal and public server IP addresses (`[IP_ADDRESS_X]`) while preventing partial double-redaction inside DB connection strings.
* 🏦 **Context-Aware Numeric Disambiguation:** Inspects preceding semantic context keywords to accurately separate financial accounts (`[BANK_ACCOUNT_X]`) from phone numbers (`[PHONE_NUMBER_X]`), avoiding naive 10-digit regex misclassifications.
* 🧠 **Shannon Entropy Secret Scanner:** Calculates Shannon entropy (`> 4.2`) across alphanumeric tokens longer than 20 characters to catch unlabeled cryptographic keys while filtering out URLs, file paths, and ordinary English words.
* 🛡️ **Presidio Analyzer Integration (Non-Blocking Fallback):** Integrates `presidio-analyzer` with a graceful fallback to internal context-aware recognizers when spaCy pipeline weights are not pre-downloaded.
* 🔄 **Bidirectional Local Vault Re-hydration:** Stores redacted secrets in a strictly local in-memory vault and restores original values (`reverse_scrub`) back into the terminal response after cloud inference completes.
* ⚡ **Token Optimization & Savings Metrics:** Strips conversational filler (`"kindly"`, `"could you"`, `"please"`) to compress prompts and displays real-time token reduction percentages and estimated cost savings.
* 🖥️ **OpenCode-Style Split-Pane Textual TUI:**
  * **Left Workspace (70%):** Scrollable Markdown chat history, `@filename` workspace attachment, non-blocking background LLM workers, and fixed bottom command input.
  * **Right Sidebar (30%):** Live Security Shield stats (`Total Shielded`, `Database URIs`, `API & Auth Keys`, `IP Addresses`, `Financial / Bank Accounts`, `Passwords`, `PII`), `Token Efficiency`, and a live `Local Redaction Vault` table.
* 🤖 **HITL Agentic Tool Execution Engine:** Enables Gemini tool calling (`execute_shell_command`, `read_file`, `write_file`, `list_directory`) guarded by destructive-command blacklists, workspace path-traversal locks, unified Git diffs, and a dedicated **Approval Modal (`[ALLOW]` / `[EDIT]` / `[REJECT]`)**.
* 🔌 **Multi-Provider & MCP Registry:** Switch providers/models (`Ctrl+M`), configure API keys (`Ctrl+K`), inspect payloads offline with Dry-Run (`Ctrl+D`), and manage MCP server connections (`~/.sentinel/mcp_servers.json`).

---

## 🏗️ Architecture

```text
┌────────────────────────────────────────────────────────────────────┐
│                    Developer Input / @file Context                 │
└─────────────────────────────────┬──────────────────────────────────┘
                                  │ Raw Prompt & Attached Workspace Files
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│             🛡️ Kaavalan Pre-Flight Interceptor (Local)             │
│                                                                    │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ 1. Structural Regex (Keys, DB URIs, IPs, JWTs, Private Keys) │  │
│  └──────────────────────────────┬───────────────────────────────┘  │
│                                 ▼                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ 2. Context-Aware Number Disambiguation (Bank Acc vs Phone)   │  │
│  └──────────────────────────────┬───────────────────────────────┘  │
│                                 ▼                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ 3. Natural Language Passwords + Shannon Entropy (> 4.2)      │  │
│  └──────────────────────────────┬───────────────────────────────┘  │
│                                 ▼                                  │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │ 4. Local Vault Map + Prompt Optimizer (Filler Compression)   │  │
│  └──────────────────────────────┬───────────────────────────────┘  │
└─────────────────────────────────┼──────────────────────────────────┘
                                  │ Sanitized Payload ([API_KEY_1], [IP_ADDRESS_1])
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│     🤖 Cloud LLM Engine (Gemini Tool Loop / OpenRouter / OpenAI)   │
└─────────────────────────────────┬──────────────────────────────────┘
                                  │
         ┌────────────────────────┴────────────────────────┐
         │ (If Gemini requests shell cmd or file write)     │
         ▼                                                 │
┌────────────────────────────────────────────────────┐     │
│ ⚠️ HITL ToolApprovalModal ([y] Allow / [e] Edit /   │     │
│                           [n] Reject)              │     │
│  • Runner Guardrails block rm -rf /, mkfs, dd, etc │     │
│  • FileOps enforces workspace boundary & Git diffs │     │
│  • Terminal stdout/stderr scrubbed before LLM sync │     │
└────────────────────────┬───────────────────────────┘     │
                         │                                 │
                         ▼                                 ▼
┌────────────────────────────────────────────────────────────────────┐
│                 🛡️ Local Vault Re-hydration Engine                 │
│             Restores [TAG_N] placeholders locally only             │
└─────────────────────────────────┬──────────────────────────────────┘
                                  │
                                  ▼
┌────────────────────────────────────────────────────────────────────┐
│          🖥️ Final Rendered Output in Textual Split-Pane TUI        │
└────────────────────────────────────────────────────────────────────┘
```

---

## 🛠️ Tech Stack

| Component         | Technology                                                |
| ----------------- | --------------------------------------------------------- |
| Language          | Python 3.9+                                               |
| Terminal UI       | [Textual](https://textual.textualize.io/) (`>= 0.50.0`)   |
| CLI & Formatting  | Rich, Questionary, `argparse`                             |
| LLM Providers     | Google Gemini (`google-genai`), OpenRouter, OpenAI        |
| PII & NLP Engine  | Regex, Shannon Entropy, Context Rules, `presidio-analyzer`|
| Agentic Guardrails| `subprocess` (30s timeout), `difflib` unified diffs, `pathlib` |
| Persistence       | Local JSON config (`~/.sentinel/config.json`, `mcp_servers.json`) |
| Testing           | `unittest` + Textual Pilot Async Integration Harness      |
| Packaging         | `pyproject.toml` (`setuptools`)                           |

---

## ⚡ Quick Start

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/madhan404/sentinel-llm-security-gateway.git
cd sentinel-llm-security-gateway
```

### 2️⃣ Create & Activate a Virtual Environment

```bash
python3 -m venv .venv
```

#### Linux / macOS

```bash
source .venv/bin/activate
```

#### Windows PowerShell

```powershell
.venv\Scripts\Activate.ps1
```

### 3️⃣ Install in Editable Mode

```bash
pip install -e .
```

*(This installs both `sentinel` and `kaavalan` CLI entrypoints into your virtual environment.)*

---

## 🔑 Environment & API Key Configuration

Kaavalan supports **Google Gemini**, **OpenRouter**, and **OpenAI**. You can configure keys in three ways:

### Option 1: Interactive In-App Setup (Recommended)

Launch `sentinel` (or `kaavalan`), press **`Ctrl+K`** (or type `/key`), pick your provider, and paste your API key. It is stored locally in `~/.sentinel/config.json`.

### Option 2: `.env` File

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
OPENROUTER_API_KEY=your_openrouter_key_optional
OPENAI_API_KEY=your_openai_key_optional
```

> **Important:** Never commit real API keys to Git. `.env` is already excluded in `.gitignore`.

### Option 3: Export Environment Variables

#### Linux / macOS

```bash
export GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

#### Windows PowerShell

```powershell
$env:GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

---

## 🚀 Usage & Shortcuts

### 1. Launch the Modern Textual TUI

```bash
sentinel
# or
kaavalan
# or explicitly
sentinel tui
```

| Shortcut / Command | Action                                                   |
| ------------------ | -------------------------------------------------------- |
| `Ctrl+P` / `/menu` | Open Command Palette Modal                               |
| `Ctrl+M` / `/model`| Switch AI Provider & Model (Gemini / OpenRouter / OpenAI)|
| `Ctrl+K` / `/key`  | Configure Provider API Key                               |
| `Ctrl+D` / `/dryrun`| Toggle Dry-Run Mode (inspect sanitized payload locally) |
| `Ctrl+L` / `/clear`| Clear Chat History & Session Context                     |
| `@filename`        | Attach workspace file context directly into prompt       |
| `y` / `e` / `n`    | Allow, Edit inline, or Reject inside HITL Tool Modal     |
| `Ctrl+C` / `/exit` | Quit KAAVALAN AI                                         |

### 2. Single-Shot & Dry-Run CLI Modes

```bash
# Test redaction and token optimization locally with zero network transmission
sentinel "Hey AI, kindly review postgres://admin:secret456@127.0.0.1:5432/users on 192.168.1.50" --dry-run

# Override model for a single prompt
sentinel "Explain sentinel_cli/scrubber.py" --model gemini-2.5-flash

# Launch previous Rich fallback CLI
sentinel --legacy
```

---

## 🧪 Example Sanitization Flow

Suppose a developer enters:

```text
My server is 192.168.1.50, bank account is 9876543210, call 9876543211, DB postgres://admin:secret456@127.0.0.1:5432/users
```

1. **Before chat rendering or network call**, `scrub_sensitive_data()` detects and masks all sensitive entities:
   * `postgres://admin:secret456@127.0.0.1:5432/users` $\rightarrow$ `[DB_URI_1]`
   * `192.168.1.50` $\rightarrow$ `[IP_ADDRESS_1]`
   * `9876543210` (preceded by `"bank account"`) $\rightarrow$ `[BANK_ACCOUNT_1]`
   * `9876543211` (preceded by `"call"`) $\rightarrow$ `[PHONE_NUMBER_1]`
2. **Cloud LLM receives only the sanitized payload:**

```text
My server is [IP_ADDRESS_1], bank account is [BANK_ACCOUNT_1], call [PHONE_NUMBER_1], DB [DB_URI_1]
```

3. **Local Sidebar Vault updates immediately** with entity tags (`IP`, `BANK_ACC`, `PHONE`, `DB_URI`) and `🔒 Vaulted` status.
4. **Local Re-hydration (`reverse_scrub`)** restores original values back into the AI response on your screen.

---

## 🔐 Multi-Layer Sanitization Strategy

| Layer | Mechanism | Examples Caught | Vault Tag |
| ----- | --------- | --------------- | --------- |
| **1. Structural Regex** | Ordered regexes avoiding partial collisions | `AQ.` / `AIza` keys, `sk-or-v1-`, `sk-ant-`, `sk-`, `hf_`, `ghp_`, `AKIA`, DB URIs, IPv4/IPv6, JWTs, PEM Private Keys, PAN, ATM, Emails | `[API_KEY_N]`, `[DB_URI_N]`, `[IP_ADDRESS_N]`, `[JWT_TOKEN_N]`, `[PRIVATE_KEY_N]` |
| **2. Context Disambiguation** | 60-char preceding semantic keyword window (stripped of existing tags) | `bank account is 9876543210` vs `call 9876543211` | `[BANK_ACCOUNT_N]` vs `[PHONE_NUMBER_N]` |
| **3. Natural Passwords** | Bounded relational phrasing patterns | `madh'.hjy is myaws db pass`, `db_pass = ...` | `[PASSWORD_N]` |
| **4. Shannon Entropy** | `calculate_shannon_entropy(token) > 4.2` on tokens > 20 chars (excluding URLs/paths) | Unlabeled random tokens & API secrets | `[HIGH_ENTROPY_SECRET_N]` |
| **5. Presidio Engine** | `presidio-analyzer` with automatic non-blocking fallback | Installed NLP entity pipeline when spaCy weights exist | Standardized local vault |

---

## 🤖 Agentic Tools & HITL Security Guardrails

When using **Google Gemini**, Kaavalan declares workspace tools via `google-genai` function calling with `automatic_function_calling` disabled so **no command or write can ever run silently**:

| Tool | Purpose | Built-In Guardrail |
| ---- | ------- | ------------------ |
| `execute_shell_command(command)` | Run workspace CLI commands (30s timeout) | Blocks `rm -rf /`, `rm -rf ~`, `mkfs`, `:(){ :|:& };:`, `dd if=/dev/zero`, raw disk writes, `shutdown`/`reboot`; scrubs `stdout`/`stderr` via `scrubber.py`; requires `ToolApprovalModal` approval |
| `read_file(path, max_lines=500)` | Read workspace files safely | Blocks path traversal outside project root; scrubs file output before sending to LLM |
| `write_file(path, content)` | Modify or create files in workspace | Blocks traversal (`/etc/passwd`, `~/.ssh/`, `../`); generates Git unified diff; requires `ToolApprovalModal` approval |
| `list_directory(path=".")` | Inspect project directory entries | Enforces workspace root boundaries (`resolve_safe_path`) |

If the user clicks **`[REJECT]`** (or presses `n` / `Esc`), Kaavalan passes `"User rejected execution of command: <command>"` back to the model cleanly.

---

## 📁 Project Structure

```text
sentinel-llm-security-gateway/
├── pyproject.toml                 # Package metadata & CLI entrypoints (sentinel, kaavalan)
├── readme.md                      # Project documentation
├── LICENSE                        # MIT License
├── .gitignore                     # Excludes local .env, .venv, __pycache__, *.egg-info & scratch files
│
├── sentinel_cli/
│   ├── __init__.py
│   ├── cli.py                     # CLI argument routing, single-shot & legacy Rich UI fallback
│   ├── tui.py                     # Textual split-pane TUI, live vault sidebar & ToolApprovalModal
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
│
└── tests/
    ├── test_scrubber.py           # Unit & TUI integration tests for PII, IP, bank/phone & entropy
    └── test_tools.py              # Unit & modal tests for guardrails, path traversal & HITL approval
```

---

## 🛡️ Security Considerations

Kaavalan minimizes accidental secret leakage and unsafe agent actions, and should be paired with good operational hygiene:

* 🔑 Store API keys via `Ctrl+K` (`~/.sentinel/config.json`) or environment variables — never hardcode secrets in committed files.
* 🔍 Use `--dry-run` (`Ctrl+D`) whenever testing custom log formats or unfamiliar files before enabling cloud calls.
* ⚠️ Always review exact commands and unified file diffs inside `ToolApprovalModal` before pressing `y` (`Allow`).
* 🔄 Rotate any credential immediately if it was ever exposed outside a sanitized channel.
* 🧪 Run the automated test suite after modifying regexes, entropy thresholds, or tool guardrails.

---

## 🧪 Testing

Run the full automated unit and Textual integration test suite from the project root:

```bash
python -m unittest discover tests
```

With verbose output:

```bash
python -m unittest discover -s tests -v
```

Current test coverage (28 tests) validates:
* Modern Gemini (`AQ.`) and legacy GCP (`AIza`) key redaction and `reverse_scrub()` restoration
* OpenAI, Anthropic, Hugging Face, GitHub PAT, JWT, PEM private key, DB URI, and email scrubbing
* IPv4 & IPv6 detection (`[IP_ADDRESS_X]`)
* Context-aware disambiguation between `[BANK_ACCOUNT_X]` and `[PHONE_NUMBER_X]`
* Shannon entropy calculation (`> 4.2`) and dictionary-word false-positive rejection
* Non-blocking `presidio-analyzer` fallback behavior
* Destructive shell command blocking, 30s timeout engine, and `stdout`/`stderr` secret scrubbing
* Workspace path-traversal protection (`/etc/passwd`, `~/.ssh/id_rsa`, `../../etc/shadow`) and unified diff generation
* Direct Textual Pilot integration tests for live sidebar counters, masked chat bubbles, and `ToolApprovalModal` (`Allow`, `Reject`, `Edit`)

---

## 🔮 Future Improvements

* [ ] Publish official `sentinel-cli` wheel updates to PyPI
* [ ] Encrypted persistent redaction vault across sessions
* [ ] Live stdio/SSE MCP tool invocation wired into the Gemini agent loop
* [ ] Tool calling & HITL modal support for OpenRouter and OpenAI function-calling endpoints
* [ ] Custom user-defined regex policies via `~/.sentinel/rules.json`
* [ ] Prompt-injection & secret-exfiltration heuristic alerts
* [ ] GitHub Actions CI workflow for automated test verification

---

## 🎯 Architecture Pitch

> **காவலன் (Kaavalan) — Sentinel-LLM Security Gateway** acts as a local zero-leak firewall and OpenCode-style agentic terminal between developers and Cloud LLMs. It intercepts API keys, database URIs, server IPs, bank accounts, passwords, and high-entropy secrets in real time before any prompt leaves the machine, optimizes token efficiency, executes workspace tools strictly behind Human-In-The-Loop diff/command approval modals, and re-hydrates vaulted secrets locally upon response.

---

### A Thought from Thirukkural 📜

```text
அறத்தான் வருவதே இன்பம் மற்றெல்லாம்
புறத்த புகழும் இல.
```

> *True joy comes only from actions rooted in integrity; all else is mere outward show without lasting honor.* — **Thirukkural 39**

---

## 📄 License

Distributed under the **MIT License**. See the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Madhanraj S**

* GitHub: [madhan404](https://github.com/madhan404)
* Repository: [sentinel-llm-security-gateway](https://github.com/madhan404/sentinel-llm-security-gateway)

<div align="center">

### 🛡️ Protect sensitive data before it reaches your LLM.

**காவலன் (Kaavalan) — Security at the Prompt Boundary**

</div>
