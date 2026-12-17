import os
import sys
from pathlib import Path
from typing import Dict, Any, List, Optional, Tuple, Callable
import threading

from textual.app import App, ComposeResult
from textual.containers import Container, Horizontal, Vertical, VerticalScroll
from textual.screen import ModalScreen
from textual.widgets import (
    Header,
    Footer,
    Input,
    Static,
    Label,
    DataTable,
    OptionList,
    Button,
)
from rich.markdown import Markdown as RichMarkdown
from textual.binding import Binding
from textual import work

from sentinel_cli.config import (
    load_config,
    get_provider_key,
    set_provider_key,
    set_active_model,
    toggle_dry_run,
    update_stats,
    PROVIDERS_MODELS,
)
from sentinel_cli.scrubber import scrub_sensitive_data, reverse_scrub, rehydrate_response
from sentinel_cli.optimizer import compress_prompt
from sentinel_cli.llm import generate_llm_response
from sentinel_cli.memory import ConversationMemory
from sentinel_cli.file_selector import inject_file_context, list_workspace_files
from sentinel_cli.file_editor import apply_agentic_file_edits


TUI_CSS = """
Screen {
    background: #0d1117;
    color: #c9d1d9;
    layout: vertical;
}

Header {
    background: #161b22;
    color: #58a6ff;
    dock: top;
    height: 1;
}

Footer {
    background: #161b22;
    color: #8b949e;
    dock: bottom;
    height: 1;
}

#main-container {
    width: 100%;
    height: 1fr;
    layout: horizontal;
}

#left-pane {
    width: 70%;
    height: 100%;
    layout: vertical;
    border-right: solid #30363d;
}

#chat-scroll {
    width: 100%;
    height: 1fr;
    padding: 1 2;
    overflow-y: auto;
}

#input-container {
    dock: bottom;
    height: auto;
    padding: 1 2;
    background: #161b22;
    border-top: solid #30363d;
}

#chat-input {
    width: 100%;
    background: #0d1117;
    border: tall #388bfd;
    color: #f0f6fc;
}

#chat-input:focus {
    border: tall #58a6ff;
}

#right-pane {
    width: 30%;
    height: 100%;
    background: #0d1117;
    padding: 1;
    overflow-y: auto;
}

.sidebar-title {
    color: #58a6ff;
    text-style: bold;
    text-align: center;
    margin-bottom: 1;
}

.sidebar-card {
    background: #161b22;
    border: round #30363d;
    padding: 1;
    margin-bottom: 1;
    height: auto;
}

.card-header {
    color: #79c0ff;
    text-style: bold;
    margin-bottom: 1;
}

.stat-row {
    color: #8b949e;
    margin-bottom: 0;
}

.user-bubble {
    background: #1f242c;
    border-left: thick #58a6ff;
    padding: 1 2;
    margin-bottom: 1;
    width: 100%;
}

.bot-bubble {
    background: #161b22;
    border-left: thick #238636;
    padding: 1 2;
    margin-bottom: 1;
    width: 100%;
}

.shield-bubble {
    background: #2b1d1d;
    border-left: thick #f85149;
    padding: 1 2;
    margin-bottom: 1;
    width: 100%;
}

.system-bubble {
    background: #161b22;
    border: dashed #30363d;
    color: #8b949e;
    padding: 1 2;
    margin-bottom: 1;
    width: 100%;
}

#vault-table {
    height: 8;
    margin-top: 1;
    background: #0d1117;
}

/* Modals */
ModalScreen {
    align: center middle;
    background: rgba(0, 0, 0, 0.7);
}

.modal-dialog {
    width: 60;
    height: auto;
    max-height: 80%;
    background: #161b22;
    border: round #58a6ff;
    padding: 1 2;
}

.modal-title {
    color: #58a6ff;
    text-style: bold;
    text-align: center;
    margin-bottom: 1;
}

.modal-desc {
    color: #8b949e;
    margin-bottom: 1;
    text-align: center;
}

.modal-input {
    margin-bottom: 1;
    background: #0d1117;
    border: tall #388bfd;
}

.modal-buttons {
    margin-top: 1;
    align: center middle;
    width: 100%;
}

#approval-dialog {
    width: 75;
    max-height: 85%;
    border: thick #f0883e;
}

#approval-title {
    color: #f0883e;
    text-style: bold;
    margin-bottom: 1;
    text-align: center;
}

#approval-desc {
    color: #8b949e;
    margin-bottom: 1;
    text-align: center;
}

#approval-preview-container {
    height: auto;
    max-height: 14;
    background: #0d1117;
    border: solid #30363d;
    padding: 1;
    margin-bottom: 1;
}

#approval-preview {
    width: 100%;
}

.hidden {
    display: none;
}
"""


