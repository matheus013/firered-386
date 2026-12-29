// Cosmetic walking companion. No object-event slot, save field or collision.
#include "global.h"
#include "game_settings.h"
#include "party_follower.h"
#ifdef GWORLD_CASTFORM
#include "field_weather.h"
#include "constants/weather.h"
#endif
#include "gflib.h"
#include "event_object_movement.h"
#include "fieldmap.h"
#include "field_player_avatar.h"
#include "metatile_behavior.h"
#include "overworld.h"
#include "pokemon.h"
#include "pokemon_icon.h"
#include "script.h"
#include "constants/map_types.h"
#include "constants/maps.h"
#include "event_data.h"
#include "constants/songs.h"
#include "sound.h"
#include "constants/metatile_behaviors.h"
#include "constants/event_objects.h"
#include "constants/species.h"

// FireRed field sheets contain south, north and west. East mirrors west.
#define TAG_FOLLOWER 0xDA7D
static const u8 sFieldGraphics[] = {
    [SPECIES_CHANSEY] = OBJ_EVENT_GFX_CHANSEY,
    [SPECIES_CLEFAIRY] = OBJ_EVENT_GFX_CLEFAIRY,
    [SPECIES_CUBONE] = OBJ_EVENT_GFX_CUBONE,
    [SPECIES_DODUO] = OBJ_EVENT_GFX_DODUO,
    [SPECIES_FEAROW] = OBJ_EVENT_GFX_FEAROW,
    [SPECIES_JIGGLYPUFF] = OBJ_EVENT_GFX_JIGGLYPUFF,
    [SPECIES_KABUTO] = OBJ_EVENT_GFX_KABUTO,
    [SPECIES_KANGASKHAN] = OBJ_EVENT_GFX_KANGASKHAN,
    [SPECIES_LAPRAS] = OBJ_EVENT_GFX_LAPRAS,
    [SPECIES_MACHOKE] = OBJ_EVENT_GFX_MACHOKE,
    [SPECIES_MACHOP] = OBJ_EVENT_GFX_MACHOP,
    [SPECIES_MEOWTH] = OBJ_EVENT_GFX_MEOWTH,
    [SPECIES_NIDORAN_F] = OBJ_EVENT_GFX_NIDORAN_F,
    [SPECIES_NIDORAN_M] = OBJ_EVENT_GFX_NIDORAN_M,
    [SPECIES_NIDORINO] = OBJ_EVENT_GFX_NIDORINO,
    [SPECIES_OMANYTE] = OBJ_EVENT_GFX_OMANYTE,
    [SPECIES_PIDGEOT] = OBJ_EVENT_GFX_PIDGEOT,
    [SPECIES_PIDGEY] = OBJ_EVENT_GFX_PIDGEY,
    [SPECIES_PIKACHU] = OBJ_EVENT_GFX_PIKACHU,
    [SPECIES_POLIWRATH] = OBJ_EVENT_GFX_POLIWRATH,
    [SPECIES_PSYDUCK] = OBJ_EVENT_GFX_PSYDUCK,
    [SPECIES_SEEL] = OBJ_EVENT_GFX_SEEL,
    [SPECIES_SLOWBRO] = OBJ_EVENT_GFX_SLOWBRO,
    [SPECIES_SLOWPOKE] = OBJ_EVENT_GFX_SLOWPOKE,
    [SPECIES_SPEAROW] = OBJ_EVENT_GFX_SPEAROW,
    [SPECIES_VOLTORB] = OBJ_EVENT_GFX_VOLTORB,
    [SPECIES_WIGGLYTUFF] = OBJ_EVENT_GFX_WIGGLYTUFF,
};

#include "data/follower_starters.h"
#include "data/follower_families.h"
#include "data/follower_routes.h"
#include "data/follower_garden.h"
#include "data/follower_bugs.h"

static const struct ObjectEventGraphicsInfo *BugGraphics(u16 icon)
{
    if (icon >= SPECIES_CATERPIE && icon <= SPECIES_BUTTERFREE)
        return &sCaterpieFamily[icon - SPECIES_CATERPIE];
    if (icon >= SPECIES_WEEDLE && icon <= SPECIES_BEEDRILL)
        return &sWeedleFamily[icon - SPECIES_WEEDLE];
    if (icon >= SPECIES_PARAS && icon <= SPECIES_PARASECT)
        return &sParasFamily[icon - SPECIES_PARAS];
    if (icon >= SPECIES_VENONAT && icon <= SPECIES_VENOMOTH)
        return &sVenonatFamily[icon - SPECIES_VENONAT];
    if (icon >= SPECIES_LEDYBA && icon <= SPECIES_LEDIAN)
        return &sLedybaFamily[icon - SPECIES_LEDYBA];
    if (icon >= SPECIES_SPINARAK && icon <= SPECIES_ARIADOS)
        return &sSpinarakFamily[icon - SPECIES_SPINARAK];
    if (icon >= SPECIES_WURMPLE && icon <= SPECIES_DUSTOX)
        return &sWurmpleFamily[icon - SPECIES_WURMPLE];
    if (icon >= SPECIES_SURSKIT && icon <= SPECIES_MASQUERAIN)
        return &sSurskitFamily[icon - SPECIES_SURSKIT];
    return NULL;
}

static bool8 IsWingedBug(u16 species)
{
    return species == SPECIES_BUTTERFREE || species == SPECIES_BEEDRILL || species == SPECIES_VENOMOTH
        || species == SPECIES_BEAUTIFLY || species == SPECIES_DUSTOX
        || species == SPECIES_LEDYBA || species == SPECIES_LEDIAN || species == SPECIES_MASQUERAIN;
}

static const struct ObjectEventGraphicsInfo *GardenGraphics(u16 icon)
{
    if (icon >= SPECIES_ODDISH && icon <= SPECIES_VILEPLUME)
        return &sOddishFamily[icon - SPECIES_ODDISH];
    if (icon == SPECIES_BELLOSSOM)
        return &sBellossomFamily[icon - SPECIES_BELLOSSOM];
    if (icon >= SPECIES_BELLSPROUT && icon <= SPECIES_VICTREEBEL)
        return &sBellsproutFamily[icon - SPECIES_BELLSPROUT];
    if (icon >= SPECIES_HOPPIP && icon <= SPECIES_JUMPLUFF)
        return &sHoppipFamily[icon - SPECIES_HOPPIP];
    if (icon >= SPECIES_SUNKERN && icon <= SPECIES_SUNFLORA)
        return &sSunkernFamily[icon - SPECIES_SUNKERN];
    if (icon >= SPECIES_LOTAD && icon <= SPECIES_LUDICOLO)
        return &sLotadFamily[icon - SPECIES_LOTAD];
    if (icon >= SPECIES_SEEDOT && icon <= SPECIES_SHIFTRY)
        return &sSeedotFamily[icon - SPECIES_SEEDOT];
    if (icon >= SPECIES_CACNEA && icon <= SPECIES_CACTURNE)
        return &sCacneaFamily[icon - SPECIES_CACNEA];
    return NULL;
}

static const struct ObjectEventGraphicsInfo *LookupFieldGraphics(u16 icon)
{
    if (BugGraphics(icon) != NULL)
        return BugGraphics(icon);
    if (icon >= SPECIES_BULBASAUR && icon <= SPECIES_BLASTOISE)
        return &sKantoStarters[icon - SPECIES_BULBASAUR];
    if (icon >= SPECIES_CHIKORITA && icon <= SPECIES_FERALIGATR)
        return &sJohtoStarters[icon - SPECIES_CHIKORITA];
    if (icon >= SPECIES_TREECKO && icon <= SPECIES_SWAMPERT)
        return &sHoennStarters[icon - SPECIES_TREECKO];
    if (icon >= SPECIES_PICHU && icon <= SPECIES_TOGETIC)
        return &sNursery[icon - SPECIES_PICHU];
    if (icon >= SPECIES_EEVEE && icon <= SPECIES_FLAREON)
        return &sStoneEvolutions[icon - SPECIES_EEVEE];
    if (icon >= SPECIES_ESPEON && icon <= SPECIES_UMBREON)
        return &sFriendshipEvolutions[icon - SPECIES_ESPEON];
    if (icon == SPECIES_RAICHU)
        return &sThunder[icon - SPECIES_RAICHU];
    if (icon == SPECIES_CLEFABLE)
        return &sMoon[icon - SPECIES_CLEFABLE];
    if (icon >= SPECIES_RATTATA && icon <= SPECIES_RATICATE)
        return &sRouteRats[icon - SPECIES_RATTATA];
    if (icon == SPECIES_PIDGEOTTO)
        return &sRouteBird[icon - SPECIES_PIDGEOTTO];
    if (icon >= SPECIES_SENTRET && icon <= SPECIES_FURRET)
        return &sRouteScouts[icon - SPECIES_SENTRET];
    if (icon >= SPECIES_POOCHYENA && icon <= SPECIES_LINOONE)
        return &sRouteRunners[icon - SPECIES_POOCHYENA];
    if (icon >= SPECIES_SANDSHREW && icon <= SPECIES_SANDSLASH)
        return &sRouteShrews[icon - SPECIES_SANDSHREW];
    if (icon == SPECIES_PERSIAN)
        return &sRouteCat[icon - SPECIES_PERSIAN];
    if (icon >= ARRAY_COUNT(sFieldGraphics) || !sFieldGraphics[icon])
        return GardenGraphics(icon);
    return GetObjectEventGraphicsInfo(sFieldGraphics[icon]);
}

#define ICON_BYTES (16 * TILE_SIZE_4BPP)

// Registered sheets must provide south, north and west in the same format.
// The single OAM allocation can hold either four or sixteen 4bpp tiles.
static const struct ObjectEventGraphicsInfo *FieldGraphics(u16 icon)
{
    const struct ObjectEventGraphicsInfo *info = LookupFieldGraphics(icon);
    u16 bytes;
    u8 i;
    if (!info || !info->images)
        return NULL;
    bytes = info->images[0].size;
    if (bytes != 4 * TILE_SIZE_4BPP && bytes != ICON_BYTES)
        return NULL;
    for (i = 0; i < 3; i++)
        if (!info->images[i].data || info->images[i].size != bytes)
            return NULL;
    return info;
}

static const struct OamData sFollowerOam = {
    .shape = SPRITE_SHAPE(32x32),
    .size = SPRITE_SIZE(32x32),
};
static const struct SpriteFrameImage sFollowerImage = {NULL, ICON_BYTES};
static const struct SpriteTemplate sFollowerTemplate = {
    .tileTag = TAG_NONE,
    .paletteTag = TAG_NONE,
    .oam = &sFollowerOam,
    .anims = gDummySpriteAnimTable,
    .images = &sFollowerImage,
    .affineAnims = gDummySpriteAffineAnimTable,
    .callback = SpriteCallbackDummy,
};

// Keep the trail on the sprite so resetting sprites also resets the trail.
#define sIcon data[0]
#define sLeaderX data[1]
#define sLeaderY data[2]
#define sTrailX data[3]
#define sTrailY data[4]
#define sFromX data[5]
#define sFromY data[6]
#define sPose data[7] // Idle tick (0-4,11-13), uploaded frame (5-6), greeting progress (7-10).
#define FOLLOWER_EAVE (1 << 14)
#define FOLLOWER_DOUBLE_HOP (1 << 15)

static u8 IdleTick(const struct Sprite *sprite)
{
    return (sprite->sPose & 31) | ((sprite->sPose >> 6) & 0xE0);
}

static bool8 IsDevonLab(void)
{
    return gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_2F)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_RUSTBORO_CITY_DEVON_CORP_2F);
}

#ifdef GWORLD_CASTFORM
// Pack-only graphics IDs. Never use them as save, party or battle species.
enum {
    PARTNER_CASTFORM_SUNNY = SPECIES_UNOWN_QMARK + 1,
    PARTNER_CASTFORM_RAINY,
    PARTNER_CASTFORM_SNOWY
};

