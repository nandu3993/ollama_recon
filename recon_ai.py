#!/usr/bin/env python3
"""
╔══════════════════════════════════════════════════════════════════╗
║                                                                  ║
║   ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗ █████╗ ██╗       ║
║   ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║██╔══██╗██║       ║
║   ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║███████║██║       ║
║   ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║██╔══██║██║       ║
║   ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║██║  ██║██║       ║
║   ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝       ║
║                                                                  ║
║        AI-Powered Automated Reconnaissance Tool v1.0             ║
║        Powered by Ollama (Local LLM) + Nmap                      ║
║                                                                  ║
╠══════════════════════════════════════════════════════════════════╣
║  License  : MIT                                                  ║
║  WARNING  : For authorized penetration testing ONLY              ║
╚══════════════════════════════════════════════════════════════════╝

DESCRIPTION:
    ReconAI automates the reconnaissance phase of penetration testing
    by combining Nmap port scanning with local AI-powered vulnerability
    analysis. All processing is done locally — no data leaves your machine.

FEATURES:
    - Interactive target configuration with guided prompts
    - Multiple Nmap scan profiles (Quick, Full, Stealth, Aggressive, Custom)
    - AI-powered vulnerability identification with CVE mappings
    - Exploit suggestions (Metasploit, ExploitDB, manual techniques)
    - Interactive Q&A follow-up session
    - Detailed report generation

REQUIREMENTS:
    - Python 3.8+
    - Nmap       : sudo apt install nmap
    - Ollama     : curl -fsSL https://ollama.com/install.sh | bash
    - Packages   : pip install ollama rich

USAGE:
    python3 recon_ai.py                    # Interactive mode
    python3 recon_ai.py --model llama3     # Use a different model
    python3 recon_ai.py --no-save          # Skip saving report
    python3 recon_ai.py --help             # Show help

LEGAL DISCLAIMER:
    This tool is intended for authorized security testing and educational
    purposes only. Unauthorized scanning or exploitation of systems is
    illegal and unethical. The authors assume no liability for misuse.
"""

# ══════════════════════════════════════════════════════════════════
# IMPORTS
# ══════════════════════════════════════════════════════════════════

import argparse
import os
import re
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

try:
    import ollama
except ImportError:
    print("\n[!] Error: 'ollama' package not found.")
    print("    Fix: pip install ollama\n")
    sys.exit(1)

try:
    from rich.align import Align
    from rich.columns import Columns
    from rich.console import Console
    from rich.panel import Panel
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.prompt import Confirm, Prompt
    from rich.rule import Rule
    from rich.table import Table
    from rich.theme import Theme
except ImportError:
    print("\n[!] Error: 'rich' package not found.")
    print("    Fix: pip install rich\n")
    sys.exit(1)


# ══════════════════════════════════════════════════════════════════
# CONFIGURATION
# ══════════════════════════════════════════════════════════════════

VERSION       = "1.0.0"
DEFAULT_MODEL = "mistral"
OUTPUT_DIR    = Path("./recon_reports")

CUSTOM_THEME = Theme({
    "success":   "bold green",
    "warning":   "bold yellow",
    "error":     "bold red",
    "info":      "bold cyan",
    "highlight": "bold magenta",
})

console = Console(theme=CUSTOM_THEME)


# ══════════════════════════════════════════════════════════════════
# AI SYSTEM PROMPT
# ══════════════════════════════════════════════════════════════════

