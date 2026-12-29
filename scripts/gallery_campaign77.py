"""Build a portable gallery from local captures, without accessing external assets."""
from pathlib import Path
import base64
import html
import re

OUT = Path(__file__).resolve().parents[1] / 'output'


def picture(label, file):
    data = (OUT / (file + '.png')).read_bytes()
    if not data.startswith(b'\x89PNG\r\n\x1a\n'):
        raise ValueError(file)
    src = base64.b64encode(data).decode('ascii')
    return f'<figure><figcaption>{html.escape(label)}</figcaption><img width="240" height="160" alt="{html.escape(label)}" src="data:image/png;base64,{src}"></figure>'


def archive():
    """Embed earlier comparisons when a local gallery exists."""
    source = OUT / 'expansao.html'
    if not source.is_file():
        return

    def embed(match):
        path = (OUT / match[1]).resolve()
        if path.suffix.lower() != '.png' or not path.is_relative_to(OUT.resolve()):
            raise ValueError(path)
        data = base64.b64encode(path.read_bytes()).decode('ascii')
        return f'src="data:image/png;base64,{data}"'

    page = re.sub(r'src="([^"]+\.png)"', embed, source.read_text(encoding='utf-8'))
    (OUT / 'historico77.html').write_text(page, encoding='utf-8')


def main():
    parts = ['''<!doctype html><html lang="pt-BR"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Pokémon G World • Campanha e acompanhantes</title>
<style>body{font:17px system-ui;background:#f3f6fa;color:#15314b;margin:3vw auto;max-width:1050px;padding:0 2vw}
section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(320px,100%),1fr));gap:16px}
figure{background:white;padding:12px;border:1px solid #ccd7df;border-radius:12px;margin:0}
img{width:100%;height:auto;display:block;image-rendering:pixelated}
figcaption{font-weight:bold;margin-bottom:10px}h2{margin-top:2em}</style>
<h1>Pokémon G World</h1><p>Capturas do mGBA. Todas as imagens estão incluídas neste arquivo.</p>
<h2>Kanto • Novo jogo</h2><section>''']
    parts.extend([picture('Pallet Town', 'pallet77'), picture('Laboratório após a entrega', 'parcel77')])
    parts.append('</section><h2>Testes regionais</h2><p>Partidas separadas com a Liga de Kanto concluída e equipes de teste fortalecidas.</p><section>')
    for label, path in [('Silver em Johto','jo77/sea-case1-step84'), ('Sr. Pokémon','jo77/sea-case1-step89'),
                        ('May em Hoenn','ho77devon/sea-case1-step84'), ('Devon em Rustboro','ho77devon/sea-case1-step16')]:
        parts.append(picture(label, path))
    parts.append('</section><h2>Acompanhantes • Dewford</h2>')
    for folder in sorted((OUT/'f77post').iterdir()):
        if not folder.is_dir():
            continue
        parts.append(f'<h3>{html.escape(folder.name.title())}</h3><section>')
        for step, view in [(14, 'perfil'), (0, 'costas')]:
            for bank, label in [('pre', 'Antes'), ('post', 'Depois')]:
                parts.append(picture(f'{label} · {view}', f'f77{bank}/{folder.name}/corner-case1-step{step}'))
        parts.append('</section>')
    (OUT/'galeria77.html').write_text(''.join(parts) + '</html>', encoding='utf-8')


if __name__ == '__main__':
    main()
    archive()
