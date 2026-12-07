"""Still frames and their matching motion keyframes use the same vehicle coordinates."""
from html import escape

SCENES = {
    "it": [(48,78,34), (92,78,145), (195,44,258)],
    "se": [(48,78,34), (150,78,98), (251,44,157)],
}
ROAD = ('<path fill="#e1e4db" d="M0 6h300v54h-22l-57 33H0z"/>'
        '<path d="M0 6h300M0 93h221l57-33h22" stroke="#56685d" fill="none"/>'
        '<path d="M0 27h300M0 60h248" stroke="#fff" stroke-width="2" stroke-dasharray="9 5"/>')

def vehicle(letter,x,y):
    a = letter == "A"
    fill = "#8b481e" if a else "#205968"
    body = ('M-15-8h21l10 8-10 8h-21z' if a else 'M-15-8h26q5 0 5 5v6q0 5-5 5h-26z')
    dash = ' stroke-dasharray="3 2"' if a else ''
    arrow = f'<path d="M18 0h14" stroke="{fill}" stroke-width="2"{dash}/><path d="m28-4 5 4-5 4" stroke="{fill}" stroke-width="2" fill="none"/>'
    return (f'<g class="car-{letter}" transform="translate({x} {y})"><path d="{body}" fill="{fill}"/>'
            f'<text x="-1" y="4" text-anchor="middle" style="font:700 12px system-ui;fill:white">{letter}</text>{arrow}</g>')

def lane(scene,step,caption,moving=False):
    x,y,b = SCENES[scene][step]
    # Paths show direction; dotted joining trace bends only at the actual entry.
    trace = f'M8 78 H{x-16}' if step < 2 else f'M8 78 H{x-68} C{x-40} 78 {x-42} 44 {x-16} 44'
    trails = '' if moving else (f'<path d="{trace}" stroke="#8b481e" stroke-width="2" stroke-dasharray="4 3" fill="none"/>'
                                f'<path d="M6 44H{b-16}" stroke="#205968" stroke-width="2"/>')
    return (f'<svg viewBox="0 0 300 100" role="img" aria-label="{escape(caption,quote=True)}">{ROAD}{trails}'
            f'{vehicle("B",b,44)}{vehicle("A",x,y)}</svg>')

def merge_figure(t):
    panels = []
    for scene,title,keys in [("it","mitaly",["mstart","mi2","mi3"]),("se","msweden",["mstart","ms2","ms3"])]:
        frames = "".join(f'<li><span>{n+1}</span><p>{t(key)}</p>{lane(scene,n,t(key))}</li>' for n,key in enumerate(keys))
        states = ";".join(",".join(map(str,coords)) for coords in SCENES[scene])
        moving = lane(scene,0,t(title),moving=True)
        player = (f'<div class="merge-player" hidden data-states="{states}" data-pause="{t("mpause")}" '
                  f'data-resume="{t("mresume")}" data-replay="{t("mreplay")}"><div aria-hidden="true">{moving}</div>'
                  f'<button type="button">{t("mplay")}</button> <output aria-live="off">1 / 3</output></div>')
        panels.append(f'<div class="merge-case"><h4>{t(title)}</h4>{player}<ol>{frames}</ol></div>')
    return (f'<figure class="merge-plate" id="motorway-merge"><figcaption><h3>{t("mtitle")}</h3><p>{t("mlegend")}</p></figcaption>'
            + "".join(panels)+f'<p>{t("mcaution")}</p></figure>')
