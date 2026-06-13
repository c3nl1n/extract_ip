# extract_ips

Extract IPv4 and IPv6 addresses from arbitrary text — with deduplication, clipboard support, and cross-platform one-click launchers.

## Features

- Extracts **IPv4** and **IPv6** from any text
- **Deduplication** — each IP appears once, preserving first-seen order
- **Auto-copy** mode — results go straight to clipboard when done
- **Loop mode** — extract multiple batches in one session
- Three input modes: **interactive paste**, **pipe**, **file args**

## Requirements

- **Python 3.6+** (standard library only, no pip install needed)

## Quick Start

### Double-click (Windows / macOS)

| Platform | File | Action |
|----------|------|--------|
| Windows | `Run.bat` | Double-click → opens in PowerShell |
| macOS | `Run.command` | Double-click → opens in Terminal ¹ |

### Command line

```bash
# Interactive — paste text, type "end" to finish
python extract_ips.py

# Pipe
cat log.txt | python extract_ips.py

# File
python extract_ips.py access.log error.log
```

## Usage

```
$ python extract_ips.py
Mode: [0] output only  [1] output + copy to clipboard  (default: 0)
Paste text, then type end (or END) on a blank line to finish:
192.168.1.1
10.0.0.1
::1
end
192.168.1.1
10.0.0.1
::1
Again? [Y/n]:
```

- **Mode 0** (default) — print results only
- **Mode 1** — print results and auto-copy to clipboard
- **Again?** — press Enter to process another batch, `n` to exit
- **end** / **END** — finish pasting and start extraction

## Examples

```bash
# Extract from a log file, copy to clipboard
python extract_ips.py server.log
# (choose mode 1 when prompted)

# Chain with other tools
grep "ERROR" app.log | python extract_ips.py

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

| Platform | Method |
|----------|--------|
| macOS | `pbcopy` (built-in) |
| Windows | `clip` (built-in) |

## License

MIT

> ¹ If `Run.command` doesn't open when double-clicked after downloading, run:  
> `chmod +x Run.command`  
> This restores the execute permission that browsers or zip files may strip.