AI_SYSTEM_PROMPT = """You are an elite penetration tester and vulnerability researcher with 20+ years of experience in offensive security.

Your role is to analyze Nmap scan results and provide a comprehensive security assessment.

Always structure your response EXACTLY as follows:

## 1. SERVICES OVERVIEW
List every open port with its service and version. Note anything unusual.

## 2. VULNERABILITY ANALYSIS
For each service found, list:
- CVE ID (e.g. CVE-2021-44228)
- CVSS Score (e.g. 9.8 Critical)
- Description of the vulnerability
- Affected versions

## 3. AVAILABLE EXPLOITS
For each vulnerability:
- Metasploit module path (e.g. exploit/multi/handler)
- ExploitDB ID (e.g. EDB-ID: 50064)
- Manual exploit commands where applicable

## 4. ATTACK CHAIN
Provide a step-by-step attack path from initial access to privilege escalation.
Include actual tool commands.

## 5. RISK RATING
Overall risk: CRITICAL / HIGH / MEDIUM / LOW with justification.

## 6. REMEDIATION
For each finding, provide specific remediation steps.

Be extremely specific, technical, and actionable. Include real commands and real CVE IDs."""


# ══════════════════════════════════════════════════════════════════
# BANNER
# ══════════════════════════════════════════════════════════════════

def print_banner():
    """Display the application banner."""
    console.print()
    console.print(r"""[bold red]
  ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗ █████╗ ██╗
  ██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║██╔══██╗██║
  ██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║███████║██║
  ██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║██╔══██║██║
  ██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║██║  ██║██║
  ╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝[/bold red]""")

    console.print(Align.center(
        "[bold yellow]AI-Powered Automated Reconnaissance Tool[/bold yellow]"
    ))
    console.print(Align.center(
        f"[dim]v{VERSION}  |  Powered by Ollama + Nmap  |  100%% Local — Zero Data Leaks[/dim]"
    ))
    console.print(Align.center(
        "[dim red]⚠   For authorized penetration testing only   ⚠[/dim red]"
    ))
    console.print()


# ══════════════════════════════════════════════════════════════════
# OLLAMA MODEL DETECTION (compatible with all library versions)
# ══════════════════════════════════════════════════════════════════

def get_ollama_models() -> list:
    """
    Retrieve available Ollama models.
    Handles all known API response formats across different library versions.
    """
    try:
        response = ollama.list()

        # New API: response is an object with a .models attribute
        if hasattr(response, 'models'):
            models = response.models
            if not models:
                return []
            # Each model may have .model or .name
            names = []
            for m in models:
                if hasattr(m, 'model'):
                    names.append(m.model)
                elif hasattr(m, 'name'):
                    names.append(m.name)
                else:
                    names.append(str(m))
            return names

        # Old API: response is a plain dict
        if isinstance(response, dict):
            models = response.get('models', [])
            names = []
            for m in models:
                if isinstance(m, dict):
                    names.append(m.get('model') or m.get('name', ''))
                else:
                    names.append(str(m))
            return names

        return []

    except Exception:
        return []


# ══════════════════════════════════════════════════════════════════
# DEPENDENCY CHECKER
# ══════════════════════════════════════════════════════════════════

def check_dependencies(model_name: str) -> bool:
    """Check all required dependencies and report status."""
    console.print(Rule("[info]Dependency Check[/info]"))
    console.print()

    all_ok = True

    # ── Nmap ──────────────────────────────────────────────────────
    nmap_result = subprocess.run(["which", "nmap"], capture_output=True)
    if nmap_result.returncode == 0:
        ver_result = subprocess.run(["nmap", "--version"], capture_output=True, text=True)
        ver_line = ver_result.stdout.splitlines()[0] if ver_result.stdout else "unknown version"
        console.print(f"  [success]✔[/success]  nmap          [dim]{ver_line}[/dim]")
    else:
        console.print("  [error]✘[/error]  nmap          [error]Not found[/error]")
        console.print("             [dim]Fix: sudo apt install nmap -y[/dim]")
        all_ok = False

    # ── Ollama service ────────────────────────────────────────────
    try:
        ollama.list()
        console.print("  [success]✔[/success]  Ollama        [dim]Service is running[/dim]")
    except Exception:
        console.print("  [error]✘[/error]  Ollama        [error]Service not running[/error]")
        console.print("             [dim]Fix: ollama serve  (in a separate terminal)[/dim]")
        console.print()
        return False

    # ── Model availability ────────────────────────────────────────
    available = get_ollama_models()
    matched   = any(model_name in name for name in available)

    if matched:
        console.print(f"  [success]✔[/success]  Model         [dim]'{model_name}' is ready[/dim]")
    else:
        if available:
            console.print(
                f"  [warning]⚠[/warning]  Model         [warning]'{model_name}' not found[/warning]"
            )
            console.print(
                f"             [dim]Available models: {', '.join(available)}[/dim]"
            )
        else:
            console.print(
                f"  [warning]⚠[/warning]  Model         [warning]No models found[/warning]"
            )
        console.print(f"             [dim]Fix: ollama pull {model_name}[/dim]")

        console.print()
        proceed = Confirm.ask(
            f"  Model '{model_name}' not detected. Proceed anyway?",
            default=False
        )
        if not proceed:
            all_ok = False

    console.print()
    return all_ok


