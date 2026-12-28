// Cosmetic walking companion. No object-event slot, save field or collision.
#include "global.h"
#include "gflib.h"
#include "event_object_movement.h"
#include "fieldmap.h"
#include "metatile_behavior.h"
#include "overworld.h"
#include "pokemon.h"
#include "pokemon_icon.h"
#include "script.h"
#include "constants/map_types.h"
#include "constants/species.h"

#define ICON_BYTES (16 * TILE_SIZE_4BPP)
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
#define sTick data[7]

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
    if (type != MAP_TYPE_TOWN && type != MAP_TYPE_CITY && type != MAP_TYPE_ROUTE)
        return SPECIES_NONE;
    species = GetMonData(&gPlayerParty[0], MON_DATA_SPECIES_OR_EGG);
    if (!species || species >= SPECIES_EGG)
        return SPECIES_NONE;
    return GetIconSpecies(species, GetMonData(&gPlayerParty[0], MON_DATA_PERSONALITY));
}

static struct Sprite *NewFollower(u16 icon, s16 x, s16 y)
{
    u8 id, slot;
    struct Sprite *sprite;
    const struct SpritePalette *palette = &gMonIconPaletteTable[gMonIconPaletteIndices[icon]];
    // Never borrow a palette that another effect might release.
    if (IndexOfSpritePaletteTag(palette->tag) != 0xFF)
        return NULL;
    slot = LoadSpritePalette(palette);
    if (slot == 0xFF)
        return NULL;
    id = CreateSpriteAtEnd(&sFollowerTemplate, 0, 0, 0);
    if (id == MAX_SPRITES)
    {
        FreeSpritePaletteByTag(palette->tag);
        return NULL;
    }
    sprite = &gSprites[id];
    sprite->invisible = TRUE;
    sprite->coordOffsetEnabled = TRUE;
    sprite->animBeginning = FALSE;
    sprite->animPaused = TRUE;
    sprite->oam.paletteNum = slot;
    sprite->sIcon = icon;
    sprite->sLeaderX = sprite->sTrailX = x;
    sprite->sLeaderY = sprite->sTrailY = y;
    return sprite;
}

void UpdatePartyFollower(bool8 gameplay)
{
    u16 icon = GetWalkingIcon(gameplay);
    struct ObjectEvent *player;
    struct Sprite *sprite, *leader;
    s16 x, y, dx, dy, remaining;
    u8 i;
    for (i = 0; i < MAX_SPRITES; i++)
        if (gSprites[i].inUse && gSprites[i].template == &sFollowerTemplate)
            break;
    if (i < MAX_SPRITES && gSprites[i].sIcon != icon)
    {
        FreeSpritePaletteByTag(gMonIconPaletteTable[gMonIconPaletteIndices[gSprites[i].sIcon]].tag);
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
            sprite->invisible = TRUE;
            return;
        }
        sprite->sFromX = sprite->sTrailX - sprite->sLeaderX;
        sprite->sFromY = sprite->sTrailY - sprite->sLeaderY;
        sprite->sTrailX = sprite->sLeaderX;
        sprite->sTrailY = sprite->sLeaderY;
        sprite->sLeaderX = x;
        sprite->sLeaderY = y;
    }
    if ((x == sprite->sTrailX && y == sprite->sTrailY)
        || GetObjectEventIdByXY(sprite->sTrailX, sprite->sTrailY) != OBJECT_EVENTS_COUNT
        || MetatileBehavior_IsSurfable(MapGridGetMetatileBehaviorAt(sprite->sTrailX, sprite->sTrailY)))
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
    sprite->oam.priority = leader->oam.priority;
    sprite->subpriority = leader->subpriority + 1;
    if (sprite->invisible || !(sprite->sTick & 15))
        RequestSpriteCopy(GetMonIconTiles(icon, TRUE) + ((sprite->sTick >> 4) & 1) * ICON_BYTES,
                          (u8 *)(OBJ_VRAM0 + sprite->oam.tileNum * TILE_SIZE_4BPP), ICON_BYTES);
    sprite->sTick = (sprite->sTick + 1) & 31;
    sprite->invisible = FALSE;
}