static u16 CastformSheet(u8 weather)
{
    switch (weather)
    {
    case WEATHER_SUNNY:
    case WEATHER_DROUGHT:
        return PARTNER_CASTFORM_SUNNY;
    case WEATHER_RAIN:
    case WEATHER_RAIN_THUNDERSTORM:
    case WEATHER_DOWNPOUR:
        return PARTNER_CASTFORM_RAINY;
    case WEATHER_SNOW:
        return PARTNER_CASTFORM_SNOWY;
    default:
        return SPECIES_CASTFORM;
    }
}
#endif

static u16 GetWalkingIcon(bool8 gameplay)
{
    u16 species;
    u8 type;
    if (!gameplay || gPaletteFade.active || ArePlayerFieldControlsLocked()
        || ScriptContext_IsEnabled() || gPlayerAvatar.preventStep
        || !(gPlayerAvatar.flags & PLAYER_AVATAR_FLAG_ON_FOOT)
        || gPlayerAvatar.flags & (PLAYER_AVATAR_FLAG_SURFING | PLAYER_AVATAR_FLAG_FORCED)
        || !gPlayerPartyCount || gPlayerAvatar.objectEventId >= OBJECT_EVENTS_COUNT
        || gPlayerAvatar.spriteId >= MAX_SPRITES || !gObjectEvents[gPlayerAvatar.objectEventId].active
        || !gSprites[gPlayerAvatar.spriteId].inUse || gSprites[gPlayerAvatar.spriteId].invisible)
        return SPECIES_NONE;
    type = GetCurrentMapType();
    if (type != MAP_TYPE_TOWN && type != MAP_TYPE_CITY && type != MAP_TYPE_ROUTE && !IsDevonLab())
        return SPECIES_NONE;
    species = GetMonData(&gPlayerParty[0], MON_DATA_SPECIES_OR_EGG);
    if (!species || species >= SPECIES_EGG)
        return SPECIES_NONE;
#ifdef GWORLD_CASTFORM
    if (species == SPECIES_CASTFORM)
        return CastformSheet(GetCurrentWeather());
#endif
    return GetIconSpecies(species, GetMonData(&gPlayerParty[0], MON_DATA_PERSONALITY));
}

// Preserve the existing trail while the dialogue locks field controls.
static bool8 sFollowerTalking;

static const u8 *PartnerReaction(void)
{
    // Map and terrain cues adapted from the Merrp follower conditions.
    static const u8 league[] = _("Your partner gazes up at\nthe POKéMON LEAGUE.");
    static const u8 leaguePt[] = _("Seu parceiro olha para\na LIGA POKéMON.");
    static const u8 peak[] = _("Your partner watches smoke\nrise from MT. CHIMNEY.");
    static const u8 peakPt[] = _("Seu parceiro observa a fumaça\nque sobe do MT. CHIMNEY.");
    static const u8 splash[] = _("Your partner splashes you\nwhile playing in the water!");
    static const u8 splashPt[] = _("Seu parceiro brinca na água\ne molha você!");
    static const u8 sand[] = _("Your partner follows your\nfootprints in the sand.");
    static const u8 sandPt[] = _("Seu parceiro segue suas\npegadas na areia.");
    static const u8 grass[] = _("A blade of grass tickles\nyour partner's nose.");
    static const u8 grassPt[] = _("Uma folha de capim faz cócegas\nno nariz do seu parceiro.");
    static const u8 ice[] = _("Your partner slips on the ice\nbut catches its balance.");
    static const u8 icePt[] = _("Seu parceiro escorrega no gelo,\nmas recupera o equilíbrio.");
    static const u8 tired[] = _("Your partner slows down.\nIt could use a rest.");
    static const u8 tiredPt[] = _("Seu parceiro diminui o passo.\nPrecisa descansar.");
    static const u8 sick[] = _("Your partner shivers.\nSomething feels wrong.");
    static const u8 sickPt[] = _("Seu parceiro treme.\nAlgo está errado.");
    static const u8 lamp[] = _("Your partner watches the beam\nsweep across the sea.");
    static const u8 lampPt[] = _("Seu parceiro observa a luz\ndo farol cruzar o mar.");
    static const u8 lab[] = _("Your partner sniffs around\nthe workbenches.");
    static const u8 labPt[] = _("Seu parceiro fareja as\nbancadas da oficina.");
    static const u8 happy[] = _("Your partner presses close\nto you and smiles.");
    static const u8 happyPt[] = _("Seu parceiro se aconchega\nem você e sorri.");
    static const u8 route[] = _("Your partner studies the trail\nfor fresh tracks.");
    static const u8 routePt[] = _("Seu parceiro procura pegadas\nnovas na trilha.");
    static const u8 town[] = _("Your partner looks around\nat the passing crowd.");
    static const u8 townPt[] = _("Seu parceiro olha as pessoas\nque passam pela rua.");
    struct Pokemon *mon = &gPlayerParty[0];
    bool8 pt = GameSettings_GetLanguage() == GAME_LANGUAGE_PTBR;
    s16 x, y;
    u8 ground;
    if (GetMonData(mon, MON_DATA_HP) * 4 <= GetMonData(mon, MON_DATA_MAX_HP))
        return pt ? tiredPt : tired;
    if (GetMonData(mon, MON_DATA_STATUS))
        return pt ? sickPt : sick;
    if (IsDevonLab())
        return pt ? labPt : lab;
    if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_JOHTO_OLIVINE_CITY)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_JOHTO_OLIVINE_CITY))
        return pt ? lampPt : lamp;
    if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HOENN_EVER_GRANDE_CITY)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_EVER_GRANDE_CITY))
        return pt ? leaguePt : league;
    if (gSaveBlock1Ptr->location.mapGroup == MAP_GROUP(MAP_HOENN_ROUTE112)
        && gSaveBlock1Ptr->location.mapNum == MAP_NUM(MAP_HOENN_ROUTE112))
        return pt ? peakPt : peak;
    if (GetMonData(mon, MON_DATA_FRIENDSHIP) >= 220)
        return pt ? happyPt : happy;
    // The interaction already established that the facing tile holds the partner.
    GetXYCoordsOneStepInFrontOfPlayer(&x, &y);
    ground = MapGridGetMetatileBehaviorAt(x, y);
    if (ground == MB_PUDDLE || ground == MB_SHALLOW_WATER)
        return pt ? splashPt : splash;
    if (MetatileBehavior_IsSand(ground))
        return pt ? sandPt : sand;
    if (MetatileBehavior_IsPokeGrass(ground))
        return pt ? grassPt : grass;
    if (ground == MB_ICE)
        return pt ? icePt : ice;
    if (GetCurrentMapType() == MAP_TYPE_ROUTE)
        return pt ? routePt : route;
    return pt ? townPt : town;
}

const u8 *GetPartyFollowerInteraction(s16 x, s16 y)
{
    extern const u8 EventScript_PartnerReaction[];
    u8 i;
    if (!JOY_HELD(B_BUTTON) || !GetWalkingIcon(TRUE))
        return NULL;
    for (i = 0; i < MAX_SPRITES; i++)
    {
        const struct Sprite *sprite = &gSprites[i];
        if (sprite->inUse && sprite->template == &sFollowerTemplate && !sprite->invisible
            && sprite->sTrailX == x && sprite->sTrailY == y)
        {
            StringCopy(gStringVar4, PartnerReaction());
            sFollowerTalking = TRUE;
            return EventScript_PartnerReaction;
        }
    }
    return NULL;
}

#ifdef GWORLD_PARTNERS
struct PartnerSheet
{
    u8 frames[6][ICON_BYTES];
    u16 palettes[2][16];
    u8 northClearance;
    u8 padding[3];
};
extern const struct PartnerSheet gPartnerFrames[];
static bool8 HasPartnerFrames(u16 icon)
{
#ifdef GWORLD_CASTFORM
    if (icon >= PARTNER_CASTFORM_SUNNY && icon <= PARTNER_CASTFORM_SNOWY)
        return TRUE;
#endif
    return (icon > 0 && icon <= SPECIES_UNOWN_QMARK && icon != SPECIES_EGG
            && (icon < 252 || icon > 276));
}
#else
#define HasPartnerFrames(icon) FALSE
#endif

static struct Sprite *NewFollower(u16 icon, s16 x, s16 y)
{
    u8 id, slot;
    struct Sprite *sprite;
    const struct ObjectEventGraphicsInfo *info = FieldGraphics(icon);
    if (IndexOfSpritePaletteTag(TAG_FOLLOWER) != 0xFF)
        return NULL;
    slot = AllocSpritePalette(TAG_FOLLOWER);
    if (slot == 0xFF)
        return NULL;
#ifdef GWORLD_PARTNERS
    if (HasPartnerFrames(icon))
        LoadPalette(gPartnerFrames[icon].palettes[IsMonShiny(&gPlayerParty[0]) ? 1 : 0],
                    OBJ_PLTT_ID(slot), PLTT_SIZE_4BPP);
    else
#endif
    if (info && info->paletteTag != TAG_NONE)
        PatchObjectPalette(info->paletteTag, slot);
    else
        LoadPalette(gMonIconPaletteTable[gMonIconPaletteIndices[icon]].data, OBJ_PLTT_ID(slot), PLTT_SIZE_4BPP);
    id = CreateSpriteAtEnd(&sFollowerTemplate, 0, 0, 0);
    if (id == MAX_SPRITES)
    {
        FreeSpritePaletteByTag(TAG_FOLLOWER);
        return NULL;
    }
    sprite = &gSprites[id];
    sprite->invisible = TRUE;
    sprite->coordOffsetEnabled = TRUE;
    sprite->animBeginning = FALSE;
    sprite->animPaused = TRUE;
    sprite->oam.paletteNum = slot;
    if (info && !HasPartnerFrames(icon))
    {
        sprite->oam.size = info->images[0].size == ICON_BYTES ? SPRITE_SIZE(32x32) : SPRITE_SIZE(16x16);
        CalcCenterToCornerVec(sprite, sprite->oam.shape, sprite->oam.size, sprite->oam.affineMode);
    }
    sprite->sIcon = icon;
    sprite->sLeaderX = sprite->sTrailX = x;
    sprite->sLeaderY = sprite->sTrailY = y;
    return sprite;
}

// Face the companion for one greeting. A repeats it after landing, with
// a second hop at the friendship evolution threshold. Never consume input.
static u8 UpdateGreeting(struct Sprite *sprite, s16 remaining)
{
    static const u8 sHeight[] = {0, 1, 2, 3, 4, 4, 4, 4, 3, 2, 1, 0};
    static const u8 sDoubleHeight[] = {0, 1, 2, 3, 3, 2, 1, 0, 1, 2, 3, 4, 3, 2, 1, 0};
    s16 x, y;
    u8 step = (sprite->sPose >> 7) & 15;
    bool8 doubleHop = (sprite->sPose & FOLLOWER_DOUBLE_HOP) != 0;
    sprite->sPose &= ~FOLLOWER_DOUBLE_HOP;
    if (remaining || sprite->invisible)
        return 0;
    GetXYCoordsOneStepInFrontOfPlayer(&x, &y);
    if (x != sprite->sTrailX || y != sprite->sTrailY)
        return 0;
    if (!doubleHop && step == ARRAY_COUNT(sHeight) - 1)
    {
        if (!JOY_NEW(A_BUTTON))
            return step;
        doubleHop = GetMonData(&gPlayerParty[0], MON_DATA_FRIENDSHIP) >= 220;
        step = 0;
    }
    step++;
    if (doubleHop)
    {
        if (step == ARRAY_COUNT(sDoubleHeight) - 1)
            return ARRAY_COUNT(sHeight) - 1;
        sprite->sPose |= FOLLOWER_DOUBLE_HOP;
    }
    sprite->y -= doubleHop ? sDoubleHeight[step] : sHeight[step];
    return step;
}

