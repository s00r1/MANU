"""Build the printable A4 booklets from editable multilingual panels."""

import argparse
import base64
import html
import io
import json
import re
import runpy
import shutil
import sys
from pathlib import Path

import qrcode
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
PROJECT = ROOT.parents[1]
LANG = ["fr", "en", "ar", "de", "es", "it", "pt", "ko", "ru", "tr", "zh"]
REPO = "https://github.com/s00r1/MANU"
VERSION = runpy.run_path(str(PROJECT / "manu" / "__init__.py"))["__version__"]
SHEETS = [
    ("#006960", "#e2f5ee"),
    ("#314b97", "#ebf1ff"),
    ("#93401d", "#fff0e2"),
    ("#5c348b", "#f4eefa"),
]
ICON = {
    2: "M2 8q10-9 20 0 M5 12q7-6 14 0 M8 16q4-3 8 0 M12 20v.1",
    3: "M3 5h18v14H3z M7 11v2 M12 11v2 M17 11v2",
    4: "M1 12q11-16 22 0q-11 16-22 0 M16 12a4 4 0 1 1-8 0a4 4 0 1 1 8 0",
    5: "M9 5a3 3 0 0 1 6 0v6a3 3 0 0 1-6 0z M5 10v1a7 7 0 0 0 14 0v-1 M12 18v4 M9 22h6",
    6: "M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M2 12h20 M12 2q-9 10 0 20q9-10 0-20",
    7: "M2 11v2 M6 6v12 M10 2v20 M14 8v8 M18 5v14 M22 11v2",
    8: "M3 17a10 10 0 1 1 18 0 M12 14l5-6 M10 15a2 2 0 1 1 4 0a2 2 0 1 1-4 0 M4 20h16",
    9: "M3 7l15-5 M4 7h16q2 0 2 2v10q0 2-2 2H4q-2 0-2-2V9q0-2 2-2 M5 14a3 3 0 1 0 6 0a3 3 0 1 0-6 0 M15 12h4 M15 16h4",
    10: "M18 10a8 8 0 1 0-16 0a8 8 0 1 0 16 0 M16 16l6 6",
    11: "M4 13a8 8 0 1 0 16 0a8 8 0 1 0-16 0 M2 6l4-4 M18 2l4 4 M7 20l-2 2 M17 20l2 2 M12 8v5l3 2",
    12: "M2 7q0-3 3-3h14q3 0 3 3v12q0 3-3 3H5q-3 0-3-3z M7 2v5 M17 2v5 M2 10h20 M7 16l3 3 7-6",
    13: "M3 21v-2a6 6 0 0 1 6-6h2a6 6 0 0 1 6 6v2 M6 6a4 4 0 1 0 8 0a4 4 0 1 0-8 0 M18 5a4 4 0 0 1 0 6 M19 14q3 1 3 6",
    14: "M2 5h4 M11 5h11 M6 5a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0 M2 12h11 M18 12h4 M13 12a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0 M2 19h4 M11 19h11 M6 19a2.5 2.5 0 1 0 5 0a2.5 2.5 0 1 0-5 0",
    15: "M2 12a10 10 0 1 0 20 0a10 10 0 1 0-20 0 M9 8a3.1 3.1 0 1 1 4 3q-1 .4-1 3 M12 18v.1",
    16: "M3 4H8q4 0 4 3v14q0-3-4-3H2V4z M21 4H16q-4 0-4 3v14q0-3 4-3h6V4z",
    "cloud": "M5 18a4 4 0 0 1 0-8a7 7 0 1 1 14 1a3.5 3.5 0 0 1 0 7z",
    "news": "M4 4h16v16H4z M8 8h8 M8 12h8 M8 16h5",
    "line": "M2 12h18 M15 6l6 6-6 6",
}


def icon(n):
    return f'<svg class="i{n} {"line" if n == "line" else ""}" viewBox="0 0 24 24"><path d="{ICON[n]}" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"/></svg>'


