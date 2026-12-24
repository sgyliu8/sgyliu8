"""Build Second Light from its real photographs: the changing light, the answer, and the model.

Usage: python3 scripts/photos.py PATH/TO/sgyliu8.github.io     Needs: pip install fonttools brotli pillow
Part 06 of the game is M2AD Holder/damage_1_scratch_2_024/A270 under its ten lights. The pair of
small photographs is the site's own comparison of a real photo with a predicted one. See NOTICE.md.
Writes assets/{light,scratch,model}-LANG-{wide,narrow}.svg with the photographs inside.
"""
import base64
import io
import json
import sys
from pathlib import Path

from PIL import Image

from draw import Type, button, page, save, text

LIGHT = {
    "en": dict(name="Second Light", why="Some flaws only show under the right light.", ask="One metal part, ten lights, one scratch. Can you see it?",
               play="Play the game", light="Light", here="The scratch, under light 3",
               shows="It shows under lights 1 to 4, 9 and 10, faintly under 8, and not under 5, 6 and 7."),
    "zh": dict(name="第二束光（Second Light）", why="有些缺陷，|只在合适的光线下才看得见。", ask="一个金属零件，十种光线，|一道划痕。你看得见吗？",
               play="开始玩", light="光线", here="3 号光线下的划痕",
               shows="1 到 4 号、9 号和 10 号光线下看得见，8 号隐约可见，5、6、7 号看不见。"),
}
MODEL = {
    "en": dict(name="The model behind it", text="It predicts the photo of a part under a light it was not given.", action="The model and its limits",
               real=["Real photo,", "light 8"], guess=["Predicted from", "one other photo"], test="A separate detector then looked for flaws, using four photos of each part.",
               counts=[("Tested: found 15 of 15, retested metal parts", 15, 15), ("Tested: 1 false alarm on 17 intact parts", 1, 17),
                       ("Not yet: found 7 of 20, new plastic parts", 7, 20)]),
    "zh": dict(name="背后的模型", text="它能预测一个零件|在没拍过的光线下的样子。", action="模型和它的局限",
               real=["真实照片，", "8 号光线"], guess=["由另一张", "照片预测"], test="再由另一个检测器找缺陷，每个零件用四张照片。",
               counts=[("已验证：复测金属零件，15 处缺陷全部定位", 15, 15), ("已验证：17 件完好零件，误报 1 件", 1, 17),
                       ("尚未做到：新的塑料零件，20 件找出 7 件", 7, 20)]),
}
ORDER = [5, 6, 7, 8, 9, 10, 1, 2, 3, 4]     # start where the scratch is hidden
STILL = 3                                   # without motion: the light that shows it best
HOLD, FADE = 1.5, .35                       # seconds
GROUND, GLOW = "#050506", "#ffffff"         # a photograph is dark in both themes


