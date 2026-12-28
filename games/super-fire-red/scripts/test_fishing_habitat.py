"""Compile the actual habitat predicates with two decoys past the fishing list."""
from pathlib import Path
import subprocess
import tempfile

game = Path(__file__).resolve().parents[1]
header = (game/'include/wild_encounter.h').read_text()
code = (game/'src/wild_pokemon_area.c').read_text()
start = code.rindex('static bool32 IsSpeciesOnMap(')
mid = code.index('static bool32 IsSpeciesInEncounterTable(', start)
end = code.index('\n}', mid) + 2
test = """
#include <assert.h>
#include <stddef.h>
typedef unsigned char u8;
typedef unsigned short u16;
typedef int s32, bool32;
enum { FALSE, TRUE };
""" + header[header.index('#define LAND_WILD_COUNT'):header.index('extern const')] + code[mid:end] + '\n' + code[start:mid] + """
int main(void) {
    struct WildPokemon entries[FISH_WILD_COUNT + 2] = {0};
    const struct WildPokemonInfo fish = {1, entries};
    const struct WildPokemonHeader map = {.fishingMonsInfo = &fish};
    entries[0].species = 1;
    entries[FISH_WILD_COUNT-1].species = 2;
    entries[FISH_WILD_COUNT].species = 3;
    entries[FISH_WILD_COUNT+1].species = 4;
    assert(IsSpeciesOnMap(&map, 1) && IsSpeciesOnMap(&map, 2));
    assert(!IsSpeciesOnMap(&map, 3) && !IsSpeciesOnMap(&map, 4));
}
"""
with tempfile.TemporaryDirectory() as folder:
    exe = Path(folder)/'habitat'
    for flags in ([], ['-DBUGFIX']):
        subprocess.run(['cc', '-std=c99', *flags, '-x', 'c', '-', '-o', exe], input=test, text=True, check=True)
        subprocess.run([exe], check=True)
    print('PASS fishing boundaries with and without BUGFIX')
