"""Auto-refreshing frame loop for the slurm tools, built on rich.live.Live.

Every script keeps its own renderer; this module owns only the loop: redraw every
interval, space freezes the frame (so a mouse selection survives), q quits, and a
pipe gets whole frames appended instead of an in-place redraw.
"""

from __future__ import annotations

import select
import sys
import termios
import time
import tty
from typing import Callable

from rich.console import Console, Group, RenderableType
from rich.live import Live
from rich.text import Text

FOOTER = "space: pause   q: quit"
PAUSED_FOOTER = "paused - space to resume, q to quit"


def frame(body: Callable[[], RenderableType], paused: bool) -> RenderableType:
    """One screen: body() plus the key hint; a failing body becomes a red line."""
    try:
        content = body()
    except Exception as e:  # one bad fetch must not kill the loop
        content = Text(f"{type(e).__name__}: {e}", style="red")
    return Group(content, Text(PAUSED_FOOTER if paused else FOOTER, style="dim"))


def watch(console: Console, body: Callable[[], RenderableType], interval: float = 2.0) -> int:
    """Redraw body() every interval seconds; space freezes the frame, q quits."""
    if not (console.is_terminal and sys.stdin.isatty()):
        try:
            while True:
                console.print(frame(body, False))  # piped: append whole frames
                time.sleep(interval)
        except KeyboardInterrupt:
            return 0

    fd = sys.stdin.fileno()
    saved = termios.tcgetattr(fd)
    tty.setcbreak(fd)  # single-key input; ISIG stays on, so Ctrl-C still works
    paused = False
    try:
        # Live owns the cursor, the per-line erase and the last frame on exit.
        with Live(console=console, auto_refresh=False, vertical_overflow="visible") as live:
            live.update(frame(body, paused), refresh=True)
            deadline = time.time() + interval
            while True:
                if not paused and time.time() >= deadline:
                    live.update(frame(body, paused), refresh=True)
                    deadline = time.time() + interval
                if select.select([sys.stdin], [], [], 0.2)[0]:
                    key = sys.stdin.read(1)
                    if key in ("q", "Q"):
                        break
                    if key == " ":
                        paused = not paused
                        live.update(frame(body, paused), refresh=True)
    except KeyboardInterrupt:
        pass
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, saved)
    return 0