// Select by sprite, not type. Grounded birds and two-legged runners keep
// their walking animation. No extra palette, sprite or per-frame type lookup.
enum {
    MOTION_NONE,
    MOTION_TROT,
    MOTION_STRETCH,
    MOTION_LEAP,
    MOTION_SLITHER,
    MOTION_SPLASH,
    MOTION_SIDESTEP,
    MOTION_SWAY,
    MOTION_JAB,
    MOTION_SCURRY,
    MOTION_STOMP,
    MOTION_SHIVER,
    MOTION_ROCK,
    MOTION_PRANCE,
    MOTION_FOCUS,
    MOTION_DRIFT,
    MOTION_PULSE,
    MOTION_BRACE,
    MOTION_PEEK,
    MOTION_GREET,
    MOTION_SKIP,
    MOTION_PERCH,
    MOTION_FEINT,
    MOTION_BREEZE,
    MOTION_SCAN,
    MOTION_SOAR,
    MOTION_HEAVE,
    MOTION_SHUFFLE,
    FLIGHT_HOVER,
    FLIGHT_GLIDE,
    FLIGHT_FLUTTER,
};
static const u8 sIconMotion[] = {
    [SPECIES_UNOWN] = MOTION_SCAN,
    [SPECIES_LUGIA] = MOTION_SOAR,
    [SPECIES_HO_OH] = MOTION_SOAR,
    [SPECIES_AERODACTYL] = MOTION_SOAR,
    [SPECIES_ARTICUNO] = MOTION_SOAR,
    [SPECIES_ZAPDOS] = MOTION_SOAR,
    [SPECIES_MOLTRES] = MOTION_SOAR,
    [SPECIES_DRAGONITE] = MOTION_SOAR,
    [SPECIES_TROPIUS] = MOTION_SOAR,
    [SPECIES_SALAMENCE] = MOTION_SOAR,
    [SPECIES_GROUDON] = MOTION_HEAVE,
    [SPECIES_REGIROCK] = MOTION_HEAVE,
    [SPECIES_REGICE] = MOTION_HEAVE,
    [SPECIES_REGISTEEL] = MOTION_HEAVE,
    [SPECIES_SLAKING] = MOTION_HEAVE,
    [SPECIES_LOUDRED] = MOTION_HEAVE,
    [SPECIES_EXPLOUD] = MOTION_HEAVE,
    [SPECIES_BAGON] = MOTION_SHUFFLE,
    [SPECIES_GRUMPIG] = MOTION_SHUFFLE,
    [SPECIES_SLAKOTH] = MOTION_SHUFFLE,
    [SPECIES_ANORITH] = MOTION_SHUFFLE,
    [SPECIES_EXEGGCUTE] = MOTION_SHUFFLE,
    [SPECIES_VIBRAVA] = MOTION_BREEZE,
    [SPECIES_FLYGON] = MOTION_BREEZE,
    [SPECIES_LATIAS] = MOTION_BREEZE,
    [SPECIES_LATIOS] = MOTION_BREEZE,
    [SPECIES_RAYQUAZA] = MOTION_BREEZE,
    [SPECIES_SHEDINJA] = MOTION_BREEZE,
    [SPECIES_PORYGON] = MOTION_SCAN,
    [SPECIES_PORYGON2] = MOTION_SCAN,
    [SPECIES_BELDUM] = MOTION_SCAN,
    [SPECIES_METANG] = MOTION_SCAN,
    [SPECIES_GLALIE] = MOTION_SCAN,
    [SPECIES_ELECTRODE] = MOTION_SCAN,
    [SPECIES_DEOXYS] = MOTION_SCAN,
    [SPECIES_MEWTWO] = MOTION_SCAN,
    [SPECIES_HOOTHOOT] = MOTION_PERCH,
    [SPECIES_NATU] = MOTION_PERCH,
    [SPECIES_FARFETCHD] = MOTION_PERCH,
    [SPECIES_DODRIO] = MOTION_PERCH,
    [SPECIES_DELIBIRD] = MOTION_PERCH,
    [SPECIES_PELIPPER] = MOTION_PERCH,
    [SPECIES_ALTARIA] = MOTION_PERCH,
    [SPECIES_SKARMORY] = MOTION_PERCH,
    [SPECIES_SCIZOR] = MOTION_FEINT,
    [SPECIES_SCYTHER] = MOTION_FEINT,
    [SPECIES_ZANGOOSE] = MOTION_FEINT,
    [SPECIES_MAWILE] = MOTION_FEINT,
    [SPECIES_KABUTOPS] = MOTION_FEINT,
    [SPECIES_VIGOROTH] = MOTION_FEINT,
    [SPECIES_ELECTABUZZ] = MOTION_FEINT,
    [SPECIES_MAGMAR] = MOTION_FEINT,
    [SPECIES_ARMALDO] = MOTION_FEINT,
    [SPECIES_BLISSEY] = MOTION_GREET,
    [SPECIES_AMPHAROS] = MOTION_GREET,
    [SPECIES_FLAAFFY] = MOTION_GREET,
    [SPECIES_NIDORINA] = MOTION_GREET,
    [SPECIES_LICKITUNG] = MOTION_GREET,
    [SPECIES_EXEGGUTOR] = MOTION_GREET,
    [SPECIES_SLOWKING] = MOTION_GREET,
    [SPECIES_GOLDUCK] = MOTION_GREET,
    [SPECIES_AIPOM] = MOTION_SKIP,
    [SPECIES_SNUBBULL] = MOTION_SKIP,
    [SPECIES_SNEASEL] = MOTION_SKIP,
    [SPECIES_KECLEON] = MOTION_SKIP,
    [SPECIES_SPINDA] = MOTION_SKIP,
    [SPECIES_SMEARGLE] = MOTION_SKIP,
    [SPECIES_LARVITAR] = MOTION_BRACE,
    [SPECIES_ONIX] = MOTION_BRACE,
    [SPECIES_GRAVELER] = MOTION_BRACE,
    [SPECIES_SUDOWOODO] = MOTION_BRACE,
    [SPECIES_NOSEPASS] = MOTION_BRACE,
    [SPECIES_TORKOAL] = MOTION_BRACE,
    [SPECIES_MAROWAK] = MOTION_BRACE,
    [SPECIES_PINSIR] = MOTION_BRACE,
    [SPECIES_GRANBULL] = MOTION_BRACE,
    [SPECIES_DIGLETT] = MOTION_PEEK,
    [SPECIES_DUGTRIO] = MOTION_PEEK,
    [SPECIES_TRAPINCH] = MOTION_PEEK,
    [SPECIES_NINCADA] = MOTION_PEEK,
    [SPECIES_GEODUDE] = MOTION_PEEK,
    [SPECIES_GLIGAR] = MOTION_PEEK,
    [SPECIES_HORSEA] = MOTION_DRIFT,
    [SPECIES_SEADRA] = MOTION_DRIFT,
    [SPECIES_KINGDRA] = MOTION_DRIFT,
    [SPECIES_TENTACOOL] = MOTION_DRIFT,
    [SPECIES_TENTACRUEL] = MOTION_DRIFT,
    [SPECIES_STARYU] = MOTION_DRIFT,
    [SPECIES_STARMIE] = MOTION_DRIFT,
    [SPECIES_GYARADOS] = MOTION_DRIFT,
    [SPECIES_MANTINE] = MOTION_DRIFT,
    [SPECIES_MILOTIC] = MOTION_DRIFT,
    [SPECIES_HUNTAIL] = MOTION_DRIFT,
    [SPECIES_GOREBYSS] = MOTION_DRIFT,
    [SPECIES_KYOGRE] = MOTION_DRIFT,
    [SPECIES_DITTO] = MOTION_PULSE,
    [SPECIES_GRIMER] = MOTION_PULSE,
    [SPECIES_MUK] = MOTION_PULSE,
    [SPECIES_GULPIN] = MOTION_PULSE,
    [SPECIES_SWALOT] = MOTION_PULSE,
    [SPECIES_WOBBUFFET] = MOTION_PULSE,
    [SPECIES_SLUGMA] = MOTION_PULSE,
    [SPECIES_MAGCARGO] = MOTION_PULSE,
    [SPECIES_OCTILLERY] = MOTION_PULSE,
    [SPECIES_LILEEP] = MOTION_PULSE,
    [SPECIES_CRADILY] = MOTION_PULSE,
    [SPECIES_CORSOLA] = MOTION_PULSE,
    [SPECIES_OMASTAR] = MOTION_PULSE,
    [SPECIES_PONYTA] = MOTION_PRANCE,
    [SPECIES_RAPIDASH] = MOTION_PRANCE,
    [SPECIES_TAUROS] = MOTION_PRANCE,
    [SPECIES_STANTLER] = MOTION_PRANCE,
    [SPECIES_GIRAFARIG] = MOTION_PRANCE,
    [SPECIES_RAIKOU] = MOTION_PRANCE,
    [SPECIES_ENTEI] = MOTION_PRANCE,
    [SPECIES_SUICUNE] = MOTION_PRANCE,
    [SPECIES_MAREEP] = MOTION_PRANCE,
    [SPECIES_MILTANK] = MOTION_PRANCE,
    [SPECIES_NUMEL] = MOTION_PRANCE,
    [SPECIES_ARON] = MOTION_PRANCE,
    [SPECIES_ABRA] = MOTION_FOCUS,
    [SPECIES_KADABRA] = MOTION_FOCUS,
    [SPECIES_ALAKAZAM] = MOTION_FOCUS,
    [SPECIES_DROWZEE] = MOTION_FOCUS,
    [SPECIES_HYPNO] = MOTION_FOCUS,
    [SPECIES_XATU] = MOTION_FOCUS,
    [SPECIES_KIRLIA] = MOTION_FOCUS,
    [SPECIES_GARDEVOIR] = MOTION_FOCUS,
    [SPECIES_MR_MIME] = MOTION_FOCUS,
    [SPECIES_JYNX] = MOTION_FOCUS,
    [SPECIES_DUSCLOPS] = MOTION_FOCUS,
    [SPECIES_SABLEYE] = MOTION_FOCUS,
    [SPECIES_BANETTE] = MOTION_FOCUS,
    [SPECIES_SHUPPET] = MOTION_FOCUS,
    [SPECIES_GENGAR] = MOTION_FOCUS,
    [SPECIES_SNORUNT] = MOTION_SHIVER,
    [SPECIES_SMOOCHUM] = MOTION_SHIVER,
    [SPECIES_ELEKID] = MOTION_SHIVER,
    [SPECIES_MAGBY] = MOTION_SHIVER,
    [SPECIES_SHROOMISH] = MOTION_SHIVER,
    [SPECIES_WYNAUT] = MOTION_SHIVER,
    [SPECIES_WHISMUR] = MOTION_SHIVER,
    [SPECIES_RALTS] = MOTION_SHIVER,
    [SPECIES_SPHEAL] = MOTION_ROCK,
    [SPECIES_SEALEO] = MOTION_ROCK,
    [SPECIES_WALREIN] = MOTION_ROCK,
    [SPECIES_DEWGONG] = MOTION_ROCK,
    [SPECIES_PILOSWINE] = MOTION_ROCK,
    [SPECIES_WAILMER] = MOTION_ROCK,
    [SPECIES_PINECO] = MOTION_ROCK,
    [SPECIES_FORRETRESS] = MOTION_ROCK,
    [SPECIES_PUPITAR] = MOTION_ROCK,
    [SPECIES_SHELGON] = MOTION_ROCK,
    [SPECIES_CLAMPERL] = MOTION_ROCK,
    [SPECIES_SHELLDER] = MOTION_ROCK,
    [SPECIES_CLOYSTER] = MOTION_ROCK,
    [SPECIES_PLUSLE] = MOTION_SCURRY,
    [SPECIES_MINUN] = MOTION_SCURRY,
    [SPECIES_TEDDIURSA] = MOTION_SCURRY,
    [SPECIES_PHANPY] = MOTION_SCURRY,
    [SPECIES_SWINUB] = MOTION_SCURRY,
    [SPECIES_AGGRON] = MOTION_STOMP,
    [SPECIES_LAIRON] = MOTION_STOMP,
    [SPECIES_DONPHAN] = MOTION_STOMP,
    [SPECIES_RHYDON] = MOTION_STOMP,
    [SPECIES_RHYHORN] = MOTION_STOMP,
    [SPECIES_SNORLAX] = MOTION_STOMP,
    [SPECIES_TYRANITAR] = MOTION_STOMP,
    [SPECIES_GOLEM] = MOTION_STOMP,
    [SPECIES_STEELIX] = MOTION_STOMP,
    [SPECIES_CAMERUPT] = MOTION_STOMP,
    [SPECIES_WAILORD] = MOTION_STOMP,
    [SPECIES_URSARING] = MOTION_STOMP,
    [SPECIES_METAGROSS] = MOTION_STOMP,
    [SPECIES_NIDOKING] = MOTION_STOMP,
    [SPECIES_NIDOQUEEN] = MOTION_STOMP,
    [SPECIES_ROSELIA] = MOTION_SWAY,
    [SPECIES_TANGELA] = MOTION_SWAY,
    [SPECIES_HITMONCHAN] = MOTION_JAB,
    [SPECIES_HITMONLEE] = MOTION_JAB,
    [SPECIES_HITMONTOP] = MOTION_JAB,
    [SPECIES_TYROGUE] = MOTION_JAB,
    [SPECIES_MANKEY] = MOTION_JAB,
    [SPECIES_PRIMEAPE] = MOTION_JAB,
    [SPECIES_MACHAMP] = MOTION_JAB,
    [SPECIES_MAKUHITA] = MOTION_JAB,
    [SPECIES_HARIYAMA] = MOTION_JAB,
    [SPECIES_BRELOOM] = MOTION_JAB,
    [SPECIES_MEDITITE] = MOTION_JAB,
    [SPECIES_MEDICHAM] = MOTION_JAB,
    [SPECIES_HERACROSS] = MOTION_JAB,
    [SPECIES_MAGIKARP] = MOTION_SPLASH,
    [SPECIES_FEEBAS] = MOTION_SPLASH,
    [SPECIES_GOLDEEN] = MOTION_SPLASH,
    [SPECIES_SEAKING] = MOTION_SPLASH,
    [SPECIES_REMORAID] = MOTION_SPLASH,
    [SPECIES_CARVANHA] = MOTION_SPLASH,
    [SPECIES_SHARPEDO] = MOTION_SPLASH,
    [SPECIES_BARBOACH] = MOTION_SPLASH,
    [SPECIES_WHISCASH] = MOTION_SPLASH,
    [SPECIES_RELICANTH] = MOTION_SPLASH,
    [SPECIES_LUVDISC] = MOTION_SPLASH,
    [SPECIES_CHINCHOU] = MOTION_SPLASH,
    [SPECIES_LANTURN] = MOTION_SPLASH,
    [SPECIES_QWILFISH] = MOTION_SPLASH,
    [SPECIES_KRABBY] = MOTION_SIDESTEP,
    [SPECIES_KINGLER] = MOTION_SIDESTEP,
    [SPECIES_CORPHISH] = MOTION_SIDESTEP,
    [SPECIES_CRAWDAUNT] = MOTION_SIDESTEP,
    [SPECIES_SHUCKLE] = MOTION_SIDESTEP,
    [SPECIES_SPOINK] = MOTION_LEAP,
    [SPECIES_AZURILL] = MOTION_LEAP,
    [SPECIES_MARILL] = MOTION_LEAP,
    [SPECIES_AZUMARILL] = MOTION_LEAP,
    [SPECIES_POLIWAG] = MOTION_LEAP,
    [SPECIES_POLIWHIRL] = MOTION_LEAP,
    [SPECIES_POLITOED] = MOTION_LEAP,
    [SPECIES_WOOPER] = MOTION_LEAP,
    [SPECIES_QUAGSIRE] = MOTION_LEAP,
    [SPECIES_EKANS] = MOTION_SLITHER,
    [SPECIES_ARBOK] = MOTION_SLITHER,
    [SPECIES_SEVIPER] = MOTION_SLITHER,
    [SPECIES_DRATINI] = MOTION_SLITHER,
    [SPECIES_DRAGONAIR] = MOTION_SLITHER,
    [SPECIES_DUNSPARCE] = MOTION_SLITHER,
    [SPECIES_GROWLITHE] = MOTION_TROT,
    [SPECIES_ARCANINE] = MOTION_TROT,
    [SPECIES_HOUNDOUR] = MOTION_TROT,
    [SPECIES_HOUNDOOM] = MOTION_TROT,
    [SPECIES_ELECTRIKE] = MOTION_TROT,
    [SPECIES_MANECTRIC] = MOTION_TROT,
    [SPECIES_ABSOL] = MOTION_TROT,
    [SPECIES_VULPIX] = MOTION_STRETCH,
    [SPECIES_NINETALES] = MOTION_STRETCH,
    [SPECIES_SKITTY] = MOTION_STRETCH,
    [SPECIES_DELCATTY] = MOTION_STRETCH,
    [SPECIES_MAGNEMITE] = FLIGHT_HOVER,
    [SPECIES_MAGNETON] = FLIGHT_HOVER,
    [SPECIES_GASTLY] = FLIGHT_HOVER,
    [SPECIES_HAUNTER] = FLIGHT_HOVER,
    [SPECIES_KOFFING] = FLIGHT_HOVER,
    [SPECIES_WEEZING] = FLIGHT_HOVER,
    [SPECIES_MISDREAVUS] = FLIGHT_HOVER,
    [SPECIES_MEW] = FLIGHT_HOVER,
    [SPECIES_CELEBI] = FLIGHT_HOVER,
    [SPECIES_LUNATONE] = FLIGHT_HOVER,
    [SPECIES_SOLROCK] = FLIGHT_HOVER,
    [SPECIES_BALTOY] = FLIGHT_HOVER,
    [SPECIES_CLAYDOL] = FLIGHT_HOVER,
    [SPECIES_CASTFORM] = FLIGHT_HOVER,
    [SPECIES_DUSKULL] = FLIGHT_HOVER,
    [SPECIES_CHIMECHO] = FLIGHT_HOVER,
    [SPECIES_JIRACHI] = FLIGHT_HOVER,
    [SPECIES_ZUBAT] = FLIGHT_GLIDE,
    [SPECIES_GOLBAT] = FLIGHT_GLIDE,
    [SPECIES_CROBAT] = FLIGHT_GLIDE,
    [SPECIES_MURKROW] = FLIGHT_GLIDE,
    [SPECIES_NOCTOWL] = FLIGHT_GLIDE,
    [SPECIES_TAILLOW] = FLIGHT_GLIDE,
    [SPECIES_SWELLOW] = FLIGHT_GLIDE,
    [SPECIES_WINGULL] = FLIGHT_GLIDE,
    [SPECIES_SWABLU] = FLIGHT_GLIDE,
    [SPECIES_YANMA] = FLIGHT_FLUTTER,
    [SPECIES_NINJASK] = FLIGHT_FLUTTER,
    [SPECIES_VOLBEAT] = FLIGHT_FLUTTER,
    [SPECIES_ILLUMISE] = FLIGHT_FLUTTER,
};

