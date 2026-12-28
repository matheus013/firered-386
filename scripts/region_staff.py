"""Shared roster for expansion maps using the FireRed Center floor plan."""


def staff_for_interior(layout, npc):
    attendant = {
        'type': 'object', 'graphics_id': npc[0], 'x': npc[1], 'y': npc[2], 'elevation': 3,
        'movement_type': 'MOVEMENT_TYPE_FACE_DOWN', 'movement_range_x': 0, 'movement_range_y': 0,
        'trainer_type': 'TRAINER_TYPE_NONE', 'trainer_sight_or_berry_tree_id': '0',
        'script': npc[3], 'flag': '0',
    }
    # Nurse must retain local ID 1 for the post-blackout respawn event.
    if layout != 'LAYOUT_POKEMON_CENTER_1F':
        return [attendant]
    coach = dict(attendant, graphics_id='OBJ_EVENT_GFX_SCIENTIST',
                 x=10, y=6, script='EventScript_TrainingCoach')
    return [attendant, coach]