class CommandPaletteModal(ModalScreen):
    """Modern modal command palette triggered by Ctrl+P or /menu."""

    BINDINGS = [Binding("escape", "dismiss_modal", "Close", show=True)]

    def compose(self) -> ComposeResult:
        with Vertical(classes="modal-dialog"):
            yield Label("⚙️  KAAVALAN COMMAND PALETTE", classes="modal-title")
            yield Label("Select an action (Use ▲/▼ or Enter, Esc to close):", classes="modal-desc")
            yield OptionList(
                "🔄 Switch Model (Google / OpenRouter / OpenAI)",
                "🔑 Connect Provider API Key",
                "⚡ Toggle Dry-Run Mode",
                "🛡️ Toggle Pre-Flight Shield Review",
                "📂 Attach Workspace File Context",
                "🧹 Clear Screen & Session Memory",
                "🚪 Quit KAAVALAN AI",
                id="cmd-list"
            )

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        idx = event.option_index
        self.dismiss(result=idx)

    def action_dismiss_modal(self) -> None:
        self.dismiss(result=None)


class ModelSelectModal(ModalScreen):
    """Modal to choose AI model across providers."""

    BINDINGS = [Binding("escape", "dismiss_modal", "Close", show=True)]

    def compose(self) -> ComposeResult:
        with Vertical(classes="modal-dialog"):
            yield Label("🔄 SELECT AI MODEL", classes="modal-title")
            yield Label("Choose provider and model (Esc to cancel):", classes="modal-desc")

            options = []
            self.model_data = []
            for category, info in PROVIDERS_MODELS.items():
                provider_code = info["provider"]
                for m in info["models"]:
                    options.append(f"{category} · {m}")
                    self.model_data.append((provider_code, m, category))

            yield OptionList(*options, id="model-list")

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        selected = self.model_data[event.option_index]
        self.dismiss(result=selected)

    def action_dismiss_modal(self) -> None:
        self.dismiss(result=None)


class ApiKeyModal(ModalScreen):
    """Modal to set API key for the active provider."""

    BINDINGS = [Binding("escape", "dismiss_modal", "Close", show=True)]

    def __init__(self, provider_name: str) -> None:
        super().__init__()
        self.provider_name = provider_name

    def compose(self) -> ComposeResult:
        with Vertical(classes="modal-dialog"):
            yield Label(f"🔑 SET API KEY: {self.provider_name.upper()}", classes="modal-title")
            yield Label(f"Enter API key for {self.provider_name.upper()} (stored securely in ~/.sentinel):", classes="modal-desc")
            yield Input(password=True, placeholder="Paste API Key here...", id="key-input", classes="modal-input")
            with Horizontal(classes="modal-buttons"):
                yield Button("Save Key", variant="primary", id="btn-save")
                yield Button("Cancel", variant="default", id="btn-cancel")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "btn-save":
            key_val = self.query_one("#key-input", Input).value.strip()
            self.dismiss(result=key_val)
        else:
            self.dismiss(result=None)

    def on_input_submitted(self, event: Input.Submitted) -> None:
        self.dismiss(result=event.value.strip())

    def action_dismiss_modal(self) -> None:
        self.dismiss(result=None)


class FileSelectModal(ModalScreen):
    """Modal to browse and attach workspace files."""

    BINDINGS = [Binding("escape", "dismiss_modal", "Close", show=True)]

    def compose(self) -> ComposeResult:
        files = list_workspace_files()
        with Vertical(classes="modal-dialog"):
            yield Label("📂 ATTACH WORKSPACE FILE", classes="modal-title")
            yield Label("Select file to inject into prompt context (Esc to cancel):", classes="modal-desc")
            if files:
                yield OptionList(*files, id="file-list")
            else:
                yield Label("No workspace files found.", classes="modal-desc")

    def on_option_list_option_selected(self, event: OptionList.OptionSelected) -> None:
        file_path = str(event.option.prompt)
        self.dismiss(result=file_path)

    def action_dismiss_modal(self) -> None:
        self.dismiss(result=None)