static u8 FlightHeight(u8 motion, u8 tick, s16 dy, u8 greeting)
{
    static const u8 sHover[] = {1, 1, 1, 2, 2, 3, 3, 4, 4, 4, 4, 3, 3, 2, 2, 1};
    static const u8 sGlide[] = {1, 1, 2, 3, 4, 4, 4, 4, 3, 3, 3, 2, 2, 2, 1, 1};
    static const u8 sFlutter[] = {1, 2, 3, 3, 3, 2, 2, 1};
    u8 height;

    if (motion == FLIGHT_HOVER)
        return sHover[(tick >> 2) & 15];
    if (greeting)
        return 0;
    height = motion == FLIGHT_FLUTTER ? sFlutter[(tick >> 1) & 7] : sGlide[(tick >> 1) & 15];
    // Behind a northbound trainer the lift narrows the gap between sprites.
    return dy < 0 ? height >> 1 : height;
}

// A short pair of hops during a quiet pause, before the existing glances.
static bool8 IsFieldBird(u16 species)
{
    return species == SPECIES_PIDGEY || species == SPECIES_PIDGEOTTO || species == SPECIES_PIDGEOT
        || species == SPECIES_SPEAROW || species == SPECIES_FEAROW;
}

// Use display offsets only. A greeting or a new stride cancels both hops.
static void DrawBirdHop(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sHeight[] = {1, 2, 3, 4, 5, 5, 5, 4, 3, 2, 1,
                                 0, 0, 0, 0, 0, 1, 2, 3, 3, 3, 2, 1};
    s16 forwardX = *dx;
    if (tick < 24 || tick >= 24 + ARRAY_COUNT(sHeight) || !sHeight[tick - 24])
        return;
    if (IsFieldBird(sprite->sIcon))
    {
        // Face the opposite side on the second hop. Land facing the trainer.
        sprite->y -= sHeight[tick - 24];
        *dx = tick < 40 ? -*dy : *dy;
        *dy = tick < 40 ? forwardX : -forwardX;
    }
}

static bool8 IsFieldTwirl(u16 species)
{
    return species == SPECIES_CLEFAIRY || species == SPECIES_JIGGLYPUFF
        || species == SPECIES_WIGGLYTUFF
        || species == SPECIES_CLEFFA || species == SPECIES_CLEFABLE
        || species == SPECIES_IGGLYBUFF || GardenGraphics(species) != NULL
        || (BugGraphics(species) != NULL && !IsWingedBug(species));
}

// A single twirl, using four existing views rather than rotating the bitmap.
// Rotate the local facing only. The trail remains anchored to the same tile.
static void DrawIdleTwirl(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sHeight[] = {1, 2, 3, 3, 4, 4, 4, 4, 3, 3, 2, 1};
    s16 oldX = *dx;
    if (tick < 32 || tick >= 56)
        return;
    if (!IsFieldTwirl(sprite->sIcon))
        return;
    sprite->y -= sHeight[(tick - 32) / 2];
    if (tick >= 40 && tick < 48)
    {
        *dx = -oldX;
        *dy = -*dy;
    }
    else
    {
        *dx = tick < 40 ? -*dy : *dy;
        *dy = tick < 40 ? oldX : -oldX;
    }
}

static bool8 IsFieldPouncer(u16 species)
{
    return (species >= SPECIES_BULBASAUR && species <= SPECIES_VENUSAUR)
        || (species >= SPECIES_CHIKORITA && species <= SPECIES_MEGANIUM)
        || (species >= SPECIES_TREECKO && species <= SPECIES_SCEPTILE)
        || species == SPECIES_MEOWTH || species == SPECIES_NIDORAN_F
        || species == SPECIES_NIDORAN_M || species == SPECIES_NIDORINO
        || species == SPECIES_EEVEE || species == SPECIES_VAPOREON
        || species == SPECIES_JOLTEON || species == SPECIES_FLAREON
        || species == SPECIES_ESPEON || species == SPECIES_UMBREON
        || species == SPECIES_RATTATA || species == SPECIES_RATICATE
        || species == SPECIES_SANDSHREW || species == SPECIES_SANDSLASH
        || species == SPECIES_SENTRET || species == SPECIES_FURRET
        || species == SPECIES_PERSIAN
        || (species >= SPECIES_POOCHYENA && species <= SPECIES_LINOONE);
}

