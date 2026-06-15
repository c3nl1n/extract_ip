# extract_ips

[![Python](https://img.shields.io/badge/python-3.10%2B-blue)](https://www.python.org/)
[![License](https://img.shields.io/badge/license-MIT-green)](./LICENSE)

Extract IPv4 and IPv6 addresses from arbitrary text — with deduplication, clipboard support, and cross-platform one-click launchers.

## Features

- Extracts **IPv4** and **IPv6** from any text
- **Deduplication** — each IP appears once, preserving first-seen order
- **Auto-copy** mode — results go straight to clipboard when done
- **Loop mode** — extract multiple batches in one session
- Three input modes: **interactive paste**, **pipe**, **file args**

## Requirements

- **Python 3.10+** (standard library only, no pip install needed)

## Quick Start

### Double-click (Windows / macOS)

| Platform | File | Action |
|----------|------|--------|
| Windows | `Run.bat` | Double-click → prefer PowerShell, fallback cmd |
| macOS | `Run.command` | Double-click → opens in Terminal ¹ |

### Command line

```bash
# Interactive — paste text, type "end" to finish
python extract_ips.py

# Pipe
cat log.txt | python extract_ips.py

# Pipe + auto-copy to clipboard
cat log.txt | python extract_ips.py -c

# File
python extract_ips.py access.log error.log
```

## Usage

```
$ python extract_ips.py -c
Paste text, then type end (or END) on a blank line to finish:
192.168.1.1
10.0.0.1
::1
end
192.168.1.1
10.0.0.1
::1
[copied to clipboard]
Found 2 IPv4, 1 IPv6
Again? [Y/n]:
```

- **`-c` / `--clipboard`** — auto-copy results to clipboard (skip mode prompt)
- **Without `-c`** — output only, then prompt for mode selection in interactive mode
- **Again?** — press Enter to process another batch, `n` to exit
- **end** / **END** — finish pasting and start extraction

## Examples

```bash
# Extract from a log file, copy to clipboard
python extract_ips.py -c server.log

# Chain with other tools, auto-copy
grep "ERROR" app.log | python extract_ips.py -c

# Process multiple files at once
python extract_ips.py /var/log/*.log
```

## Project Structure

```
extract_ips/
├── extract_ips.py      # Core script
├── Run.bat             # Windows double-click launcher
├── Run.command         # macOS double-click launcher
├── LICENSE             # MIT
└── README.md
```

## Cross-Platform Clipboard

| Platform | Read clipboard | Write clipboard |
|----------|---------------|-----------------|
| macOS | — | `pbcopy` (built-in) |
| Windows | Win32 API (auto, no deps) | `clip` (built-in) |

> On Windows, when launched via `Run.bat` with no files or pipe, the script
> will automatically read from clipboard — no need to paste manually.

## License

MIT

> ¹ If `Run.command` doesn't open when double-clicked after downloading, run:  
> `chmod +x Run.command`  
> This restores the execute permission that browsers or zip files may strip.
