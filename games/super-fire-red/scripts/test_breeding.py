"""Run under WSL with a configured GBA tree. Patches a disposable copy only."""
from pathlib import Path
import subprocess as sp
import sys
import tempfile

FIXTURE = r"""
#include "new_game.h"
#include "load_save.h"
#include "malloc.h"
#include "save.h"
#include "play_time.h"
EWRAM_DATA volatile u32 gBreedResult = 0;
#define VERIFY(cond) do { if (!(cond)) { gBreedResult = 0xBEE00000 | __LINE__; return; } } while (0)
void BreedProbe(void)
{
    struct DayCare *dc;
    struct Pokemon egg;
    u8 i, count, zero = 0, ivs[NUM_STATS];
    u16 brace = ITEM_MACHO_BRACE, stone = ITEM_EVERSTONE, protein = ITEM_PROTEIN;
    static u16 idleFrames;
    if (idleFrames)
    {
        dc = &gSaveBlock1Ptr->daycare;
        if (++idleFrames == 3721)
        {
            VERIFY(PerfectEggSeconds()==60 && !dc->offspringPersonality);
            SetPerfectEggSeconds(3598);
            VERIFY(TrySavingData(SAVE_NORMAL)==SAVE_STATUS_OK);
            gBreedResult=0xBEE10000;
        }
        return;
    }
    gBreedResult=0xAAA00001;
    SetSaveBlocksPointers();
    if (LoadGameSave(SAVE_NORMAL)==SAVE_STATUS_OK)
    {
        dc = &gSaveBlock1Ptr->daycare;
        VERIFY(PerfectEggSeconds()==3598 && !dc->offspringPersonality);
        VERIFY(Daycare_GetBreedingStatus()==4 && Nuzlocke_IsActive());
        goto checkTimer;
    }
    gSaveBlock2Ptr->playerName[0] = EOS;
    gSaveBlock1Ptr->rivalName[0] = EOS;
    gBreedResult=0xAAA00002;
    NewGameInitData();
    InitHeap(gHeap, HEAP_SIZE);
    gBreedResult=0xAAA00003;
    dc = &gSaveBlock1Ptr->daycare;
    VERIFY(!SmartBreedingUnlocked());
    FlagSet(FLAG_SYS_GAME_CLEAR);
    VERIFY(SmartBreedingUnlocked());
    Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);
    VERIFY(!SmartBreedingUnlocked());
    Nuzlocke_Start();
    VERIFY(SmartBreedingUnlocked());
    CreateBoxMon(&dc->mons[0].mon, SPECIES_BULBASAUR, 5, 31, TRUE, 7, OT_ID_PLAYER_ID, 0);
    CreateBoxMon(&dc->mons[1].mon, SPECIES_DITTO, 5, 31, TRUE, 17, OT_ID_PLAYER_ID, 0);
    CreateMon(&egg, SPECIES_BULBASAUR, 5, 0, TRUE, 3, OT_ID_PLAYER_ID, 0);
    InheritIVs(&egg,dc);
    count = 0;
    for (i=0;i<NUM_STATS;i++)
        if (GetMonData(&egg, MON_DATA_HP_IV+i) == 31) count++;
    VERIFY(count == 3);
    CreateMon(&egg, SPECIES_BULBASAUR, 5, 31, TRUE, 3, OT_ID_PLAYER_ID, 0);
    InheritIVs(&egg,dc);
    VERIFY(GetMonData(&egg, MON_DATA_IVS) != 0x3FFFFFFF);
    SetBoxMonData(&dc->mons[0].mon, MON_DATA_HELD_ITEM, &brace);
    SetBoxMonData(&dc->mons[1].mon, MON_DATA_HELD_ITEM, &stone);
    VERIFY(Daycare_GetBreedingStatus() == 4);
    dc->mons[1].steps = 254;
    TryProduceOrHatchEgg(dc);
    VERIFY(!dc->offspringPersonality);
    PlayTimeCounter_Start();
    idleFrames=1;
    gBreedResult=0xAAA00005;
    return;
checkTimer:
    Daycare_TickPerfectEgg();
    VERIFY(PerfectEggSeconds()==3599 && !dc->offspringPersonality);
    _TriggerPendingDaycareEgg(dc);
    gBreedResult=0xAAA00004;
    GiveEggFromDaycare();
    VERIFY(!CalculatePlayerPartyCount() && !DaycareAreaSpent());
    dc->offspringPersonality = 0;
    Daycare_TickPerfectEgg();
    VERIFY(PerfectEggSeconds()==3600 && Daycare_GetBreedingStatus()==2);
    gBreedResult=0xAAA00004;
    GiveEggFromDaycare();
    VERIFY(CalculatePlayerPartyCount()==1 && DaycareAreaSpent());
    VERIFY(GetMonData(gPlayerParty,MON_DATA_IVS)==0x3FFFFFFF);
    VERIFY(GetMonData(gPlayerParty,MON_DATA_PERSONALITY)%25==17);
    VERIFY(!PerfectEggSeconds() && CountPokemonInDaycare(dc)==2);
    SetBoxMonData(&dc->mons[0].mon,MON_DATA_HELD_ITEM,&protein);
    SetBoxMonData(&dc->mons[0].mon,MON_DATA_ATK_IV,&zero);
    VERIFY(PlanBreedingIVs(dc,ivs)==62 && ivs[1]==0);
    _TriggerPendingDaycareEgg(dc);
    VERIFY(Daycare_GetBreedingStatus()==3);
    gBreedResult=0xAAA00004;
    GiveEggFromDaycare();
    VERIFY(CalculatePlayerPartyCount()==1);
    SetPerfectEggSeconds(170);
    RejectEggFromDayCare();
    VERIFY(!PerfectEggSeconds() && !dc->offspringPersonality);
    for (i=1;i<128;i++) VERIFY(!TryProduceOrHatchEgg(dc));
    VERIFY(TryProduceOrHatchEgg(dc));
    count = 255;
    SetMonData(gPlayerParty, MON_DATA_FRIENDSHIP, &count);
    CreateMon(&gPlayerParty[1],SPECIES_MAGMAR,10,31,TRUE,11,OT_ID_PLAYER_ID,0);
    VERIFY(CalculatePlayerPartyCount()==2 && GetMonAbility(&gPlayerParty[1])==ABILITY_FLAME_BODY);
    for (i=1;i<64;i++) VERIFY(!TryProduceOrHatchEgg(dc));
    VERIFY(TryProduceOrHatchEgg(dc));
    gBreedResult = 0xBEE00000;
}
"""
RUN = r"""
#define TRAINING_UI_FIXTURE
#include "hardcore_smoke.c"
#undef main
int main(int argc,char **argv) {
    color_t *pixels;
    struct mCore *core=OpenTestCore(argv[1], &pixels);
    static struct mLogger logger={.log=SmokeLog};
    mLogSetDefaultLogger(&logger);
    if (!core) return 2;
    core->reset(core);
    uint32_t addr=strtoul(argv[2],NULL,16);
    for (int phase=1;phase<=2;phase++){
        int pressed=0;
        uint32_t value=0;
        for (int i=0;i<5300;i++){
            core->setKeys(core,0);
            if (!pressed && value==0xAAA00005){
                core->setKeys(core,1);
                pressed=1;
            }
            core->runFrame(core);
            value=core->busRead32(core,addr);
            if ((value>>20)==0xBEE) break;
        }
        printf("Breeding phase %d: %08x (failure line %u)\n",phase,value,value&0xffff);
        if (phase==2) return value!=0xBEE00000;
        if (value!=0xBEE10000) return 3;
        void *data=NULL;
        size_t size=core->savedataClone(core,&data);
        if (size!=131072 || !data) return 4;
        FILE *file=fopen("breed-test.sav","wb");
        if (!file || fwrite(data,1,size,file)!=size) return 5;
        fclose(file);
        core->deinit(core);
        free(pixels);
        memset(data,0,size);
        file=fopen("breed-test.sav","rb");
        if (!file || fread(data,1,size,file)!=size) return 6;
        fclose(file);
        core=OpenTestCore(argv[1],&pixels);
        if (!core || !core->savedataRestore(core,data,size,false)) return 7;
        free(data);
        core->reset(core);
    }
    return 8;
}
"""

if __name__ == "__main__":
    source = Path(sys.argv[1]).resolve()
    with tempfile.TemporaryDirectory(dir=source.parent) as tmp:
        work = Path(tmp)
        sp.run(['cp','-a',str(source)+'/.',tmp],check=True)
        with (work/'src/daycare.c').open('a') as f:
            f.write(FIXTURE)
        main = work/'src/main.c'
        main.write_text('extern void BreedProbe(void);\n'+main.read_text().replace(
            'SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);','SetMainCallback2(BreedProbe);'))
        sp.run(['make','-j6'],cwd=work,check=True,stdout=sp.DEVNULL)
        symbols = sp.check_output(['arm-none-eabi-nm','pokefirered.elf'],cwd=work,text=True)
        addr = next(line.split()[0] for line in symbols.splitlines() if line.endswith(' gBreedResult'))
        (work/'probe.c').write_text(RUN)
        sp.run(['gcc','-O2','-I',Path(__file__).resolve().parent,'probe.c','-o','probe','-lmgba','-lpng'],cwd=work,check=True)
        sp.run(['./probe','pokefirered.gba',addr],cwd=work,check=True)