def embed(path, crop=None, quality=70):
    data, photo = io.BytesIO(), Image.open(path).convert("RGB")
    (photo.crop(crop) if crop else photo).save(data, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(data.getvalue()).decode()


def layout(wide):
    """Size of the picture, the crop, where it sits, and how a point on the photograph maps to the picture."""
    W, H, x, y, h, scale, left, top = (846, 344, 78, 0, 344, 1, 0, 78) if wide else (308, 436, 0, 126, 226, .58, 90, 78)
    crop = (left, top, left + round((W - x) / scale), top + round(h / scale))
    place = f'x="{x}" y="{y}" width="{W - x}" height="{h}" preserveAspectRatio="none"'
    return W, H, crop, place, lambda px, py: (x + (px - left) * scale, y + (py - top) * scale)


def shade(wide):
    """The photograph comes out of the dark, from the left or, on a phone, from above and below."""
    ease = [(0, 1), (.15, .93), (.35, .7), (.55, .38), (.75, .12), (.9, .02), (1, 0)]
    stops = lambda a, b: "".join(f'<stop offset="{a + (b - a) * t:.3f}" stop-color="{GROUND}" stop-opacity="{o}"/>' for t, o in (ease if b > a else ease[::-1]))
    if wide:
        return f'<defs><linearGradient id="a">{stops(0, 1)}</linearGradient></defs><rect x="77" width="260" height="344" fill="url(#a)"/>'
    return (f'<defs><linearGradient id="a" x2="0" y2="1">{stops(0, .18)}{stops(1, .84)}</linearGradient></defs>'
            f'<rect y="125" width="308" height="228" fill="url(#a)"/>')


def poster(words, wide, folder, pen):
    W, H, crop, place, _ = layout(wide)
    n, total = len(ORDER), len(ORDER) * HOLD
    at = lambda t: f"{100 * t / total:.2f}%"
    photos, dim, lit, css = [], [], [], ""
    for i, light in enumerate(ORDER):
        # Each light fades in over the one before it; the first lies under all of them.
        photos.append(f'<image id="p{i}"{" opacity=" + chr(34) + "0" + chr(34) if light != STILL else ""} {place} href="{embed(folder / f"{light}.webp", crop)}"/>')
        a, b = i * HOLD, (i + 1) * HOLD
        out = f"{at(b - FADE)}{{opacity:1}}{at(b)}{{opacity:0}}" if i == n - 1 else f"{at(b + FADE)}{{opacity:1}}{at(b + FADE + .01)}{{opacity:0}}"
        css += f"#p{i}{{animation:p{i} {total}s infinite}}@keyframes p{i}{{" + (
            "0%,100%{opacity:1}" if i == 0 else f"0%,{at(a)}{{opacity:0}}{at(a + FADE)}{{opacity:1}}{out}100%{{opacity:0}}") + "}"
        x, y = (W - 30 - (10 - light) * 25, 39) if wide else (68 + (light - 1) * 24.6, 370)
        dim.append(pen.draw(str(light), x, y, 14, "#b6bcc4", 500, "middle"))
        lit.append(f'<g id="n{light}"{" opacity=" + chr(34) + "0" + chr(34) if light != STILL else ""}><circle cx="{x}" cy="{y - 5}" r="11" fill="{GLOW}"/>'
                   + pen.draw(str(light), x, y, 14, GROUND, 700, "middle") + "</g>")
        css += f"#n{light}{{animation:n {total}s {a - total if a else 0:.1f}s steps(1) infinite}}"
    css += f"@keyframes n{{0%{{opacity:1}}{100 / n:.0f}%,100%{{opacity:0}}}}"
    o = photos + [shade(wide)] + dim + lit
    left = 26 if wide else 16
    o.append(pen.draw(words["light"], W - 30 - 9 * 25 - 18 if wide else left, 39 if wide else 370, 14, "#b6bcc4", 500, "end" if wide else "start"))
    o.append(pen.draw(words["name"], left, 39 if wide else 34, 18, GLOW, 600))
    drawn, y = text(pen, words["why"], left, 66 if wide else 60, 210 if wide else W - 32, 15.5, GLOW, 400)
    o.append(drawn)
    o.append(text(pen, words["ask"], left, y + 6 if wide else y, 210 if wide else W - 32, 15.5, GLOW, 400)[0])
    o.append(button(pen, words["play"], left, H - 62 if wide else H - 54, edge=GLOW, ink=GLOW, face=GROUND))
    return page(W, H, words["name"], "".join(o), f"{words['why']} {words['ask']}", css, GROUND)


def answer(words, wide, folder, box, pen):
    W, H, crop, place, spot = layout(wide)
    (x0, y0), (x1, y1) = spot(box[0] - 14, box[1] - 12), spot(box[2] + 14, box[3] + 12)
    left = 26 if wide else 16
    o = [f'<image {place} href="{embed(folder / f"{STILL}.webp", crop, 88)}"/>', shade(wide),
         f'<rect x="{x0:.0f}" y="{y0:.0f}" width="{x1 - x0:.0f}" height="{y1 - y0:.0f}" rx="10" fill="none" stroke="{GLOW}" stroke-width="2.5"/>',
         pen.draw(words["here"], left, 39 if wide else 116, 15.5, GLOW, 600),
         text(pen, words["shows"], left, 66 if wide else 372, 210 if wide else W - 32, 15 if wide else 14, GLOW, 400)[0]]
    return page(W, H, words["here"], "".join(o), words["shows"], ground=GROUND) if wide else \
        page(W, 330, words["here"], f'<g transform="translate(0 -92)">{"".join(o)}</g>', words["shows"], ground=GROUND)


def model(words, wide, media, pen):
    """A real photograph, the predicted one, and every part that was tested as a dot."""
    W, size = (846, 112) if wide else (308, 112)
    drawn, y = text(pen, words["text"], 0, 42, 236 if wide else W, 15)
    o = [pen.draw(words["name"], 0, 16, 16, "ink", 600), drawn]
    px, py = (276, 4) if wide else (0, y - 6)
    for i, (file, rows) in enumerate((("0", words["real"]), ("new", words["guess"]))):
        x = px + i * (size + 12)
        o.append(f'<image x="{x}" y="{py}" width="{size}" height="{size}" href="{embed(media / f"line-8-{file}.webp", quality=90)}"/>')
        o += [pen.draw(row, x, py + size + 18 + 17 * k, 13, "soft", 450) for k, row in enumerate(rows)]
    left, top = (px + 2 * size + 46, 15) if wide else (0, py + size + 66)
    drawn, y = text(pen, words["test"], left, top, W - left, 13.5, "soft", 450)
    o.append(drawn)
    for label, found, total in words["counts"]:
        o.append(pen.draw(label, left, y + 3, 13.5, "ink", 600))
        o += [f'<circle cx="{left + 5 + 13.4 * i:.1f}" cy="{y + 15}" r="4.3" fill="var(--{"ink" if i < found else "paper"})" stroke="var(--ink)" stroke-width="1.4"/>' for i in range(total)]
        y += 38
    y = 92 if wide else y - 4
    o.append(button(pen, words["action"], 0, y))
    return page(W, 156 if wide else y + 42, words["name"], "".join(o), words["text"])


if __name__ == "__main__":
    site = Path(sys.argv[1]) / "public/lab/second-light"
    box = next(p["box"] for p in json.loads((site / "parts/parts.json").read_text())["parts"] if p["id"] == "06")
    pen = Type()
    for lang in LIGHT:
        for wide in (True, False):
            shape = "wide" if wide else "narrow"
            save(f"light-{lang}-{shape}.svg", poster(LIGHT[lang], wide, site / "parts/06", pen))
            save(f"scratch-{lang}-{shape}.svg", answer(LIGHT[lang], wide, site / "parts/06", box, pen))
            save(f"model-{lang}-{shape}.svg", model(MODEL[lang], wide, site / "media/v3", pen))