// A curious companion peeks to one side, pauses, then springs back.
// Keep the excursion inside the current tile regardless of initial facing.
static void DrawIdlePeek(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sDistance[] = {1, 1, 2, 3, 4, 4, 4, 4};
    static const u8 sLift[] = {1, 2, 2, 2, 2, 1, 1, 0};
    s16 sideX, sideY;
    u8 phase;
    if (tick < 32 || tick >= 64)
        return;
    if (!IsFieldPouncer(sprite->sIcon))
        return;
    sideX = -*dy;
    sideY = *dx;
    phase = tick < 48 ? tick - 32 : 63 - tick;
    if (phase >= ARRAY_COUNT(sDistance))
        phase = ARRAY_COUNT(sDistance) - 1;
    sprite->x += sideX * sDistance[phase];
    sprite->y += sideY * sDistance[phase] - sLift[phase];
    *dx = tick < 52 ? sideX : -sideX;
    *dy = tick < 52 ? sideY : -sideY;
}

static bool8 IsFieldSpar(u16 species)
{
    return species == SPECIES_MACHOP || species == SPECIES_MACHOKE
        || species == SPECIES_POLIWRATH || species == SPECIES_CUBONE;
}

// Two short practice hops with alternating turns. Only change the drawn pose.
static void DrawIdleSpar(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sHeight[] = {1, 2, 3, 3, 3, 3, 2, 1};
    s16 forwardX;
    u8 phase;

    if (tick < 32 || tick >= 64)
        return;
    if (!IsFieldSpar(sprite->sIcon))
        return;
    phase = (tick - 32) % 16;
    if (phase >= 12)
        return;
    if (phase < ARRAY_COUNT(sHeight))
        sprite->y -= sHeight[phase];
    forwardX = *dx;
    *dx = tick < 48 ? -*dy : *dy;
    *dy = tick < 48 ? forwardX : -forwardX;
}

static bool8 IsFieldWaddler(u16 species)
{
    return (species >= SPECIES_SQUIRTLE && species <= SPECIES_BLASTOISE)
        || (species >= SPECIES_TOTODILE && species <= SPECIES_FERALIGATR)
        || (species >= SPECIES_MUDKIP && species <= SPECIES_SWAMPERT)
        || species == SPECIES_PSYDUCK || species == SPECIES_SLOWPOKE
        || species == SPECIES_SLOWBRO || species == SPECIES_SEEL
        || species == SPECIES_TOGEPI;
}

// Two slow weight shifts with a pause on each foot. Never move the trail.
static void DrawIdleWaddle(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sShift[] = {1, 2, 2, 3, 3, 3, 3, 2, 2, 1};
    s16 sideX, sideY;
    u8 phase;

    if (tick < 32 || tick >= 72)
        return;
    if (!IsFieldWaddler(sprite->sIcon))
        return;
    phase = ((tick - 32) % 20) / 2;
    sideX = tick < 52 ? -*dy : *dy;
    sideY = tick < 52 ? *dx : -*dx;
    sprite->x += sideX * sShift[phase];
    sprite->y += sideY * sShift[phase];
    if (phase == 1 || phase == 2 || phase == 7 || phase == 8)
        sprite->y--;
    if (phase < 7)
    {
        *dx = sideX;
        *dy = sideY;
    }
}

static bool8 IsFieldGlider(u16 species)
{
    return species == SPECIES_CHARIZARD || species == SPECIES_LAPRAS || species == SPECIES_KABUTO
        || species == SPECIES_OMANYTE || species == SPECIES_VOLTORB
        || species == SPECIES_TOGETIC || IsWingedBug(species);
}

// Glide to each side of the trail, turning back before the return stroke.
static void DrawIdleGlide(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sDistance[] = {0, 1, 1, 2, 2, 2, 1, 1, 0};
    s16 sideX, sideY;
    u8 phase;

    if (tick < 32 || tick >= 70 || tick == 50 || tick == 51)
        return;
    if (!IsFieldGlider(sprite->sIcon))
        return;
    phase = (tick < 50 ? tick - 32 : tick - 52) / 2;
    sideX = tick < 50 ? -*dy : *dy;
    sideY = tick < 50 ? *dx : -*dx;
    sprite->x += sideX * sDistance[phase];
    sprite->y += sideY * sDistance[phase] - (phase >= 2 && phase <= 6);
    *dx = phase < 5 ? sideX : -sideX;
    *dy = phase < 5 ? sideY : -sideY;
}

static bool8 IsFieldHopper(u16 species)
{
    return (species >= SPECIES_CHARMANDER && species <= SPECIES_CHARMELEON)
        || (species >= SPECIES_CYNDAQUIL && species <= SPECIES_TYPHLOSION)
        || (species >= SPECIES_TORCHIC && species <= SPECIES_BLAZIKEN)
        || species == SPECIES_PIKACHU || species == SPECIES_CHANSEY
        || species == SPECIES_KANGASKHAN || species == SPECIES_DODUO
        || species == SPECIES_PICHU || species == SPECIES_RAICHU;
}

// Look to the right, bound sideways and spring back with a smaller hop.
// The lift is screen-relative but the step follows the direction of the trail.
static void DrawIdleBound(struct Sprite *sprite, u8 tick, s16 *dx, s16 *dy)
{
    static const u8 sLift[] = {1, 2, 2, 3, 3, 3, 3, 2, 2, 1};
    s16 sideX, sideY;
    u8 phase, distance;

    if (tick < 32 || tick >= 68)
        return;
    if (!IsFieldHopper(sprite->sIcon))
        return;
    sideX = -*dy;
    sideY = *dx;
    phase = tick < 50 ? tick - 32 : 67 - tick;
    distance = (phase >= 6) + (phase >= 10);
    sprite->x += sideX * distance;
    sprite->y += sideY * distance;
    if (phase >= 3 && phase < 3 + ARRAY_COUNT(sLift))
        sprite->y -= sLift[phase - 3] - (tick >= 50);
    if (tick < 46 || tick >= 54)
    {
        *dx = tick < 46 ? sideX : -sideX;
        *dy = tick < 46 ? sideY : -sideY;
    }
}

// Step away from the last horizontal facing to leave room around the player.
// Use the two original icon poses. Do not flip the icon while backing up.
static void DrawPawIdle(struct Sprite *sprite, u8 motion, u8 tick, u8 *frame)
{
    static const u8 sTrotLift[] = {0, 1, 2, 2, 1, 0, 0, 0, 0, 0,
                                   0, 1, 2, 3, 3, 2, 1, 0, 0, 0};
    static const u8 sStretchLift[] = {0, 0, 0, 1, 1, 2, 2, 2, 2, 1,
                                      1, 0, 0, 0, 1, 1, 1, 0, 0, 0};
    static const u8 sRetreat[] = {0, 0, 1, 2, 2, 3, 3, 3, 3, 3,
                                  3, 3, 3, 2, 2, 1, 1, 0, 0, 0};
    u8 phase;

    if (tick < 28 || tick >= 68)
        return;
    phase = (tick - 28) >> 1;
    sprite->x += sprite->oam.matrixNum ? -sRetreat[phase] : sRetreat[phase];
    if (motion == MOTION_TROT)
    {
        sprite->y -= sTrotLift[phase];
        *frame = sTrotLift[phase] != 0;
    }
    else
    {
        sprite->y -= sStretchLift[phase];
        *frame = phase >= 3 && phase <= 10;
    }
}

