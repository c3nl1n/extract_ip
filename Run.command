#!/bin/bash
cd "$(dirname "$0")"

SCRIPT="$(dirname "$0")/extract_ips.py"

if [ ! -f "$SCRIPT" ]; then
    echo "extract_ips.py not found. Place this file in the same folder as the script."
    read -p "Press Enter to close..."
    exit 1
fi

if ! command -v python3 &>/dev/null; then
    echo "python3 not found. Install Python or Xcode Command Line Tools."
    read -p "Press Enter to close..."
    exit 1
fi

# Capture this Terminal window so we can close it when done
WIN_ID=$(osascript -e 'tell app "Terminal" to id of front window' 2>/dev/null)

python3 "$SCRIPT"

# Close the window after the script exits
if [ -n "$WIN_ID" ]; then
    osascript -e "tell app \"Terminal\" to close window id $WIN_ID" 2>/dev/null
fi
