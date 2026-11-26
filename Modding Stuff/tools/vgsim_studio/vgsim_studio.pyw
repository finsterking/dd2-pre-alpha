"""vgsim Studio: the window. Starts studio_server.py on a free local port and shows it in a native window (pywebview).

Opened by "Modding Stuff/vgsim Studio.cmd". Fight viewers open in their own windows. Closing the main window stops the
jobs it started (each one keeps the report it has written so far).
"""
from __future__ import annotations

import faulthandler
import sys
import traceback
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOG = HERE / "vgsim_studio.log"
sys.path.insert(0, str(HERE))
faulthandler.enable(open(LOG, "a", encoding="utf-8"))


class Bridge:
    """Things the page cannot do by itself inside the window."""

    def __init__(self):
        self.window = None

    def open_window(self, url, title="Fight viewer"):
        import webview
        webview.create_window(f"vgsim - {title}", url, width=1500, height=940, min_size=(900, 600),
                              background_color="#0b1020")
        return True

    def copy(self, text):
        """Win32 clipboard (CF_UNICODETEXT), safe from any thread."""
        import ctypes
        from ctypes import wintypes
        k32, u32 = ctypes.windll.kernel32, ctypes.windll.user32
        k32.GlobalAlloc.restype = wintypes.HGLOBAL
        k32.GlobalLock.restype = ctypes.c_void_p
        k32.GlobalLock.argtypes = [wintypes.HGLOBAL]
        u32.SetClipboardData.argtypes = [wintypes.UINT, wintypes.HANDLE]
        data = (text + "\0").encode("utf-16-le")
        h = k32.GlobalAlloc(0x0042, len(data))                 # GMEM_MOVEABLE | GMEM_ZEROINIT
        p = k32.GlobalLock(h)
        ctypes.memmove(p, data, len(data))
        k32.GlobalUnlock(h)
        if not u32.OpenClipboard(None):
            return False
        try:
            u32.EmptyClipboard()
            u32.SetClipboardData(13, h)                        # CF_UNICODETEXT
        finally:
            u32.CloseClipboard()
        return True


def main():
    import webview
    import studio_server as srv
    server = srv.serve(0)
    url = f"http://127.0.0.1:{server.server_address[1]}/"
    bridge = Bridge()
    window = webview.create_window("vgsim Studio", url, js_api=bridge, width=1480, height=940, min_size=(1100, 700),
                                   background_color="#080c1a")
    bridge.window = window

    def on_closed():
        srv.JOBS.stop_all()
    window.events.closed += on_closed
    webview.start()


if __name__ == "__main__":
    try:
        main()
    except Exception:                                  # noqa: BLE001 - a window app has nowhere else to say it
        with open(LOG, "a", encoding="utf-8") as f:
            f.write(traceback.format_exc())
        raise