// A larger leap away from the trainer followed by a smaller return.
// Crawlers instead alternate two low arcs. Never move into the trainer's tile.
static void DrawGroundIdle(struct Sprite *sprite, u8 motion, u8 tick, u8 *frame)
{
    static const u8 sLeapHeight[] = {0, 0, 1, 2, 3, 4, 4, 3, 2, 1,
                                      0, 0, 1, 2, 3, 3, 2, 1, 0, 0};
    static const u8 sLeapDistance[] = {0, 0, 0, 1, 1, 2, 2, 3, 3, 3,
                                       3, 3, 3, 2, 2, 1, 1, 0, 0, 0};
    static const u8 sSplash[] = {0, 0, 1, 2, 2, 3, 3, 2, 2, 1,
                                 0, 0, 0, 1, 2, 2, 2, 1, 0, 0};
    static const u8 sSway[] = {0, 0, 1, 1, 2, 2, 2, 1, 1, 0};
    static const u8 sJab[] = {0, 0, 0, 1, 3, 3, 2, 1, 0, 0};
    static const u8 sShiver[] = {0, 1, 2, 1, 0, 2, 1, 0, 2, 1,
                                 0, 0, 0, 1, 2, 1, 0, 1, 1, 0};
    static const u8 sCoil[] = {0, 1, 2, 3, 3, 3, 3, 2, 1, 0};
    u8 phase;
    s16 direction = sprite->oam.matrixNum ? -1 : 1;

    if (tick < 28 || tick >= 68)
        return;
    phase = (tick - 28) >> 1;
    if (motion == MOTION_LEAP)
    {
        sprite->x += direction * sLeapDistance[phase];
        sprite->y -= sLeapHeight[phase];
        *frame = sLeapHeight[phase] != 0;
        return;
    }
    // Fish flick their tails at the peak of each splash.
    if (motion == MOTION_SPLASH)
    {
        sprite->y -= sSplash[phase];
        if (sSplash[phase] >= 2)
            sprite->x += direction * (sSplash[phase] - 1);
        *frame = sSplash[phase] != 0;
        return;
    }
    if (motion == MOTION_PRANCE)
    {
        // Lift the front feet, settle, then take a shorter second step.
        static const u8 sPranceLift[] = {0, 0, 0, 1, 2, 2, 2, 1, 0, 0,
                                         0, 1, 2, 2, 1, 0, 0, 0, 0, 0};
        static const u8 sPranceShift[] = {0, 0, 1, 1, 2, 3, 3, 2, 2, 2,
                                          2, 2, 3, 3, 2, 1, 1, 0, 0, 0};
        sprite->x += direction * sPranceShift[phase];
        sprite->y -= sPranceLift[phase];
        *frame = sPranceLift[phase] != 0;
        return;
    }
    if (motion == MOTION_FOCUS)
    {
        // Rise into a held pose, drifting gently away from the trainer.
        static const u8 sFocusLift[] = {0, 0, 1, 1, 1, 2, 2, 2, 2, 2,
                                        2, 2, 2, 2, 1, 1, 1, 0, 0, 0};
        if (phase >= 3 && phase <= 15)
            sprite->x += direction * (phase >= 5 && phase <= 12 ? 2 : 1);
        sprite->y -= sFocusLift[phase];
        *frame = sFocusLift[phase] != 0;
        return;
    }
    if (motion == MOTION_SHIVER)
    {
        // A quick tremor followed by a quieter echo after a short rest.
        sprite->x += direction * sShiver[phase];
        sprite->y -= sShiver[phase] == 2;
        *frame = phase > 0 && sShiver[phase] && (phase >= 17 || sShiver[phase] == 2
                                    || sShiver[phase - 1] == 2);
        return;
    }
    if (motion == MOTION_STOMP)
    {
        // Shift the weight between two deliberate steps with a long planted pause.
        sprite->x += direction * (phase >= 4 && phase <= 13 ? 2 : phase >= 2 && phase <= 15);
        sprite->y -= (phase >= 3 && phase <= 5) || (phase >= 13 && phase <= 15);
        *frame = phase >= 5 && phase < 15;
        return;
    }
    if (motion == MOTION_JAB)
    {
        // Step back twice, keeping both strikes away from the player.
        if (phase >= ARRAY_COUNT(sJab))
            phase -= ARRAY_COUNT(sJab);
        sprite->x += direction * sJab[phase];
        sprite->y -= sJab[phase] >= 2;
        *frame = phase >= 4 && phase <= 6;
        return;
    }
    if (phase >= ARRAY_COUNT(sCoil))
    {
        phase -= ARRAY_COUNT(sCoil);
        if (sprite->sLeaderX == sprite->sTrailX)
            direction = -direction;
    }
    if (motion == MOTION_SOAR)
    {
        // One slow downstroke, a short glide, then a gentle landing.
        static const u8 sHeight[] = {0, 0, 2, 4, 5, 5, 4, 3, 1, 0};
        sprite->x += direction * ((phase >= 2 && phase <= 8) + (phase >= 4 && phase <= 6));
        sprite->y -= sHeight[phase];
        *frame = phase >= 1 && phase <= 4;
        return;
    }
    if (motion == MOTION_HEAVE)
    {
        // Heavy companions hold their weight over one foot before settling.
        sprite->x += direction * (phase >= 3 && phase <= 6);
        sprite->y -= phase >= 2 && phase <= 4;
        *frame = phase >= 2 && phase <= 7;
        return;
    }
    if (motion == MOTION_SHUFFLE)
    {
        // Two quick footfalls, with a pause between them.
        static const u8 sShuffle[] = {0, 1, 2, 2, 2, 2, 1, 0, 0, 0};
        sprite->x += direction * sShuffle[phase];
        sprite->y -= phase == 1 || phase == 6;
        *frame = phase == 1 || phase == 2 || phase == 6 || phase == 7;
        return;
    }
    if (motion == MOTION_BREEZE)
    {
        // Rise into the breeze and drift sideways on the descent.
        static const u8 sRise[] = {0, 1, 2, 3, 4, 4, 3, 2, 1, 0};
        static const u8 sDrift[] = {0, 0, 0, 1, 1, 2, 2, 2, 1, 0};
        sprite->x += direction * sDrift[phase];
        sprite->y -= sRise[phase];
        *frame = phase >= 2 && phase <= 6;
        return;
    }
    if (motion == MOTION_SCAN)
    {
        // Pause at the edge of the sweep, then return on a lower path.
        static const u8 sSweep[] = {0, 0, 1, 2, 3, 3, 3, 2, 1, 0};
        sprite->x += direction * sSweep[phase];
        sprite->y -= (phase >= 1 && phase <= 7) + (phase >= 2 && phase <= 4);
        *frame = phase >= 4 && phase <= 7;
        return;
    }
    if (motion == MOTION_PERCH)
    {
        // Tuck in, hop sideways, then fold the wings on landing.
        static const u8 sHop[] = {0, 0, 2, 4, 4, 3, 1, 0, 0, 0};
        sprite->x += direction * (phase >= 3 && phase <= 7);
        sprite->y -= sHop[phase];
        *frame = phase == 1 || (phase >= 4 && phase <= 7);
        return;
    }
    if (motion == MOTION_FEINT)
    {
        // Draw back before a quick step toward the leader.
        static const s8 sFeint[] = {0, -1, -1, -1, 1, 3, 2, 1, 0, 0};
        sprite->x += direction * sFeint[phase];
        sprite->y -= phase == 4 || phase == 5;
        *frame = phase >= 4 && phase <= 6;
        return;
    }
    if (motion == MOTION_GREET)
    {
        // Lean toward the trainer, pause, then rise back onto both feet.
        static const u8 sLean[] = {0, 1, 1, 2, 2, 2, 1, 1, 0, 0};
        sprite->x += direction * sLean[phase];
        sprite->y -= phase == 6 || phase == 7;
        *frame = phase >= 1 && phase <= 5;
        return;
    }
    if (motion == MOTION_SKIP)
    {
        // A high outward hop and a smaller hop back, landing between them.
        static const u8 sBounce[] = {0, 2, 3, 2, 0, 0, 1, 2, 1, 0};
        static const u8 sStep[] = {0, 0, 1, 2, 2, 2, 2, 1, 0, 0};
        sprite->x += direction * sStep[phase];
        sprite->y -= sBounce[phase];
        *frame = sBounce[phase] != 0;
        return;
    }
    if (motion == MOTION_BRACE)
    {
        // Shift weight over the planted foot before stepping back.
        static const u8 sWeight[] = {0, 0, 1, 1, 2, 2, 2, 1, 1, 0};
        sprite->x += direction * sWeight[phase];
        sprite->y -= phase == 3 || phase == 4;
        *frame = phase >= 2 && phase <= 7;
        return;
    }
    if (motion == MOTION_PEEK)
    {
        // Rise first, look sideways at the crest and settle in place.
        static const u8 sRise[] = {0, 1, 2, 3, 3, 3, 2, 1, 0, 0};
        sprite->x += direction * (phase >= 3 && phase <= 6);
        sprite->y -= sRise[phase];
        *frame = phase >= 3 && phase <= 6;
        return;
    }
    if (motion == MOTION_DRIFT)
    {
        // Fin stroke leads the rise, then the body settles as it drifts back.
        static const u8 sDrift[] = {0, 1, 1, 2, 2, 2, 2, 2, 1, 0};
        static const u8 sFloat[] = {0, 0, 0, 1, 1, 2, 2, 2, 1, 0};
        sprite->x += direction * sDrift[phase];
        sprite->y -= sFloat[phase];
        *frame = phase >= 1 && phase <= 5;
        return;
    }
    if (motion == MOTION_PULSE)
    {
        // Expand while planted, then relax with a small delayed rebound.
        sprite->x += direction * sSway[phase];
        sprite->y -= phase >= 6 && phase <= 8;
        *frame = phase >= 2 && phase <= 6;
        return;
    }
    if (motion == MOTION_ROCK)
    {
        // Round bodies rise as their weight rolls away from the contact point.
        u8 shift = sSway[phase];
        if (tick < 48 && shift)
            shift += phase >= 3 && phase <= 7;
        sprite->x += direction * shift;
        sprite->y -= shift >= 2;
        *frame = shift >= 2;
        return;
    }
    if (motion == MOTION_SCURRY)
    {
        // Two quick steps and a shorter return without crossing into the trainer.
        sprite->x += direction * (tick < 48 ? sCoil[phase] : sSway[phase]);
        *frame = (phase >= 2 && phase <= 3) || (phase >= 6 && phase <= 7);
        sprite->y -= *frame;
        return;
    }
    if (motion == MOTION_SWAY)
    {
        // Alternate the leaves at each end of a gentle rocking cycle.
        sprite->x += direction * sSway[phase];
        sprite->y -= phase == 4 || phase == 5;
        *frame = tick < 48;
        return;
    }
    sprite->x += direction * sCoil[phase];
    if (motion == MOTION_SIDESTEP)
    {
        // Alternate feet while the body stays close to the sand.
        *frame = (phase >= 1 && phase <= 2) || (phase >= 5 && phase <= 6);
        return;
    }
    sprite->y -= phase >= 2 && phase <= 4;
    *frame = phase >= 2 && phase <= 6;
}

static bool8 IsIdleGlance(u8 tick)
{
    return (tick >= 96 && tick < 116) || (tick >= 128 && tick < 148);
}

#ifdef GWORLD_PARTNERS
// Reuse the species' two-pose idle cycle within the active direction.
// Only the stride bit changes. Facing, trail coordinates and collision stay put.
static u8 PartnerIdleStride(struct Sprite *sprite, u8 motion, u8 tick, s16 dy)
{
    s16 ground = sprite->y;
    u8 stride = 0;

    if (motion >= FLIGHT_HOVER)
    {
        // A sideways glance already lifts the sprite by up to three pixels.
        u8 lift = FlightHeight(motion, tick, dy, 0);
        if (lift > 3 && IsIdleGlance(tick))
            lift = 3;
        sprite->y -= lift;
        stride = (tick >> (motion == FLIGHT_FLUTTER ? 3 : 4)) & 1;
    }
    else if (motion == MOTION_TROT || motion == MOTION_STRETCH)
        DrawPawIdle(sprite, motion, tick, &stride);
    else
        DrawGroundIdle(sprite, motion, tick, &stride);

    // Leave the trainer's feet clear when the partner stands below them.
    if (dy < 0 && sprite->y < ground - 1)
        sprite->y = ground - 1;
    return stride;
}
#endif

// Keep the form's own sheet and share the base species' motion.
static u16 PartnerMotionIcon(u16 icon)
{
    if (icon >= SPECIES_UNOWN_B && icon <= SPECIES_UNOWN_QMARK)
        return SPECIES_UNOWN;
#ifdef GWORLD_CASTFORM
    if (icon >= PARTNER_CASTFORM_SUNNY && icon <= PARTNER_CASTFORM_SNOWY)
        return SPECIES_CASTFORM;
#endif
    return icon;
}

