"""Desktop launcher. Profiles use the same patch engine as mods.py."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import mods

base = Path(__file__).resolve().parent
root = tk.Tk()
root.title('VBA Link Modern  •  Mods')
root.minsize(880, 460)
panel = ttk.Frame(root, padding=20)
panel.pack(fill='both', expand=True)
panel.columnconfigure(1, weight=1)
panel.rowconfigure(5, weight=1)
rom, profile = tk.StringVar(), tk.StringVar(value='principal')
binary = 'vba-modern.exe' if os.name == 'nt' else 'vba-modern'
exe = tk.StringVar(value=str(base / binary if (base / binary).exists() else base / 'build' / binary))
video = tk.StringVar(value='auto')
resolution, mode = tk.StringVar(value='1080'), tk.StringVar(value='smooth')
status = tk.StringVar(value='Escolha a ROM e adicione os patches na ordem desejada.')
patches = tk.Listbox(panel, height=7, exportselection=False, activestyle='none')


def choose(var, pattern):
    name = filedialog.askopenfilename(filetypes=[('Arquivo', pattern)])
    if name:
        var.set(name)


def move(delta):
    if patches.curselection():
        index = patches.curselection()[0]
        dest = index + delta
        if 0 <= dest < patches.size():
            name = patches.get(index)
            patches.delete(index)
            patches.insert(dest, name)
            patches.selection_clear(0, 'end')
            patches.selection_set(dest)


def add():
    for path in filedialog.askopenfilenames(filetypes=[('Patches IPS e BPS','*.ips *.bps')]):
        patches.insert('end',path)


def config():
    return dict(rom=rom.get(), profile=profile.get(), patches=patches.get(0,'end'),
                resolution=resolution.get(), filter=mode.get(), video=video.get())


def save():
    name = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('Perfil','*.json')])
    if name:
        Path(name).write_text(json.dumps(config(),indent=2,ensure_ascii=False),encoding='utf8')


def load():
    name = filedialog.askopenfilename(filetypes=[('Perfil','*.json')])
    if not name:
        return
    try:
        obj = json.loads(Path(name).read_text(encoding='utf8'))
        if not isinstance(obj['patches'],list) or not all(isinstance(x,str) for x in obj['patches']):
            raise ValueError('Lista de patches inválida')
        rom.set(obj['rom'])
        profile.set(obj['profile'])
        resolution.set(obj['resolution'])
        mode.set(obj['filter'])
        video.set(obj.get('video','auto'))
        patches.delete(0,'end')
        for item in obj['patches']:
            patches.insert('end',item)
    except (OSError, KeyError, TypeError, ValueError) as error:
        messagebox.showerror('Perfil inválido',str(error))


def play():
    item = config()
    try:
        data, key = mods.prepare(Path(item['rom']), [Path(x) for x in item['patches']],item['profile'])
        del data
        if not Path(exe.get()).is_file():
            raise ValueError('Selecione o executável do VBA Link Modern.')
        process = subprocess.Popen([sys.executable,str(base/'mods.py'),'--emulator',exe.get(),
                                    '--profile='+item['profile'],'--',item['rom'],*item['patches']],
                                   env=dict(os.environ,VBA_VIDEO=item['video'],VBA_FILTER=item['filter'],VBA_RESOLUTION=item['resolution']))
    except (ValueError,OSError) as error:
        messagebox.showerror('Não foi possível iniciar',str(error))
        return
    status.set('Em execução  •  Save: '+key)
    launch.state(['disabled'])
    def check():
        if process.poll() is None:
            root.after(500,check)
            return
        launch.state(['!disabled'])
        status.set('Jogo encerrado.' if process.returncode==0 else 'Falha ao executar. Confira o emulador e se o perfil está em uso.')
    check()


ttk.Label(panel,text='VBA Link Modern',font=('Segoe UI',18,'bold')).grid(row=0,column=0,columnspan=3,sticky='w',pady=(0,12))
for row,(label,var,pattern) in enumerate([('Emulador',exe,'*.exe' if os.name=='nt' else '*'),('ROM base',rom,'*.gba'),('Perfil de save',profile,None)],1):
    ttk.Label(panel,text=label).grid(row=row,column=0,sticky='w')
    ttk.Entry(panel,textvariable=var).grid(row=row,column=1,sticky='ew',padx=10,pady=4)
    if pattern:
        ttk.Button(panel,text='Escolher',command=lambda v=var,p=pattern:choose(v,p)).grid(row=row,column=2,sticky='ew')
ttk.Label(panel,text='Patches em ordem de aplicação').grid(row=4,column=0,columnspan=3,sticky='w',pady=8)
patches.grid(row=5,column=0,columnspan=2,sticky='nsew',padx=(0,10))
buttons=ttk.Frame(panel)
buttons.grid(row=5,column=2,sticky='n')
for label,action in [('Adicionar',add),('Subir',lambda:move(-1)),('Descer',lambda:move(1)),('Remover',lambda:patches.curselection() and patches.delete(patches.curselection()[0]))]:
    ttk.Button(buttons,text=label,command=action).pack(fill='x',pady=2)
bar=ttk.Frame(panel)
bar.grid(row=6,column=0,columnspan=3,sticky='ew',pady=12)
for label,var,values in [('Vídeo',video,['auto','d3d11','software'] if os.name=='nt' else ['auto','software']),('Saída (p)',resolution,['720','1080','1440','2160']),('Filtro',mode,['nearest','smooth','integer','sharp','curves','contour'])]:
    ttk.Label(bar,text=label).pack(side='left')
    ttk.Combobox(bar,textvariable=var,values=values,width=9,state='readonly').pack(side='left',padx=6)
launch=ttk.Button(bar,text='Jogar',command=play)
launch.pack(side='right')
ttk.Button(bar,text='Salvar perfil',command=save).pack(side='right',padx=5)
ttk.Button(bar,text='Abrir perfil',command=load).pack(side='right')
ttk.Label(panel,textvariable=status,wraplength=670).grid(row=7,column=0,columnspan=3,sticky='w')
root.mainloop()
