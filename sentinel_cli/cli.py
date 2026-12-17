import sys
import argparse
from typing import Optional
import questionary
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown
from rich.prompt import Prompt
from rich.table import Table
from rich.align import Align

from sentinel_cli.config import (
    load_config,
    get_provider_key,
    set_provider_key,
    set_active_model,
    toggle_dry_run,
    update_stats,
    PROVIDERS_MODELS
)
from sentinel_cli.scrubber import scrub_sensitive_data, rehydrate_response
from sentinel_cli.optimizer import compress_prompt
from sentinel_cli.llm import generate_llm_response
from sentinel_cli.memory import ConversationMemory
from sentinel_cli.file_selector import inject_file_context, interactive_file_picker
from sentinel_cli.file_editor import apply_agentic_file_edits
from sentinel_cli.mcp_manager import load_mcp_config, toggle_mcp_server, add_custom_mcp_server

console = Console()
session_memory = ConversationMemory()
SHIELD_REVIEW_MODE = True  # World-First Pre-Flight Secret Shield Review Mode

KAAVALAN_ASCII = """
  ██╗  ██╗ █████╗  █████╗ ██╗   ██╗ █████╗ ██╗      █████╗ ███╗   ██╗
  ██║ ██╔╝██╔══██╗██╔══██╗██║   ██║██╔══██╗██║     ██╔══██╗████╗  ██║
  █████╔╝ ███████║███████║██║   ██║███████║██║     ███████║██╔██╗ ██║
  ██╔═██╗ ██╔══██║██╔══██║╚██╗ ██╔╝██╔══██║██║     ██╔══██║██║╚██╗██║
  ██║  ██╗██║  ██║██║  ██║ ╚████╔╝ ██║  ██║███████╗██║  ██║██║ ╚████║
  ╚═╝  ╚═╝╚═╝  ╚═╝╚═╝  ╚═╝  ╚═══╝  ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝╚═╝  ╚═══╝
"""

def print_centered_banner():
    console.clear()
    console.print(Align.center(f"[bold cyan]{KAAVALAN_ASCII}[/bold cyan]"))
    console.print(Align.center("[dim cyan]🛡️  KAAVALAN AI — Centered OpenCode Security Gateway & Multi-LLM Agent[/dim cyan]\n"))

def render_centered_status_bar():
    cfg = load_config()
    provider = cfg.get("active_provider", "google").upper()
    model = cfg.get("active_model", "gemini-2.5-flash")
    dry_state = "[bold yellow]ON[/bold yellow]" if cfg.get("dry_run", False) else "[bold green]OFF[/bold green]"
    shield_state = "[bold green]ON[/bold green]" if SHIELD_REVIEW_MODE else "[bold dim]OFF[/bold dim]"
    
    key_exists = bool(get_provider_key(cfg.get("active_provider", "google")))
    key_badge = "[bold green]✓ Configured[/bold green]" if key_exists else "[bold red]✗ Missing Key[/bold red]"

    status_str = f" [bold cyan]Build[/bold cyan]  ·  Provider: [bold magenta]{provider}[/bold magenta]  ·  Model: [bold green]{model}[/bold green]  ·  Shield Review: {shield_state}  ·  Dry-Run: {dry_state}  ·  Key: {key_badge} "
    console.print(Align.center(Panel(status_str, border_style="dim white", expand=False)))
    console.print(Align.center("[dim] 💡 Press [cyan]/menu[/cyan] (Ctrl+P) for Palette. Type [cyan]@file[/cyan] to select files. [cyan]ESC[/cyan] to cancel.[/dim]\n"))

def render_input_box() -> str:
    """Render a centered input box UI for asking questions."""
    input_panel = Panel(
        "[bold cyan]💬 Ask anything, type @file, or press /menu (Ctrl+P)...[/bold cyan]",
        border_style="cyan",
        expand=False
    )
    console.print(Align.center(input_panel))
    return Prompt.ask("[bold cyan]❯[/bold cyan]").strip()