# ══════════════════════════════════════════════════════════════════
# SCAN PROFILES
# ══════════════════════════════════════════════════════════════════

SCAN_PROFILES = {
    "1": {
        "name":  "Quick Scan",
        "flags": "-F -sV --open",
        "desc":  "Top 100 ports, fast, basic version detection",
        "time":  "~30 sec",
    },
    "2": {
        "name":  "Standard Scan",
        "flags": "-sV -sC --open",
        "desc":  "Top 1000 ports + default scripts + versions",
        "time":  "~2 min",
    },
    "3": {
        "name":  "Full Port Scan",
        "flags": "-p- -sV --open",
        "desc":  "All 65535 ports — thorough, slow",
        "time":  "~15 min",
    },
    "4": {
        "name":  "Stealth SYN Scan",
        "flags": "-sS -sV --open",
        "desc":  "SYN scan, less detectable (requires root)",
        "time":  "~2 min",
    },
    "5": {
        "name":  "Aggressive Scan",
        "flags": "-A -sV -sC -O --open",
        "desc":  "OS detection + version + scripts + traceroute",
        "time":  "~5 min",
    },
    "6": {
        "name":  "Vuln Script Scan",
        "flags": "-sV --script=vuln --open",
        "desc":  "Runs Nmap vulnerability detection scripts",
        "time":  "~10 min",
    },
    "7": {
        "name":  "Custom",
        "flags": "",
        "desc":  "Enter your own Nmap flags manually",
        "time":  "varies",
    },
}


def display_scan_menu():
    """Render scan profile options as a formatted table."""
    table = Table(
        show_header=True,
        header_style="bold cyan",
        border_style="dim",
        box=None,
        padding=(0, 2),
    )
    table.add_column("#",        style="bold yellow", width=4)
    table.add_column("Profile",  style="bold white",  width=20)
    table.add_column("Description",                   width=48)
    table.add_column("Est. Time", style="dim cyan",   width=12)

    for key, p in SCAN_PROFILES.items():
        table.add_row(key, p["name"], p["desc"], p["time"])

    console.print(table)


# ══════════════════════════════════════════════════════════════════
# TARGET CONFIGURATION
# ══════════════════════════════════════════════════════════════════

