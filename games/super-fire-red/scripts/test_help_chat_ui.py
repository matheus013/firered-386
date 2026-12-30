"""Exercise Help over Options and Easy Chat with physical GBA button events."""
from pathlib import Path
from png_util import read_png
import shutil
import subprocess
import tempfile

GAME = Path(__file__).resolve().parents[1]
OUT = GAME / "output/tests/help-chat"
BOOT = r"""
#include "new_game.h"
#include "load_save.h"
#include "game_settings.h"
#include "easy_chat.h"
#include "constants/easy_chat.h"
#include "trainer_card.h"
#include "mail.h"
#include "constants/items.h"
#include "slot_machine.h"
#include "coins.h"
#include "pokemon_jump.h"
#include "dodrio_berry_picking.h"
#include "berry_crush.h"
#include "fame_checker.h"
#include "naming_screen.h"
#include "teachy_tv.h"
#include "pokemon.h"
#include "malloc.h"
#include "hall_of_fame.h"
extern void EnterPokeStorage(u8 boxOption);

#include "help_system.h"
#include "option_menu.h"
#include "string_util.h"
static void AuditReturn(void) {}
static void AuditStart(void)
{
    static const u8 name[] = _("WWWWWWW");
    if (!(gMain.heldKeys & SELECT_BUTTON)) return;
    SetSaveBlocksPointers();
    StringCopy(gSaveBlock2Ptr->playerName,name);
    StringCopy(gSaveBlock1Ptr->rivalName,name);
    NewGameInitData();
    InitHeap(gHeap, HEAP_SIZE);
    GameSettings_SetLanguage((gMain.heldKeys & DPAD_RIGHT) ? GAME_LANGUAGE_PTBR : 0);
    gSaveBlock2Ptr->optionsButtonMode = OPTIONS_BUTTON_MODE_HELP;
    gHelpSystemEnabled = TRUE;
    gMain.savedCallback = AuditReturn;
    CreateMon(&gPlayerParty[0], 25, 50, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    gPlayerPartyCount = 1;
    // Exercise the twelve-character limit on both lines of the profile.
    gSaveBlock1Ptr->easyChatProfile[0] = EC_WORD_ENCYCLOPEDIA;
    gSaveBlock1Ptr->easyChatProfile[2] = EC_WORD_ENCYCLOPEDIA;
    if ((gMain.heldKeys & (L_BUTTON | B_BUTTON)) == (L_BUTTON | B_BUTTON))
        DoEasyChatScreen(EASY_CHAT_TYPE_BATTLE_START, gSaveBlock1Ptr->easyChatBattleStart, AuditReturn);
    else if ((gMain.heldKeys & (R_BUTTON | A_BUTTON)) == (R_BUTTON | A_BUTTON))
    {
        struct Mail *mail = &gSaveBlock1Ptr->mail[0];
        int i;
        for (i = 0; i < MAIL_WORDS_COUNT; i++)
            mail->words[i] = 0xFFFF;
        mail->words[0] = EC_WORD_HELLO;
        mail->words[1] = EC_WORD_FRIEND;
        mail->words[3] = EC_WORD_THANKS;
        StringCopy(mail->playerName, name);
        mail->species = 25;
        mail->itemId = ITEM_ORANGE_MAIL;
        ReadMail(mail, AuditReturn, TRUE);
    }
    else if ((gMain.heldKeys & (R_BUTTON | B_BUTTON)) == (R_BUTTON | B_BUTTON))
    {
        SetCoins(99);
        PlaySlotMachine(0, AuditReturn);
    }
    else if ((gMain.heldKeys & (L_BUTTON | A_BUTTON)) == (L_BUTTON | A_BUTTON))
    {
        // All three wireless games must back out without a peer.
        StartPokemonJump(0, AuditReturn);
        if (gMain.callback2 != AuditReturn) return;
        SetMainCallback2(AuditStart);
        StartDodrioBerryPicking(0, AuditReturn);
        if (gMain.callback2 != AuditReturn) return;
        SetMainCallback2(AuditStart);
        StartBerryCrush(AuditReturn);
        if (gMain.callback2 != AuditReturn) return;
        SetMainCallback2(CB2_OptionsMenuFromStartMenu);
    }
    else if (gMain.heldKeys & (L_BUTTON | R_BUTTON))
        SetMainCallback2(CB2_DoHallOfFameScreen);
    else if (gMain.heldKeys & A_BUTTON)
        EnterPokeStorage(2);
    else if (gMain.heldKeys & B_BUTTON)
        InitTeachyTvController(0, AuditReturn);
    else if (gMain.heldKeys & DPAD_UP)
        DoNamingScreen(NAMING_SCREEN_PLAYER,gSaveBlock2Ptr->playerName,0,0,0,AuditReturn);
    else if (gMain.heldKeys & DPAD_LEFT)
    {
        FullyUnlockFameChecker();
        UseFameChecker(AuditReturn);
    }
    else if (gMain.heldKeys & DPAD_DOWN && gMain.heldKeys & START_BUTTON)
        ShowPlayerTrainerCard(AuditReturn);
    else if (gMain.heldKeys & DPAD_DOWN)
        DoEasyChatScreen(0, gSaveBlock1Ptr->easyChatProfile, AuditReturn);
    else
        SetMainCallback2(CB2_OptionsMenuFromStartMenu);
}
"""
RUN = r"""
#define TRAINING_UI_FIXTURE
#include "hardcore_smoke.c"
#undef main
#include <assert.h>
int main(int argc, char **argv) {
    color_t *pixels;
    struct mCore *core = OpenTestCore(argv[1], &pixels);
    assert(core);
    static struct mLogger logger = {.log=SmokeLog};
    mLogSetDefaultLogger(&logger);
    core->reset(core);
    int button = atoi(argv[3]);
    if (button == 64) {
        core->setKeys(core, 4 | button | (atoi(argv[4]) ? 16 : 0));
        for (int n=0; n<220; n++) core->runFrame(core);
        core->setKeys(core, 0);
        for (int n=0; n<40; n++) core->runFrame(core);
        Shot(argv[2],"0",pixels);
        core->setKeys(core, 1);
        for (int n=1; n<=70; n++) {
            core->runFrame(core);
            if (n==10) Shot(argv[2],"1",pixels);
            if (n==40) Shot(argv[2],"2",pixels);
            if (n==70) Shot(argv[2],"3",pixels);
        }
        return 0;
    }
    int chat = button == 128;
    int keys[] = {4 | button | (atoi(argv[4]) ? 16 : 0),
                  chat ? 1 : 512, 1, 128, 2, 2, 2};
    for (int i=0; i<(chat ? 7 : button ? 1 : 5); i++) {
        core->setKeys(core, keys[i]);
        for (int n=0; n<(i ? 3 : 220); n++) core->runFrame(core);
        core->setKeys(core, 0);
        for (int n=0; n<(button == 256 ? 2900 : button == 512 ? 450 : 150); n++) {
            if (button == 256 && n >= 500 && n < 950)
                core->setKeys(core,n % 30 < 3 ? 1 : 0);
            core->runFrame(core);
            if (button == 256 && n == 1399) Shot(argv[2],"exit",pixels);
        }
        char stage[8];
        snprintf(stage,sizeof(stage),"%d",i);
        Shot(argv[2],stage,pixels);
    }
    return 0;
}
"""

