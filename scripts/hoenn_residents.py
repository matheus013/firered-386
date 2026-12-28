"""Residents of the furnished Hoenn homes. The two languages share one record."""
import json
import textwrap
from pathlib import Path

# Positions and dialogue are specific to the furnished layouts.
RESIDENTS = {
    'DewfordTown_Hall': (8, 4, 'GENTLEMAN', 'Today the whole hall is talking about the lights in MAUVILLE GYM.', 'Hoje só se fala nas luzes do GINÁSIO de MAUVILLE.'),
    'DewfordTown_House1': (6, 3, 'SAILOR', 'Heading east? ROUTE 107 starts right off our beach.', 'Vai para leste? A ROTA 107 começa logo após a praia.'),
    'DewfordTown_House2': (5, 4, 'FISHER', 'I can tell when the ferry is near. The line on my rod starts to dance!', 'Sei quando um barco se aproxima. A linha da minha vara começa a dançar!'),
    'FallarborTown_CozmosHouse': (5, 3, 'SCIENTIST', 'Meteorites look dull until you cut them. Then you see the metal inside.', 'Meteoritos parecem sem graça até você cortar um e ver o metal por dentro.'),
    'FortreeCity_DecorationShop': (2, 2, 'WOMAN_3', 'Our tree houses sway in the wind. I sew loops on the rugs to tie them down.', 'As casas balançam com o vento. Costuro alças nos tapetes para prender tudo.'),
    'FortreeCity_House1': (5, 2, 'LITTLE_GIRL', 'When it rains, the leaves above my bed sound like drums.', 'Quando chove, as folhas sobre a minha cama soam como tambores.'),
    'FortreeCity_House2': (5, 3, 'OLD_MAN_1', 'Follow ROUTE 120 southeast. The road bends toward LILYCOVE.', 'Siga a ROTA 120 para sudeste. A estrada vira rumo a LILYCOVE.'),
    'FortreeCity_House3': (2, 2, 'LASS', 'My partner loves the bridges. I still look down at every step.', 'Meu parceiro adora as pontes. Eu ainda olho para baixo a cada passo.'),
    'FortreeCity_House4': (2, 3, 'COOLTRAINER_F', 'For a double battle, try a Flying partner next to a user of EARTHQUAKE.', 'Em duplas, tente pôr um Voador ao lado de quem usa EARTHQUAKE.'),
    'FortreeCity_House5': (5, 2, 'MAN', 'The longest climb here is carrying groceries up to the kitchen!', 'A pior subida daqui é levar as compras até a cozinha!'),
    'LavaridgeTown_House': (2, 3, 'OLD_WOMAN', 'The best time for a hot bath is just before sunrise, when the town is quiet.', 'A melhor hora para um banho quente é antes do amanhecer, com a cidade em silêncio.'),
    'LilycoveCity_House1': (6, 4, 'WOMAN_2', 'The elevator stops at 5F. Take the stairs there to reach the rooftop.', 'O elevador para no quinto andar. De lá, suba a escada para o terraço.'),
    'LilycoveCity_House2': (5, 3, 'GENTLEMAN', 'Look at the art in our museum. One painting shows SKY PILLAR from the sea.', 'Visite o museu. Uma pintura mostra SKY PILLAR visto do mar.'),
    'LilycoveCity_House3': (4, 4, 'COOLTRAINER_M', 'I bought PROTECT on 4F. Now my partner can attack while I guard.', 'Comprei PROTECT no quarto andar. Agora meu parceiro ataca enquanto me protejo.'),
    'LilycoveCity_House4': (4, 3, 'OLD_MAN_2', 'Think twice before deleting a move. To relearn one, bring mushrooms to FALLARBOR.', 'Pense antes de apagar um golpe. Para relembrar, leve cogumelos a FALLARBOR.'),
    'LilycoveCity_PokemonTrainerFanClub': (6, 6, 'POKE_MANIAC', 'A champion is only half the story. Who was the first partner to stand beside you?', 'Ser Campeão só conta metade da história. Quem foi seu primeiro parceiro?'),
    'MauvilleCity_House1': (3, 3, 'YOUNGSTER', 'I count four switches in the GYM. Watch which barriers change after each step.', 'Contei quatro botões no GINÁSIO. Veja quais barreiras mudam a cada passo.'),
    'MauvilleCity_House2': (7, 3, 'WOMAN_1', 'West takes you to VERDANTURF. Head south for SLATEPORT.', 'A oeste fica VERDANTURF. Siga para o sul até SLATEPORT.'),
    'MossdeepCity_House1': (7, 4, 'SCIENTIST_F', 'From the SPACE CENTER, the ocean looks like a second sky.', 'Do CENTRO ESPACIAL, o mar parece um segundo céu.'),
    'MossdeepCity_House2': (5, 4, 'SAILOR', 'To reach SOOTOPOLIS, look for deep water around the crater on ROUTE 126.', 'Para chegar a SOOTOPOLIS, procure água funda em volta da cratera na ROTA 126.'),
    'MossdeepCity_House3': (3, 4, 'FISHER', 'While surfing on deep water, press A to dive. Press B below an opening to surface.', 'Ao usar SURF em água funda, aperte A para descer. Sob uma abertura, aperte B para subir.'),
    'MossdeepCity_House4': (6, 4, 'LITTLE_BOY', 'I draw the stars every night. One day I want to see them from a rocket!', 'Desenho as estrelas toda noite. Um dia quero ver todas de um foguete!'),
    'MossdeepCity_StevensHouse': (3, 3, 'SCIENTIST', 'A sample from the ocean floor sits next to a stone from the sky. Both are full of iron.', 'Uma amostra do fundo do mar e uma pedra do céu. As duas são ricas em ferro.'),
    'OldaleTown_House1': (6, 3, 'WOMAN_3', 'Going to PETALBURG? Take ROUTE 102 west.', 'Vai para PETALBURG? Pegue a ROTA 102 a oeste.'),
    'OldaleTown_House2': (7, 3, 'MAN', 'At the POKéMON CENTER, talk to the scientist to train EVs without a battle.', 'No CENTRO POKéMON, fale com o cientista para treinar EVs sem batalhar.'),
    'PacifidlogTown_House1': (7, 4, 'SAILOR', 'The currents west of here carry you toward SLATEPORT. Plan your return first.', 'As correntes a oeste levam a SLATEPORT. Planeje a volta antes de sair.'),
    'PacifidlogTown_House2': (3, 3, 'FISHER', 'The sea is my clock. I wake up when the water starts tapping the floor.', 'O mar é meu relógio. Acordo quando a água bate no piso.'),
    'PacifidlogTown_House3': (2, 4, 'HIKER', 'The entrance to SKY PILLAR lies north of the open water on ROUTE 131.', 'A entrada de SKY PILLAR fica ao norte das águas abertas da ROTA 131.'),
    'PacifidlogTown_House4': (6, 4, 'OLD_WOMAN', 'Even on land my legs still expect the floor to move.', 'Mesmo em terra firme, minhas pernas ainda esperam que o piso se mexa.'),
    'PacifidlogTown_House5': (6, 3, 'BOY', 'I raced a WINGULL across the walkways. It took a shortcut!', 'Disputei uma corrida com um WINGULL nas passarelas. Ele pegou um atalho!'),
    'PetalburgCity_House1': (5, 4, 'BLACK_BELT', 'In a double battle, protect your partner while it gets ready to attack.', 'Em duplas, proteja seu parceiro enquanto ele prepara o ataque.'),
    'PetalburgCity_House2': (3, 3, 'WOMAN_1', 'To reach RUSTBORO, head west and follow the path through the woods.', 'Para ir a RUSTBORO, siga a oeste e atravesse a floresta.'),
    'PetalburgCity_WallysHouse': (4, 3, 'MAN', 'WALLY used to practice throwing a ball at a mark on that wall. I kept the mark.', 'WALLY treinava a pontaria jogando uma bola naquela marca na parede. Guardei a marca.'),
    'RustboroCity_CuttersHouse': (6, 4, 'BLACK_BELT', 'A sharp blade cuts cleanly. A good gardener knows which branches to leave.', 'Uma lâmina afiada corta bem. Um bom jardineiro sabe quais galhos preservar.'),
    'RustboroCity_House1': (7, 4, 'GENTLEMAN', 'The lab on 2F of DEVON can check how much EV training your partner still needs.', 'O laboratório da DEVON informa quanto falta para completar o treino de EVs.'),
    'RustboroCity_House2': (4, 4, 'WOMAN_2', 'Take a fully trained partner to DEVON on 3F to earn an Effort Ribbon.', 'Leve seu parceiro com treino completo ao terceiro andar da DEVON para ganhar uma Fita de Esforço.'),
    'RustboroCity_House3': (8, 3, 'HIKER', 'ROUTE 116 leads east to RUSTURF TUNNEL. I always pack a spare rope.', 'A ROTA 116 segue a leste até RUSTURF TUNNEL. Sempre levo uma corda extra.'),
    'SlateportCity_House': (3, 3, 'SAILOR', 'Try the displays at the OCEANIC MUSEUM. The diving exhibit explains how to surface.', 'Veja as exposições do MUSEU OCEÂNICO. A de mergulho ensina a voltar à superfície.'),
    'SootopolisCity_House1': (5, 3, 'OLD_WOMAN', 'I grew up here. The first time I saw a flat horizon, I missed our cliffs.', 'Cresci aqui. Ao ver um horizonte plano pela primeira vez, senti falta dos penhascos.'),
    'SootopolisCity_House2': (2, 3, 'MAN', 'To leave by sea, dive in the crater and swim back through the opening.', 'Para sair pelo mar, mergulhe na cratera e volte pela abertura.'),
    'SootopolisCity_House3': (4, 3, 'FISHER', 'On calm mornings the GYM has a perfect reflection in the water.', 'Em manhãs calmas, o reflexo do GINÁSIO na água é perfeito.'),
    'SootopolisCity_House4': (2, 3, 'LASS', 'On the ice in the GYM I plan the last step first. Then I work backward.', 'No gelo do GINÁSIO, planejo o último passo primeiro. Depois penso no resto.'),
    'SootopolisCity_House5': (6, 3, 'LITTLE_GIRL', 'I count the white roofs from the stairs. I get a different answer every time.', 'Conto os telhados brancos da escada. Cada vez dá um número diferente.'),
    'SootopolisCity_House6': (2, 3, 'SCIENTIST', 'The CAVE OF ORIGIN lies inside the crater. Look for the entrance to the north.', 'A CAVERNA DA ORIGEM fica na cratera. Procure a entrada ao norte.'),
    'SootopolisCity_House7': (5, 3, 'WOMAN_1', 'On a clear night the stars look twice as bright inside the crater.', 'Em noites claras, as estrelas brilham em dobro dentro da cratera.'),
    'SootopolisCity_LotadAndSeedotHouse': (5, 3, 'LITTLE_BOY', 'A LOTAD can float on water. I tried putting a leaf on my head, too.', 'LOTAD flutua na água. Também tentei pôr uma folha na cabeça.'),
    'VerdanturfTown_House': (6, 4, 'OLD_MAN_1', 'A slow walk with your partner is a fine way to end a busy day.', 'Uma caminhada com seu parceiro é um bom jeito de terminar um dia agitado.'),
    'VerdanturfTown_WandasHouse': (7, 4, 'WOMAN_3', 'When WALLY visits, we walk out to the tunnel and listen for the echo.', 'Quando WALLY vem, vamos até o túnel para ouvir o eco.'),
}