def gather_target_info(model_name: str) -> dict:
    """Interactively collect scan configuration from the user."""
    console.print(Rule("[info]Target Configuration[/info]"))
    console.print()

    # ── 1. Target ─────────────────────────────────────────────────
    console.print("  [bold cyan][1/5][/bold cyan] [bold]Target[/bold]")
    console.print("        Examples: 192.168.1.1 | 10.10.10.0/24 | example.com | 10.0.0.1-50")
    target = Prompt.ask("\n        Enter target").strip()
    if not target:
        console.print("[error]No target provided. Exiting.[/error]")
        sys.exit(1)

    # ── 2. Scan profile ───────────────────────────────────────────
    console.print()
    console.print("  [bold cyan][2/5][/bold cyan] [bold]Scan Profile[/bold]")
    console.print()
    display_scan_menu()
    console.print()

    choice = Prompt.ask(
        "        Select profile",
        choices=list(SCAN_PROFILES.keys()),
        default="2"
    )
    profile = dict(SCAN_PROFILES[choice])   # copy

    if choice == "7":
        custom_flags = Prompt.ask(
            "        Enter custom Nmap flags",
            default="-sV -p 80,443,22,21,3306,8080"
        )
        profile["flags"] = custom_flags

    # ── 3. Port range ─────────────────────────────────────────────
    console.print()
    console.print("  [bold cyan][3/5][/bold cyan] [bold]Port Range[/bold]")
    add_ports = Confirm.ask("        Specify a custom port range?", default=False)
    if add_ports:
        ports = Prompt.ask(
            "        Port range (e.g. 1-10000 or 22,80,443,8080)",
            default="1-10000"
        )
        profile["flags"] += f" -p {ports}"

    # ── 4. Timing ─────────────────────────────────────────────────
    console.print()
    console.print("  [bold cyan][4/5][/bold cyan] [bold]Scan Timing[/bold]")
    console.print("        T1=Paranoid (stealthy/slow)   T3=Normal   T5=Insane (fast/noisy)")
    timing = Prompt.ask(
        "        Timing template",
        choices=["1", "2", "3", "4", "5"],
        default="3"
    )
    profile["flags"] += f" -T{timing}"

    # ── 5. Output ─────────────────────────────────────────────────
    console.print()
    console.print("  [bold cyan][5/5][/bold cyan] [bold]Output[/bold]")
    save = Confirm.ask("        Save full report to file?", default=True)

    # ── Legal confirmation ─────────────────────────────────────────
    console.print()
    console.print(Panel(
        "[bold yellow]⚠  LEGAL AUTHORIZATION REQUIRED  ⚠[/bold yellow]\n\n"
        "You must have [bold]explicit written permission[/bold] to scan this target.\n"
        "Unauthorized scanning is [bold red]illegal[/bold red] under computer fraud laws worldwide.\n"
        "This tool is for [bold]authorized security testing and education only[/bold].",
        border_style="red",
        expand=False,
        padding=(1, 2),
    ))

    authorized = Confirm.ask(
        "\n  I confirm I am authorized to scan this target",
        default=False
    )
    if not authorized:
        console.print("\n[error]  Scan aborted. Only test systems you have authorization to scan.[/error]\n")
        sys.exit(0)

    console.print()
    return {
        "target":       target,
        "flags":        profile["flags"],
        "profile_name": profile["name"],
        "save_report":  save,
        "model":        model_name,
        "timing":       timing,
        "timestamp":    datetime.now(),
    }


# ══════════════════════════════════════════════════════════════════
# NMAP EXECUTION
# ══════════════════════════════════════════════════════════════════

def run_nmap(config: dict) -> str:
    """Execute Nmap with the configured options and return raw output."""
    target = config["target"]
    flags  = config["flags"]
    cmd    = f"nmap {flags} {target}"

    # Certain scan types require root privileges
    needs_root = any(f in flags for f in ["-sS", "-O", "-A"])
    if needs_root and os.geteuid() != 0:
        console.print(
            "  [warning]⚠  SYN/OS scan requires root privileges. Prepending sudo...[/warning]"
        )
        cmd = "sudo " + cmd

    console.print(Rule("[info]Nmap Scan[/info]"))
    console.print()
    console.print(f"  [dim]Profile :[/dim] [bold]{config['profile_name']}[/bold]")
    console.print(f"  [dim]Target  :[/dim] [bold]{target}[/bold]")
    console.print(f"  [dim]Command :[/dim] [dim]{cmd}[/dim]")
    console.print()

    with Progress(
        SpinnerColumn(style="cyan"),
        TextColumn("[cyan]{task.description}"),
        console=console,
        transient=True,
    ) as progress:
        task = progress.add_task(f"Scanning {target} ...", total=None)
        result = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        progress.update(task, completed=True)

    if result.returncode != 0 and not result.stdout.strip():
        console.print(f"\n[error]Nmap failed:[/error]\n{result.stderr.strip()}")
        sys.exit(1)

    nmap_output = result.stdout.strip()

    console.print(Panel(
        nmap_output,
        title="[bold green]Nmap Raw Output[/bold green]",
        border_style="green",
        padding=(1, 2),
    ))

    return nmap_output