def eyes(state=2):
    bits = [
        '<svg viewBox="0 0 80 50"><rect x=".5" y=".5" width="79" height="49" rx="8" fill="#0b2837" stroke="#43797c"/>'
    ]
    for x in (16, 45):
        bits.append(
            f'<rect x="{x}" y="12" width="19" height="22" rx="9" fill="#9affdf"/><circle cx="{x + 8}" cy="23" r="5" fill="#0b2837"/>'
        )
    if state == 0:
        bits.append('<circle cx="40" cy="41" r="3" fill="#9affdf"/>')
    if state == 1:
        bits.append(
            '<path d="M16 9l18-3 M46 6l18 3" stroke="#9affdf" stroke-width="3" stroke-linecap="round"/>'
        )
    if state == 2:
        for j, h in enumerate((1, 2, 3, 1, 2, 4, 1, 2, 3, 1, 2, 4, 3, 2, 1, 2, 1)):
            bits.append(
                f'<path d="M{16 + 3 * j} {41 - h}v{2 * h}" stroke="#78e4d0" stroke-width="1.6" stroke-linecap="round"/>'
            )
    return "".join(bits) + "</svg>"


def qr():
    code = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_Q, box_size=12, border=4)
    code.add_data(REPO)
    code.make(fit=True)
    buf = io.BytesIO()
    code.make_image().save(buf, format="PNG")
    encoded = base64.b64encode(buf.getvalue()).decode()
    return f'<a class="qr" href="{REPO}"><img src="data:image/png;base64,{encoded}" alt="GitHub">{REPO}</a>'


def rich(text, lang):
    labels = [
        "Nouvelle personne",
        "Instructions personnalisées pour tous",
        "Vitesse de parole",
        "Enregistrer les réglages",
        "Audio et matériel",
        "MANU-SETUP",
        "Conversation",
        "Nouveau profil",
        "Réveils",
        "Audio direct",
        "Voix et volume",
        "Profils vocaux",
        "Réseau Wi-Fi",
        "Langue de réponse",
        "Tous les réglages",
        "Visage",
        "K1",
        "K2",
        "K3",
        "Musique et radio",
        "Rythme et façon de parler",
        "Reconnaissance",
        "Profils",
        "Personnes et mémoire",
        "Actions du scénario",
    ]
    pattern = (
        r"https?://192\.168\.77\.1|aistudio\.google\.com/apikey|[«“„][^»”“]+[»”“]|"
        + "|".join(labels)
    )
    if lang == "ar":
        pattern += r"|[a-zA-Z][a-zA-Z0-9:/.é-]*(?: [a-zA-Z][a-zA-Z0-9:/.é-]*)*"

    def sub(match):
        txt = html.escape(match[0])
        if txt.startswith(("http", "aistudio")):
            return f'<a href="{txt if txt.startswith("http") else "https://" + txt}">{txt}</a>'
        if txt[0] in "«“„":
            return '<bdi class="say">' + txt + "</bdi>"
        if txt == "MANU-SETUP":
            return '<strong style="white-space:nowrap"><bdi>MANU-SETUP</bdi></strong>'
        if txt in labels:
            return f"<strong><bdi>{txt}</bdi></strong>"
        return '<bdi dir="ltr">' + txt + "</bdi>"

    if lang == "fr":
        text = (
            text.replace("« ", "«\u00a0")
            .replace(" »", "\u00a0»")
            .replace(" ?", "\u00a0?")
            .replace(" %", "\u00a0%")
            .replace(" h ", "\u00a0h\u00a0")
        )
    return re.sub(pattern, sub, html.escape(text, quote=False))