static void DrawFollower(struct Sprite *sprite, s16 remaining)
{
    const struct ObjectEventGraphicsInfo *info = FieldGraphics(sprite->sIcon);
    s16 dx = sprite->sLeaderX - sprite->sTrailX;
    s16 dy = sprite->sLeaderY - sprite->sTrailY;
    u8 frame, tick = IdleTick(sprite);
    u8 greeting = UpdateGreeting(sprite, remaining);
    u16 motionIcon = PartnerMotionIcon(sprite->sIcon);
    bool8 directional = info != NULL || HasPartnerFrames(sprite->sIcon);
    u8 animationFrame;
    u8 motion = motionIcon < ARRAY_COUNT(sIconMotion)
        ? sIconMotion[motionIcon] : MOTION_NONE;
    u8 flight = !directional && motion >= FLIGHT_HOVER ? motion : MOTION_NONE;
    const void *tiles;
    u16 size;

    // Only lift on a right-angle turn. Keep straight steps and reversals level.
    s16 dot = sprite->sFromX * dx + sprite->sFromY * dy;
    u8 turnAt = 4;
    bool8 stride = remaining >= 5 && remaining <= 12;
    bool8 gliding = FALSE;
    bool8 waddling = FALSE;
    bool8 planting = FALSE;
    bool8 customLift = FALSE;
    if (remaining && remaining <= 16 && directional && (sprite->sFromX || sprite->sFromY) && !dot)
    {
        if (IsFieldBird(sprite->sIcon))
        {
            u8 lift = (remaining < 8 ? remaining : 16 - remaining) / 2;
            if (sprite->sIcon == SPECIES_SPEAROW)
            {
                // Short, late wingbeat. Pivot as the feet leave the trail.
                turnAt = 6;
                sprite->y -= (remaining >= 3 && remaining <= 9)
                    + (remaining >= 5 && remaining <= 7);
            }
            else if (sprite->sIcon == SPECIES_FEAROW)
            {
                // Lead the bend and hold a level bank on extended wings.
                turnAt = 10;
                sprite->y -= (remaining >= 2 && remaining <= 14)
                    + (remaining >= 4 && remaining <= 12);
            }
            else
            {
                sprite->y -= lift > 3 ? 3 : lift;
                turnAt = 8;
            }
        }
        else if (IsFieldGlider(sprite->sIcon))
        {
            // Ease into the new heading at mid-stride with a low, level glide.
            gliding = TRUE;
            turnAt = 8;
            stride = remaining >= 3 && remaining <= 13;
        }
        else if (IsFieldWaddler(sprite->sIcon))
        {
            // Two short steps with a grounded pivot between them.
            waddling = TRUE;
            turnAt = 8;
            stride = (remaining >= 2 && remaining <= 6) || (remaining >= 10 && remaining <= 14);
        }
        else if (IsFieldTwirl(sprite->sIcon))
        {
            // Float across the corner, turning just before the top of the arc.
            turnAt = 10;
            sprite->y -= (remaining >= 4 && remaining <= 12) + (remaining >= 6 && remaining <= 10);
        }
        else if (IsFieldSpar(sprite->sIcon))
        {
            // Plant one foot to pivot, then push off into the new heading.
            planting = TRUE;
            turnAt = 8;
            stride = (remaining >= 10 && remaining <= 13) || (remaining >= 2 && remaining <= 6);
        }
        else if (IsFieldPouncer(sprite->sIcon))
        {
            // Look into the bend near the apex, then land on the original trail.
            turnAt = 9;
            sprite->y -= (remaining >= 6 && remaining <= 13) + (remaining >= 8 && remaining <= 11);
        }
        else if (IsFieldHopper(sprite->sIcon))
        {
            // A short spring into the new heading, landing before the tile edge.
            turnAt = 6;
            stride = remaining >= 3 && remaining <= 9;
            sprite->y -= (remaining >= 3 && remaining <= 9) + (remaining >= 5 && remaining <= 7);
        }
        else if (HasPartnerFrames(sprite->sIcon))
        {
            // Drive the partner sheet from travel distance, even when running.
            u8 gait = motion;
            turnAt = 8;
            stride = (remaining >= 10 && remaining <= 14) || (remaining >= 2 && remaining <= 6);
            if (gait == MOTION_SLITHER)
            {
                // Carry a single wave through the turn without a walking bounce.
                customLift = TRUE;
                turnAt = 10;
                stride = remaining >= 4 && remaining <= 12;
            }
            else if (gait == MOTION_BRACE || gait == MOTION_STOMP)
            {
                // Settle the weight before rotating, then lift on the push-off.
                customLift = TRUE;
                turnAt = 6;
                stride = (remaining >= 11 && remaining <= 14) || (remaining >= 2 && remaining <= 5);
                sprite->y -= stride;
            }
            else if (gait == MOTION_DRIFT || gait == MOTION_SOAR)
            {
                // Swimmers trail the turn, large flyers bank early. Hold a
                // single pose through the apex without adding a walking bounce.
                customLift = TRUE;
                turnAt = gait == MOTION_SOAR ? 10 : 6;
                stride = remaining >= 5 && remaining <= 12;
                sprite->y -= (remaining >= 3 && remaining <= 13)
                    + (gait == MOTION_SOAR && remaining >= 6 && remaining <= 10);
            }
            else if (gait == FLIGHT_HOVER || gait == FLIGHT_GLIDE)
            {
                // Suspended partners hold their height. Gliders bank into
                // the new heading before the apex and coast on open wings.
                customLift = TRUE;
                if (gait == FLIGHT_HOVER)
                {
                    stride = remaining >= 6 && remaining <= 10;
                    sprite->y -= remaining >= 4 && remaining <= 12;
                }
                else
                {
                    turnAt = 10;
                    stride = remaining >= 3 && remaining <= 13;
                    sprite->y -= (remaining >= 3 && remaining <= 13)
                        + (remaining >= 7 && remaining <= 11);
                }
            }
            else if (gait == FLIGHT_FLUTTER)
            {
                // Three wingbeats with a brief lift through the turn.
                customLift = TRUE;
                stride = (remaining >= 12 && remaining <= 14)
                    || (remaining >= 7 && remaining <= 9) || (remaining >= 2 && remaining <= 4);
                sprite->y -= stride + (remaining >= 5 && remaining <= 11);
            }
            else if (gait == MOTION_STRETCH || gait == MOTION_JAB)
            {
                // Lead with the front paws or plant the rear foot before a quick pivot.
                customLift = TRUE;
                turnAt = gait == MOTION_STRETCH ? 9 : 6;
                stride = (remaining >= 10 && remaining <= 13) || (remaining >= 2 && remaining <= 5);
                sprite->y -= stride + (gait == MOTION_STRETCH && remaining >= 11 && remaining <= 12);
            }
            else if (gait == MOTION_SIDESTEP || gait == MOTION_SWAY)
            {
                // Keep the base level. Crabs alternate feet and vines hold
                // the trailing pose as the body catches up with the turn.
                customLift = TRUE;
                turnAt = 7;
                if (gait == MOTION_SIDESTEP)
                    stride = (remaining >= 11 && remaining <= 14) || (remaining >= 4 && remaining <= 7);
                else
                    stride = remaining >= 5 && remaining <= 13;
            }
            else if (gait == MOTION_HEAVE || gait == MOTION_SHUFFLE)
            {
                // Heavy partners take a long planted step before changing
                // direction. Shufflers keep their feet close to the ground.
                customLift = TRUE;
                turnAt = gait == MOTION_HEAVE ? 5 : 8;
                stride = (remaining >= 9 && remaining <= 14) || (remaining >= 2 && remaining <= 4);
                if (gait == MOTION_HEAVE)
                    sprite->y -= remaining >= 10 && remaining <= 12;
            }
            else if (gait == MOTION_SCAN || gait == MOTION_FEINT)
            {
                // Look into the next leg early. A feint adds a short push-off.
                customLift = TRUE;
                turnAt = 11;
                stride = remaining >= 6 && remaining <= 13;
                if (gait == MOTION_FEINT)
                    sprite->y -= stride + (remaining >= 9 && remaining <= 11);
            }
            else if (gait == MOTION_PERCH)
            {
                // Fold the wings on landing and let the feet settle.
                customLift = TRUE;
                turnAt = 7;
                stride = remaining >= 6 && remaining <= 11;
                sprite->y -= stride + (remaining >= 8 && remaining <= 9);
            }
            else if (gait == MOTION_PULSE)
            {
                // Compress through the bend and stretch on exit, keeping
                // the base on the ground instead of taking two walking steps.
                customLift = TRUE;
                turnAt = 7;
                stride = remaining >= 4 && remaining <= 11;
            }
            else if (gait == MOTION_ROCK)
            {
                // Roll over the leading edge, settle, then follow through.
                customLift = TRUE;
                turnAt = 9;
                stride = (remaining >= 9 && remaining <= 13) || (remaining >= 2 && remaining <= 5);
                sprite->y -= (remaining >= 10 && remaining <= 12) || (remaining >= 3 && remaining <= 4);
            }
            else if (gait == MOTION_SHIVER)
            {
                // Short paired shuffles before and after the change of facing.
                customLift = TRUE;
                stride = (remaining >= 11 && remaining <= 12) || (remaining >= 5 && remaining <= 6);
                sprite->y -= stride;
            }
            else if (gait == MOTION_SPLASH)
            {
                // A short tail flick at takeoff and a smaller one on landing.
                customLift = TRUE;
                turnAt = 7;
                stride = (remaining >= 11 && remaining <= 13) || (remaining >= 3 && remaining <= 5);
                sprite->y -= (remaining >= 6 && remaining <= 12) + (remaining >= 8 && remaining <= 10);
            }
            else if (gait == MOTION_PRANCE || gait == MOTION_TROT)
            {
                // Keep the supporting foot down at the pivot. Hooves lift higher
                // on entry while trotting partners keep both steps even.
                customLift = TRUE;
                stride = (remaining >= 10 && remaining <= 13) || (remaining >= 3 && remaining <= 6);
                sprite->y -= stride + (gait == MOTION_PRANCE && remaining >= 11 && remaining <= 12);
            }
            else if (gait == MOTION_SKIP)
            {
                // Push off late and hang in the air through the change of heading.
                turnAt = 7;
                stride = remaining >= 4 && remaining <= 10;
            }
            else if (gait == MOTION_SCURRY)
            {
                // Three short contacts rather than a sustained jump.
                customLift = TRUE;
                stride = (remaining >= 12 && remaining <= 14)
                    || (remaining >= 7 && remaining <= 9) || (remaining >= 2 && remaining <= 4);
                sprite->y -= stride;
            }
            else if (gait == MOTION_BREEZE || gait == MOTION_LEAP)
            {
                // Glide through the apex or tuck the feet at the top of a hop.
                turnAt = gait == MOTION_BREEZE ? 10 : 7;
                stride = remaining >= 5 && remaining <= 11;
            }
        }
    }

    // Keep moving along the tile path, without cutting across an obstacle.
    if (remaining && (sprite->sFromX || sprite->sFromY)
        && (remaining > turnAt || dot != 0))
    {
        dx = -sprite->sFromX;
        dy = -sprite->sFromY;
    }
    // Two-frame icons have no back view. Keep their last horizontal
    // orientation during vertical travel instead of snapping west.
    if (!directional && dx)
        sprite->oam.matrixNum = dx > 0 ? 8 : 0;
    if (directional)
    {
        // Glance to either side after a pause. Rotate the facing vector
        // without moving the trail or interrupting eye contact.
        if (remaining || greeting || sprite->invisible)
            tick = 0;
        // Turn on each friendship hop, facing the trainer again on landing.
        if (sprite->sPose & FOLLOWER_DOUBLE_HOP)
        {
            s16 forwardX = dx;
            if (greeting != 7)
            {
                dx = greeting < 7 ? -dy : dy;
                dy = greeting < 7 ? forwardX : -forwardX;
            }
        }
        else if (IsIdleGlance(tick))
        {
            // Take a small step into each glance and settle before turning back.
            u8 phase = tick < 128 ? tick - 96 : tick - 128;
            s16 oldX = dx;
            if (phase >= 10)
                phase = 19 - phase;
            dx = tick < 128 ? -dy : dy;
            dy = tick < 128 ? oldX : -oldX;
            if (phase >= 2)
            {
                s16 distance = phase >= 4 ? 2 : 1;
                sprite->x += dx * distance;
                sprite->y += dy * distance - (phase <= 4);
            }
        }
        DrawBirdHop(sprite, tick, &dx, &dy);
        DrawIdleTwirl(sprite, tick, &dx, &dy);
        DrawIdlePeek(sprite, tick, &dx, &dy);
        DrawIdleSpar(sprite, tick, &dx, &dy);
        DrawIdleWaddle(sprite, tick, &dx, &dy);
        DrawIdleGlide(sprite, tick, &dx, &dy);
        DrawIdleBound(sprite, tick, &dx, &dy);
        sprite->oam.matrixNum = dx > 0 ? 8 : 0;
        frame = dx ? 2 : (dy < 0);
#ifdef GWORLD_PARTNERS
        if (HasPartnerFrames(sprite->sIcon))
        {
            if (motion && !remaining && !greeting && !sprite->invisible)
                stride = PartnerIdleStride(sprite, motion, tick, sprite->sLeaderY - sprite->sTrailY);
            tiles = gPartnerFrames[sprite->sIcon].frames[frame * 2 + stride];
            size = ICON_BYTES;
        }
        else
#endif
        {
            tiles = info->images[frame].data;
            size = info->images[frame].size;
        }
        // Keep the bottom of full-height sheets on the same ground line.
        if (size == ICON_BYTES)
            sprite->y -= 8;
        // The field sheets repeat the standing pose for both feet. Lift
        // gradually by two pixels, using distance so running stays in sync.
        sprite->y += 2;
        if (planting)
            sprite->y -= (remaining >= 10 && remaining <= 13)
                + (remaining >= 2 && remaining <= 6) + (remaining >= 3 && remaining <= 5);
        else if (waddling)
            sprite->y -= (remaining >= 2 && remaining <= 6) || (remaining >= 10 && remaining <= 14);
        else if (gliding)
            sprite->y -= remaining >= 4 && remaining <= 12;
        else if (!customLift)
        {
            if (remaining >= 2 && remaining <= 14)
                sprite->y--;
            if (remaining >= 6 && remaining <= 10)
                sprite->y--;
        }
    }
    else
    {
        // Do not resume a half-finished idle motion after greeting the player.
        if (greeting && !flight)
            tick = 0;
        frame = (tick >> 4) & 1;
        if (flight)
        {
            // Follow the trainer's heading even during a turn, when the icon
            // still faces down the previous leg and is closest to the trainer.
            sprite->y -= FlightHeight(flight, tick, sprite->sLeaderY - sprite->sTrailY, greeting);
            if (flight == FLIGHT_FLUTTER)
                frame = (tick >> 3) & 1;
        }
        else if (remaining)
        {
            // Give the push-off a small lift before the second pose lands.
            if (remaining >= 9 && remaining <= 14)
                sprite->y--;
            frame = remaining <= 8;
        }
        else if (!greeting && !sprite->invisible)
        {
            if (motion == MOTION_TROT || motion == MOTION_STRETCH)
                DrawPawIdle(sprite, motion, tick, &frame);
            else if (motion != MOTION_NONE)
                DrawGroundIdle(sprite, motion, tick, &frame);
        }
        tiles = GetMonIconTiles(sprite->sIcon, TRUE) + frame * ICON_BYTES;
        size = ICON_BYTES;
    }
    // The sprite uses manual tile copies with its animation paused.
    animationFrame = frame;
    if (HasPartnerFrames(sprite->sIcon))
        animationFrame = frame * 2 + stride;
    if (sprite->invisible || sprite->animCmdIndex != animationFrame)
        RequestSpriteCopy(tiles, (u8 *)(OBJ_VRAM0 + sprite->oam.tileNum * TILE_SIZE_4BPP), size);
    sprite->animCmdIndex = animationFrame;
    tick = remaining && !flight ? 0 : tick + 1;
    sprite->sPose = (sprite->sPose & (FOLLOWER_EAVE | FOLLOWER_DOUBLE_HOP)) | (greeting << 7) | (frame << 5)
                  | ((tick & 0xE0) << 6) | (tick & 31);
    sprite->invisible = FALSE;
}

