"""Compare matching mGBA frames before and after the stride changes."""
from gallery_campaign77 import OUT, picture

SPECIES = ('steelix', 'rayquaza', 'togetic', 'dratini', 'azurill', 'pikachu')


def main():
    page = ["""<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>G World · Acompanhantes em Dewford</title>
<style>
body{background:#0c1721;color:#e8f3ff;font:16px system-ui;margin:auto;padding:2%;max-width:1100px}
section{display:flex;gap:2%}figure{width:49%;margin:0}img{width:100%;height:auto;image-rendering:pixelated}
a,figcaption{color:#64e6c1;line-height:2}nav{position:sticky;top:0;background:#0c1721}
h2{scroll-margin-top:5em}
</style><h1>Acompanhantes em Dewford</h1><p>mGBA · Etapas 88 e 89 · Curvas</p><nav>"""]
    page.append(" · ".join(f'<a href="#{n}">{n.title()}</a>' for n in SPECIES))
    page.append('</nav>')
    for name in SPECIES:
        page.append(f'<h2 id="{name}">{name.title()}</h2>')
        steps = {'pikachu': (2, 10), 'togetic': (2, 12)}.get(name, (2, 8, 12))
        for step in steps:
            pose = 'Curva'
            page.append(f'<h3>{pose} · quadro {step}</h3><section>')
            for label, folder in [('Antes', 'test88'), ('Depois', 'test89')]:
                page.append(picture(label, f'{folder}/{name}/corner-case1-step{step}'))
            page.append('</section>')
    (OUT / 'galeria89.html').write_text(''.join(page) + '</html>', encoding='utf-8')


if __name__ == '__main__':
    main()
