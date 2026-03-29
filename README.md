<div align="center">

```
██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗ █████╗ ██╗
██╔══██╗██╔════╝██╔════╝██╔═══██╗████╗  ██║██╔══██╗██║
██████╔╝█████╗  ██║     ██║   ██║██╔██╗ ██║███████║██║
██╔══██╗██╔══╝  ██║     ██║   ██║██║╚██╗██║██╔══██║██║
██║  ██║███████╗╚██████╗╚██████╔╝██║ ╚████║██║  ██║██║
╚═╝  ╚═╝╚══════╝ ╚═════╝ ╚═════╝ ╚═╝  ╚═══╝╚═╝  ╚═╝╚═╝
```

# ReconAI 🔍

### AI-Powered Automated Reconnaissance Tool

[![Python](https://img.shields.io/badge/Python-3.8%2B-blue?style=for-the-badge&logo=python)](https://python.org)
[![Ollama](https://img.shields.io/badge/Ollama-Local%20AI-black?style=for-the-badge)](https://ollama.com)
[![Nmap](https://img.shields.io/badge/Nmap-Port%20Scanner-orange?style=for-the-badge)](https://nmap.org)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](LICENSE)
[![Platform](https://img.shields.io/badge/Platform-Kali%20Linux-blue?style=for-the-badge&logo=linux)](https://kali.org)

> **Automate the reconnaissance phase of penetration testing using local AI — no API keys, no subscriptions, no data leaves your machine.**

</div>

---

## 📌 What is ReconAI?

ReconAI combines **Nmap port scanning** with a **locally running AI model (via Ollama)** to automatically:

- Discover open ports and running services
- Identify known vulnerabilities with **CVE IDs and CVSS scores**
- Suggest **Metasploit modules** and **ExploitDB** entries
- Generate a full **attack chain** with step-by-step commands
- Save a complete **penetration testing report**
- Let you ask **follow-up questions** interactively

All processing is done **100% locally** — no internet needed after setup, no data sent to any server.

---

## 🖥️ Demo

```
  ██████╗ ███████╗ ██████╗ ██████╗ ███╗   ██╗ █████╗ ██╗
  ...

  ✔  nmap          Nmap version 7.94SVN
  ✔  Ollama        Service is running
  ✔  Model         'tinyllama' is ready

  [1/5] Target
        Enter target » 192.168.1.1

  [2/5] Scan Profile
  #   Profile            Description                                       Est. Time
  1   Quick Scan         Top 100 ports, fast, basic version detection      ~30 sec
  2   Standard Scan      Top 1000 ports + default scripts + versions       ~2 min
  ...

  Scanning 192.168.1.1 ...

  PORT     PROTO   STATE   SERVICE   VERSION
  22/tcp   tcp     open    ssh       OpenSSH 7.4
  80/tcp   tcp     open    http      Apache 2.4.6
  3306/tcp tcp     open    mysql     MySQL 5.7.31

  AI Security Report ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

  ## 1. SERVICES OVERVIEW
  ...
  ## 2. VULNERABILITY ANALYSIS
  CVE-2021-41773 — CVSS 9.8 Critical — Apache Path Traversal
  ...
  ## 3. AVAILABLE EXPLOITS
  Metasploit: exploit/multi/http/apache_normalize_path_rce
  ExploitDB: EDB-ID: 50383
  ...
```

---

## ⚙️ Features

| Feature | Description |
|---|---|
| 🔍 **Smart Recon** | Guided Nmap scanning with 6 built-in profiles |
| 🤖 **Local AI Analysis** | Vulnerability analysis using Ollama — fully offline |
| 🧾 **CVE Mapping** | Maps services to known CVEs with CVSS scores |
| 💣 **Exploit Finder** | Suggests Metasploit modules and ExploitDB entries |
| 💬 **Interactive Q&A** | Ask follow-up questions about scan results |
| 📄 **Report Generation** | Saves full report with timestamp to `./recon_reports/` |
| 🔒 **Privacy First** | Zero data leaves your machine |
| 🖥️ **Low RAM Support** | Works with models as small as 600MB (tinyllama) |

---

## 🧰 Requirements

| Requirement | Install |
|---|---|
| Python 3.8+ | Pre-installed on Kali |
| Nmap | `sudo apt install nmap -y` |
| Ollama | `curl -fsSL https://ollama.com/install.sh \| bash` |
| pip packages | `pip install ollama rich` |

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone https://github.com/yourusername/recon-ai.git
cd recon-ai
```

### 2. Install Nmap

```bash
sudo apt install nmap -y
```

### 3. Install Ollama

```bash
curl -fsSL https://ollama.com/install.sh | bash
```

### 4. Pull an AI Model

Choose a model based on your available RAM:

| Model | Download Size | Min RAM | Recommended For |
|---|---|---|---|
| `tinyllama` | ~600 MB | 1 GB | Low-end systems ✅ |
| `gemma:2b` | ~1.5 GB | 2 GB | Mid-range systems ✅ |
| `phi3:mini` | ~2.2 GB | 3 GB | Better quality ✅ |
| `mistral` | ~4.4 GB | 6 GB | High-end systems ✅ |
| `llama3` | ~4.7 GB | 8 GB | Best quality ✅ |

```bash
# Recommended for most systems (low RAM):
ollama pull tinyllama

# If you have 6GB+ RAM:
ollama pull mistral
```

### 5. Set Up Python Environment

```bash
# Create virtual environment (recommended on Kali)
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install ollama rich
```

---

## 🎮 Usage

### Start Ollama (in a separate terminal)

```bash
ollama serve
```

### Run ReconAI

```bash
# Default (uses mistral model)
python3 recon_ai.py

# ✅ Low RAM systems — use tinyllama
python3 recon_ai.py --model tinyllama

# Use a specific model
python3 recon_ai.py --model phi3:mini
python3 recon_ai.py --model gemma:2b

# Skip saving the report
python3 recon_ai.py --model tinyllama --no-save

# Show version
python3 recon_ai.py --version
```

### Available Flags

```
usage: recon_ai [-h] [--model MODEL] [--no-save] [--version]

options:
  -h, --help       Show this help message and exit
  --model MODEL    Ollama model to use (default: mistral)
  -m MODEL         Short form of --model
  --no-save        Skip saving report to disk
  --version        Show version and exit
```

---

## 📋 Scan Profiles

| # | Profile | Nmap Flags | Time |
|---|---|---|---|
| 1 | Quick Scan | `-F -sV --open` | ~30 sec |
| 2 | Standard Scan | `-sV -sC --open` | ~2 min |
| 3 | Full Port Scan | `-p- -sV --open` | ~15 min |
| 4 | Stealth SYN Scan | `-sS -sV --open` | ~2 min |
| 5 | Aggressive Scan | `-A -sV -sC -O --open` | ~5 min |
| 6 | Vuln Script Scan | `-sV --script=vuln --open` | ~10 min |
| 7 | Custom | Your own flags | varies |

---

## 📁 Report Output

Reports are saved to `./recon_reports/` with this format:

```
recon_reports/
└── recon_192_168_1_1_20240329_142500.txt
```

Each report includes:
- Scan metadata (target, profile, timestamp, model used)
- Open ports summary table
- Full Nmap raw output
- Complete AI vulnerability analysis (CVEs, exploits, attack chain)
- Remediation recommendations

---

## 🔧 Troubleshooting

### ❌ `externally-managed-environment` error
```bash
# Use a virtual environment
python3 -m venv venv
source venv/bin/activate
pip install ollama rich
```

### ❌ Model requires more memory than available
```bash
# Switch to a smaller model
python3 recon_ai.py --model tinyllama
```

### ❌ Ollama not running
```bash
# Start Ollama in a separate terminal
ollama serve
```

### ❌ Model not found
```bash
# List downloaded models
ollama list

# Pull the model you want to use
ollama pull tinyllama
```

### ❌ Nmap requires root for certain scans
```bash
# Run with sudo for SYN/OS detection scans
sudo python3 recon_ai.py --model tinyllama
```

---

## 🗂️ Project Structure

```
recon-ai/
├── recon_ai.py        # Main tool
├── README.md          # This file
├── requirements.txt   # Python dependencies
├── LICENSE            # MIT License
└── recon_reports/     # Generated reports (auto-created)
```

---

## 📦 requirements.txt

```
ollama
rich
```

---

## ⚠️ Legal Disclaimer

> This tool is intended **strictly for authorized penetration testing and educational purposes only**.
>
> - Only scan systems you **own** or have **explicit written permission** to test.
> - Unauthorized scanning is **illegal** under the Computer Fraud and Abuse Act (CFAA) and similar laws worldwide.
> - The authors of ReconAI assume **no liability** for any misuse or damage caused by this tool.
> - Use responsibly. Hack ethically.

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Commit your changes: `git commit -m "Add my feature"`
4. Push to the branch: `git push origin feature/my-feature`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

Made with ❤️ for the ethical hacking and CTF community

⭐ **Star this repo if you found it useful!** ⭐

</div>
