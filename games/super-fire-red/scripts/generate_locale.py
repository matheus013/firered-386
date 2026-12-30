"""Compile the PT-BR draft and reviewed overrides into a ROM-only lookup table."""
from pathlib import Path
import ast,collections,json,re,unicodedata,argparse
parser=argparse.ArgumentParser();parser.add_argument('--check',action='store_true');args=parser.parse_args()
root=Path(__file__).resolve().parents[3];folder=root/'games/super-fire-red/hack-data/localization'
chars={};constants={}
for line in (root/'games/super-fire-red/charmap.txt').read_text(encoding='utf-8').splitlines():
 m=re.match(r"^'((?:\\.|[^'])*)'\s*=\s*((?:[0-9A-F]{2}(?:\s+|$))+)",line)
 if m:
  char=m[1].replace("\\'","'").replace('\\"','"');chars[char]=bytes.fromhex(m[2]);continue
 m=re.match(r'^([A-Z_0-9]+)\s*=\s*((?:[0-9A-F]{2}(?:\s+|$))+)',line)
 if m:constants[m[1]]=bytes.fromhex(m[2])
def encode(text):
 out=bytearray();i=0
 while i<len(text):
  if text[i]=='{':
   end=text.index('}',i);tokens=text[i+1:end].split()
   for token in tokens:
    if token in constants:out+=constants[token]
    else:
     n=int(token,16 if token.startswith('0x') else 10);width=max(1,(len(token)-2+1)//2) if token.startswith('0x') else 1 if n<256 else 2 if n<65536 else 4
     out+=n.to_bytes(width,'little')
   i=end+1
  elif text[i] in '\n\r':out+=chars['\\n'];i+=1
  elif text[i]=='\\' and i+1<len(text) and text[i:i+2] in chars:out+=chars[text[i:i+2]];i+=2
  else:out+=chars[text[i]];i+=1
 return bytes(out).split(b'\xff')[0]+b'\xff'
def supported(text):
 out=[]
 for fragment in re.split(r'(\{[^}]+\})',text):
  if fragment.startswith('{') and fragment.endswith('}'):out.append(fragment);continue
  for c in fragment:
   if c in chars or c in '\n\r\\{}':out.append(c)
   else:
    substitute={'–':'-','—':'-','\u00a0':' ','\t':' ','¹':'1','²':'2','³':'3'}.get(c)
    if substitute is None:substitute=''.join(x for x in unicodedata.normalize('NFKD',c) if not unicodedata.combining(x))
    out.append(substitute if substitute and all(x in chars for x in substitute) else '?')
 return ''.join(out)
font_source=(root/'games/super-fire-red/src/text.c').read_text(encoding='utf-8')
normal_widths=list(map(int,re.findall(r'\d+',re.search(r'sFontNormalLatinGlyphWidths\[\]\s*=\s*\{(.*?)\};',font_source,re.S)[1])))
def dialog_width(text):
 width=0
 for part in re.split(r'(\{[^}]+\})',supported(text)):
  if part.startswith('{'):
   width+=42 if part in ('{PLAYER}','{RIVAL}') else 96 if part.startswith('{STR_VAR') else 0
  else:
   width+=sum(normal_widths[chars[c][0]] for c in part if c in chars)
 return width

def wrap_dialog(text):
 pages=re.split(r'\\p',text);result=[]
 for page in pages:
  page=page.replace('\\l',' ').replace('\n',' ')
  words=re.findall(r'(?:\{[^}]+\}|[^\s{}])+',page);lines=[];line=[];length=0
  for word in words:
   width=dialog_width(word)
   if line and length+6+width>204:lines.append(' '.join(line));line=[];length=0
   line.append(word);length+=width+(6 if length else 0)
  if line:lines.append(' '.join(line))
  result.append(''.join(('' if i==0 else '\n' if i==1 else '\\l')+line for i,line in enumerate(lines)))
 return '\\p'.join(result)
def fnv(data):
 value=2166136261
 for byte in data[:-1]:value=((value^byte)*16777619)&0xffffffff
 return value
draft=json.loads((folder/'ptbr_draft.json').read_text(encoding='utf-8'))
overrides=json.loads((folder/'ptbr_overrides.json').read_text(encoding='utf-8'))
rows={row['en']:row for row in draft['entries']}
for row in rows.values():row['sources']=[p.replace('\\','/') for p in row['sources']]
protected=set()
# Character names and competitive identifiers must not become ordinary words.
for row in rows.values():
 if any(p in ('src/data/trainers.h','src/trainer_tower_sets.c','src/data/text/nature_names.h') for p in row['sources']):protected.add(row['en'])
ability_source=(root/'games/super-fire-red/src/data/text/abilities.h').read_text(encoding='utf-8')
protected.update(ast.literal_eval(m) for m in re.findall(r'_\(\s*("(?:[^"\\]|\\.)*")\s*\)',ability_source[ability_source.index('const u8 gAbilityNames'):]))
for en in protected:
 if en in rows:rows[en]['pt']=en
for file in ('ui_reviewed_ptbr.json','ability_descriptions_ptbr.json','story_reviewed_ptbr.json','battle_reviewed_ptbr.json','services_reviewed_ptbr.json'):
 overrides.update(json.loads((folder/file).read_text(encoding='utf-8')))
review107 = {}
for file in sorted(folder.glob('review_*107.json')):
 batch = json.loads(file.read_text(encoding='utf-8'))
 if batch.keys() - rows.keys() or batch.keys() & review107.keys():
  raise ValueError(f'Unknown or duplicated review keys: {file}')
 for en, pt in batch.items():
  if not pt.strip() or en in protected and pt != en:
   raise ValueError(f'Invalid review for {en!r}')
  review107[en] = pt
overrides.update(review107)
moves=json.loads((folder/'move_descriptions_ptbr.json').read_text(encoding='utf-8'))
move_source=(root/'games/super-fire-red/src/move_descriptions.c').read_text(encoding='utf-8')
descriptions=dict((name,ast.literal_eval(literal)) for name,literal in re.findall(r'gMoveDescription_(\w+)\[\]\s*=\s*_\(\s*("(?:[^"\\]|\\.)*")\s*\)',move_source))
assert set(moves)==set(descriptions),'All implemented move descriptions must be reviewed'
for name,pt in moves.items():overrides[descriptions[name]]=pt
item_texts=json.loads((folder/'item_descriptions_ptbr.json').read_text(encoding='utf-8'))
items=json.loads((root/'games/super-fire-red/src/data/items.json').read_text(encoding='utf-8'))['items']
# The lookup is content based. Even a name copied into a UI buffer must
# stay in the original language, including special items and TM labels.
move_names_source=(root/'games/super-fire-red/src/data/text/move_names.h').read_text(encoding='utf-8')
original_names={item['english'] for item in items}
original_names.update(re.findall(r'_\("([^"]+)"\)',move_names_source))
original_bytes={encode(name) for name in original_names}
protected.update(original_names)
def wrap_description(text):
 lines=[];line=''
 for word in text.split():
  candidate=(line+' '+word).strip()
  if line and dialog_width(candidate)>198:lines.append(line);line=word
  else:line=candidate
 if line:lines.append(line)
 if len(lines)>3:raise ValueError('Item description exceeds three lines: '+text)
 return '\n'.join(lines)
for item in items:
 if item['itemId'] in item_texts:
  en=item['description_english'].replace('\\n','\n')
  rows.setdefault(en,{'en':en,'pt':en,'sources':['src/data/items.json']})
  overrides[en]=wrap_description(item_texts[item['itemId']])
# Dex pages reserve three lines at 240 px. Keep 8 px free on each side.
def wrap_dex(name, text):
 lines = []
 line = ''
 for word in text.split():
  candidate = (line + ' ' + word).strip()
  if dialog_width(candidate) > 224:
   lines.append(line)
   line = word
  else:
   line = candidate
 lines.append(line)
 if len(lines) > 3 or any(not line or dialog_width(line) > 224 for line in lines):
  raise ValueError(f'Dex description exceeds frame: {name} {lines}')
 return '\n'.join(lines)

dex_text = (root/'games/super-fire-red/src/data/pokemon/pokedex_text_fr.h').read_text(encoding='utf-8')
dex_keys = {name: ast.literal_eval('(' + literal + ')')
            for name, literal in re.findall(r'const u8 g(\w+)PokedexText\[\] = _\((.*?)\);', dex_text, re.S)
            if name != 'Dummy'}
dex_pt = {}
for region, count in [('kanto', 151), ('johto', 100), ('hoenn', 135)]:
 texts = json.loads((folder/f'dex_{region}_ptbr.json').read_text(encoding='utf-8'))
 if len(texts) != count or dex_pt.keys() & texts.keys():
  raise ValueError(f'Invalid or duplicate dex entries in {region}')
 dex_pt.update(texts)
if dex_pt.keys() != dex_keys.keys():
 raise ValueError(f'Mismatched dex keys {dex_pt.keys() ^ dex_keys.keys()}')
for name, text in dex_pt.items():
 overrides[dex_keys[name]] = wrap_dex(name, text)

for en,pt in overrides.items():rows[en]={'en':en,'pt':pt,'sources':rows.get(en,{}).get('sources',[]),'reviewed':True}
# Region pilot maps: reviewed texts are map dialogue, wrapped like the other map rows.
for en,pt in json.loads((folder/'region_pilot_ptbr.json').read_text(encoding='utf-8')).items():rows[en]={'en':en,'pt':pt,'sources':['data/maps/region_pilot'],'reviewed':True}
accepted={};skipped=[]
def decode_game_text(literal):
 # The game uses \p for a page break, which is not a Python escape.
 return ast.literal_eval(re.sub(r'\\(\\|p)',lambda m: r'\\p' if m[1]=='p' else m[0],literal))

direct_pt=set()
for path in (root/'games/super-fire-red/src').rglob('*.c'):
 source=path.read_text(encoding='utf-8')
 for match in re.finditer(r'\b\w+Pt\[\]\s*=\s*_\(\s*("(?:[^"\\]|\\.)*")\s*\)',source):
  direct_pt.add(decode_game_text(match[1]))
 for block in re.findall(r'\b\w+Pt\[\]\[\d+\]\s*=\s*\{(.*?)\};',source,re.S):
  direct_pt.update(decode_game_text(value) for value in re.findall(r'_\(\s*("(?:[^"\\]|\\.)*")\s*\)',block))
def clean(pt,en):
 # SentencePiece word markers (U+2581) leaked into the machine draft; restore plain spacing.
 pt=re.sub(r' {2,}',' ',pt.replace('▁',' '))
 pt=re.sub(r' *\n *','\n',pt)
 for old,new in {'utilizador':'usuário','utilizadores':'usuários','equipa':'equipe','equipas':'equipes','ficheiro':'arquivo','ficheiros':'arquivos','ecrã':'tela','relva':'grama','rapariga':'menina','registar':'registrar','registo':'registro','afectado':'afetado','afectada':'afetada','contacto':'contato','óptimo':'ótimo','óptima':'ótima','protecção':'proteção','controlo':'controle'}.items():
  pt=re.sub(r'\b'+old+r'\b',new,pt,flags=re.I)
 if re.search(r'\bparty\b',en,re.I):pt=re.sub(r'\bfesta\b','equipe',pt,flags=re.I)
 return en[:len(en)-len(en.lstrip(' '))]+pt.strip(' ')+en[len(en.rstrip(' ')):]
# Compact labels are already indexed by dex number. Avoid a second global
# translation when the renderer receives one of those labels.
dex_only = {r['en'] for r in rows.values()
            if set(r['sources']) == {'src/data/pokemon/pokedex_entries.h'}}
compact_labels = json.loads((folder/'pokedex_categories_ptbr.json').read_text(encoding='utf-8'))
if dex_only - compact_labels.keys():
 raise ValueError(f'Unclassified dex labels: {dex_only - compact_labels.keys()}')

def review_wrap(text, help_page=False):
 # Help screens scroll with \l, while tutorials have explicit step markers.
 pages = text.split(r'\p')
 result = []
 for part in pages:
  lines = []
  for step in re.split(r'\n(?=\{CIRCLE_\d\})', part):
   step = step.replace('\n', ' ').replace(r'\l',' ')
   line = ''
   for word in re.findall(r'(?:\{[^}]+\}|[^\s{}])+',step):
    candidate = (line+' '+word).strip()
    if line and dialog_width(candidate)>201:
     lines.append(line)
     line = word
    else:
     line = candidate
   lines.append(line)
  result.append(''.join(('' if not i else '\n' if i==1 or help_page and '{CIRCLE_' in part else r'\l')+line for i,line in enumerate(lines)))
 return r'\p'.join(result)

# The controls guide reserves 54 pixels for button icons. Keep its
# manually reviewed line breaks instead of using the full dialogue width.
guide_source = (root/'games/super-fire-red/data/text/new_game_intro.inc').read_text(encoding='utf-8')
guide_labels = {
 ''.join(re.findall(r'\.string "([^"]*)"', block)).rstrip('$').replace(r'\n','\n')
 for block in re.findall(r'gControlsGuide_Text_(?!Intro)\w+::\s*((?:\.string "[^"]*"\s*)+)',guide_source)
}
if len(guide_labels) != 6:raise ValueError('Unexpected controls guide layout')
wrapped=0
for row in rows.values():
 en,pt=row['en'],row['pt']
 if not row.get('reviewed'):pt=clean(pt,en)
 if en==pt or en in dex_only:continue
 if en in direct_pt:continue
 try:
  en_bytes=encode(en)
  if en_bytes in original_bytes:continue
  if any(p.startswith('data/maps/') for p in row['sources']) and (en in review107 or '\n' in en or '\\l' in en or '\\p' in en):pt=wrap_dialog(pt);wrapped+=1
  elif en in review107:
   if en in guide_labels:
    if len(pt.splitlines()) > 3 or any(dialog_width(line)>180 for line in pt.splitlines()):
     raise ValueError('Controls guide label exceeds icon column')
   elif 'data/text/help_system.inc' in row['sources'] and r'\p' not in en:
    pt=review_wrap(pt, help_page=True)
   elif any(f.startswith(('data/scripts/', 'data/text/')) or f=='src/data/text/teachy_tv.h' for f in row['sources']):
    if r'\p' in en or r'\l' in en or '\n' in en or dialog_width(pt)>204:
     pt=review_wrap(pt)
  pt_bytes=encode(supported(pt))
  if len(pt_bytes)>900:raise ValueError('translation exceeds safe message budget')
  if collections.Counter(re.findall(r'\{[^}]+\}',en))!=collections.Counter(re.findall(r'\{[^}]+\}',pt)):raise ValueError('placeholder mismatch')
  accepted[en_bytes]=(pt_bytes,en,pt,bool(row.get('reviewed')))
 except (KeyError,ValueError,OverflowError) as error:
  if row.get('reviewed'):raise ValueError(f'Invalid reviewed translation: {en!r}: {error}') from error
  skipped.append({'en':en,'reason':str(error)})
entries=sorted(accepted.items(),key=lambda pair:(fnv(pair[0]),pair[0]));code=['// Generated by scripts/generate_locale.py; PT-BR draft with reviewed overrides.']
for i,(en,(pt,*_)) in enumerate(entries):
 code+=['static const u8 sLocaleEn%d[] = {%s};'%(i,','.join(map(str,en))),'static const u8 sLocalePt%d[] = {%s};'%(i,','.join(map(str,pt)))]
code+=['static const struct LocaleEntry sPtLocale[] = {']+[f'    {{0x{fnv(en):08X},sLocaleEn{i},sLocalePt{i}}},' for i,(en,_) in enumerate(entries)]+['};']
def output(path,text):
 if args.check:
  if path.read_text(encoding='utf-8')!=text:raise SystemExit(f'Out of date: {path}')
 else:path.write_text(text,encoding='utf-8',newline='\n')
output(root/'games/super-fire-red/src/data/localization_ptbr.h','\n'.join(code)+'\n')
# Category names share strings with moves and items. Use the dex index, never
# global overrides, so the compact 11-glyph labels only affect the Pokédex.
dex_source = (root / 'games/super-fire-red/src/data/pokemon/pokedex_entries.h').read_text(encoding='utf-8')
categories = re.findall(r'\[(NATIONAL_DEX_\w+)\]\s*=\s*\{\s*\.categoryName = _\("([^"]+)"\)', dex_source)
names_pt = json.loads((folder / 'pokedex_categories_ptbr.json').read_text(encoding='utf-8'))
if len(categories) != 387 or set(names_pt) != {en for _, en in categories}:
 raise ValueError('Incomplete Pokédex category table')
dex_code = ['// Generated by scripts/generate_locale.py', 'static const u8 sCategoryNamesPt[][12] = {']
small_widths = list(map(int, re.findall(r'\d+', re.search(r'sFontSmallLatinGlyphWidths\[\]\s*=\s*\{(.*?)\};',font_source,re.S)[1])))
for dex_id, en in categories:
 label = supported(names_pt[en])
 data = encode(label)
 if not label or '?' in label or len(data) > 12 or sum(small_widths[c] for c in data[:-1]) > 104:
  raise ValueError(f'Invalid Pokédex category for {dex_id}: {label}')
 dex_code.append(f'    [{dex_id}] = _("{label}"),')
dex_code.append('};')
output(root / 'games/super-fire-red/src/data/pokedex_categories_ptbr.h', '\n'.join(dex_code)+'\n')
# Partition source keys so a rejected entry cannot be confused with a name,
# an already localized string, or an indexed Pokédex label.
compiled_keys = {v[1] for v in accepted.values()}
skipped_keys = {v['en'] for v in skipped}
unchanged = collections.Counter()
for key in rows.keys() - compiled_keys - skipped_keys:
 if key in protected: reason = 'protected'
 elif key in dex_only: reason = 'indexed_dex_label'
 elif key in direct_pt: reason = 'already_portuguese'
 elif key in review107 or rows[key].get('reviewed'): reason = 'reviewed_unchanged'
 elif not re.search('[a-zA-Z]',re.sub(r'\{[^}]+\}', '',key)): reason = 'symbols_or_non_latin'
 elif any(p in ('src/berry.c','src/data/ingame_trades.h') for p in rows[key]['sources']): reason = 'names'
 elif re.search('[\u3040-\u30ff]',key): reason = 'legacy_japanese'
 elif key.startswith('\n') and 'src/strings.c' in rows[key]['sources']: reason = 'credits'
 elif re.search(r'\{(?:COLOR|PAUSE|CLEAR|DYNAMIC|STR_VAR|FONT|B_)',key): reason = 'formatted_source'
 elif any(p in ('src/keyboard_text.c','data/text/new_game_intro.inc') for p in rows[key]['sources']): reason = 'keyboard_or_name_selection'
 elif any(p.startswith('data/maps/') for p in rows[key]['sources']): reason = 'regional_names_or_calls'
 else: reason = 'retained_short_labels_and_calls'
 unchanged[reason] += 1
draft_count = sum(not row[3] for row in accepted.values())
report={'status':'ptbr_catalog_reviewed_pending_context' if not draft_count else 'ptbr_beta_reviewed_gameplay_with_machine_draft_dialogue','unreviewed_substitutions':draft_count,'unchanged_by_reason':dict(sorted(unchanged.items())),'catalog_strings':len(rows),'translated_entries':len(entries),'reviewed_overrides':sum(v[3] for v in accepted.values()),'reviewed_move_descriptions':len(moves),'reviewed_item_descriptions':len(item_texts),'protected_identifiers':len(protected),'wrapped_map_dialogues':wrapped,'fallback_unchanged':len(rows)-len(entries)-len(skipped),'skipped':skipped,'font_policy':'Latin fonts support Ã, Õ, ã and õ. Remaining unsupported glyphs are transliterated; supported accents, controls and placeholders preserved.','linguistic_review_complete':False}
output(folder/'coverage.json',json.dumps(report,ensure_ascii=False,indent=2)+'\n')
print('Generated',len(entries),'substitutions;',sum(unchanged.values()),'unchanged;',len(skipped),'rejected;',draft_count,'unreviewed')