// A walkable foreground tile can be the upper lip of a building below it.
// Give the companion a little headroom within its own tile, but keep the
// normal layer priority so the roof still hides the part behind it.
static bool8 HasEaveClearance(s16 x, s16 y)
{
    u8 terrain = MapGridGetMetatileBehaviorAt(x, y);

    return (terrain == MB_NORMAL || terrain == MB_SAND)
        && MapGridGetMetatileLayerTypeAt(x, y) == METATILE_LAYER_TYPE_NORMAL
        && MapGridGetCollisionAt(x, y + 1)
        && !MapGridGetCollisionAt(x, y - 1)
        && MapGridGetMetatileLayerTypeAt(x, y - 1) == METATILE_LAYER_TYPE_COVERED
        && !MetatileBehavior_IsSurfable(MapGridGetMetatileBehaviorAt(x, y - 1))
        && GetObjectEventIdByXY(x, y - 1) == OBJECT_EVENTS_COUNT;
}

// The leader can already be on another level while the partner is still
// crossing a stair. Transition tiles (0 and 15) inherit the player's layer.
static u8 TrailElevation(const struct Sprite *sprite, u8 fallback)
{
    u8 elevation = MapGridGetElevationAt(sprite->sTrailX, sprite->sTrailY);
    return elevation == 0 || elevation == 15 ? fallback : elevation;
}

// Offset only the drawing. Never change the trail tile used by interactions.
static s16 TerrainStep(const struct Sprite *sprite, u8 terrain, s16 remaining)
{
    u16 icon = PartnerMotionIcon(sprite->sIcon);
    u8 motion;
    if (!remaining || remaining >= 16 || icon >= ARRAY_COUNT(sIconMotion))
        return 0;
    motion = sIconMotion[icon];
    if (motion >= FLIGHT_HOVER || motion == MOTION_SOAR || IsFieldBird(icon))
        return 0;
    // Feet sink slightly into soft sand, then settle at their normal height.
    if (MetatileBehavior_IsSand(terrain))
        return remaining >= 2 && remaining <= 5;
    // Lift over grass and shallow water. Leave room below the trainer on a
    // northbound step, particularly for the tallest 32x32 partners.
    if (MetatileBehavior_IsPokeGrass(terrain) || terrain == MB_PUDDLE || terrain == MB_SHALLOW_WATER)
    {
        s16 lift = remaining >= 4 && remaining <= 12;
        if (sprite->sLeaderY >= sprite->sTrailY && remaining >= 6 && remaining <= 10)
            lift++;
        return -lift;
    }
    return 0;
}

static void EaseEaveOffset(struct Sprite *sprite, s16 remaining)
{
    s16 target = sprite->sPose & FOLLOWER_EAVE ? -4 : 0;

    if (sprite->invisible)
        sprite->y2 = 0;
    if (!(remaining & 1))
    {
        if (sprite->y2 < target)
            sprite->y2++;
        else if (sprite->y2 > target)
            sprite->y2--;
    }
}

// The three workstations on the bottom row serve as paired switches.
// Only count a visible follower after the player finishes a full tile step.
static void CheckDevonPair(const struct Sprite *sprite)
{
    static const s8 seats[] = {6, 14, 10};
    static const s8 partners[] = {5, 15, 11};
    u16 stage;

    if (sprite->sLeaderY != MAP_OFFSET + 8 || sprite->sTrailY != MAP_OFFSET + 8 || !IsDevonLab())
        return;
    stage = VarGet(VAR_DEVON_PARTNER_TEST);
    if (stage < 1 || stage > ARRAY_COUNT(seats))
        return;
    if (sprite->sLeaderX == MAP_OFFSET + seats[stage - 1]
        && sprite->sTrailX == MAP_OFFSET + partners[stage - 1])
    {
        VarSet(VAR_DEVON_PARTNER_TEST, stage + 1);
        PlaySE(SE_PIN);
    }
}

// Keep 32px partners on an arc instead of cutting across the trainer.
// The trail coordinates remain unchanged for interactions and puzzles.
#ifdef GWORLD_PARTNERS
static void SpaceLargePartner(struct Sprite *sprite, s16 remaining)
{
    s16 x = sprite->sFromX * remaining + (sprite->sTrailX - sprite->sLeaderX) * (16 - remaining);
    s16 y = sprite->sFromY * remaining + (sprite->sTrailY - sprite->sLeaderY) * (16 - remaining);
    s16 ax = abs(x);
    s16 ay = abs(y);
    s16 distance = ax > ay ? ax + ay / 2 : ay + ax / 2;
    s16 vertical = y > 0 ? 25 + gPartnerFrames[sprite->sIcon].northClearance : 22;
    if (ax + ay != 16 || !distance)
        return;
    sprite->x += x * (22 + gPartnerFrames[sprite->sIcon].northClearance * 2 / 3 - distance) / distance;
    // A diagonal shortens the apparent stride most for the tallest poses.
    if (y > 0 && x)
        vertical += gPartnerFrames[sprite->sIcon].northClearance * (ax < ay ? ax : ay) / 8;
    sprite->y += y * (vertical - distance) / distance;
    // At an outside corner the old trail can share a foreground roof tile.
    // Keep the partner visible until it crosses the edge of that tile.
    if (sprite->oam.priority && y
        && ((x && IsFieldBird(sprite->sIcon)) || (sprite->sFromX && y > 0
            && MapGridGetCollisionAt(sprite->sTrailX + sprite->sFromX, sprite->sTrailY + 1))))
        sprite->oam.priority--;
}
#endif

void UpdatePartyFollower(bool8 gameplay)
{
    u16 icon = GetWalkingIcon(gameplay);
    struct ObjectEvent *player;
    struct Sprite *sprite, *leader;
    s16 x, y, dx, dy, remaining;
    u8 i, terrain, elevation;
    if (sFollowerTalking && gameplay && ScriptContext_IsEnabled() && !gPaletteFade.active)
        return;
    sFollowerTalking = FALSE;
    for (i = 0; i < MAX_SPRITES; i++)
        if (gSprites[i].inUse && gSprites[i].template == &sFollowerTemplate)
            break;
#ifdef GWORLD_CASTFORM
    // A weather change swaps only the sheet. Keep the trail and step timing.
    if (i < MAX_SPRITES && gSprites[i].sIcon != icon
        && PartnerMotionIcon(icon) == SPECIES_CASTFORM
        && PartnerMotionIcon(gSprites[i].sIcon) == SPECIES_CASTFORM)
    {
        sprite = &gSprites[i];
        sprite->sIcon = icon;
        sprite->animCmdIndex = 0xFF;
        LoadPalette(gPartnerFrames[icon].palettes[IsMonShiny(&gPlayerParty[0]) ? 1 : 0],
                    OBJ_PLTT_ID(sprite->oam.paletteNum), PLTT_SIZE_4BPP);
    }
#endif
    if (i < MAX_SPRITES && gSprites[i].sIcon != icon)
    {
        FreeSpritePaletteByTag(TAG_FOLLOWER);
        DestroySprite(&gSprites[i]);
        i = MAX_SPRITES;
    }
    if (!icon)
        return;
    player = &gObjectEvents[gPlayerAvatar.objectEventId];
    leader = &gSprites[gPlayerAvatar.spriteId];
    x = player->currentCoords.x;
    y = player->currentCoords.y;
    if (i == MAX_SPRITES)
    {
        NewFollower(icon, x, y);
        return;
    }
    sprite = &gSprites[i];
    dx = x - sprite->sLeaderX;
    dy = y - sprite->sLeaderY;
    if (dx || dy)
    {
        // Discard stale positions after a map connection or a ledge jump.
        if (abs(dx) + abs(dy) != 1)
        {
            sprite->sLeaderX = sprite->sTrailX = x;
            sprite->sLeaderY = sprite->sTrailY = y;
            sprite->sFromX = sprite->sFromY = 0;
            sprite->sPose = 0;
            sprite->y2 = 0;
            sprite->invisible = TRUE;
            return;
        }
        sprite->sFromX = sprite->sTrailX - sprite->sLeaderX;
        sprite->sFromY = sprite->sTrailY - sprite->sLeaderY;
        sprite->sTrailX = sprite->sLeaderX;
        sprite->sTrailY = sprite->sLeaderY;
        sprite->sLeaderX = x;
        sprite->sLeaderY = y;
        sprite->sPose &= ~FOLLOWER_EAVE;
        if (!dy && HasEaveClearance(sprite->sTrailX, sprite->sTrailY))
            sprite->sPose |= FOLLOWER_EAVE;
    }
    terrain = MapGridGetMetatileBehaviorAt(sprite->sTrailX, sprite->sTrailY);
    elevation = TrailElevation(sprite, player->previousElevation);
    if ((x == sprite->sTrailX && y == sprite->sTrailY)
        || GetObjectEventIdByPosition(sprite->sTrailX, sprite->sTrailY, elevation) != OBJECT_EVENTS_COUNT
        || MetatileBehavior_IsSurfable(terrain))
    {
        sprite->invisible = TRUE;
        return;
    }
    SetSpritePosToOffsetMapCoords(&x, &y, 8, 16);
    remaining = abs(x - leader->x) + abs(y + leader->centerToCornerVecY - leader->y);
    if (remaining > 16)
        remaining = 16;
    sprite->x = x + 16 * (sprite->sTrailX - sprite->sLeaderX) + remaining * sprite->sFromX;
    sprite->y = y - 10 + 16 * (sprite->sTrailY - sprite->sLeaderY) + remaining * sprite->sFromY;
    if (elevation == player->previousElevation)
    {
        sprite->oam.priority = leader->oam.priority;
        sprite->subpriority = leader->subpriority + 1;
    }
    else
    {
        sprite->oam.priority = ElevationToPriority(elevation);
        SetObjectSubpriorityByElevation(elevation, sprite, 2);
    }
    EaseEaveOffset(sprite, remaining);
#ifdef GWORLD_PARTNERS
    if (HasPartnerFrames(icon))
        SpaceLargePartner(sprite, remaining);
    else
#endif
    // On a northbound bend the flight arc otherwise cuts through the
    // trainer's backpack. Ease back to the trail before the next tile.
    if (sprite->sFromX && sprite->sLeaderY < sprite->sTrailY && IsFieldBird(sprite->sIcon))
    {
        s16 clearance = (16 - remaining) * 2;
        s16 lateral = 16 - remaining;
        if (lateral > remaining - 5)
            lateral = remaining - 5;
        if (lateral > 0)
            sprite->x += sprite->sFromX * lateral;
        // Flying birds pass over the foreground lip during the bank.
        if (remaining && sprite->oam.priority)
            sprite->oam.priority--;
        if (clearance > 12)
            clearance = 12;
        if (clearance > remaining * 2)
            clearance = remaining * 2;
        sprite->y += clearance;
    }
    sprite->y += TerrainStep(sprite, terrain, remaining);
    DrawFollower(sprite, remaining);
    if (remaining == 0)
        CheckDevonPair(sprite);
}