def interactive_command_palette():
    """Arrow Key & Mouse interactive menu modal styled like OpenCode."""
    global SHIELD_REVIEW_MODE
    
    choices = [
        "📂 [1] Attach File Context        (Select workspace file @file)",
        "🔄 [2] Switch Model             (Google / OpenRouter / OpenAI)",
        "🔑 [3] Connect Provider Key      (Set API Keys)",
        "🛡️  [4] Toggle Pre-Flight Shield  (World-First Secret Review Modal)",
        "⚡ [5] Toggle Dry-Run            (Inspect payload locally)",
        "⚙️  [6] MCP Connections          (Preset MCP Servers & Tools)",
        "📊 [7] View Security Stats       (Secrets Redacted & Tokens Saved)",
        "🧹 [8] Clear Session & History   (Reset Context)",
        "⬅️  [9] Back to Chat             (Cancel & Close Menu)",
        "🚪 [10] Exit Session            (Close KAAVALAN AI)"
    ]

    action = questionary.select(
        "⚙️  KAAVALAN Command Palette (Use ▲/▼ Arrow Keys or Mouse, Press Enter):",
        choices=choices,
        style=questionary.Style([
            ('qmark', 'fg:#00ffff bold'),
            ('question', 'fg:#ffffff bold'),
            ('pointer', 'fg:#00ffff bold'),
            ('highlighted', 'fg:#00ffff bold bg:#112233'),
            ('selected', 'fg:#00ff00 bold'),
        ])
    ).ask()

    if not action or "[9]" in action:
        return

    if "[1]" in action:
        selected_file = interactive_file_picker()
        if selected_file:
            console.print(Align.center(f"[bold green]✓ Selected file: @{selected_file}[/bold green]"))
            user_instruction = Prompt.ask(f"[bold cyan]Instruction for @{selected_file} (or type 'cancel' to go back)[/bold cyan]").strip()
            if user_instruction and user_instruction.lower() not in ["cancel", "back", "/back", "/menu"]:
                execute_sentinel_prompt(f"@{selected_file} {user_instruction}")
    elif "[2]" in action:
        handle_model_select_interactive()
    elif "[3]" in action:
        handle_key_config_interactive()
    elif "[4]" in action:
        SHIELD_REVIEW_MODE = not SHIELD_REVIEW_MODE
        console.print(Align.center(f"[bold green]✓ Pre-Flight Secret Shield Review Mode is now {'ON' if SHIELD_REVIEW_MODE else 'OFF'}[/bold green]"))
    elif "[5]" in action:
        new_state = toggle_dry_run()
        console.print(Align.center(f"[bold yellow]✓ Dry-Run Mode is now {'ON' if new_state else 'OFF'}[/bold yellow]"))
    elif "[6]" in action:
        handle_mcp_interactive()
    elif "[7]" in action:
        handle_stats_command()
    elif "[8]" in action:
        session_memory.clear()
        print_centered_banner()
        console.print(Align.center("[bold green]✓ Session context & screen cleared.[/bold green]"))
    elif "[10]" in action:
        console.print(Align.center("[bold blue]Exiting KAAVALAN AI. Stay secure! 👋[/bold blue]"))
        sys.exit(0)

def handle_model_select_interactive():
    model_choices = []
    for category, info in PROVIDERS_MODELS.items():
        for m in info["models"]:
            model_choices.append(f"{category} :: {m}")
    model_choices.append("⬅️ Back to Menu")

    selected = questionary.select(
        "Select AI Provider & Model (Use ▲/▼ Arrow Keys):",
        choices=model_choices
    ).ask()

    if selected and "Back" not in selected:
        category, m_name = selected.split(" :: ")
        provider_code = PROVIDERS_MODELS[category]["provider"]
        set_active_model(provider_code, m_name)
        console.print(Align.center(f"[bold green]✓ Switched active model to {category} ({m_name})[/bold green]"))

def handle_key_config_interactive():
    provider = questionary.select(
        "Select Provider to Connect Key:",
        choices=["Google Gemini", "OpenRouter", "OpenAI", "⬅️ Back to Menu"]
    ).ask()

    if not provider or "Back" in provider:
        return

    prov_code = provider.split()[0].lower()
    key_val = questionary.password(f"Enter API Key for {provider}:").ask()
    if key_val and key_val.strip():
        set_provider_key(prov_code, key_val.strip())
        console.print(Align.center(f"[bold green]✓ API Key for {provider} saved to ~/.sentinel/config.json[/bold green]"))

def handle_mcp_interactive():
    mcp_cfg = load_mcp_config()
    servers = mcp_cfg.get("servers", [])
    
    choices = []
    for s in servers:
        status_badge = "🟢 Active" if s["status"] == "Active" else "⚪ Available"
        choices.append(f"{status_badge} :: {s['name']} ({s['description']})")
    
    choices.append("+ Add Custom MCP Server")
    choices.append("⬅️ Back to Menu")

    selected = questionary.select(
        "⚙️  MCP Connections (Select to Toggle Active Status):",
        choices=choices
    ).ask()

    if not selected or "Back" in selected:
        return

    if selected == "+ Add Custom MCP Server":
        s_name = questionary.text("MCP Server Name:").ask()
        s_url = questionary.text("MCP Server URL / Port:").ask()
        if s_name and s_url:
            add_custom_mcp_server(s_name, s_url)
            console.print(Align.center("[bold green]✓ Custom MCP Server added successfully![/bold green]"))
    else:
        server_name = selected.split(" :: ")[1].split(" (")[0]
        new_status = toggle_mcp_server(server_name)
        console.print(Align.center(f"[bold green]✓ Toggled '{server_name}' -> {'Active' if new_status else 'Available'}[/bold green]"))

