// Host harness for the built-in LinkTestScreen and Viridian cable club.
#include <mgba/flags.h>
#include <mgba/core/core.h>
#include <mgba/core/log.h>
#include <mgba/internal/gba/gba.h>
#include <mgba/internal/gba/sio/lockstep.h>
#include <stdio.h>
#include <stdlib.h>
#include <assert.h>

static struct GBASIOLockstep cable;
static struct GBASIOLockstepNode nodes[2];
static struct mCore *cores[2];
static int cycles;
static color_t *frames[2];
static bool waiting;

static bool notify(struct mLockstep *ctx, unsigned mask) { waiting = false; return true; }
static bool block(struct mLockstep *ctx, unsigned mask) { waiting = true; return true; }
static void add(struct mLockstep *ctx, int id, int32_t c) { cycles += c; }
static int32_t use(struct mLockstep *ctx, int id, int32_t c) { return cycles -= c; }
static int32_t available(struct mLockstep *ctx, int id) { return cycles; }
static void unload(struct mLockstep *ctx, int id) { waiting = false; cycles = 0; }
static void quiet(struct mLogger *l, int cat, enum mLogLevel level, const char *fmt, va_list ap) {}

static void start(const char *rom, int i, bool trade)
{
    struct mCore *c = cores[i] = mCoreFind(rom);
    assert(c && c->init(c));
    mCoreInitConfig(c, "link72");
    assert(mCoreLoadFile(c, rom));
    c->setVideoBuffer(c, frames[i] = calloc(240 * 160, sizeof(color_t)), 240);
    c->setAudioBufferSize(c, 1024);
    c->reset(c);
    for (int f = 0; f < 850 + i; f++)
    {
        c->setKeys(c, f > 290 && f % 50 == 0 ? 1 : 0);
        c->runFrame(c);
    }
    c->setKeys(c, 0);
    if (trade)
    {
        // Disposable game in RAM. Load Viridian Center 2F at (10, 4).
        c->busWrite16(c, c->busRead32(c, ADDR_SAVE1) + 0x3a4c, 0xffbe);
        c->busWrite16(c, c->busRead32(c, ADDR_SAVE), 0xffbb + i);
        c->busWrite8(c, ADDR_MAIN + 0x438, 0);
        c->busWrite32(c, ADDR_MAIN + 4, ADDR_NEWGAME | 1);
        for (int n = 0; n < 100; n++) c->runFrame(c);
        uint32_t block = c->busRead32(c, ADDR_SAVE1);
        c->busWrite32(c, block, 0x0004000a);
        c->busWrite32(c, block + 4, 0x00ff0505);
        c->busWrite32(c, block + 8, 0x0004000a);
        c->busWrite32(c, ADDR_MAIN + 4, ADDR_LOADMAP | 1);
        for (int n = 0; n < 100; n++) c->runFrame(c);
    }
    GBASIOLockstepNodeCreate(&nodes[i]);
    assert(GBASIOLockstepAttachNode(&cable, &nodes[i]));
    GBASIOSetDriver(&((struct GBA *)c->board)->sio, &nodes[i].d, SIO_MULTI);
    uint32_t save = c->busRead32(c, ADDR_SAVE);
    assert(save >= 0x02000000 && save < 0x02040000);
    // Isolated names A/B and callback for the existing ROM diagnostic.
    c->busWrite16(c, save, 0xffbb + i);
    if (!trade)
        c->busWrite32(c, ADDR_MAIN + 4, ADDR_TEST | 1);
    else
    {
        // PT-BR, fast text, Pokédex and party access.
        c->busWrite8(c, save + 0xb74, 1);
        c->busWrite32(c, save + 0xb6c, 0x31544553);
        c->busWrite8(c, save + 0x14, 2);
        c->busWrite8(c, c->busRead32(c, ADDR_SAVE1) + 0xfe5, 3);
    }
}

static void check(int frame, bool connected)
{
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        uint32_t status = c->busRead32(c, ADDR_STATUS);
        int remote = c->busRead8(c, ADDR_REMOTE);
        printf("frame=%d player=%d status=%08x remote=%d\n", frame, i, status, remote);
        if (connected)
        {
            // include/link.h: count 2, master bit, local ID, established, no errors.
            assert((status & 0x7f07f) == (i ? 0x49 : 0x68) && remote == 1);
            // LinkPlayer is 28 bytes, name starts at offset eight.
            assert(c->busRead16(c, ADDR_PLAYERS + 8) == 0xffbb);
            assert(c->busRead16(c, ADDR_PLAYERS + 36) == 0xffbc);
        }
        else
            assert(status == 0 && remote == 0);
    }
}

// Each trade participant gets two different party records supplied by the runner.
static void prepareParty(void)
{
    FILE *party = fopen("parties.bin", "rb");
    assert(party);
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        c->busWrite8(c, c->busRead32(c, ADDR_SAVE) + 0xb74, 1);
        for (int n = 0; n < 200; n++)
        {
            int byte = fgetc(party);
            assert(byte != EOF);
            c->busWrite8(c, ADDR_PLAYER + n, byte);
        }
        c->busWrite8(c, ADDR_COUNT, 2);
    }
    fclose(party);
}

