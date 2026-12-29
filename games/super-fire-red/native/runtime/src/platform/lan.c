#include <stdlib.h>
#include <SDL2/SDL.h>
#include "global.h"
#include "lan.h"
#include "game_settings.h"
#include "item.h"
#include "main.h"
#include "overworld.h"
#include "pokemon.h"
#include "link.h"
#include "link_rfu.h"
#include "pokemon_jump.h"
#include "berry_crush.h"
#include "dodrio_berry_picking.h"

// A private, trusted LAN only. One record per logic tick, identical little-endian builds.
struct Frame {
    u32 sequence, barrier;
    u16 length, closing;
    u16 command[7];
    u8 block[BLOCK_BUFFER_SIZE];
};
static struct Frame local, remote;
static int active, id, received, requested, held, attempted;

int LanActive(void) { return active; }
int LanId(void) { return id; }
int LanReady(void) { return !local.length && local.barrier <= remote.barrier; }
int LanBlocks(void) { return received; }
void LanClear(int mask) { received &= ~mask; }
void LanBarrier(void) { local.barrier++; }
void LanFinish(void) { local.closing = 1; }

void LanPacket(const void *data)
{
    local.command[0] = RFUCMD_SEND_PACKET;
    memcpy(local.command + 1, data, RFU_PACKET_SIZE * sizeof(u16));
}

int LanBlock(const void *data, int size)
{
    if (size <= 0 || size > BLOCK_BUFFER_SIZE || local.length)
        return 0;
    memcpy(local.block, data, size);
    local.length = size;
    return 1;
}

static void notice(const char *en, const char *pt)
{
    const char *msg = GameSettings_GetLanguage() == GAME_LANGUAGE_PTBR ? pt : en;
    SDL_Log("LAN: %s", msg);
    if (!getenv("FIRERED_PC_TEST_FRAMES"))
        SDL_ShowSimpleMessageBox(SDL_MESSAGEBOX_INFORMATION, "G World LAN", msg, NULL);
}

static void stop(void)
{
    LanClose();
    active = received = 0;
    gWirelessCommType = gReceivedRemoteLinkPlayers = 0;
    memset(gRecvCmds, 0, sizeof(gRecvCmds));
}

static void leave(void)
{
    stop();
    SDL_Log("LAN: field return");
    CB2_ReturnToField();
}

static void receive(int who, const struct Frame *frame)
{
    memcpy(gRecvCmds[who], frame->command, sizeof(frame->command));
    if (frame->length) {
        memcpy(gBlockRecvBuffer[who], frame->block, frame->length);
        received |= 1 << who;
    }
}

void LanTick(void)
{
    if (!LanExchange(&local, &remote, sizeof(local)) || remote.sequence != local.sequence
        || remote.length > BLOCK_BUFFER_SIZE || remote.closing > 1
        || (remote.command[0] && remote.command[0] != RFUCMD_SEND_PACKET)) {
        stop();
        notice("Connection lost. Reload your last save.", "Conexão perdida. Reabra o último save.");
        DoSoftReset();
        return;
    }
    receive(id, &local);
    receive(1-id, &remote);

    memset(local.command, 0, sizeof(local.command));
    local.length = 0;
    local.sequence++;
    if (local.sequence == 300) SDL_Log("LAN: tick 300");
    if (local.closing && remote.closing) {
        SDL_Log("LAN: closed at tick %u", local.sequence);
        stop();
    }
}

static void begin(void)
{
    if (requested == 1) StartPokemonJump(0, leave);
    if (requested == 2) StartDodrioBerryPicking(0, leave);
    if (requested == 3) StartBerryCrush(leave);
}

int LanStart(void)
{
    // SDL_getenv on Windows reuses its buffer across unrelated lookups.
    const char *address = getenv("GW_LAN");
    if (!address || !*address || active || gReceivedRemoteLinkPlayers || gWirelessCommType)
        return 0;
    const Uint8 *keys = SDL_GetKeyboardState(NULL);
    int mode = keys[SDL_SCANCODE_F8] ? 1 : keys[SDL_SCANCODE_F9] ? 2 : keys[SDL_SCANCODE_F10] ? 3 : 0;
    if (!attempted && getenv("FIRERED_PC_TEST_FRAMES") && getenv("GW_LAN_TEST"))
        mode = SDL_atoi(getenv("GW_LAN_TEST"));
    if (!mode || held || mode > 3 || mode < 1) {
        held = mode;
        return 0;
    }
    held = attempted = 1;
    u16 species = GetMonData(gPlayerParty, MON_DATA_SPECIES_OR_EGG);
    if (!gPlayerPartyCount || (mode == 1 && !IsSpeciesAllowedInPokemonJump(species))
        || (mode == 2 && species != SPECIES_DODRIO)) {
        SDL_Log("LAN: species %d", species);
        notice("Put an eligible Pokemon first.", "Coloque um Pokémon elegível em primeiro.");
        return 0;
    }
    if (mode == 3 && !HasAtLeastOneBerry()) {
        notice("Bring a Berry.", "Leve uma fruta.");
        return 0;
    }
    id = SDL_strcmp(address, "host") != 0;
    u32 hello = 0x47570100u | mode, reply;
    if (!LanConnect(id ? address : NULL, 38672)
        || !LanExchange(&hello, &reply, sizeof(hello)) || reply != hello) {
        LanClose();
        notice("Check IP and game mode.", "Confira o IP e a modalidade.");
        return 0;
    }
    requested = mode;
    memset(&local, 0, sizeof(local));
    memset(&remote, 0, sizeof(remote));
    memset(gRecvCmds, 0, sizeof(gRecvCmds));
    memset(gLinkPlayers, 0, sizeof(gLinkPlayers));
    for (int i = 0; i < 2; i++) {
        gLinkPlayers[i].name[0] = 0xCA; // P
        gLinkPlayers[i].name[1] = 0xA2 + i;
        gLinkPlayers[i].name[2] = 0xFF;
        gLinkPlayers[i].language = LANGUAGE_ENGLISH;
    }
    active = gWirelessCommType = gReceivedRemoteLinkPlayers = 1;
    SDL_Log("LAN: player %d mode %d", id, mode);
    SetMainCallback2(begin);
    return 1;
}
