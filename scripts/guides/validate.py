"""Check every guide and decode the GitHub QR at two resolutions."""

import argparse
import runpy
import subprocess
from pathlib import Path

import pymupdf as fitz
import zxingcpp
from PIL import Image

PROJECT = Path(__file__).resolve().parents[2]
VERSION = runpy.run_path(str(PROJECT / "manu" / "__init__.py"))["__version__"]


def check(path, render):
    code = path.name.split("-")[2]
    doc = fitz.open(path)
    assert len(doc) == 4
    last = "https://github.com/s00r1/MANU"
    assert all("v" + VERSION in page.get_text() for page in doc)
    assert "YouTube" in doc[2].get_text(), code
    assert "profil" in doc[3].get_text().lower(), code
    assert {link["uri"].rstrip("/") for pg in doc for link in pg.get_links() if "uri" in link} == {
        last,
        "http://192.168.77.1",
        "https://aistudio.google.com/apikey",
    }, code
    for j, pg in enumerate(doc):
        assert len(pg.get_text()) > 200
        assert abs(pg.rect.width - 595.28) < 1 and abs(pg.rect.height - 841.89) < 1
        for x, y, z, t, *_ in pg.get_text("words"):
            assert x > 15 and z < 581 and y > 13 and t < 829, (code, j, x, y, z, t)
            assert not x < 298 < z and not y < 420 < t, (code, j, x, y, z, t)
    subprocess.run(
        ["pdftoppm", "-scale-to", "1230", "-png", str(path), str(render / code)], check=True
    )
    sheet = Image.new("RGB", (4 * 237, 334), "#ccc")
    for j in range(1, 5):
        im = Image.open(str(render / code) + f"-{j}.png")
        if j == 4:
            r = zxingcpp.read_barcode(im)
            assert r and r.text == last, code
            r = zxingcpp.read_barcode(im.convert("L").resize((565, 800)))
            assert r and r.text == last, code
        im.thumbnail((234, 331))
        sheet.paste(im, ((j - 1) * 237, 0))
    print(code, "pass", flush=True)
    return sheet


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=PROJECT / "output" / "pdf")
    parser.add_argument("--render", type=Path, default=PROJECT / "tmp" / "pdfs")
    args = parser.parse_args()
    render = args.render
    render.mkdir(parents=True, exist_ok=True)
    paths = [
        args.out / f"MANU-Guide-{lang}-v{VERSION}.pdf"
        for lang in ["AR", "DE", "EN", "ES", "FR", "IT", "KO", "PT", "RU", "TR", "ZH"]
    ]
    sheets = [check(path, render) for path in paths]
    for j in range(3):
        n = sheets[j * 4 : j * 4 + 4]
        pages = Image.new("RGB", (4 * 237, len(n) * 334), "#ccc")
        for i, s in enumerate(n):
            pages.paste(s, (0, 334 * i))
        pages.save(render / f"contact{j}.png")