static void snapshot(int frame)
{
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        char file[48];
        snprintf(file, sizeof(file), "trade-%d-%d.rgba", frame, i);
        FILE *out = fopen(file, "wb");
        assert(out && sizeof(color_t) == 4);
        assert(fwrite(frames[i], sizeof(color_t), 240 * 160, out) == 240 * 160);
        fclose(out);
        if (frame != 1840 && frame != 5200) continue;
        assert(c->busRead8(c, ADDR_COUNT) == 2 && c->busRead8(c, ADDR_ECNT) == 2);
        assert(c->busRead32(c, ADDR_MAIN + 4) == (ADDR_TRADEMENU | 1));
        assert(c->busRead32(c, ADDR_ENEMY) == cores[1-i]->busRead32(cores[1-i], ADDR_PLAYER));
        printf("frame=%d player=%d pid=%08x other=%08x\n", frame, i,
            c->busRead32(c, ADDR_PLAYER), c->busRead32(c, ADDR_ENEMY));
    }
}

static void checkExit(int frame)
{
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        assert(c->busRead32(c, ADDR_MAIN + 4) == (ADDR_FIELD | 1));
        assert(c->busRead16(c, c->busRead32(c, ADDR_SAVE1) + 4) == 0x0505);
        uint32_t obj = ADDR_OBJECTS + 36 * c->busRead8(c, ADDR_AVATAR + 5);
        int x = c->busRead16(c, obj + 16) - 7;
        int y = c->busRead16(c, obj + 18) - 7;
        printf("frame=%d player=%d Viridian 2F (%d,%d)\n", frame, i, x, y);
        assert(x == 9 && y == (frame == 6700 ? 4 : 6));
        if (frame == 6700) continue;
        void *flash = NULL;
        assert(c->savedataClone(c, &flash) == 131072 && flash);
        FILE *out = fopen(i ? "p2.bin" : "p1.bin", "wb");
        assert(out && fwrite(flash, 1, 131072, out) == 131072);
        fclose(out);
        free(flash);
    }
}

static unsigned keys(int frame, bool trade, int i)
{
    if (!trade)
        return frame == 45 || frame == 90 ? 1 : frame == 180 ? 4 : 0;
    // Speak to the attendant, accept the save, connect and walk to both seats.
    if (frame < 1200)
        return frame >= 20 && frame < 27 ? 64 : frame >= 40 && frame % 20 == 0 ? 1 : 0;
    if (frame < 1228 || (frame >= 1260 && frame < 1280)) return 64;
    if (frame >= 1240 && frame < 1252) return i ? 16 : 32;
    if (frame == 1860 || frame == 5230) return 128;
    if (frame == 1850 || frame == 1870 || frame == 5250 || frame == 5290) return 1;
    if (frame >= 1900 && frame < 4650 && frame % 40 == 0) return 1;
    // Leave the seats, walk to the south exit, confirm and move in Viridian.
    if (frame >= 5700 && frame < 5730) return 128;
    if (frame >= 5780 && frame < 5792) return i ? 32 : 16;
    if (frame >= 5850 && frame < 5900) return 128;
    if (frame >= 6050 && frame < 6530 && frame % 30 == 0) return 1;
    return frame >= 6800 && frame < 6830 ? 128 : 0;
}

int main(int argc, char **argv)
{
    assert(argc == 2 || argc == 3);
    bool trade = argc == 3;
    static struct mLogger logger = {.log = quiet};
    mLogSetDefaultLogger(&logger);
    mLockstepInit(&cable.d);
    GBASIOLockstepInit(&cable);
    cable.d.signal = notify;
    cable.d.wait = block;
    cable.d.addCycles = add;
    cable.d.useCycles = use;
    cable.d.unusedCycles = available;
    cable.d.unload = unload;
    start(argv[1], 0, trade);
    start(argv[1], 1, trade);
    int last = -1, checks = 0;
    for (int iter = 0; iter < 30000000; iter++)
    {
        int frame = (int)cores[0]->frameCounter(cores[0]) - (trade ? 1050 : 850);
        // Run the slave while the master waits or there is cycle credit.
        int i = cable.attachedMulti < 2 ? iter % 2 : waiting || cycles > 0;
        struct mCore *c = cores[i];
        c->setKeys(c, keys(frame, trade, i));
        c->runLoop(c);
        if (frame == last) continue;
        last = frame;
        if (trade)
        {
            if (frame == 0) prepareParty();
            if (frame == 1200 || frame == 1840 || frame == 5200) check(frame, true);
            if (frame == 100 || frame == 1200 || frame == 1840 || frame == 2100 ||
                frame == 5200 || frame == 5600 || frame == 6000 || frame == 6700 || frame == 7100)
                snapshot(frame);
            if (frame == 6700 || frame == 7100)
            {
                check(frame, false);
                checkExit(frame);
                if (frame == 7100) return 0;
            }
        }
        else if (frame == 70 || frame == 170 || frame == 190 || frame == 220)
        {
            check(frame, frame < 180);
            if (++checks == 4)
            {
                puts("PASS GBA cable: both peers received A/B and closed the session");
                return 0;
            }
        }
    }
    return 1;
}
