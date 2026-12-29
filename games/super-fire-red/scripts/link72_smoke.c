// Host harness for the built-in LinkTestScreen. No ROM patch or save file.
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

static void start(const char *rom, int i)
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
    GBASIOLockstepNodeCreate(&nodes[i]);
    assert(GBASIOLockstepAttachNode(&cable, &nodes[i]));
    GBASIOSetDriver(&((struct GBA *)c->board)->sio, &nodes[i].d, SIO_MULTI);
    uint32_t save = c->busRead32(c, ADDR_SAVE);
    assert(save >= 0x02000000 && save < 0x02040000);
    // Isolated names A/B and callback for the existing ROM diagnostic.
    c->busWrite16(c, save, 0xffbb + i);
    c->busWrite32(c, ADDR_MAIN + 4, ADDR_TEST | 1);
}

static void check(int frame)
{
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        uint32_t status = c->busRead32(c, ADDR_STATUS);
        int remote = c->busRead8(c, ADDR_REMOTE);
        printf("frame=%d player=%d status=%08x remote=%d\n", frame, i, status, remote);
        if (frame < 180)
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
static void openTrade(void)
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
        c->busWrite32(c, ADDR_MAIN + 4, ADDR_TRADE | 1);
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
        assert(c->busRead8(c, ADDR_COUNT) == 2 && c->busRead8(c, ADDR_ECNT) == 2);
        assert(c->busRead32(c, ADDR_MAIN + 4) == (ADDR_TRADEMENU | 1));
        assert(c->busRead32(c, ADDR_ENEMY) == cores[1-i]->busRead32(cores[1-i], ADDR_PLAYER));
        printf("frame=%d player=%d pid=%08x other=%08x\n", frame, i,
            c->busRead32(c, ADDR_PLAYER), c->busRead32(c, ADDR_ENEMY));
    }
}

static void checkExit(void)
{
    for (int i = 0; i < 2; i++)
    {
        struct mCore *c = cores[i];
        assert(c->busRead32(c, ADDR_MAIN + 4) == (ADDR_RETURN | 1));
        void *flash = NULL;
        assert(c->savedataClone(c, &flash) == 131072 && flash);
        FILE *out = fopen(i ? "p2.bin" : "p1.bin", "wb");
        assert(out && fwrite(flash, 1, 131072, out) == 131072);
        fclose(out);
        free(flash);
    }
}

static unsigned keys(int frame, bool trade)
{
    if (!trade)
        return frame == 45 || frame == 90 ? 1 : frame == 180 ? 4 : 0;
    if (frame == 460 || frame == 3830) return 128; // Down to Trade, later Exit
    if (frame == 45 || frame == 450 || frame == 470 || frame == 3850 || frame == 3890)
        return 1;
    return frame >= 500 && frame < 3250 && frame % 40 == 0 ? 1 : 0;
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
    start(argv[1], 0);
    start(argv[1], 1);
    int last = -1, checks = 0;
    for (int iter = 0; iter < 30000000; iter++)
    {
        int frame = (int)cores[0]->frameCounter(cores[0]) - 850;
        // Run the slave while the master waits or there is cycle credit.
        int i = cable.attachedMulti < 2 ? iter % 2 : waiting || cycles > 0;
        struct mCore *c = cores[i];
        c->setKeys(c, keys(frame, trade));
        c->runLoop(c);
        if (frame == last) continue;
        last = frame;
        if (trade)
        {
            if (frame == 70) check(frame);
            if (frame == 100) openTrade();
            if (frame == 440 || frame == 3800) snapshot(frame);
            if (frame == 3980)
            {
                check(frame);
                checkExit();
                return 0;
            }
        }
        else if (frame == 70 || frame == 170 || frame == 190 || frame == 220)
        {
            check(frame);
            if (++checks == 4)
            {
                puts("PASS GBA cable: both peers received A/B and closed the session");
                return 0;
            }
        }
    }
    return 1;
}
