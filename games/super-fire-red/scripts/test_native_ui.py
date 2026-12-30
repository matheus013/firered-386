"""Render the bilingual #71 cases on a native build, including profile save/reload."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import tempfile

from PIL import Image, ImageChops
from test_help_chat_ui import BOOT, GAME
from test_native_dex import prepare, digest

INPUTS = {"card":136, "storage":1, "name":64, "chat":128, "mail":257,
          "slots":258, "offline":513, "greeting":514, "fame":32,
          "tv":2, "help":0, "hall":512}
FRAMES = {"help":373, "hall":670}

# Use the same entry points as mGBA. Never access a player's save directory.
BOOT_NATIVE = """
#include "save.h"
#include "platform.h"
extern int atoi(const char *);
extern void exit(int);
""" + BOOT.replace("static void AuditReturn(void) {}", """
static void AuditReturn(void)
{
    const char *expected = getenv("UI_NAME_HEX");
    int i;
    if (!expected) return;
    for (i = 0; i <= PLAYER_NAME_LENGTH; i++)
    {
        const char *digits = "0123456789abcdef";
        u8 ch = gSaveBlock2Ptr->playerName[i];
        if (*expected++ != digits[ch >> 4] || *expected++ != digits[ch & 15]) exit(7);
        if (ch == 255) exit(*expected ? 8 : 9);
    }
    exit(10);
}
""").replace("gMain.heldKeys", 'atoi(getenv("UI_BUTTONS"))').replace(
    "    if (!(atoi", """    if (getenv("UI_RELOAD"))
    {
        SetSaveBlocksPointers();
        if (LoadGameSave(SAVE_NORMAL) != SAVE_STATUS_OK) exit(4);
        if (gSaveBlock1Ptr->easyChatProfile[0] != (EC_WORD_ENCYCLOPEDIA)
            || gSaveBlock1Ptr->easyChatProfile[2] != (EC_WORD_ENCYCLOPEDIA)) exit(5);
        InitHeap(gHeap, HEAP_SIZE);
        DoEasyChatScreen(0, gSaveBlock1Ptr->easyChatProfile, AuditReturn);
        return;
    }
    if (!(atoi""").replace(
    "    gSaveBlock1Ptr->easyChatProfile[2] = EC_WORD_ENCYCLOPEDIA;",
    """    gSaveBlock1Ptr->easyChatProfile[2] = EC_WORD_ENCYCLOPEDIA;
    if (getenv("UI_SAVE") && (TrySavingData(SAVE_NORMAL) != SAVE_STATUS_OK
        || !Platform_CommitSaveFile())) exit(3);""")


def run(exe, game, screens=None):
    if json.loads(exe.with_suffix(".json").read_text()) != [digest(game), digest(exe)]:
        raise ValueError("Native build changed")
    for screen in screens or INPUTS:
        buttons = INPUTS[screen]
        for lang in ("en", "ptbr"):
            with tempfile.TemporaryDirectory() as directory:
                bmp = Path(directory)/"screen.bmp"
                env = dict(os.environ, UI_BUTTONS=str(buttons | 4 | (16 if lang=="ptbr" else 0)),
                           SDL_VIDEODRIVER="dummy", SDL_AUDIODRIVER="dummy",
                           FIRERED_PC_TEST_FRAMES=str(FRAMES.get(screen,210)), FIRERED_PC_TEST_FAST="1",
                           FIRERED_PC_SAVE_DIR=directory, FIRERED_PC_SCREENSHOT=str(bmp))
                # SDL reads hexadecimal masks. A neutral trace isolates XInput.
                keys = Path(directory) / "keys.txt"
                keys.write_text("220 223 200\n" if screen == "help" else "0 1 0\n", encoding="ascii")
                env["FIRERED_PC_TEST_INPUT"] = str(keys)
                for mode in ("base","reload","filter") if screen=="chat" else ("base","filter"):
                    bmp.unlink(missing_ok=True)
                    env["FIRERED_HD"] = "4" if mode=="filter" else "0"
                    if screen=="chat":
                        env["UI_SAVE" if mode=="base" else "UI_RELOAD"] = "1"
                    subprocess.run([exe],cwd=directory,env=env,check=True,timeout=60)
                    with Image.open(bmp) as image:
                        shot = image.convert("RGB")
                    if shot.getcolors(4) is not None:
                        raise ValueError(f"Empty {screen} {lang}")
                    shot.save(exe.parent/f"ui-{screen}-{lang}-{mode}.png")
                    if mode=="base":
                        base = shot
                    elif mode=="reload" and ImageChops.difference(base,shot).getbbox():
                        raise ValueError(f"Profile changed after reload ({lang})")
                    elif mode=="filter" and not ImageChops.difference(base,shot).getbbox():
                        raise ValueError(f"Filter unchanged ({screen})")
                print("PASS",screen,lang,flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--platform",choices=["windows","linux"],required=True)
    parser.add_argument("--prepare",action="store_true")
    parser.add_argument("--screens", nargs="+", choices=INPUTS, help="Only exercise these screens")
    args = parser.parse_args()
    suffix = ".exe" if args.platform=="windows" else ""
    folder = GAME/"output/native-encounters"/args.platform
    folder.mkdir(exist_ok=True,parents=True)
    exe = folder/("ui-probe"+suffix)
    game = GAME/"output/pc"/args.platform/("pokemon-g-world"+suffix)
    if args.prepare:
        prepare(args.platform,exe,game,BOOT_NATIVE,"AuditStart")
    else:
        run(exe,game,args.screens)