def handle_stats_command():
    cfg = load_config()
    stats = cfg.get("stats", {})
    
    table = Table(title="📊 KAAVALAN Security & Optimization Stats", show_header=True, header_style="bold blue")
    table.add_column("Metric", style="cyan")
    table.add_column("Value", style="bold green")
    
    table.add_row("Total Prompts Processed", str(stats.get("total_prompts", 0)))
    table.add_row("Secrets Intercepted & Redacted", str(stats.get("secrets_redacted", 0)))
    table.add_row("Estimated Tokens Saved", str(stats.get("tokens_saved", 0)))
    
    console.print(Align.center(table))

def pre_flight_shield_modal(raw_prompt: str, scrubbed_prompt: str, vault: dict) -> bool:
    table = Table(show_header=True, header_style="bold yellow", expand=True)
    table.add_column("Raw Input", style="dim white")
    table.add_column("Shielded Cloud Payload", style="cyan")
    table.add_row(raw_prompt, scrubbed_prompt)

    vault_info = "\n".join([f"  🔒 {tag} -> [HIDDEN LOCAL SECRET]" for tag in vault.keys()]) if vault else "  ✓ No secrets detected"

    panel_content = (
        "[bold yellow]🛡️  PRE-FLIGHT SECRET SHIELD REVIEW[/bold yellow]\n"
        "[dim]Review the sanitized payload before sending to Cloud LLM:[/dim]\n\n"
        f"{vault_info}\n"
    )
    
    console.print(Align.center(Panel(panel_content, border_style="yellow")))
    console.print(Align.center(table))

    proceed = questionary.confirm("Approve & Transmit Shielded Payload?", default=True).ask()
    return proceed if proceed is not None else True

def execute_sentinel_prompt(user_input: str, dry_run_override: Optional[bool] = None, model_override: Optional[str] = None) -> None:
    cfg = load_config()
    provider = cfg.get("active_provider", "google")
    model = model_override or cfg.get("active_model", "gemini-2.5-flash")
    dry_run = dry_run_override if dry_run_override is not None else cfg.get("dry_run", False)

    # 1. Check for @filename context inclusion
    prompt_with_files, attached_files = inject_file_context(user_input)
    if attached_files:
        console.print(Align.center(f"[bold cyan]📎 Attached File Context:[/bold cyan] [green]{', '.join(attached_files)}[/green]"))

    # 2. Scrub secrets & PII
    scrubbed_prompt, vault = scrub_sensitive_data(prompt_with_files)
    
    # 3. Pre-Flight Secret Shield Modal (World-First Feature)
    if SHIELD_REVIEW_MODE and vault and not dry_run:
        approved = pre_flight_shield_modal(user_input, scrubbed_prompt, vault)
        if not approved:
            console.print(Align.center("[bold yellow]Transmission cancelled by user.[/bold yellow]"))
            return

    # 4. Compress prompt & optimize tokens
    optimized_prompt, metrics = compress_prompt(scrubbed_prompt)

    if vault:
        console.print(Align.center(Panel(
            f"[bold red]Secrets Shielded:[/bold red] {list(vault.keys())}\n"
            f"[dim]Local vault mapping kept strictly on your machine.[/dim]",
            title="🔒 PII & Secrets Intercepted",
            border_style="red"
        )))

    console.print(Align.center(
        f"[dim]Token Savings:[/dim] [green]{metrics['saved_percent']}% reduction[/green] ({metrics['saved_tokens_est']} tokens saved)"
    ))

    if dry_run:
        console.print(Align.center("[yellow]Dry-run mode active. Skipping cloud payload transmission.[/yellow]"))
        return

    # 5. Build multi-turn context from memory
    full_context_payload = session_memory.get_context_prompt(optimized_prompt)

    # 6. Fetch API Key & Call LLM
    api_key = get_provider_key(provider)
    if not api_key:
        console.print(Align.center(f"[bold red]Error: API Key missing for provider '{provider.upper()}'.[/bold red]"))
        console.print(Align.center("Press [cyan]/menu[/cyan] -> Option [3] to set your API Key."))
        return

    try:
        with console.status(f"[bold green]Transmitting payload securely to {provider.upper()} ({model})..."):
            raw_response = generate_llm_response(full_context_payload, api_key=api_key, provider=provider, model=model)
    except Exception as e:
        console.print(Align.center(f"[bold red]KAAVALAN Error:[/bold red] {e}"))
        return

    # 7. Check for agentic file edits in response
    cleaned_response, modified_files = apply_agentic_file_edits(raw_response)
    if modified_files:
        for mf in modified_files:
            console.print(Align.center(f"[bold green]✓ Agentic Action: Local File Updated -> {mf}[/bold green]"))

    # 8. Rehydrate secrets in final output
    final_output = rehydrate_response(cleaned_response, vault)
    
    # 9. Save to multi-turn conversation memory
    session_memory.add_user_message(optimized_prompt)
    session_memory.add_assistant_message(final_output)

    # 10. Record statistics
    update_stats(secrets_count=len(vault), tokens_saved=metrics['saved_tokens_est'])

    # Confident, Premium Centered Response Panel
    title_badge = f" 🛡️ KAAVALAN AGENTIC RESPONSE · {provider.upper()} ({model}) "
    console.print(Align.center(Panel(
        Markdown(final_output),
        title=f"[bold cyan]{title_badge}[/bold cyan]",
        border_style="cyan",
        expand=False
    )))