class ToolApprovalModal(ModalScreen):
    """Dedicated Human-In-The-Loop (HITL) approval modal for shell commands and file diffs."""

    BINDINGS = [
        Binding("y", "allow", "Allow (y)", show=True),
        Binding("n", "reject", "Reject (n)", show=True),
        Binding("e", "toggle_edit", "Edit (e)", show=True),
        Binding("escape", "reject", "Cancel (Esc)", show=True),
    ]

    def __init__(
        self,
        title_text: str,
        description_text: str,
        content_text: str,
        raw_target_value: str,
        action_type: str = "command",
    ) -> None:
        super().__init__()
        self.title_text = title_text
        self.description_text = description_text
        self.content_text = content_text
        self.raw_target_value = raw_target_value
        self.action_type = action_type
        self.is_editing = False

    def compose(self) -> ComposeResult:
        with Vertical(id="approval-dialog", classes="modal-dialog"):
            yield Label(self.title_text, id="approval-title", classes="modal-title")
            yield Label(self.description_text, id="approval-desc", classes="modal-desc")

            with VerticalScroll(id="approval-preview-container"):
                yield Static(self.content_text, id="approval-preview")

            yield Input(
                value=self.raw_target_value,
                id="approval-edit-input",
                classes="hidden modal-input",
            )

            with Horizontal(id="approval-btn-bar", classes="modal-buttons"):
                yield Button("✓ Allow [y]", variant="success", id="btn-allow")
                yield Button("✎ Edit [e]", variant="warning", id="btn-edit")
                yield Button("✗ Reject [n]", variant="error", id="btn-reject")

    def action_allow(self) -> None:
        if self.is_editing:
            val = self.query_one("#approval-edit-input", Input).value.strip()
            self.dismiss(result={"approved": True, "action": "edit", "value": val})
        else:
            self.dismiss(result={"approved": True, "action": "allow", "value": self.raw_target_value})

    def action_reject(self) -> None:
        self.dismiss(result={"approved": False, "action": "reject", "value": None})

    def action_toggle_edit(self) -> None:
        edit_input = self.query_one("#approval-edit-input", Input)
        preview_container = self.query_one("#approval-preview-container", VerticalScroll)
        btn_edit = self.query_one("#btn-edit", Button)
        if not self.is_editing:
            self.is_editing = True
            preview_container.add_class("hidden")
            edit_input.remove_class("hidden")
            edit_input.focus()
            btn_edit.label = "Preview [e]"
        else:
            self.is_editing = False
            edit_input.add_class("hidden")
            preview_container.remove_class("hidden")
            btn_edit.label = "✎ Edit [e]"

    def on_button_pressed(self, event: Button.Pressed) -> None:
        btn_id = event.button.id
        if btn_id == "btn-allow":
            self.action_allow()
        elif btn_id == "btn-reject":
            self.action_reject()
        elif btn_id == "btn-edit":
            self.action_toggle_edit()


