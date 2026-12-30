"""Button tests for the production intro plus a disposable native Options screen."""
from pathlib import Path
import hashlib,json,shutil,subprocess,tempfile,sys
root=Path(__file__).resolve().parents[3];out=root/'games/super-fire-red/output/tests/settings-ui';out.mkdir(parents=True,exist_ok=True)
source=Path((root/'games/super-fire-red/output/hack-build-path.txt').read_text().strip())
reference_sha=hashlib.sha256((root/'games/super-fire-red/output/firered-386-dev.gba').read_bytes()).hexdigest()
assert hashlib.sha256((source/'pokefirered.gba').read_bytes()).hexdigest()==reference_sha
def symbols(folder):return {p[2]:'0x'+p[0] for line in subprocess.check_output(['arm-none-eabi-nm','pokefirered.elf'],cwd=folder,text=True).splitlines() if len(p:=line.split())==3}
runner=out/'settings-ui-smoke';subprocess.run(['gcc','-O2',str(root/'games/super-fire-red/scripts/settings_ui_smoke.c'),'-o',str(runner),'-lmgba','-lpng'],check=True)
production=out/'production.gba';shutil.copyfile(root/'games/super-fire-red/output/firered-386-dev.gba',production)
sym=symbols(source)
with (out/'intro.log').open('w') as log:subprocess.run([str(runner),str(production),str(out/'intro'),'intro',*[sym[s] for s in ['gTasks','Task_ChooseGameMode','Task_ConfirmGameMode','Task_ChooseRandomizer','gSaveBlock2Ptr']]],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=90)
if '--matrix' in sys.argv:
 from PIL import Image,ImageChops
 from itertools import product
 from concurrent.futures import ThreadPoolExecutor
 def exercise(case):
  pt,hard,random=case
  prefix=out/f"choices-{pt}{hard}{random}"
  cmd=[str(runner),str(production),str(prefix),'intro',*[sym[s] for s in ['gTasks','Task_ChooseGameMode','Task_ConfirmGameMode','Task_ChooseRandomizer','gSaveBlock2Ptr']],str(pt),str(hard),str(random),sym['Task_ControlsGuide_HandleInput']]
  with tempfile.TemporaryDirectory() as tmp:
   rom=Path(tmp)/'test.gba'
   shutil.copyfile(production,rom)
   cmd[1]=str(rom)
   subprocess.run(cmd,check=True,cwd=tmp,timeout=120)
  def read(stage):
   with Image.open(str(prefix)+'-'+stage+'.png') as frame:
    assert frame.size==(240,160) and frame.convert('RGB').getcolors(4) is None,stage
    return frame.convert('RGB')
  if pt:
   for stage in ('guide2','guide3'):
    # Text must leave a visible margin at the right edge of the viewport.
    assert read(stage).crop((237,20,240,145)).getcolors(1), (case,stage,'clipped')
  # Only the bottom-right continue arrow can blink between visits.
  diff=ImageChops.difference(read('guide1'),read('back'))
  diff.paste((0,0,0),(225,148,235,156))
  assert not diff.getbbox(),(case,diff.getbbox())
  assert len({read(k).tobytes() for k in ['mode','review','randomizer','guide1','guide2','guide3']})==6
  print('PASS choices',case,flush=True)
 with ThreadPoolExecutor(max_workers=2) as pool:
  list(pool.map(exercise, product(range(2),repeat=3)))
test=Path(tempfile.mkdtemp(prefix='settings-ui-',dir=Path.home()/'.cache/firered-386'));shutil.copytree(source,test,dirs_exist_ok=True)
hook='''
#include "new_game.h"
#include "load_save.h"
#include "game_settings.h"
#include "nuzlocke.h"
#include "option_menu.h"
#include "string_util.h"
EWRAM_DATA u32 gSettingsUiResult=0;
static void SettingsUiIdle(void){gSettingsUiResult=GameSettings_GetLanguage()==GAME_LANGUAGE_PTBR && Nuzlocke_IsHardcore() && GameSettings_IsRandomizer()?1:2;}
static void SettingsUiBoot(void){
 static const u8 name[] = _("TEST");
 SetSaveBlocksPointers();StringCopy(gSaveBlock2Ptr->playerName,name);StringCopy(gSaveBlock1Ptr->rivalName,name);
 NewGameInitData();Nuzlocke_ChooseMode(GAME_MODE_HARDCORE);GameSettings_ChooseRandomizer(TRUE);
 gMain.savedCallback=SettingsUiIdle;SetMainCallback2(CB2_OptionsMenuFromStartMenu);
}
'''
main=(test/'src/main.c').read_text();(test/'src/main.c').write_text(main.replace('static void InitMainCallbacks(void)\n{',hook+'\nstatic void InitMainCallbacks(void)\n{').replace('SetMainCallback2(CB2_InitCopyrightScreenAfterBootup);','SetMainCallback2(SettingsUiBoot);'))
with (out/'build.log').open('w') as log:subprocess.run(['make','-j4'],cwd=test,stdout=log,stderr=subprocess.STDOUT,check=True)
sym=symbols(test)
with (out/'options.log').open('w') as log:subprocess.run([str(runner),str(test/'pokefirered.gba'),str(out/'menu'),'options',*[sym[s] for s in ['sOptionMenuPtr','gSettingsUiResult','gSaveBlock2Ptr']]],stdout=log,stderr=subprocess.STDOUT,check=True,timeout=90)
if '--matrix' in sys.argv:
 subprocess.run([str(runner),str(test/'pokefirered.gba'),str(out/'frames'),'option-matrix',*[sym[s] for s in ['sOptionMenuPtr','gSettingsUiResult','gSaveBlock2Ptr']]],check=True,timeout=150)
 for lang in ('en','ptbr'):
  values=[set(),set(),set()]
  for speed,frame in product(range(3),range(10)):
   with Image.open(out/f'frames-{lang}-{speed}-{frame}.png') as shot:
    # Compare the visible glyphs and frame rail independently of the shadow baseline.
    for index,box in enumerate(((145,60,210,70),(145,115,210,124),(8,48,16,157))):
     values[index].add(shot.convert('RGB').crop(box).tobytes())
  assert [len(v) for v in values]==[3,10,10],lang
assert hashlib.sha256((root/'games/super-fire-red/output/firered-386-dev.gba').read_bytes()).hexdigest()==reference_sha
(out/'results.json').write_text(json.dumps({'rom_sha256':reference_sha,'status':'passed','intro':'unmodified production ROM; real buttons; mode/randomizer choice flow','options':'disposable fixture opening native Options; real button language change and persistence'},indent=2)+'\n')
print('PASS production new-game flow and native bilingual options',flush=True)
