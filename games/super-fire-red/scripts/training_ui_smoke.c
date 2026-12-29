// Real field interaction and button-driven editor regression in disposable ROMs.
#define TRAINING_UI_FIXTURE
#include "hardcore_smoke.c"
#undef main
#include <assert.h>
static struct mCore *ui;
static uint32_t screen, party, tasks, menuTask, result;
static unsigned Page(void);
static void Frames(int count) { while (count--) ui->runFrame(ui); }
static void Key(unsigned key) { unsigned before=Page(); ui->setKeys(ui,key); Frames(Page() == 255 ? 4 : 8); ui->setKeys(ui,0); Frames(40); fprintf(stderr,"key=%u page=%u->%u\n",key,before,Page()); }
static unsigned Page(void) { uint32_t ptr=ui->busRead32(ui,screen); return ptr ? ui->busRead8(ui,ptr) : 255; }
static int MenuActive(void)
{
    for (int i=0;i<16;i++) {
        uint32_t task=tasks+40*i;
        if (ui->busRead8(ui,task+4) && ui->busRead32(ui,task)==menuTask) return 1;
    }
    return 0;
}
static void CheckInventory(unsigned step)
{
    ui->busWrite32(ui,result,step);
    Frames(2);
    fprintf(stderr,"training check=%u result=%u\n",step,ui->busRead32(ui,result));
    assert(ui->busRead32(ui,result)==100+step);
}
static void OpenTrainingPc(const char *prefix, color_t *pixels)
{
    for (int i=0;i<16 && !MenuActive();i++) Key(1);
    Frames(30);
    Shot(prefix,"pc",pixels);
    assert(MenuActive());
    Key(128); Key(128);
    Shot(prefix,"pc-training",pixels);
    Key(1); Frames(120);
    assert(Page()==0);
}
int main(int argc, char **argv)
{
    assert(argc==8);
    result=strtoul(argv[5],0,0); tasks=strtoul(argv[6],0,0); menuTask=strtoul(argv[7],0,0)|1;
    color_t *pixels;
    ui=OpenTestCore(argv[1],&pixels); assert(ui);
    screen=strtoul(argv[3],0,0); party=strtoul(argv[4],0,0);
    static struct mLogger logger={.log=TestLog};
    sLogCore=ui; sLogPixels=pixels; sLogPrefix=argv[2]; mLogSetDefaultLogger(&logger);
    ui->reset(ui); Frames(300); Shot(argv[2],"field",pixels);
    Key(64); // Face the PC immediately north of the player.
    CheckInventory(3);
    OpenTrainingPc(argv[2],pixels);
    Frames(60); Shot(argv[2],"party",pixels); assert(Page()==0);
    Key(128); Key(1); assert(Page()==0); Shot(argv[2],"egg",pixels);
    Key(64); Shot(argv[2],"eligible",pixels);
    Key(1); Shot(argv[2],"selected",pixels); assert(Page()==1);
#ifdef NORMAL_EDITOR
    Key(1);assert(Page()==3);Key(2);assert(Page()==1);
    Key(64);Key(1);assert(Page()==1);Shot(argv[2],"nature-locked",pixels);
    Key(128);Key(128);Key(1);assert(Page()==1);Shot(argv[2],"ivs-locked",pixels);
    Key(128);Key(1);assert(Page()==1);Shot(argv[2],"ability-locked",pixels);CheckInventory(3);
    Key(64);Key(64);Key(1);assert(Page()==3);Key(256);Shot(argv[2],"evs",pixels);
    Key(2);assert(Page()==1);
    ui->busWrite32(ui,result,1);Frames(2);assert(ui->busRead32(ui,result)==101);
    Key(1);assert(Page()==3);Key(256);Key(1);assert(Page()==5);
    Key(3);assert(Page()==3);
    ui->busWrite32(ui,result,1);Frames(2);assert(ui->busRead32(ui,result)==101);
    Key(1);assert(Page()==5);
    Shot(argv[2],"confirm",pixels);Key(1);assert(Page()==1);
    ui->busWrite32(ui,result,2);Frames(2);assert(ui->busRead32(ui,result)==102);
    Key(2);Key(2);Frames(180);assert(Page()==255);
    OpenTrainingPc(argv[2],pixels);
    Frames(60);assert(Page()==0);Key(1);assert(Page()==1);Key(1);assert(Page()==3);
    puts("PASS: Normal EV cancel/apply, Nature/IV blocked, exit/reopen.");
    ui->deinit(ui);free(pixels);return 0;
#else
    Key(1); assert(Page()==2);
    // Every nature page in id order, starting from the current nature; test_training_ui.py checks the colors.
    for (int nature=0;nature<25;nature++) { char name[16]; snprintf(name,sizeof name,"nature-%02d",nature); Shot(argv[2],name,pixels); Key(1u<<7); }
    Key(1u<<7); Shot(argv[2],"nature",pixels);
    Key(1); assert(Page()==5); Key(2); assert(Page()==2); CheckInventory(3);
    Key(1); assert(Page()==5); Key(1); Shot(argv[2],"applied",pixels); assert(Page()==1);
    CheckInventory(4);
    Key(1u<<7); Shot(argv[2],"after-move",pixels); Key(1); assert(Page()==3);
    Key(1u<<8); Shot(argv[2],"evs",pixels);
    Key(2); assert(Page()==1); // staging must not alter the mon on cancel
    ui->busWrite32(ui,result,1);
    Frames(2); assert(ui->busRead32(ui,result)==101);
    Key(1u<<7); Key(1); assert(Page()==3); Key(1u<<8);
    Key(1); Shot(argv[2],"confirm",pixels); Key(1); assert(Page()==1);
    Key(1u<<7); Key(1u<<7); Key(1); assert(Page()==4);
    // Attack + defense consume the gold cap despite also owning a regular one.
    Key(128); Key(256); Key(128); Key(256); Key(1); assert(Page()==5);
    Shot(argv[2],"gold-cap",pixels);
    Key(2); assert(Page()==4); CheckInventory(5);
    Key(1); Key(1); assert(Page()==1); CheckInventory(6);
    Key(128); Key(128); Key(1); assert(Page()==4);
    Key(1u<<8); Shot(argv[2],"ivs",pixels);
    Key(1); assert(Page()==5); Key(2); assert(Page()==4); CheckInventory(6);
    Key(1); Key(1); assert(Page()==1);
    ui->busWrite32(ui,result,2); Frames(2); assert(ui->busRead32(ui,result)==102);
    // Fourth menu entry. Bulbasaur cannot switch and must not consume the capsule.
    Key(64); Key(1); assert(Page()==5); Shot(argv[2],"ability-single",pixels);
    Key(1); assert(Page()==1); CheckInventory(7);
    Shot(argv[2],"ability-rejected",pixels);
    // Skip the egg and select Rattata (Run Away -> Guts).
    Key(2); assert(Page()==0); Key(128); Key(128); Key(1); assert(Page()==1);
    Key(64); Key(1); assert(Page()==5); Shot(argv[2],"ability-dual",pixels);
    Key(2); assert(Page()==1); CheckInventory(7);
    Key(1); assert(Page()==5); Key(1); assert(Page()==1); CheckInventory(8);
    Shot(argv[2],"ability-applied",pixels);
    Key(2); Key(2); Frames(180); assert(Page()==255);
    Shot(argv[2],"returned",pixels);
    OpenTrainingPc(argv[2],pixels);
    assert(Page()==0); Frames(60); Key(2); Frames(180); assert(Page()==255);
    // From (11,2) step down twice, left four, face north at the nurse.
    for (int i=0;i<3;i++) { ui->setKeys(ui,128); Frames(8); ui->setKeys(ui,0); Frames(24); }
    for (int i=0;i<5;i++) { ui->setKeys(ui,32); Frames(8); ui->setKeys(ui,0); Frames(24); }
    Key(64);
    Shot(argv[2],"nurse",pixels);
    for (int visit=0;visit<4;visit++) {
        ui->busWrite32(ui,result,10); Frames(4);
        for (int i=0;i<200 && ui->busRead32(ui,result)==110;i++) Key(1);
        unsigned expected=visit<3 ? 1201+visit : 203;
        fprintf(stderr,"nurse visit=%d result=%u expected=%u\n",visit+1,ui->busRead32(ui,result),expected);
        Shot(argv[2],visit==3 ? "nurse-blocked" : "nurse-healed",pixels);
        assert(ui->busRead32(ui,result)==expected);
    }
    puts("PASS: Viridian PC, nature apply, EV cancel/apply, IV apply, exit and reopen.");
    puts("PASS: actual nurse heals three times, refuses fourth, and leaves HP at one.");
    ui->deinit(ui); free(pixels); return 0;
#endif
}