def main():
    import sys
    OUT.mkdir(exist_ok=True,parents=True)
    source = Path((GAME / "output/hack-build-path.txt").read_text().strip())
    with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
        work = Path(tmp)
        shutil.copytree(source,work,dirs_exist_ok=True)
        main_c = work / "src/main.c"
        code = main_c.read_text()
        anchor = "static void InitMainCallbacks(void)\n{"
        assert code.count(anchor) == 1
        main_c.write_text(code.replace(anchor,BOOT+anchor).replace(
            "SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);","SetMainCallback2(AuditStart);"))
        with (OUT/"build.log").open("w") as log:
            subprocess.run(["make","-j6"],cwd=work,check=True,stdout=log,stderr=subprocess.STDOUT)
        (work/"probe.c").write_text(RUN)
        subprocess.run(["gcc","-O2","-I",GAME/"scripts","probe.c","-o","probe","-lmgba","-lpng"],cwd=work,check=True)
        screens = {"help":0, "chat":128, "name":64, "card":136, "tv":2, "storage":1,
                   "greeting":514, "mail":257, "slots":258, "offline":513, "hall":512, "fame":32, "credits":256}
        if len(sys.argv) > 1:
            screens = {k:screens[k] for k in sys.argv[1:]}
        for screen,i in screens.items():
            for j,language in enumerate(("en","ptbr")):
                subprocess.run(["./probe","pokefirered.gba",OUT/f"{screen}-{language}",str(i),str(j)],
                               cwd=work,timeout=40,check=True)
                for step in range({"help":5,"chat":7,"name":4}.get(screen,1)):
                    path = OUT/f"{screen}-{language}-{step}.png"
                    pixels = read_png(path)
                    if len({pixel for row in pixels for pixel in row}) < 4:
                        raise ValueError(f"Blank frame: {path}")
            if screen == "name":
                for lang, expected in (("en",1),("ptbr",3)):
                    glyphs = set()
                    for step in (1,2,3):
                        rows = read_png(OUT/f"name-{lang}-{step}.png")
                        glyphs.add(tuple(tuple(row[96:105]) for row in rows[39:55]))
                    if len(glyphs) != expected:
                        raise ValueError((lang, len(glyphs)))
            if screen in ("help","chat"):
                def frame(lang, step):
                    return read_png(OUT/f"{screen}-{lang}-{step}.png")
                assert frame("en",1) != frame("ptbr",1)
                for lang in ("en","ptbr"):
                    assert frame(lang,2) != frame(lang,4)
                    if screen == "chat":
                        assert frame(lang,1) == frame(lang,4)
            print("PASS",screen,flush=True)

if __name__ == "__main__":
    main()