# ══════════════════════════════════════════════════════════════════
# NMAP OUTPUT PARSER
# ══════════════════════════════════════════════════════════════════

def parse_open_ports(nmap_output: str) -> list:
    """Extract open port entries from Nmap output."""
    ports   = []
    pattern = re.compile(r'(\d+)/(tcp|udp)\s+(open\S*)\s+([\w\-\./]+)\s*(.*)')

    for line in nmap_output.splitlines():
        m = pattern.match(line.strip())
        if m:
            ports.append({
                "port":     m.group(1),
                "protocol": m.group(2),
                "state":    m.group(3),
                "service":  m.group(4),
                "version":  m.group(5).strip(),
            })

    return ports


def display_port_table(ports: list):
    """Render a rich table of discovered open ports."""
    console.print(Rule("[info]Open Ports Summary[/info]"))
    console.print()

    if not ports:
        console.print("  [dim]No open ports detected in scan output.[/dim]\n")
        return

    table = Table(
        title=f"[bold cyan]Discovered Services — {len(ports)} Open Port(s)[/bold cyan]",
        border_style="cyan",
        header_style="bold cyan",
        show_lines=True,
    )
    table.add_column("Port",    style="bold yellow", justify="right", width=8)
    table.add_column("Proto",   style="cyan",                         width=7)
    table.add_column("State",   style="bold green",                   width=10)
    table.add_column("Service", style="bold white",                   width=14)
    table.add_column("Version", style="dim white")

    for p in ports:
        table.add_row(
            p["port"],
            p["protocol"],
            p["state"],
            p["service"],
            p["version"] or "—",
        )

    console.print(Align.center(table))
    console.print()


# ══════════════════════════════════════════════════════════════════
# AI VULNERABILITY ANALYSIS
# ══════════════════════════════════════════════════════════════════

def run_ai_analysis(nmap_output: str, config: dict) -> str:
    """Send Nmap results to the local Ollama model and stream the response."""
    model  = config["model"]
    target = config["target"]

    prompt = (
        f"Perform a comprehensive penetration testing security analysis.\n"
        f"Target     : {target}\n"
        f"Scan Type  : {config['profile_name']}\n\n"
        f"NMAP OUTPUT:\n{nmap_output}\n\n"
        f"Follow your structured reporting format exactly."
    )

    console.print(Rule("[highlight]AI Vulnerability Analysis[/highlight]"))
    console.print()
    console.print(f"  [dim]Model  : {model}[/dim]")
    console.print(f"  [dim]Target : {target}[/dim]")
    console.print()

    full_response = ""

    try:
        # Brief pause so spinner is visible
        with Progress(
            SpinnerColumn(style="magenta"),
            TextColumn("[magenta]Sending results to local AI model..."),
            console=console,
            transient=True,
        ) as prog:
            prog.add_task("", total=None)
            time.sleep(0.8)

        console.print(Panel(
            "",
            title="[bold magenta]AI Security Report[/bold magenta]",
            border_style="magenta",
            subtitle="[dim]Streaming response...[/dim]",
        ))

        stream = ollama.chat(
            model=model,
            messages=[
                {"role": "system", "content": AI_SYSTEM_PROMPT},
                {"role": "user",   "content": prompt},
            ],
            stream=True,
        )

        for chunk in stream:
            token = chunk["message"]["content"]
            full_response += token
            console.print(token, end="", highlight=False)

        console.print("\n")

    except Exception as e:
        console.print(f"\n[error]AI analysis failed: {e}[/error]")
        console.print("[dim]Ensure Ollama is running:  ollama serve[/dim]")
        sys.exit(1)

    return full_response


