// Runs region pilot cases; the ROM hook chooses the held keys and asks for screenshots.
#define TRAINING_UI_FIXTURE
#include "hardcore_smoke.c"
#undef main
#include <assert.h>
#ifdef CHECK_HOENN_WATER
// Bytes 0..7 of gPilotResult remain reserved for the coastal route.
struct BattleTrace {
    unsigned started, won, frames;
};

static void TraceBattle(struct mCore *core, uint32_t result, unsigned frame, unsigned test,
                        struct BattleTrace *trace, const char *prefix, color_t *pixels)
{
    unsigned started = core->busRead8(core, result + 8);
    unsigned won = core->busRead8(core, result + 9);
    unsigned active = core->busRead8(core, result + 13);
    if (started != trace->started || won != trace->won || (!active && trace->frames)) {
        fprintf(stderr, "battle case=%u frame=%u step=%u started=%u won=%u trainers=%u wild=%u outcome=%u active=%u trainer=%u species=%u\n",
                test, frame, core->busRead16(core, result), started, won,
                core->busRead8(core, result + 10), core->busRead8(core, result + 11),
                core->busRead8(core, result + 12), active, core->busRead16(core, result + 14),
                core->busRead16(core, result + 16));
    }
    if (!active || started != trace->started) trace->frames = 0;
    trace->started = started;
    trace->won = won;
    if (!active || !started) return;
    ++trace->frames;
    // Keep only the latest diagnostic for prolonged battles.
    if (trace->frames == 280 || (trace->frames >= 1200 && (trace->frames - 1200) % 1800 == 0)) {
        char label[64];
        snprintf(label, sizeof label, "case%u-battle%u%s", test, started - 1,
                 trace->frames == 280 ? "" : "-late");
        Shot(prefix, label, pixels);
    }
}
#endif

int main(int argc, char **argv)
{
    assert(argc == 9 || argc == 11);
    color_t *pixels;
    struct mCore *core = OpenTestCore(argv[1], &pixels); assert(core);
    static struct mLogger logger = {.log = TestLog};
    sLogCore = core; sLogPixels = pixels; sLogPrefix = argv[2]; mLogSetDefaultLogger(&logger);
    unsigned cases = strtoul(argv[3], 0, 0);
    uint32_t addrCase = strtoul(argv[4], 0, 0), addrStage = strtoul(argv[5], 0, 0), addrResult = strtoul(argv[6], 0, 0);
    uint32_t addrKeys = strtoul(argv[7], 0, 0), addrShot = strtoul(argv[8], 0, 0);
#ifdef CHECK_HOENN_WATER
    const unsigned tiles[] = {432, 464, 496, 480};
    unsigned initial[4] = {0}, changed[4] = {0};
#endif
    unsigned first = argc == 11 ? strtoul(argv[9], 0, 0) : 1;
    unsigned stride = argc == 11 ? strtoul(argv[10], 0, 0) : 1;
    assert(first >= 1 && first <= cases && stride >= 1);
    for (unsigned test = first; test <= cases; test += stride) {
        core->reset(core); for (int i = 0; i < 400; i++) core->runFrame(core);
        core->busWrite32(core, addrCase, test);
        unsigned stage = 0;
#ifdef CHECK_HOENN_WATER
        struct BattleTrace battle = {0};
#endif
        for (unsigned f = 0; f < 200000 && stage < 3; f++) {
            core->setKeys(core, core->busRead16(core, addrKeys));
            core->runFrame(core);
#ifdef CHECK_HOENN_WATER
            if (core->busRead32(core, addrStage))
                TraceBattle(core, addrResult, f, test, &battle, argv[2], pixels);
            if (!battle.frames && core->busRead32(core, addrStage) == 1 && core->busRead16(core, addrResult) == 90) {
                for (unsigned i = 0; i < 4; i++) {
                    unsigned hash = 1;
                    for (unsigned j = 0; j < 6 * 32; j += 4)
                        hash = hash * 33 + core->busRead32(core, 0x06000000 + tiles[i] * 32 + j);
                    if (!initial[i]) initial[i] = hash;
                    if (hash != initial[i]) changed[i] = 1;
                }
            }
#endif
            unsigned shot = core->busRead32(core, addrShot);
            if (shot) {
                char label[32]; snprintf(label, sizeof label, "case%u-step%u", test, shot - 1); Shot(argv[2], label, pixels);
                core->busWrite32(core, addrShot, 0);
            }
            stage = core->busRead32(core, addrStage);
        }
        if (stage < 3) { char label[32]; snprintf(label, sizeof label, "case%u-stuck", test); Shot(argv[2], label, pixels); }
        printf("case=%u stage=%u text=", test, stage);
        for (unsigned i = 0; i < 128; i++) printf("%02x", core->busRead8(core, addrResult + i));
        printf("\n");
        fflush(stdout);
    }
#ifdef CHECK_HOENN_WATER
    for (unsigned i = 0; i < 4; i++) {
        printf("Hoenn tile %u changed=%u\n", tiles[i], changed[i]);
        if (!changed[i]) return 2;
    }
#endif
    core->deinit(core); free(pixels); return 0;
}
