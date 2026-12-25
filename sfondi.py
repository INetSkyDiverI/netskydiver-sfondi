#!/usr/bin/env python3
"""Sfondi che ciclano, con calendario italiano: si adatta a qualsiasi disposizione di monitor."""
import argparse, fcntl, os, re, shutil, subprocess, sys, time
from datetime import date
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter, ImageOps
import calendario as cal

__version__ = '1.0.0'
CACHE = Path(os.environ.get('XDG_CACHE_HOME') or Path.home() / '.cache') / 'netskydiver-sfondi'
RUNTIME = Path(os.environ.get('XDG_RUNTIME_DIR') or '/tmp')


def monitors():
    """Elenco (x, y, larghezza, altezza); il primo e' il principale."""
    try:
        out = subprocess.run(['xrandr', '--query'], capture_output=True, text=True, timeout=10).stdout
    except (OSError, subprocess.TimeoutExpired):
        return []
    found = re.findall(r'^\S+ connected (primary )?(\d+)x(\d+)\+(\d+)\+(\d+)', out, re.M)
    found.sort(key=lambda m: (not m[0], int(m[3]), int(m[4])))
    return [(int(x), int(y), int(w), int(h)) for _, w, h, x, y in found]


def layout(screens, mode, size=None):
    """('unito'|'singolo', (larghezza, altezza))."""
    if size:
        return ('unito' if mode == 'unito' else 'singolo'), size
    if not screens:
        return 'singolo', (1920, 1080)
    primary = screens[0][2:]
    width = max(x + w for x, _, w, _ in screens) - min(x for x, _, _, _ in screens)
    height = max(y + h for _, y, _, h in screens) - min(y for _, y, _, _ in screens)
    if mode == 'unito' or (mode == 'auto' and len(screens) > 1 and width / height >= 2.4):
        return 'unito', (width, height)
    return 'singolo', primary