# ══════════════════════════════════════════════════════════════════
# INTERACTIVE FOLLOW-UP SESSION
# ══════════════════════════════════════════════════════════════════

def interactive_session(nmap_output: str, ai_analysis: str, config: dict):
    """Launch an interactive AI Q&A session using the scan context."""
    console.print(Rule("[info]Interactive Q&A Session[/info]"))
    console.print()
    console.print("  Ask follow-up questions about the scan and vulnerabilities found.")
    console.print("  [dim]Type 'exit' to end  |  'clear' to reset conversation history[/dim]")
    console.print()

    history = [
        {"role": "system", "content": AI_SYSTEM_PROMPT},
        {
            "role": "user",
            "content": (
                f"Here is the Nmap scan output for target {config['target']}:\n\n"
                f"{nmap_output}"
            ),
        },
        {"role": "assistant", "content": ai_analysis},
    ]

    question_count = 0

    while True:
        try:
            question = Prompt.ask(
                f"\n  [bold yellow]Q{question_count + 1}[/bold yellow]"
            ).strip()
        except (EOFError, KeyboardInterrupt):
            break

        cmd = question.lower()

        if cmd in ("exit", "quit", "q", "done", "bye"):
            break

        if cmd == "clear":
            history = history[:3]
            question_count = 0
            console.print("  [dim]Conversation history cleared.[/dim]")
            continue

        if not question:
            continue

        history.append({"role": "user", "content": question})
        console.print()
        console.print("  [bold magenta]AI ›[/bold magenta] ", end="")

        reply = ""
        try:
            stream = ollama.chat(
                model=config["model"],
                messages=history,
                stream=True,
            )
            for chunk in stream:
                token = chunk["message"]["content"]
                reply += token
                console.print(token, end="", highlight=False)
            console.print()
            history.append({"role": "assistant", "content": reply})
            question_count += 1

        except Exception as e:
            console.print(f"\n  [error]Error: {e}[/error]")


# ══════════════════════════════════════════════════════════════════
# REPORT GENERATION
# ══════════════════════════════════════════════════════════════════

