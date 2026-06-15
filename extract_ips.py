#!/usr/bin/env python3
"""
IP extractor — deduplicated IPv4 / IPv6 extraction from arbitrary text.
- IPv4 listed first, IPv6 second; each deduplicated, preserving first-seen order.
- Supports: interactive paste (end/END to finish), pipe, redirect, file args.
"""
__author__ = "c3nl1n"
__license__ = "MIT"

import sys
import re
import ipaddress
import subprocess
import ctypes

def normalize_v6_candidate(token: str) -> str | None:
    """Normalize candidate to compressed IPv6, or return None on failure."""
    if '%' in token:
        token = token.split('%')[0]          # drop scope ID
    try:
        return ipaddress.IPv6Address(token).compressed
    except ValueError:
        pass
    # Handle embedded IPv4 with leading zeros, e.g. ::ffff:192.168.001.001
    if '.' in token and ':' in token:
        last_colon = token.rfind(':')
        possible_v4 = token[last_colon+1:]
        v4_match = re.fullmatch(
            r'(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.'
            r'(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.'
            r'(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.'
            r'(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\Z',
            possible_v4
        )
        if v4_match:
            fixed = token[:last_colon+1] + v4_match.group()
            try:
                return ipaddress.IPv6Address(fixed).compressed
            except ValueError:
                pass
    return None

def _read_clipboard_windows() -> str:
    """Read text from Windows clipboard via Win32 API (stdlib only, no deps)."""
    try:
        CF_TEXT = 1
        GMEM_MOVEABLE = 2
        user32 = ctypes.windll.user32
        kernel32 = ctypes.windll.kernel32

        if not user32.OpenClipboard(0):
            return ''

        if not user32.IsClipboardFormatAvailable(CF_TEXT):
            user32.CloseClipboard()
            return ''

        handle = user32.GetClipboardData(CF_TEXT)
        if not handle:
            user32.CloseClipboard()
            return ''

        ptr = kernel32.GlobalLock(handle)
        if not ptr:
            user32.CloseClipboard()
            return ''

        try:
            # CF_TEXT uses the system ANSI code page (e.g. GBK on Chinese Windows)
            data = ctypes.c_char_p(ptr).value
            if data is None:
                return ''
            return data.decode('gbk', errors='replace')
        finally:
            kernel32.GlobalUnlock(handle)
            user32.CloseClipboard()
    except Exception:
        return ''


def get_input_text():
    """Get input: file args, pipe/redirect, clipboard (Windows), or interactive terminal.
    Returns (text, is_interactive)."""
    # 1. file paths on command line (skip flags)
    file_args = [a for a in sys.argv[1:] if not a.startswith('-')]
    if file_args:
        all_text = []
        for path in file_args:
            with open(path, 'r', encoding='utf-8') as f:
                all_text.append(f.read())
        return '\n'.join(all_text), False

    # 2. pipe or redirect
    if not sys.stdin.isatty():
        return sys.stdin.read(), False

    # 3. On Windows, try clipboard auto-read (fixes cmd paste issues)
    if sys.platform == 'win32':
        cb_text = _read_clipboard_windows()
        if cb_text.strip():
            print(f"[Auto-read {len(cb_text)} chars from clipboard]", file=sys.stderr)
            return cb_text, False

    # 4. interactive fallback: read line by line until 'end' / 'END' / EOF
    print("Paste text, then type end (or END) on a blank line to finish:", file=sys.stderr)
    lines = []
    while True:
        try:
            line = input()
        except EOFError:
            break
        if line.strip().lower() == 'end':
            break
        lines.append(line)
    return '\n'.join(lines), True

USAGE = """Usage: python extract_ips.py [-h] [-c] [file ...]

Extract deduplicated IPv4 and IPv6 addresses from text.

Modes:
  python extract_ips.py                 Interactive paste (type "end" to finish)
  python extract_ips.py -c              Interactive + auto-copy to clipboard
  cat log.txt | python extract_ips.py   Pipe / redirect
  python extract_ips.py file.log        Read from file(s)

Options:
  -h, --help       Show this message
  -c, --clipboard  Copy results to clipboard"""

def main():
    if '-h' in sys.argv or '--help' in sys.argv:
        print(USAGE)
        return

    # clipboard mode via -c / --clipboard flag
    copy_mode = '-c' in sys.argv or '--clipboard' in sys.argv

    # interactive mode selection (only when no flags and no files, and in terminal)
    files = [a for a in sys.argv[1:] if not a.startswith('-')]
    if not files and sys.stdin.isatty() and not copy_mode:
        print("Mode: [0] output only  [1] output + copy to clipboard  (default: 0)",
              file=sys.stderr, end=' ')
        try:
            choice = input().strip()
            copy_mode = (choice == '1')
        except EOFError:
            pass

    while True:
        text, is_interactive = get_input_text()

        if not text.strip():
            if is_interactive:
                print("No IPs found.", file=sys.stderr)
                try:
                    input()
                except EOFError:
                    pass
            break

        # Strict IPv4 regex (no leading zeros)
        ipv4_pat = re.compile(
            r'\b((?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\.){3}'
            r'(?:25[0-5]|2[0-4][0-9]|1[0-9]{2}|[1-9][0-9]|[0-9])\b'
        )
        v4_list = []
        seen_v4 = set()
        for m in ipv4_pat.finditer(text):
            ip = m.group()
            if ip not in seen_v4:
                seen_v4.add(ip)
                v4_list.append(ip)

        # IPv6 candidates: contiguous hex/colon/dot segments
        candidates = re.split(r'[^0-9a-fA-F:.%]+', text)
        v6_list = []
        seen_v6 = set()
        for tok in candidates:
            tok = tok.strip('.')
            if not tok or ':' not in tok:
                continue
            # skip bare IPv4
            if re.fullmatch(ipv4_pat, tok):
                continue
            norm = normalize_v6_candidate(tok)
            if norm and norm not in seen_v6:
                seen_v6.add(norm)
                v6_list.append(norm)

        # Output: all IPv4 then all IPv6, each deduplicated
        out = '\n'.join(v4_list + v6_list)
        print(out)

        print(f"Found {len(v4_list)} IPv4, {len(v6_list)} IPv6", file=sys.stderr)

        if copy_mode and out:
            try:
                if sys.platform == 'darwin':
                    subprocess.run(['pbcopy'], input=out, text=True)
                elif sys.platform == 'win32':
                    subprocess.run(['clip'], input=out, text=True)
                else:  # linux
                    for cmd in (['wl-copy'], ['xclip', '-selection', 'clipboard']):
                        if subprocess.run(['which', cmd[0]],
                                          capture_output=True).returncode == 0:
                            subprocess.run(cmd, input=out, text=True)
                            break
                print("[copied to clipboard]", file=sys.stderr)
            except Exception:
                pass

        if not is_interactive:
            break

        print("Again? [Y/n]: ", end='', file=sys.stderr)
        try:
            resp = input().strip().lower()
        except EOFError:
            print(file=sys.stderr)
            break
        if resp == 'n':
            break

if __name__ == '__main__':
    main()