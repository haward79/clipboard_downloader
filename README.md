
# Overview

Clipboard Downloader watches your system clipboard and automatically downloads
image/video URLs it recognizes as soon as they're copied.

- Polls the clipboard every interval.
- When a copied string matches a known url pattern, it's queued for download and the clipboard is cleared.
- A background thread downloads queued URLs sequentially, saving each as a numbered file with auto extension inferred.
- Press `Ctrl+C` to stop.
- If any downloads are still queued, a warning is printed with the remaining count.

# Quick Start

```bash
# If python package pyperclip doesn't work properly,
# try to install xsel additionally
apt install xsel
```

```bash
# (optional) download dependencies
uv sync

# run main program
uv run python main.py <PIC_NO>
```
