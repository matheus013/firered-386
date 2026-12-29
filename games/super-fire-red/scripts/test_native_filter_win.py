"""Exercise the Windows SDL hotkey in an isolated process without global input."""
import ctypes as ct
from ctypes import wintypes as wt
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import time

user = ct.WinDLL("user32", use_last_error=True)
callback = ct.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
user.GetWindowTextW.argtypes = [wt.HWND, wt.LPWSTR, ct.c_int]
user.GetWindowThreadProcessId.argtypes = [wt.HWND, ct.POINTER(wt.DWORD)]
user.PostMessageW.argtypes = [wt.HWND, wt.UINT, wt.WPARAM, wt.LPARAM]


def find(process, suffix):
    deadline = time.monotonic() + 15
    matches = []

    @callback
    def visit(hwnd, _):
        pid = wt.DWORD()
        user.GetWindowThreadProcessId(hwnd, ct.byref(pid))
        if pid.value == process.pid:
            title = ct.create_unicode_buffer(128)
            user.GetWindowTextW(hwnd, title, len(title))
            if title.value.endswith("G World" + suffix):
                matches.append(hwnd)
        return True

    while process.poll() is None and time.monotonic() < deadline:
        user.EnumWindows(visit, 0)
        if matches:
            return matches[0]
        time.sleep(0.08)
    raise RuntimeError(f"Window mode {suffix!r} not reached, exit={process.poll()}")


def main():
    game = Path(__file__).resolve().parents[1]
    exe = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else game / "output/pc/windows/pokemon-g-world.exe"
    info = subprocess.STARTUPINFO()
    info.dwFlags = subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    with tempfile.TemporaryDirectory(prefix="gworld-display-") as saves:
        env = dict(os.environ, FIRERED_PC_SAVE_DIR=saves, FIRERED_HD="0", SDL_AUDIODRIVER="dummy")
        with subprocess.Popen([str(exe)], cwd=exe.parent, env=env, startupinfo=info,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
            try:
                hwnd = find(proc, "")
                for suffix in (" · HD 2x", " · HD 4x", ""):
                    # VK_F6, scan code 0x40. Only the test window receives the event.
                    for msg, bits in ((0x100, 0x00400001), (0x101, 0xC0400001)):
                        if not user.PostMessageW(hwnd, msg, 0x75, bits):
                            raise ct.WinError(ct.get_last_error())
                    assert find(proc, suffix) == hwnd
                user.PostMessageW(hwnd, 0x10, 0, 0)
                assert proc.wait(timeout=10) == 0
            finally:
                if proc.poll() is None:
                    proc.terminate()
    print("PASS F6 original -> 2x -> 4x -> original")


if __name__ == "__main__":
    main()