def document(lang):
    data = json.loads((ROOT / f"{lang}.json").read_text("utf8"))
    name = html.escape(data["title"])
    sections = data["sections"]
    cards = data["panels"]
    css = (ROOT / "style.css").read_text("utf8")
    bits = [
        f'<!DOCTYPE html><html lang="{lang}"><head><meta charset="utf-8"><title>MANU · {name} · v{VERSION}</title><style>{css}</style></head><body>'
    ]
    assert len(cards) == 16
    for i, card in enumerate(cards, 1):
        title, rows = card["title"], card["rows"]
        sheet = (i - 1) // 4
        if i % 4 == 1:
            accent, tint = SHEETS[sheet]
            bits.append(f'<section style="--a:{accent};--t:{tint}">')
        bits.append(
            f'<article class="p{i}"><header><span>{html.escape(sections[sheet])}</span><i></i><b>{i:02}</b></header>'
        )
        if i == 1:
            bits.append(
                f'<div class="hero"><span><strong>MANU</strong><small>{name}</small></span>{eyes()}</div>'
            )
        bits.append(
            f'<div class="title"><h2>{html.escape(title)}</h2>{icon(i) if i != 1 else ""}</div><main>'
        )
        for j, row in enumerate(rows):
            txt = rich(row["text"], lang)
            if i in (3, 4) and j == 3:
                bits.append(f'<div class="note"><p>{txt}</p></div>')
            elif i in (2, 3, 4):
                badge = (
                    eyes(j)
                    if i == 4
                    else f'<span class="tag">{"K" if i == 3 else ""}{j + 1}</span>'
                )
                bits.append(f'<div class="badged">{badge}<p>{txt}</p></div>')
            else:
                subtitle = f"<h3>{html.escape(row['label'])}</h3>" if row["label"] else ""
                bits.append(f'<div class="row">{subtitle}<p>{txt}</p></div>')
            if i == 8 and j == 1:
                bits.append(
                    '<div class="scale"><span></span>70%<strong>100%</strong><b>140%</b></div>'
                )
            if i == 12 and j == 1:
                bits.append(
                    '<div class="sequence">'
                    + icon("line").join(map(icon, [11, "cloud", "news", 9]))
                    + "</div>"
                )
            if i == 16 and j == 0:
                bits.append(qr())
        if i == 9:
            bits.append(
                '<div class="radio"><span><b>K1</b> -10</span><span><b>K2</b> +10</span><span><b>K3</b> STOP</span></div>'
            )
        progress = "".join(f'<em class="{"on" if q == sheet else ""}"></em>' for q in range(4))
        bits.append(
            f'</main><footer><span><b>MANU</b> v{VERSION}</span><span dir="ltr">{progress}<strong>{sheet + 1} / 4</strong></span></footer></article>'
        )
        if i % 4 == 0:
            bits.append("</section>")
    return "".join(bits) + "</body></html>"


ADAPT = """async()=>{await document.fonts.ready;return [...document.querySelectorAll('article')].map((article,idx)=>{
 const h=article.querySelector('h2'),main=article.querySelector('main'),foot=article.querySelector('footer');
 const overflow=()=>foot.getBoundingClientRect().bottom>article.getBoundingClientRect().bottom-24;
 const invalid=()=>[...article.querySelectorAll('p,h2,h3,span,a')].some(e=>e.clientWidth>0&&e.scrollWidth>e.clientWidth+1);
 const rtl=document.documentElement.lang==='ar';
 const cjk=['zh','ko'].includes(document.documentElement.lang);
 let size=cjk?11.2:rtl?11.7:11.35;
 while(h.offsetHeight>(rtl?45:34)&&parseFloat(getComputedStyle(h).fontSize)>19) h.style.fontSize=(parseFloat(getComputedStyle(h).fontSize)-.5)+'px';
 main.style.fontSize=size+'pt';
 if(overflow()){article.style.gap='2mm';main.style.gap='1.8mm'}
 while((overflow()||invalid())&&size>8.5){size-=.15;main.style.fontSize=size+'pt'}
 if(overflow()||invalid())throw Error(article.innerText);
 return Math.round(size*10)/10;
})}"""


def build(page, lang, out):
    src = document(lang)
    page.set_content(src)
    sizes = page.evaluate(ADAPT)
    print(lang, " ".join(str(n) for n in sizes), flush=True)
    page.pdf(
        path=str(out / f"MANU-Guide-{lang.upper()}-v{VERSION}.pdf"),
        print_background=True,
        prefer_css_page_size=True,
        tagged=True,
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PROJECT / "output" / "pdf")
    parser.add_argument("--channel", default="msedge" if sys.platform == "win32" else None)
    parser.add_argument(
        "--update-docs",
        action="store_true",
        help="Also copy the guides to the paths linked by the READMEs",
    )
    parser.add_argument("languages", nargs="*")
    args = parser.parse_args()
    languages = args.languages or LANG
    if not set(languages) <= set(LANG):
        parser.error("Unknown language")
    if args.update_docs and set(languages) != set(LANG):
        parser.error("Generate all languages to update docs")
    args.out.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=args.channel or None, headless=True)
        page = browser.new_page()
        page.emulate_media(media="print")
        for lang in languages:
            build(page, lang, args.out)
        browser.close()
    if args.update_docs:
        for lang in languages:
            name = f"MANU-Guide-{lang.upper()}-v{VERSION}.pdf"
            target = PROJECT / "docs" / ("MODE D'EMPLOIS.pdf" if lang == "fr" else "guides/" + name)
            target.parent.mkdir(exist_ok=True)
            shutil.copyfile(args.out / name, target)


if __name__ == "__main__":
    main()