def install_resident(header, script):
    key = header['name'].removeprefix('Hoenn_')
    if key not in RESIDENTS:
        return
    x, y, sprite, en, _ = RESIDENTS[key]
    label = header['name']+'_Text_Resident'
    action = header['name']+'_EventScript_Resident'
    staff = header['object_events']
    resident = dict(type='object', graphics_id='OBJ_EVENT_GFX_'+sprite, x=x, y=y, elevation=3,
                    movement_type='MOVEMENT_TYPE_FACE_DOWN', movement_range_x=0, movement_range_y=0,
                    trainer_type='TRAINER_TYPE_NONE', trainer_sight_or_berry_tree_id='0', script=action, flag='0')
    staff[:] = [o for o in staff if o['script'] != action]
    if any((o['x'],o['y'])==(x,y) for o in staff):
        raise ValueError(key)
    staff.append(resident)
    lines = textwrap.wrap(en, 32, break_long_words=False)
    en = r'\n'.join(lines[:2])+''.join(r'\l'+line for line in lines[2:])
    original = script.read_text(encoding='utf8')
    start, end = '@ Local resident\n', '@ End local resident\n'
    block = (start + f'{action}::\n\tmsgbox {label}, MSGBOX_NPC\n\tend\n\n'
             + f'{label}::\n\t.string "{en}$"\n' + end)
    if start in original:
        prefix, rest = original.split(start, 1)
        if end not in rest:
            # Refuse to absorb unrelated scripts after a damaged marker.
            if rest != block[len(start):-len(end)]:
                raise ValueError(f'Unterminated resident block in {script}')
            rest += end
        original = prefix + block + rest.split(end, 1)[1]
    else:
        original = original.rstrip() + '\n\n' + block
    script.write_bytes(original.encode())


if __name__ == '__main__':
    for key in RESIDENTS:
        p = Path('games/super-fire-red/data/maps/Hoenn_'+key+'/map.json')
        h = json.loads(p.read_bytes())
        install_resident(h,p.with_name('scripts.inc'))
        p.write_bytes((json.dumps(h,indent=2,ensure_ascii=False)+'\n').encode())