def save_report(
    nmap_output: str,
    ai_analysis: str,
    ports: list,
    config: dict,
) -> Path:
    """Write the complete recon report to a timestamped text file."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    ts          = config["timestamp"].strftime("%Y%m%d_%H%M%S")
    safe_target = re.sub(r"[^\w\-]", "_", config["target"])
    filepath    = OUTPUT_DIR / f"recon_{safe_target}_{ts}.txt"

    div  = "═" * 68
    div2 = "─" * 40

    with open(filepath, "w", encoding="utf-8") as f:
        # Header
        f.write(f"{div}\n")
        f.write("   ReconAI  —  Automated Penetration Testing Reconnaissance Report\n")
        f.write(f"{div}\n\n")

        # Metadata
        f.write("SCAN METADATA\n")
        f.write(f"{div2}\n")
        f.write(f"  Target        : {config['target']}\n")
        f.write(f"  Scan Profile  : {config['profile_name']}\n")
        f.write(f"  Nmap Flags    : {config['flags']}\n")
        f.write(f"  AI Model      : {config['model']}\n")
        f.write(f"  Date / Time   : {config['timestamp'].strftime('%Y-%m-%d %H:%M:%S')}\n")
        f.write(f"  Report File   : {filepath}\n\n")

        # Port summary
        f.write("OPEN PORTS SUMMARY\n")
        f.write(f"{div2}\n")
        if ports:
            f.write(f"  {'PORT':<10} {'PROTO':<8} {'STATE':<12} {'SERVICE':<16} VERSION\n")
            f.write(f"  {'─'*8:<10} {'─'*6:<8} {'─'*10:<12} {'─'*14:<16} {'─'*20}\n")
            for p in ports:
                f.write(
                    f"  {p['port']:<10} {p['protocol']:<8} {p['state']:<12}"
                    f" {p['service']:<16} {p['version']}\n"
                )
        else:
            f.write("  No open ports detected.\n")
        f.write("\n")

        # Raw nmap
        f.write("NMAP RAW OUTPUT\n")
        f.write(f"{div2}\n")
        f.write(nmap_output)
        f.write("\n\n")

        # AI analysis
        f.write("AI VULNERABILITY ANALYSIS\n")
        f.write(f"{div2}\n")
        f.write(ai_analysis)
        f.write("\n\n")

        # Footer
        f.write(f"{div}\n")
        f.write("LEGAL DISCLAIMER\n")
        f.write(f"{div2}\n")
        f.write(
            "This report was generated for authorized security testing purposes only.\n"
            "Unauthorized access to computer systems is illegal under local and\n"
            "international law. The ReconAI project assumes no liability for misuse.\n"
        )
        f.write(f"{div}\n")

    return filepath


# ══════════════════════════════════════════════════════════════════
# ARGUMENT PARSER
# ══════════════════════════════════════════════════════════════════

def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        prog="recon_ai",
        description="ReconAI — AI-Powered Automated Reconnaissance Tool",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog=(
            "Examples:\n"
            "  python3 recon_ai.py\n"
            "  python3 recon_ai.py --model llama3\n"
            "  python3 recon_ai.py --model codellama --no-save\n"
        ),
    )
    parser.add_argument(
        "--model", "-m",
        default=DEFAULT_MODEL,
        metavar="MODEL",
        help=f"Ollama model to use for analysis (default: {DEFAULT_MODEL})",
    )
    parser.add_argument(
        "--no-save",
        action="store_true",
        help="Skip saving the report to disk",
    )
    parser.add_argument(
        "--version", "-v",
        action="version",
        version=f"ReconAI v{VERSION}",
    )
    return parser.parse_args()


# ══════════════════════════════════════════════════════════════════
# ENTRY POINT
# ══════════════════════════════════════════════════════════════════

def main():
    args = parse_args()

    print_banner()

    # 1. Dependency check
    if not check_dependencies(args.model):
        console.print("[error]Please resolve the issues above, then re-run the tool.[/error]\n")
        sys.exit(1)

    # 2. Interactive configuration
    config = gather_target_info(args.model)
    if args.no_save:
        config["save_report"] = False

    # 3. Run Nmap
    nmap_output = run_nmap(config)

    # 4. Parse and display port table
    ports = parse_open_ports(nmap_output)
    display_port_table(ports)

    if not ports:
        console.print(
            "  [warning]⚠  No open ports parsed. "
            "AI analysis will still run but may have limited findings.[/warning]\n"
        )

    # 5. AI vulnerability analysis
    ai_analysis = run_ai_analysis(nmap_output, config)

    # 6. Save report
    if config.get("save_report"):
        report_path = save_report(nmap_output, ai_analysis, ports, config)
        console.print(
            f"  [success]✔  Report saved →[/success] [dim]{report_path}[/dim]\n"
        )

    # 7. Optional follow-up Q&A
    console.print()
    do_followup = Confirm.ask("  Launch interactive Q&A session?", default=True)
    if do_followup:
        interactive_session(nmap_output, ai_analysis, config)

    # Done
    console.print()
    console.print(Rule("[success]Scan Complete[/success]"))
    console.print(Align.center(
        f"\n[dim]ReconAI v{VERSION}  |  Always hack ethically and with authorization.[/dim]\n"
    ))


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        console.print("\n\n[warning]  Interrupted. Exiting cleanly.[/warning]\n")
        sys.exit(0)
