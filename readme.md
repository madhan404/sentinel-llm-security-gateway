<div align="center">

# 🛡️ Sentinel-LLM Security Gateway

**An Asynchronous Middleware Proxy for Real-Time PII Sanitization & LLM Data Protection**

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue?style=for-the-badge\&logo=python\&logoColor=white)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-005571?style=for-the-badge\&logo=fastapi)](https://fastapi.tiangolo.com/)
[![SQLite](https://img.shields.io/badge/SQLite-07405E?style=for-the-badge\&logo=sqlite\&logoColor=white)](https://www.sqlite.org/)
[![Google Gemini](https://img.shields.io/badge/Google%20Gemini-8E75B2?style=for-the-badge\&logo=googlegemini\&logoColor=white)](https://ai.google.dev/)
[![License](https://img.shields.io/badge/License-MIT-green.svg?style=for-the-badge)](LICENSE)

</div>

---

## 📌 Overview

**Sentinel-LLM** is an enterprise-grade middleware security gateway designed to inspect, sanitize, and redact sensitive enterprise data such as PII, credentials, passwords, and API keys before prompts reach Large Language Models (LLMs).

Built asynchronously using **FastAPI** and integrated with the **Google Gemini SDK**, Sentinel-LLM provides a security layer between client applications and LLM providers while maintaining session tracking, audit logging, and low-latency request processing.

---

## ✨ Key Features

* 🔒 **Real-Time PII Masking:** Automatically detects and redacts sensitive information including email addresses, phone numbers, database passwords, and API keys.
* 🧠 **Dual-Layer Tokenization:** Combines dynamic regular-expression pattern matching with structural dictionary-based masking.
* 🔄 **Bidirectional Metadata Mapping:** Maintains context-aware mappings that allow sanitized values to be tracked and reconstructed when required by the application workflow.
* ⚡ **Async Proxy Gateway:** Provides a low-latency asynchronous pipeline between client applications and upstream LLM services.
* 📊 **Audit & Compliance Logging:** Uses SQLite to record request metadata, sanitization states, sanitized payloads, and processing status.
* 🛡️ **Prompt Isolation:** Prevents sensitive values from being directly exposed to the downstream LLM.
* 🔍 **Structured Sanitization:** Supports both unstructured text patterns and sensitive values contained inside dictionaries or structured request data.

---

## 🏗️ Architecture

```text
┌─────────────────────┐
│   Client / User     │
│     Application     │
└──────────┬──────────┘
           │
           │ Original Prompt
           ▼
┌─────────────────────────────┐
│      Sentinel-LLM Gateway   │
│                             │
│  ┌───────────────────────┐  │
│  │ PII / Secret Detector │  │
│  └───────────┬───────────┘  │
│              ▼              │
│  ┌───────────────────────┐  │
│  │ Regex Sanitizer        │  │
│  │ Dictionary Sanitizer   │  │
│  └───────────┬───────────┘  │
│              ▼              │
│  ┌───────────────────────┐  │
│  │ Metadata / Token Map  │  │
│  └───────────┬───────────┘  │
│              │              │
│              ▼              │
│      Sanitized Prompt       │
└──────────────┬──────────────┘
               │
               │ Safe Prompt
               ▼
┌─────────────────────────────┐
│       Google Gemini         │
│            LLM              │
└──────────────┬──────────────┘
               │
               │ LLM Response
               ▼
┌─────────────────────────────┐
│      Sentinel-LLM Gateway   │
│                             │
│   Response Processing       │
│   Audit Logging             │
│   Session Tracking          │
└──────────────┬──────────────┘
               │
               ▼
┌─────────────────────┐
│  Client / User      │
│  Final Response     │
└─────────────────────┘

               ┌─────────────────┐
               │     SQLite      │
               │ Audit Database  │
               └─────────────────┘
```

---

## 🛠️ Tech Stack

| Component     | Technology                      |
| ------------- | ------------------------------- |
| Language      | Python 3.10+                    |
| API Framework | FastAPI                         |
| ASGI Server   | Uvicorn                         |
| LLM Provider  | Google Gemini                   |
| Gemini SDK    | `google-genai`                  |
| Sanitization  | Python Regex + Dictionary Rules |
| Database      | SQLite3                         |
| Configuration | Environment Variables / `.env`  |
| Architecture  | Asynchronous Middleware Proxy   |

---

## ⚡ Quick Start

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/madhan404/sentinel-llm-security-gateway.git
cd sentinel-llm-security-gateway
```

### 2️⃣ Create a Virtual Environment

```bash
python3 -m venv .venv
```

Activate the virtual environment:

#### Linux / macOS

```bash
source .venv/bin/activate
```

#### Windows

```powershell
.venv\Scripts\activate
```

### 3️⃣ Install Dependencies

```bash
pip install -r requirements.txt
```

---

## 🔑 Environment Configuration

Sentinel-LLM requires a Google Gemini API key.

There are two recommended ways to configure it.

### Option 1: `.env` File

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_actual_gemini_api_key_here
```

Install `python-dotenv`:

```bash
pip install python-dotenv
```

Then load the environment variables in `sentinel_api.py`:

```python
from dotenv import load_dotenv
import os

load_dotenv()

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
```

> **Important:** Never commit your actual API key to Git. Add `.env` to `.gitignore`.

Example `.gitignore` entry:

```gitignore
.env
.venv/
__pycache__/
*.pyc
*.db
*.sqlite
```

### Option 2: Export the API Key

#### Linux / macOS

```bash
export GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

#### Windows PowerShell

```powershell
$env:GEMINI_API_KEY="your_actual_gemini_api_key_here"
```

---

## 🚀 Run the Server

Start the FastAPI application using Uvicorn:

```bash
uvicorn sentinel_api:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

Interactive Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

---

## 🧪 Example Sanitization Flow

Suppose a client sends a prompt containing sensitive information:

```json
{
  "prompt": "My email is faah@example.com. The DB password is dbpass123 and the API key is sk-example-key. Tell me why Glory Joy is cute and gorgeous."
}
```

Sentinel-LLM detects sensitive values before forwarding the request to the LLM.

The downstream LLM receives a sanitized prompt similar to:

```text
My email is [email]. The DB password is [dbpass] and the API key is [apikey]. Tell me why Glory Joy is cute and gorgeous.
```

A representative response payload can look like:

```json
{
  "status": "success",
  "clean_prompt_sent": "my email is [email] and the DB password is [dbpass], the API key is [apikey]. Tell me why Glory Joy is cute and gorgeous?",
  "final_llm_response": "Thanks for sharing the information. Regarding your question about why someone might be considered cute or gorgeous, attraction and beauty are subjective and can be influenced by personality, appearance, expressions, and individual preferences.",
  "sanitization_metadata": {
    "redacted_fields_count": 3,
    "audit_logged": true
  }
}
```

---

## 🔐 Sanitization Strategy

Sentinel-LLM uses multiple detection mechanisms to identify sensitive information.

### 1. Regex-Based Detection

Regular expressions can identify common sensitive patterns such as:

* Email addresses
* Phone numbers
* API keys
* Password-like values
* Authentication tokens
* Other configurable secret formats

Example:

```python
EMAIL_PATTERN = r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"
```

Detected values can then be replaced with controlled placeholders:

```text
john@example.com
```

becomes:

```text
[email]
```

### 2. Dictionary-Based Detection

Structured data can also be inspected recursively.

For example:

```python
{
    "email": "john@example.com",
    "db_password": "super-secret-password",
    "api_key": "secret-api-key"
}
```

can be transformed into:

```python
{
    "email": "[email]",
    "db_password": "[dbpass]",
    "api_key": "[apikey]"
}
```

This provides an additional protection layer for secrets that may not be detectable through generic regex patterns alone.

---

## 🔄 Bidirectional Metadata Mapping

The gateway can maintain metadata describing how values were transformed during sanitization.

Conceptually:

```text
Original Value
     │
     ▼
Sensitive Data Detector
     │
     ▼
Sanitization Engine
     │
     ├── Original: john@example.com
     ├── Token:    [email]
     │
     ▼
Sanitized Prompt
```

A corresponding metadata structure can track the transformation:

```json
{
  "email": {
    "token": "[email]",
    "type": "pii"
  },
  "db_password": {
    "token": "[dbpass]",
    "type": "credential"
  },
  "api_key": {
    "token": "[apikey]",
    "type": "secret"
  }
}
```

This allows the application to maintain contextual information about the sanitization process without exposing the original secret values to the downstream LLM.

---

## 📊 Audit Logging

Sentinel-LLM uses SQLite for lightweight local audit storage.

Typical audit information can include:

| Field               | Description                         |
| ------------------- | ----------------------------------- |
| Request ID          | Unique identifier for the request   |
| Timestamp           | Request processing time             |
| Original Payload    | Incoming request information        |
| Sanitized Payload   | Data forwarded to the LLM           |
| Redacted Count      | Number of detected sensitive fields |
| Processing Status   | Success / failure state             |
| LLM Status          | Upstream LLM execution state        |
| Sanitization Status | Whether sanitization was performed  |

> **Security Note:** Storing raw sensitive payloads in audit logs can create an additional security risk. For production deployments, consider storing only hashed, encrypted, or minimized representations of sensitive data.

---

## 🧩 Example Project Structure

```text
sentinel-llm-security-gateway/
│
├── sentinel_api.py
├── requirements.txt
├── README.md
├── LICENSE
├── .gitignore
├── .env
│
├── database/
│   └── sentinel.db
│
├── sanitizer/
│   ├── __init__.py
│   ├── regex_sanitizer.py
│   └── dictionary_sanitizer.py
│
└── tests/
    ├── test_sanitization.py
    └── test_api.py
```

The exact structure may vary depending on the implementation.

---

## 📡 API Flow

A typical request lifecycle is:

```text
1. Client sends prompt
          │
          ▼
2. FastAPI receives request
          │
          ▼
3. Input validation
          │
          ▼
4. PII / secret detection
          │
          ▼
5. Regex + dictionary sanitization
          │
          ▼
6. Sanitization metadata generated
          │
          ▼
7. Sanitized prompt sent to Gemini
          │
          ▼
8. LLM response received
          │
          ▼
9. Audit information stored
          │
          ▼
10. Response returned to client
```

---

## 🛡️ Security Considerations

Sentinel-LLM is designed as a security middleware layer, but sanitization should not be treated as the only security control.

For production environments, consider implementing:

* 🔑 Secret management using a dedicated secrets manager
* 🔐 TLS/HTTPS for client-to-gateway communication
* 🧑‍💻 Authentication and authorization
* 🚦 Rate limiting
* 📝 Structured security audit logs
* 🔒 Encryption at rest
* 🧹 Data-retention and deletion policies
* 🛑 Prompt-injection defenses
* 🔍 Input/output content validation
* 🧪 Automated security testing
* 📊 Monitoring and alerting
* 🔄 Key rotation
* 🏢 Network-level access controls

Never store production API keys directly in source code.

---

## 🧪 Testing

Run the project's test suite with:

```bash
pytest
```

For verbose output:

```bash
pytest -v
```

If tests are not yet included, create tests covering at least:

* Email detection
* Phone-number detection
* API-key detection
* Password detection
* Nested dictionary sanitization
* Multiple sensitive values in one prompt
* Requests without sensitive information
* Empty input
* Malformed input
* LLM failure handling
* Database/audit logging
* Concurrent requests

---

## ⚙️ Performance

Sentinel-LLM uses an asynchronous FastAPI architecture to minimize blocking operations during request processing.

The intended processing pipeline is:

```text
Request
   │
   ├── Validation
   ├── Sanitization
   ├── LLM Request
   └── Audit Logging
```

For production workloads, performance should be evaluated using realistic traffic patterns and measured for:

* Request throughput
* Sanitization latency
* LLM latency
* Database latency
* Concurrent request handling
* Memory consumption
* Error rates

---

## 🔮 Future Improvements

Potential enhancements include:

* [ ] Configurable PII detection policies
* [ ] Custom regex rules through configuration
* [ ] Enterprise secrets-manager integration
* [ ] PostgreSQL support for distributed deployments
* [ ] Redis-backed session management
* [ ] API authentication
* [ ] Rate limiting
* [ ] Role-based access control
* [ ] Prometheus metrics
* [ ] OpenTelemetry tracing
* [ ] Docker support
* [ ] Kubernetes deployment
* [ ] Multi-LLM provider support
* [ ] OpenAI-compatible gateway endpoints
* [ ] Streaming-response sanitization
* [ ] Prompt-injection detection
* [ ] Admin dashboard
* [ ] Configurable data-retention policies

---

## 🎯 Architecture Pitch

> **Sentinel-LLM acts as an asynchronous security gateway between client applications and LLM providers. It automatically detects and redacts PII, credentials, passwords, and API keys using dynamic regex patterns and dictionary-based rules. The gateway maintains sanitization metadata, records audit states in SQLite, and provides prompt isolation before sensitive enterprise data reaches the downstream LLM.**

---

## 📚 Core Technologies

* **Python** — Application language
* **FastAPI** — Asynchronous API framework
* **Uvicorn** — ASGI server
* **Google Gemini** — LLM provider
* **google-genai** — Gemini SDK
* **SQLite** — Lightweight audit database
* **Regular Expressions** — Pattern-based sensitive-data detection

---

## 📄 License

This project is licensed under the **MIT License**.

See the [LICENSE](LICENSE) file for details.

---

## 👨‍💻 Author

**Madhan**

GitHub: [madhan404](https://github.com/madhan404)

Project Repository: [sentinel-llm-security-gateway](https://github.com/madhan404/sentinel-llm-security-gateway)

---

<div align="center">

### 🛡️ Protect sensitive data before it reaches your LLM.

**Sentinel-LLM — Security at the Prompt Boundary**

</div>
