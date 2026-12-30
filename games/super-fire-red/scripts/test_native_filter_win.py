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
            if title.value.endswith("G World · 1x" + suffix + " · F1 Controls / Controles"):
                matches.append(hwnd)
        return True

    while process.poll() is None and time.monotonic() < deadline:
        user.EnumWindows(visit, 0)
        if matches:
            return matches[0]
        time.sleep(0.08)
    raise RuntimeError(f"Window mode {suffix!r} not reached, exit={process.poll()}")


def press(hwnd, key, scan):
    for msg, bits in ((0x100, 1), (0x101, 0xC0000001)):
        if not user.PostMessageW(hwnd, msg, key, bits | (scan << 16)):
            raise ct.WinError(ct.get_last_error())


def size(hwnd):
    rect = wt.RECT()
    if not user.GetClientRect(hwnd, ct.byref(rect)):
        raise ct.WinError(ct.get_last_error())
    return rect.right, rect.bottom


def wait_size(hwnd, predicate):
    for _ in range(100):
        if predicate(size(hwnd)):
            return
        time.sleep(0.05)
    raise RuntimeError(f'Window stayed at {size(hwnd)}')


def main():
    game = Path(__file__).resolve().parents[1]
    exe = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else game / "output/pc/windows/pokemon-g-world.exe"
    info = subprocess.STARTUPINFO()
    info.dwFlags = subprocess.STARTF_USESHOWWINDOW
    info.wShowWindow = subprocess.SW_HIDE
    with tempfile.TemporaryDirectory(prefix="gworld-display-") as saves:
        trace = Path(saves) / "menu.txt"
        trace.write_text("180 183 8\n300 303 8\n450 453 1\n600 603 1\n680 683 10\n")
        env = dict(os.environ, FIRERED_PC_TEST_INPUT=str(trace), FIRERED_PC_SAVE_DIR=saves, FIRERED_HD="0", SDL_AUDIODRIVER="dummy")
        with subprocess.Popen([str(exe)], cwd=exe.parent, env=env, startupinfo=info,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL) as proc:
            try:
                hwnd = find(proc, "")
                user.GetClientRect.argtypes = [wt.HWND, ct.POINTER(wt.RECT)]
                user.SetWindowPos.argtypes = [wt.HWND, wt.HWND, ct.c_int, ct.c_int,
                                              ct.c_int, ct.c_int, wt.UINT]
                # Resize without activating the game or touching any other window.
                time.sleep(13)  # Leave the language/difficulty menu open.
                initial = size(hwnd)
                if not user.SetWindowPos(hwnd, None, 0, 0, 837, 513, 0x16):
                    raise ct.WinError(ct.get_last_error())
                wait_size(hwnd, lambda dims: dims != initial)
                small = size(hwnd)
                press(hwnd, 0x7A, 0x57)
                wait_size(hwnd, lambda dims: dims[0] > small[0] and dims[1] > small[1])
                fullscreen = size(hwnd)
                time.sleep(0.4)
                for suffix in (" · HD 2x", " · HD 4x", ""):
                    press(hwnd, 0x75, 0x40)
                    assert find(proc, suffix) == hwnd
                    assert size(hwnd) == fullscreen
                press(hwnd, 0x7A, 0x57)
                wait_size(hwnd, lambda dims: dims == initial)
                user.PostMessageW(hwnd, 0x10, 0, 0)
                assert proc.wait(timeout=10) == 0
            finally:
                if proc.poll() is None:
                    proc.terminate()
    print("PASS resize, F11 round trip and F6 original -> 2x -> 4x -> original")


if __name__ == "__main__":
    main()
