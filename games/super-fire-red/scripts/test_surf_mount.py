"""Verify the selected surfer at every settled water cell in the real mGBA journey."""
import test_dewford_journey as journey


def configure():
    # Lapras is the only Surf user. A separate lead guards against rendering
    # party slot zero unconditionally. The active fixture already has Mewtwo.
    journey.OUT = journey.GAME / 'output/tests' / ('mount-active' if journey.ACTIVE else 'mount')
    journey.SETUP = journey.replace_once(journey.SETUP, 'SPECIES_BLASTOISE, 100', 'SPECIES_LAPRAS, 100')
    journey.SETUP = journey.replace_once(journey.SETUP, '    VarSet(VAR_REPEL_STEP_COUNT', '''
    gPlayerParty[1] = gPlayerParty[0];
    CreateMon(&gPlayerParty[0], SPECIES_PIKACHU, 50, 31, FALSE, 0, OT_ID_PLAYER_ID, 0);
    CalculatePlayerPartyCount();
    VarSet(VAR_REPEL_STEP_COUNT''')
    journey.HOOK = '#include "pokemon_icon.h"\n#include "field_effect_helpers.h"\n' + journey.HOOK
    journey.HOOK = journey.replace_once(journey.HOOK, '        if (step->shot)', '''
        if (surf)
        {
            u8 id = gObjectEvents[gPlayerAvatar.objectEventId].fieldEffectSpriteId;
            struct Sprite *mount = &gSprites[id];
            const u8 *icon = GetMonIconPtr(SPECIES_LAPRAS, 0, FALSE);
            if (id >= MAX_SPRITES || !mount->inUse || mount->invisible
                || mount->callback != UpdateSurfBlobFieldEffect || !mount->images
                || mount->images[0].data != icon || mount->images[1].data != icon + 512
                || mount->images[4].data != icon || mount->images[5].data != icon + 512)
            {
                gPilotResult[7] = 4;
                gPilotShot = 100;
                gPilotStage = 3;
                return;
            }
        }
        if (step->shot)''')


if __name__ == '__main__':
    configure()
    journey.main()