def handle_interactive_chat():
    print_centered_banner()
    render_centered_status_bar()

    while True:
        try:
            cmd = render_input_box()

            if not cmd:
                continue

            if cmd in ["/exit", "exit", "quit", ":q"]:
                console.print(Align.center("[bold blue]Exiting KAAVALAN AI. Stay safe & secure! 👋[/bold blue]"))
                break
            elif cmd in ["@file", "/file", "@"]:
                selected_file = interactive_file_picker()
                if selected_file:
                    console.print(Align.center(f"[bold green]✓ Selected file: @{selected_file}[/bold green]"))
                    user_instruction = Prompt.ask(f"[bold cyan]Instruction for @{selected_file} (or type 'cancel' to go back)[/bold cyan]").strip()
                    if user_instruction and user_instruction.lower() not in ["cancel", "back", "/back", "/menu"]:
                        execute_sentinel_prompt(f"@{selected_file} {user_instruction}")
            elif cmd in ["/menu", "/help", "ctrl+p", "/"]:
                interactive_command_palette()
                print_centered_banner()
                render_centered_status_bar()
            elif cmd in ["/model"]:
                handle_model_select_interactive()
                print_centered_banner()
                render_centered_status_bar()
            elif cmd in ["/key"]:
                handle_key_config_interactive()
                print_centered_banner()
                render_centered_status_bar()
            elif cmd in ["/dryrun"]:
                new_state = toggle_dry_run()
                console.print(Align.center(f"[bold yellow]✓ Dry-Run Mode is now {'ON' if new_state else 'OFF'}[/bold yellow]"))
                render_centered_status_bar()
            elif cmd in ["/stats"]:
                handle_stats_command()
            elif cmd in ["/clear"]:
                session_memory.clear()
                print_centered_banner()
                render_centered_status_bar()
            else:
                execute_sentinel_prompt(cmd)
        except (KeyboardInterrupt, EOFError):
            console.print(Align.center("\n[bold blue]Exiting KAAVALAN AI. Stay safe & secure! 👋[/bold blue]"))
            break

from sentinel_cli.tui import run_tui

def main():
    parser = argparse.ArgumentParser(description="KAAVALAN AI: OpenCode-style Modern TUI Security Gateway & Multi-LLM Agent")
    parser.add_argument("prompt", type=str, nargs="?", help="Raw prompt to sanitize and transmit, or 'tui' to launch interface")
    parser.add_argument("--dry-run", action="store_true", help="Inspect sanitized prompt locally without cloud transmission")
    parser.add_argument("--model", type=str, help="Override target AI model")
    parser.add_argument("--legacy", action="store_true", help="Launch previous fallback CLI loop instead of Textual TUI")
    
    args, unknown = parser.parse_known_args()

    if args.legacy:
        handle_interactive_chat()
    elif args.prompt and args.prompt.strip().lower() == "tui":
        run_tui()
    elif args.prompt:
        execute_sentinel_prompt(args.prompt, dry_run_override=args.dry_run, model_override=args.model)
    else:
        run_tui()

if __name__ == "__main__":
    main()