class KaavalanTUIApp(App):
    """OpenCode-style Modern Terminal UI for KAAVALAN AI."""

    TITLE = "KAAVALAN AI"
    SUB_TITLE = "Enterprise Security Gateway & Multi-LLM Agent"
    CSS = TUI_CSS

    BINDINGS = [
        Binding("ctrl+c", "quit", "Quit", show=True, priority=True),
        Binding("ctrl+l", "clear_screen", "Clear", show=True),
        Binding("ctrl+p", "open_palette", "Palette", show=True),
        Binding("ctrl+m", "switch_model", "Model", show=True),
        Binding("ctrl+k", "set_key", "API Key", show=True),
        Binding("ctrl+d", "toggle_dryrun", "Dry-Run", show=True),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.memory = ConversationMemory()
        self.shield_review_mode = True
        self.session_secrets = {
            "total": 0,
            "db_uri": 0,
            "api_key": 0,
            "ip_address": 0,
            "financial": 0,
            "password": 0,
            "pii": 0,
        }
        self.session_tokens = {
            "saved": 0,
            "original": 0,
        }

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="main-container"):
            # Left Pane (70%): Chat History & Bottom Input Bar
            with Vertical(id="left-pane"):
                yield VerticalScroll(id="chat-scroll")
                with Container(id="input-container"):
                    yield Input(
                        placeholder="Type a message, @file to attach, or /menu (Ctrl+P)...",
                        id="chat-input"
                    )

            # Right Pane (30%): Live Security Shield & Session Stats Sidebar
            with Vertical(id="right-pane"):
                yield Static("🛡️ SECURITY SHIELD & STATS", classes="sidebar-title")

                # Card 1: Active Model & Provider
                with Vertical(id="model-card", classes="sidebar-card"):
                    yield Label("ACTIVE AGENT & MODEL", classes="card-header")
                    yield Static("", id="stat-model-info")

                # Card 2: Intercepted Secrets Counter
                with Vertical(id="secrets-card", classes="sidebar-card"):
                    yield Label("SECRETS INTERCEPTED", classes="card-header")
                    yield Static("", id="stat-secrets-info")

                # Card 3: Token Savings & Efficiency
                with Vertical(id="tokens-card", classes="sidebar-card"):
                    yield Label("TOKEN EFFICIENCY", classes="card-header")
                    yield Static("", id="stat-tokens-info")

                # Card 4: Recent Redacted Tags Table
                with Vertical(id="vault-card", classes="sidebar-card"):
                    yield Label("LOCAL REDACTION VAULT", classes="card-header")
                    yield DataTable(id="vault-table")

        yield Footer()

    def on_mount(self) -> None:
        # Initialize Vault Table columns
        table = self.query_one("#vault-table", DataTable)
        table.add_columns("Tag", "Type", "Status")

        # Initial sidebar refresh
        self.update_sidebar()

        # Welcome message in chat scroll
        self.post_system_message(
            "🛡️ **Welcome to KAAVALAN AI (v0.3.0)**\n\n"
            "Enterprise Local PII Interceptor & LLM Gateway Active.\n"
            "- Press `Ctrl+P` or type `/menu` for the Command Palette.\n"
            "- Use `@filename` to attach workspace code files.\n"
            "- All secrets (DB URIs, Passwords, API Keys) are shielded locally before hitting the cloud!"
        )

        # Focus input
        self.query_one("#chat-input", Input).focus()

    def update_sidebar(self) -> None:
        cfg = load_config()
        provider = cfg.get("active_provider", "google").upper()
        model = cfg.get("active_model", "gemini-2.5-flash")
        dry_run = cfg.get("dry_run", False)
        has_key = bool(get_provider_key(cfg.get("active_provider", "google")))

        key_badge = "[#3fb950]● Connected[/]" if has_key else "[#f85149]● Missing Key[/]"
        dry_badge = "[#d29922]ON[/]" if dry_run else "[#3fb950]OFF[/]"
        shield_badge = "[#3fb950]Active[/]" if self.shield_review_mode else "[#8b949e]Disabled[/]"

        model_text = (
            f"[#8b949e]Provider:[/] [#58a6ff]{provider}[/]\n"
            f"[#8b949e]Model:[/] [#79c0ff]{model}[/]\n"
            f"[#8b949e]Key Status:[/] {key_badge}\n"
            f"[#8b949e]Shield:[/] {shield_badge}  ·  [#8b949e]Dry-Run:[/] {dry_badge}"
        )
        self.query_one("#stat-model-info", Static).update(model_text)

        secrets_text = (
            f"[#8b949e]Total Shielded:[/] [#3fb950 bold]{self.session_secrets['total']}[/]\n"
            f"[#8b949e]Database URIs:[/] [#79c0ff]{self.session_secrets['db_uri']}[/]\n"
            f"[#8b949e]API & Auth Keys:[/] [#79c0ff]{self.session_secrets['api_key']}[/]\n"
            f"[#8b949e]IP Addresses:[/] [#79c0ff]{self.session_secrets['ip_address']}[/]\n"
            f"[#8b949e]Financial / Bank Accounts:[/] [#79c0ff]{self.session_secrets['financial']}[/]\n"
            f"[#8b949e]Passwords:[/] [#79c0ff]{self.session_secrets['password']}[/]\n"
            f"[#8b949e]PII (Emails/Phone/PAN):[/] [#79c0ff]{self.session_secrets['pii']}[/]"
        )
        self.query_one("#stat-secrets-info", Static).update(secrets_text)

        total_orig = self.session_tokens["original"]
        total_saved = self.session_tokens["saved"]
        eff_pct = (total_saved / total_orig * 100) if total_orig > 0 else 0.0

        tokens_text = (
            f"[#8b949e]Tokens Saved:[/] [#3fb950 bold]{total_saved}[/]\n"
            f"[#8b949e]Token Efficiency:[/] [#58a6ff bold]{eff_pct:.1f}%[/]\n"
            f"[#8b949e]Cloud Cost Reduction:[/] [#79c0ff]~{eff_pct:.0f}%[/]"
        )
        self.query_one("#stat-tokens-info", Static).update(tokens_text)

    def post_user_message(self, text: str) -> None:
        chat = self.query_one("#chat-scroll", VerticalScroll)
        bubble = Static(f"[#58a6ff bold]You:[/] {text}", classes="user-bubble")
        chat.mount(bubble)
        bubble.scroll_visible()

    def post_assistant_message(self, markdown_text: str) -> Static:
        cfg = load_config()
        provider = cfg.get("active_provider", "google").upper()
        model = cfg.get("active_model", "gemini-2.5-flash")
        chat = self.query_one("#chat-scroll", VerticalScroll)
        header = f"[#3fb950 bold]🛡️ KAAVALAN ({provider} · {model}):[/]\n\n"
        bubble = Static(RichMarkdown(header + markdown_text), classes="bot-bubble")
        chat.mount(bubble)
        bubble.scroll_visible()
        return bubble

    def post_shield_alert(self, vault: Dict[str, str]) -> None:
        chat = self.query_one("#chat-scroll", VerticalScroll)
        tags_str = ", ".join(vault.keys())
        alert_text = (
            f"[#f85149 bold]🔒 Pre-Flight Shield Intercepted Secrets:[/] {tags_str}\n"
            f"[#8b949e]Secrets were replaced with local vault tags. Cloud LLM will NEVER see your credentials.[/]"
        )
        bubble = Static(alert_text, classes="shield-bubble")
        chat.mount(bubble)
        bubble.scroll_visible()

    def post_system_message(self, text: str) -> None:
        chat = self.query_one("#chat-scroll", VerticalScroll)
        bubble = Static(RichMarkdown(text), classes="system-bubble")
        chat.mount(bubble)
        bubble.scroll_visible()

    def on_input_submitted(self, event: Input.Submitted) -> None:
        user_text = event.value.strip()
        if not user_text:
            return

        input_widget = self.query_one("#chat-input", Input)
        input_widget.value = ""

        # Handle Slash Commands
        if user_text.lower() in ["/menu", "/help", "ctrl+p"]:
            self.action_open_palette()
            return
        elif user_text.lower() == "/clear":
            self.action_clear_screen()
            return
        elif user_text.lower() in ["/exit", "/quit"]:
            self.action_quit()
            return
        elif user_text.lower() == "/model":
            self.action_switch_model()
            return
        elif user_text.lower() == "/key":
            self.action_set_key()
            return
        elif user_text.lower() == "/dryrun":
            self.action_toggle_dryrun()
            return
        elif user_text.lower() in ["@file", "/file", "@"]:
            self.push_screen(FileSelectModal(), self.on_file_selected)
            return

        self.process_prompt(user_text)

    def on_file_selected(self, file_path: Optional[str]) -> None:
        if file_path:
            input_widget = self.query_one("#chat-input", Input)
            input_widget.value = f"@{file_path} "
            input_widget.focus()

    def process_prompt(self, raw_input: str) -> None:
        # 1. Attach file context if @file present
        prompt_with_files, attached_files = inject_file_context(raw_input)
        if attached_files:
            self.post_system_message(f"📎 **Attached File Context:** `{', '.join(attached_files)}`")

        # 2. Intercept Secrets via scrubber BEFORE pushing text to chat log or network
        scrubbed_prompt, vault = scrub_sensitive_data(prompt_with_files)

        # 3. Mask user message for chat log display (NEVER print raw secrets)
        display_user_text = raw_input
        for tag, secret in vault.items():
            display_user_text = display_user_text.replace(secret, tag)
        self.post_user_message(display_user_text)

        # 4. Compress Prompt & Calculate Savings
        optimized_prompt, metrics = compress_prompt(scrubbed_prompt)

        # 5. Update Metrics & Vault Table
        if vault:
            self.post_shield_alert(vault)
            self.session_secrets["total"] += len(vault)
            table = self.query_one("#vault-table", DataTable)
            for tag, secret in vault.items():
                sec_type = "API_KEY"
                if "IP_ADDRESS" in tag or "IP" in tag:
                    sec_type = "IP"
                    self.session_secrets["ip_address"] += 1
                elif "BANK_ACCOUNT" in tag or "BANK_ACC" in tag or "ATM" in tag:
                    sec_type = "BANK_ACC"
                    self.session_secrets["financial"] += 1
                elif "PHONE" in tag:
                    sec_type = "PHONE"
                    self.session_secrets["pii"] += 1
                elif "DB_URI" in tag:
                    sec_type = "DB_URI"
                    self.session_secrets["db_uri"] += 1
                elif "PASSWORD" in tag:
                    sec_type = "PASSWORD"
                    self.session_secrets["password"] += 1
                elif "EMAIL" in tag:
                    sec_type = "EMAIL"
                    self.session_secrets["pii"] += 1
                elif "PAN" in tag:
                    sec_type = "PAN"
                    self.session_secrets["pii"] += 1
                elif any(k in tag for k in ["KEY", "TOKEN", "HIGH_ENTROPY", "JWT"]):
                    sec_type = "API_KEY"
                    self.session_secrets["api_key"] += 1
                else:
                    sec_type = "API_KEY"
                    self.session_secrets["api_key"] += 1
                table.add_row(tag, sec_type, "🔒 Vaulted")

        self.session_tokens["original"] += metrics.get("original_tokens_est", 0)
        self.session_tokens["saved"] += metrics.get("saved_tokens_est", 0)
        self.update_sidebar()

        cfg = load_config()
        dry_run = cfg.get("dry_run", False)
        provider = cfg.get("active_provider", "google")
        model = cfg.get("active_model", "gemini-2.5-flash")

        if dry_run:
            self.post_system_message(
                "⚡ **Dry-Run Mode Active**\n\n"
                f"- **Sanitized Cloud Payload:** `{optimized_prompt}`\n"
                f"- **Token Savings:** `{metrics['saved_percent']}% reduction` ({metrics['saved_tokens_est']} tokens saved)\n"
                "- Transmission skipped. Secrets stayed safe in local vault."
            )
            return

        api_key = get_provider_key(provider)
        if not api_key:
            self.post_system_message(
                f"❌ **API Key Missing for {provider.upper()}**\n\n"
                "Press `Ctrl+K` or type `/key` to set your API key."
            )
            return

        # 6. Show placeholder loading bubble and trigger background worker
        chat = self.query_one("#chat-scroll", VerticalScroll)
        loading_bubble = Static(
            f"[#8b949e italic]Transmitting payload securely to {provider.upper()} ({model})...[/]",
            classes="bot-bubble"
        )
        chat.mount(loading_bubble)
        loading_bubble.scroll_visible()

        # Run in background thread to keep UI completely responsive
        full_context = self.memory.get_context_prompt(optimized_prompt)
        self.execute_llm_worker(loading_bubble, full_context, api_key, provider, model, vault, optimized_prompt)

    def _update_loading_status(self, loading_bubble: Static, msg: str) -> None:
        try:
            loading_bubble.update(f"[#8b949e italic]{msg}...[/]")
        except Exception:
            pass

    def _request_hitl_approval(
        self, action_type: str, details: str, extra: Dict[str, Any]
    ) -> Tuple[bool, Optional[str]]:
        event = threading.Event()
        decision: Dict[str, Any] = {"approved": False, "value": None}

        def on_dismissed(result: Optional[Dict[str, Any]]) -> None:
            nonlocal decision
            if result and result.get("approved"):
                decision = result
            else:
                decision = {"approved": False, "value": None}
            event.set()

        if action_type == "command":
            cmd = extra.get("command", details)
            title = "⚠️ SHELL COMMAND EXECUTION APPROVAL"
            desc = "The AI assistant requests permission to run this command in your workspace:"
            preview = f"[bold yellow]$ {cmd}[/bold yellow]"
            target_val = cmd
        elif action_type == "file_write":
            path = extra.get("path", "file")
            title = f"⚠️ FILE MODIFICATION APPROVAL: {path}"
            desc = "The AI assistant requests permission to write changes to disk. Review diff:"
            preview = f"[bold cyan]{details}[/bold cyan]"
            target_val = extra.get("content", "")
        else:
            title = "⚠️ ACTION APPROVAL"
            desc = f"Action: {action_type}"
            preview = details
            target_val = details

        modal = ToolApprovalModal(
            title_text=title,
            description_text=desc,
            content_text=preview,
            raw_target_value=target_val,
            action_type=action_type,
        )

        self.app.call_from_thread(self.push_screen, modal, on_dismissed)
        event.wait()

        if decision.get("approved"):
            return True, decision.get("value")
        return False, None

    @work(thread=True)
    def execute_llm_worker(
        self,
        loading_bubble: Static,
        payload: str,
        api_key: str,
        provider: str,
        model: str,
        vault: Dict[str, str],
        optimized_prompt: str
    ) -> None:
        try:
            raw_response = generate_llm_response(
                payload,
                api_key=api_key,
                provider=provider,
                model=model,
                approval_callback=self._request_hitl_approval,
                status_callback=lambda msg: self.app.call_from_thread(self._update_loading_status, loading_bubble, msg),
            )
            cleaned_response, modified_files = apply_agentic_file_edits(raw_response)
            final_output = reverse_scrub(cleaned_response, vault)

            self.memory.add_user_message(optimized_prompt)
            self.memory.add_assistant_message(final_output)
            update_stats(secrets_count=len(vault), tokens_saved=0)

            # Update UI on main thread
            self.app.call_from_thread(self._finish_llm_response, loading_bubble, final_output, modified_files, provider, model)
        except Exception as e:
            err_msg = f"❌ **KAAVALAN Error:** {str(e)}"
            self.app.call_from_thread(self._finish_llm_error, loading_bubble, err_msg)

    def _finish_llm_response(
        self,
        loading_bubble: Static,
        response_text: str,
        modified_files: List[str],
        provider: str,
        model: str
    ) -> None:
        loading_bubble.remove()
        if modified_files:
            self.post_system_message(f"✓ **Agentic Action:** Updated files on disk -> `{', '.join(modified_files)}`")
        self.post_assistant_message(response_text)

    def _finish_llm_error(self, loading_bubble: Static, error_text: str) -> None:
        loading_bubble.remove()
        self.post_system_message(error_text)

    # Key Action Handlers
    def action_clear_screen(self) -> None:
        self.memory.clear()
        chat = self.query_one("#chat-scroll", VerticalScroll)
        for child in list(chat.children):
            child.remove()
        self.post_system_message("🧹 **Screen and session context cleared.**")

    def action_open_palette(self) -> None:
        self.push_screen(CommandPaletteModal(), self.on_palette_action)

    def on_palette_action(self, action_idx: Optional[int]) -> None:
        if action_idx is None:
            return
        if action_idx == 0:  # Switch Model
            self.action_switch_model()
        elif action_idx == 1:  # Set Key
            self.action_set_key()
        elif action_idx == 2:  # Toggle Dry Run
            self.action_toggle_dryrun()
        elif action_idx == 3:  # Toggle Shield Review
            self.shield_review_mode = not self.shield_review_mode
            self.update_sidebar()
            self.post_system_message(f"✓ **Pre-Flight Shield Mode:** `{'Active' if self.shield_review_mode else 'Disabled'}`")
        elif action_idx == 4:  # Attach File
            self.push_screen(FileSelectModal(), self.on_file_selected)
        elif action_idx == 5:  # Clear screen
            self.action_clear_screen()
        elif action_idx == 6:  # Quit
            self.action_quit()

    def action_switch_model(self) -> None:
        self.push_screen(ModelSelectModal(), self.on_model_selected)

    def on_model_selected(self, model_info: Optional[tuple]) -> None:
        if model_info:
            provider_code, model_name, category = model_info
            set_active_model(provider_code, model_name)
            self.update_sidebar()
            self.post_system_message(f"✓ **Switched active model to** `{category} · {model_name}`")

    def action_set_key(self) -> None:
        cfg = load_config()
        active_provider = cfg.get("active_provider", "google")
        self.push_screen(ApiKeyModal(active_provider), self.on_key_entered)

    def on_key_entered(self, key_val: Optional[str]) -> None:
        if key_val:
            cfg = load_config()
            active_provider = cfg.get("active_provider", "google")
            set_provider_key(active_provider, key_val)
            self.update_sidebar()
            self.post_system_message(f"✓ **API Key for {active_provider.upper()} saved successfully.**")

    def action_toggle_dryrun(self) -> None:
        new_state = toggle_dry_run()
        self.update_sidebar()
        self.post_system_message(f"✓ **Dry-Run Mode:** `{'ON' if new_state else 'OFF'}`")


def run_tui() -> None:
    """Launch the Kaaavalan AI Textual TUI."""
    app = KaavalanTUIApp()
    app.run()


if __name__ == "__main__":
    run_tui()
