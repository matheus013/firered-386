#define TRAINING_UI_FIXTURE
#include "hardcore_smoke.c"
#undef main
#include <assert.h>
static struct mCore *sCore;
static void Frames(unsigned count){while(count--)sCore->runFrame(sCore);}
static void Key(unsigned key){sCore->setKeys(sCore,key);Frames(4);sCore->setKeys(sCore,0);Frames(45);}
int main(int argc,char **argv)
{
    assert(argc>=6);
    color_t *pixels;sCore=OpenTestCore(argv[1],&pixels);assert(sCore);
    static struct mLogger logger={.log=SmokeLog};mLogSetDefaultLogger(&logger);
    sCore->reset(sCore);
    if(!strcmp(argv[3],"intro"))
    {
        assert(argc==9 || argc==13);
        uint32_t tasks=strtoul(argv[4],0,0),choose=strtoul(argv[5],0,0),review=strtoul(argv[6],0,0),randomizer=strtoul(argv[7],0,0),savePtr=strtoul(argv[8],0,0);
        for(unsigned frame=0;frame<3600 && !TaskExists(sCore,tasks,choose);frame++)
        {sCore->setKeys(sCore,frame%60==0?8:frame%60==30?1:0);sCore->runFrame(sCore);}
        sCore->setKeys(sCore,0);Frames(90);assert(TaskExists(sCore,tasks,choose));
        if (argc == 13) {
            int pt = atoi(argv[9]), hard = atoi(argv[10]), random = atoi(argv[11]);
            uint32_t guide = strtoul(argv[12],0,0);
            if (hard) Key(128);
            if (pt) Key(16);
            Shot(argv[2],"mode",pixels);
            for (int attempt = 0; attempt < 3; attempt++) {
                if (attempt && hard) Key(128);
                Key(1);
                assert(TaskExists(sCore,tasks,review));
                if (!attempt) {
                    Shot(argv[2],"review",pixels);
                    Key(2);
                    assert(TaskExists(sCore,tasks,choose));
                    continue;
                }
                Key(1);
                assert(TaskExists(sCore,tasks,randomizer));
                if (random) Key(128);
                if (attempt == 1) {
                    Shot(argv[2],"randomizer",pixels);
                    Key(2);
                    assert(TaskExists(sCore,tasks,choose));
                }
            }
            Key(1); Frames(90);
            uint32_t save = sCore->busRead32(sCore,savePtr);
            assert(sCore->busRead8(sCore,save+0xB24)==hard);
            assert(sCore->busRead8(sCore,save+0xB74)==pt);
            assert(sCore->busRead8(sCore,save+0xB75)==random);
            assert(TaskExists(sCore,tasks,guide));
            Shot(argv[2],"guide1",pixels);
            Key(1); Frames(75);
            assert(TaskExists(sCore,tasks,guide));
            Shot(argv[2],"guide2",pixels);
            Key(2); Frames(75);
            assert(TaskExists(sCore,tasks,guide));
            Shot(argv[2],"back",pixels);
            Key(1); Frames(75); Key(1); Frames(75);
            assert(TaskExists(sCore,tasks,guide));
            Shot(argv[2],"guide3",pixels);
            Key(1); Frames(90);
            assert(!TaskExists(sCore,tasks,guide));
            return 0;
        }
        Shot(argv[2],"mode-en",pixels);Key(1);assert(TaskExists(sCore,tasks,review));
        Key(1);Frames(60);assert(TaskExists(sCore,tasks,randomizer));Shot(argv[2],"randomizer-off-en",pixels);
        Key(2);assert(TaskExists(sCore,tasks,choose));
        Key(128);Key(16); // Preserve Hardcore focus while switching to PT-BR.
        assert(TaskExists(sCore,tasks,choose));
        assert(sCore->busRead8(sCore,sCore->busRead32(sCore,savePtr)+0xB74)==1);
        Shot(argv[2],"mode-ptbr",pixels);
        Key(32);
        assert(sCore->busRead8(sCore,sCore->busRead32(sCore,savePtr)+0xB74)==0);
        Key(1);assert(TaskExists(sCore,tasks,review));Shot(argv[2],"hardcore-review-en",pixels);
        Key(1);assert(TaskExists(sCore,tasks,randomizer));Key(128);Shot(argv[2],"randomizer-on-en",pixels);Key(1);Frames(90);
        assert(!TaskExists(sCore,tasks,randomizer));
        uint32_t save=sCore->busRead32(sCore,savePtr);
        assert(sCore->busRead8(sCore,save+0xB24)==1 && sCore->busRead8(sCore,save+0xB75)==1 && sCore->busRead32(sCore,save+0xB70));
        Shot(argv[2],"controls-after-choices",pixels);
        puts("PASS production-ROM new game: mode review/back, randomizer back/off/on, hardcore selection and controls continuation");
    }
    else if (!strcmp(argv[3],"option-matrix"))
    {
        assert(argc==7);
        uint32_t menuPtr=strtoul(argv[4],0,0),result=strtoul(argv[5],0,0),savePtr=strtoul(argv[6],0,0);
        Frames(240);
        uint32_t menu=sCore->busRead32(sCore,menuPtr);
        assert(menu);
        unsigned initialSpeed=sCore->busRead16(sCore,menu);
        unsigned initialFrame=sCore->busRead16(sCore,menu+10);
        unsigned speed=0,frame=0;
        for (unsigned pt=0;pt<2;pt++) {
            if (pt) {
                Key(64); Key(64); Key(16); Key(128); Key(128);
            }
            for (unsigned i=0;i<3;i++) {
                speed=(initialSpeed+i)%3;
                for (unsigned j=0;j<5;j++) Key(128);
                for (unsigned j=0;j<10;j++) {
                    frame=(initialFrame+j)%10;
                    assert(sCore->busRead16(sCore,menu)==speed);
                    assert(sCore->busRead16(sCore,menu+10)==frame);
                    assert(sCore->busRead16(sCore,menu+12)==pt);
                    char name[48];
                    snprintf(name,sizeof name,"%s-%u-%u",pt?"ptbr":"en",speed,frame);
                    Shot(argv[2],name,pixels);
                    if (pt==1 && i==2 && j==9) break;
                    Key(16);
                }
                if (pt==1 && i==2) break;
                for (unsigned j=0;j<5;j++) Key(64);
                Key(16);
            }
        }
        Key(2); Frames(180);
        assert(!sCore->busRead32(sCore,menuPtr) && sCore->busRead32(sCore,result)==1);
        uint32_t save=sCore->busRead32(sCore,savePtr);
        assert(sCore->busRead8(sCore,save+0x14)==(speed|(frame<<3)));
        puts("PASS 60 options combinations, wrapping and exit persistence");
    }
    else
    {
        assert(argc==7);
        uint32_t menuPtr=strtoul(argv[4],0,0),result=strtoul(argv[5],0,0),savePtr=strtoul(argv[6],0,0);
        Frames(240);uint32_t menu=sCore->busRead32(sCore,menuPtr);assert(menu);
        Shot(argv[2],"options-en",pixels);Key(128);Key(128);Key(16);
        assert(sCore->busRead16(sCore,menu+4)==1); // Hardcore SET cannot be toggled.
        for(unsigned i=0;i<4;i++)Key(128);
        Key(16);Shot(argv[2],"options-ptbr",pixels);
        assert(sCore->busRead16(sCore,menu+12)==1);
        Key(2);Frames(180);
        assert(!sCore->busRead32(sCore,menuPtr) && sCore->busRead32(sCore,result)==1);
        uint32_t save=sCore->busRead32(sCore,savePtr);
        assert(sCore->busRead8(sCore,save+0xB74)==1 && sCore->busRead8(sCore,save+0xB75)==1);
        puts("PASS native options: EN/PT-BR switch, live redraw, exit persistence, Hardcore SET and randomizer preserved");
    }
    sCore->deinit(sCore);free(pixels);return 0;
}