def blurred_fit(image, size):
    """Immagine intera, con i vuoti riempiti da una sua copia sfocata."""
    small = ImageOps.fit(image, (max(1, size[0] // 8), max(1, size[1] // 8)))
    back = ImageEnhance.Brightness(small.filter(ImageFilter.GaussianBlur(4))).enhance(.45).resize(size)
    front = ImageOps.contain(image, size, Image.LANCZOS)
    back.paste(front, ((size[0] - front.width) // 2, (size[1] - front.height) // 2))
    return back


def adapt(image, size, focus, whole=False):
    source, target = image.width / image.height, size[0] / size[1]
    # troppo diversa (verticale, o piu' larga del panorama): niente tagli pesanti
    if whole or target < 1.2 or target > source * 1.15:
        return blurred_fit(image, size)
    return ImageOps.fit(image, size, Image.LANCZOS, centering=(focus, .5))


def compose(path, size, day, whole=False):
    with Image.open(path) as source:
        image = adapt(source.convert('RGB'), size, .5, whole)
    # calendario aggiunto dopo il ritaglio, cosi' non finisce mai fuori schermo
    panel = cal.calendar_panel(day, cal.holiday(day))
    scale = min(size[1] / 1080, size[0] * .45 / panel.width)
    panel = panel.resize((round(panel.width * scale), round(panel.height * scale)), Image.LANCZOS)
    margin = round(40 * scale)
    image.paste(panel, (size[0] - panel.width - margin, margin + round(40 * size[1] / 1080)), panel)
    return image


def desktop():
    name = (os.environ.get('XDG_CURRENT_DESKTOP') or '').lower()
    for key in ('xfce', 'cinnamon', 'mate', 'kde', 'gnome'):
        if key in name:
            return key
    return 'gnome' if 'unity' in name or 'budgie' in name else 'altro'


def commands(path, mode, where):
    """Comandi che impostano lo sfondo sul desktop indicato."""
    uri = path.as_uri()
    if where == 'xfce':
        keys = subprocess.run(['xfconf-query', '-c', 'xfce4-desktop', '-l'], capture_output=True, text=True).stdout.split()
        base = sorted({k.rsplit('/', 1)[0] for k in keys if k.endswith(('/last-image', '/image-style'))})
        base = [b for b in base if '/workspace' in b]
        out = []
        for b in base:
            out += [['xfconf-query', '-c', 'xfce4-desktop', '-p', f'{b}/{key}', '-n', '-t', kind, '-s', value] for key, kind, value in (
                ('image-style', 'int', '6' if mode == 'unito' else '5'), ('backdrop-cycle-enable', 'bool', 'false'),
                ('last-image', 'string', str(path)))]
        return out
    if where in ('gnome', 'cinnamon'):
        schema = 'org.gnome.desktop.background' if where == 'gnome' else 'org.cinnamon.desktop.background'
        out = [['gsettings', 'set', schema, 'picture-options', 'spanned' if mode == 'unito' else 'zoom'],
               ['gsettings', 'set', schema, 'picture-uri', uri]]
        if where == 'gnome':
            out.append(['gsettings', 'set', schema, 'picture-uri-dark', uri])
        return out
    if where == 'mate':
        return [['gsettings', 'set', 'org.mate.background', 'picture-options', 'spanned' if mode == 'unito' else 'zoom'],
                ['gsettings', 'set', 'org.mate.background', 'picture-filename', str(path)]]
    if where == 'kde':
        return [['plasma-apply-wallpaperimage', str(path)]]
    if shutil.which('feh'):
        return [['feh', '--no-fehbg'] + (['--no-xinerama'] if mode == 'unito' else []) + ['--bg-fill', str(path)]]
    raise SystemExit('Desktop non riconosciuto: installa feh.')


def show(path, args, day):
    mode, size = layout(monitors(), args.modo, args.risoluzione)
    CACHE.mkdir(parents=True, exist_ok=True)
    # nome nuovo a ogni giro: alcuni desktop non ricaricano un file con lo stesso nome
    old = list(CACHE.glob('sfondo-*.jpg'))
    target = CACHE / f'sfondo-{path.stem}-{int(time.time())}.jpg'
    compose(path, size, day, args.intera).save(target, quality=93, subsampling=0)
    if args.prova:
        print(mode, size, target)
        return
    for command in commands(target, mode, args.desktop or desktop()):
        subprocess.run(command, check=False)
    for file in old:
        if file != target:
            file.unlink(missing_ok=True)


def images(folder):
    found = [p for p in folder.iterdir() if p.suffix.lower() in ('.jpg', '.jpeg', '.png')]
    return sorted(found, key=lambda p: (0, int(p.stem), '') if p.stem.isdigit() else (1, 0, p.name))


def main():
    size = lambda s: tuple(int(v) for v in s.lower().split('x'))
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--cartella', type=Path, default=cal.ROOT / 'originali', help='cartella delle immagini')
    p.add_argument('--minuti', type=float, default=5, help='durata di ogni sfondo')
    p.add_argument('--modo', choices=('auto', 'unito', 'singolo'), default='auto',
                   help="unito: un'immagine su tutti i monitor; singolo: la stessa su ognuno")
    p.add_argument('--intera', action='store_true', help='mostra sempre tutto il panorama, senza tagli')
    p.add_argument('--risoluzione', type=size, help='es. 1920x1080, se il rilevamento non funziona')
    p.add_argument('--desktop', choices=('xfce', 'gnome', 'cinnamon', 'mate', 'kde', 'altro'))
    p.add_argument('--una-volta', action='store_true', help='cambia lo sfondo ed esce')
    p.add_argument('--prova', action='store_true', help="crea l'immagine senza impostarla")
    args = p.parse_args()
    lock = open(RUNTIME / f'netskydiver-sfondi-{os.getuid()}.lock', 'w')
    if not (args.una_volta or args.prova):
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except OSError:
            sys.exit('Gli sfondi stanno gia\' ciclando.')
    state = CACHE / 'ultimo'
    while True:
        found = images(args.cartella)
        if not found:
            sys.exit(f'Nessuna immagine in {args.cartella}')
        last = state.read_text() if state.exists() else ''
        names = [f.name for f in found]
        path = found[(names.index(last) + 1) % len(found) if last in names else 0]
        show(path, args, date.today())
        CACHE.mkdir(parents=True, exist_ok=True)
        state.write_text(path.name)
        if args.una_volta or args.prova:
            return
        time.sleep(max(args.minuti, .2) * 60)


if __name__ == '__main__':
    main()
