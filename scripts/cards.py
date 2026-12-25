"""Draw what stands under the engine: its six parts, the three buttons and the four project cards.

Usage: python3 scripts/cards.py PATH/TO/sgyliu8.github.io PATH/TO/Hyper     Needs: pip install fonttools brotli pillow
A card is a picture, a name and one short line; everything else is one click away. Writes assets/*.svg.
Pictures: Second Light uses part 06 of the game (M2AD Holder/damage_1_scratch_2_024/A270) under its ten lights and the
site's own pair of a real and a predicted photo; HyperLab is a screenshot from its repository; the robot arm is
rendered by scripts/blender/arm.py. See NOTICE.md.
"""
import base64
import io
import sys

from PIL import Image

from cycle import solve
from draw import ROOT, Type, page, save, text

PARTS = {
    "en": dict(inlet="Inlet", compressor="Compressor", burner1="First burner", hp="First turbine", burner2="Second burner", lp="Second turbine"),
    "zh": dict(inlet="进气", compressor="压气机", burner1="第一燃烧室", hp="高压涡轮", burner2="第二燃烧室", lp="低压涡轮"),
}
COLOURS = dict(inlet=("t15", "t15"), compressor=("t15", "t575"), burner1=("t575", "t1250"), hp=("t1250", "t1030"), burner2=("t1030", "t1250"), lp=("t1250", "t575"))
ACTIONS = {"en": dict(open="Open it in 3D", run="Run it for a day", find="Find the fault"), "zh": dict(open="打开 3D 模型", run="开机运行一天", find="找出故障")}
CARDS = {
    "en": dict(light=("Second Light", "Ten lights, one scratch. Can you see it?"),
               model=("Second Light: the AI model", "Predicts a part under another light.", "Real photo", "Predicted"),
               hyperlab=("HyperLab", "Compares regions in images and spectra."),
               so101=("SO101 robot arm", "Show it a task, record it, train on it.")),
    "zh": dict(light=("第二束光", "十种光线，一道划痕，你看得见吗？"),
               model=("第二束光的 AI 模型", "预测零件在另一种光线下的样子。", "真实照片", "模型预测"),
               hyperlab=("HyperLab", "比较图像和光谱里的不同区域。"),
               so101=("SO101 机械臂", "做示范，录下来，再拿去训练。")),
}
GAP = 12                                    # between two cards side by side; it is part of the drawings
ORDER = [5, 6, 7, 8, 9, 10, 1, 2, 3, 4]     # start where the scratch is hidden
STILL = 3                                   # without motion: the light that shows it best
HOLD, FADE = 1.5, .35                       # seconds


def embed(photo, size, quality=80):
    data = io.BytesIO()
    photo.resize(size, Image.LANCZOS).save(data, "WEBP", quality=quality, method=6)
    return "data:image/webp;base64," + base64.b64encode(data.getvalue()).decode()


def part(key, lang, wide, pen):
    """One sixth of the strip under the engine: the colour of the gas on its way through, and how hot it leaves."""
    c = solve().celsius()
    hot = dict(inlet=c["inlet"], compressor=c["compressor"], burner1=c["burner1"], hp=c["hp_turbine"], burner2=c["burner2"], lp=c["lp_turbine"])[key]
    w, (a, b), name = 141 if wide else 102.66, COLOURS[key], PARTS[lang][key]
    body = (f'<defs><linearGradient id="g"><stop stop-color="var(--{a})"/><stop offset="1" stop-color="var(--{b})"/></linearGradient></defs>'
            f'<rect y="6" width="{w}" height="4" fill="url(#g)"/>' + pen.draw(name, 0, 32, 14 if wide else 13, "link", 600) + pen.draw(f"{hot:.0f} °C", 0, 51, 14, "ink", 450))
    return page(w, 72 if wide else 62, f"{name}, {hot:.0f} °C", body)


def action(name, wide, solid, last, pen):
    """One of three equal buttons. The gap is inside the drawing: beside it on a wide screen, below it on a phone."""
    w, h = (274, 46) if wide else (308, 46)
    face, ink, edge = ("var(--button)", "#ffffff", "") if solid else ("var(--paper)", "link", ' stroke="var(--link)" stroke-width="1.5"')
    body = f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6" fill="{face}"{edge}/>' + pen.draw(name, w / 2, 28.5, 15.5, ink, 600, "middle")
    return page(w if last or not wide else w + GAP, h if last or wide else h + 8, name, body)


# The four pictures: each gives (drawing, css) for a frame of w by h ---------------------------------------------

def light(words, w, h, folder, pen):
    """The same part under ten lights, one after the other."""
    n, total, crop = len(ORDER), len(ORDER) * HOLD, (100, 160, 740, 160 + round(640 * h / w))
    at = lambda t: f"{100 * t / total:.2f}%"
    photos, dots, css = [], [], ""
    for i, number in enumerate(ORDER):
        hidden, photo = "" if number == STILL else ' opacity="0"', Image.open(folder / f"parts/06/{number}.webp").convert("RGB").crop(crop)
        photos.append(f'<image id="p{i}"{hidden} width="{w}" height="{h}" href="{embed(photo, (round(w * 1.5), round(h * 1.5)), 62)}"/>')
        a, b = i * HOLD, (i + 1) * HOLD
        out = f"{at(b - FADE)}{{opacity:1}}{at(b)}{{opacity:0}}" if i == n - 1 else f"{at(b + FADE)}{{opacity:1}}{at(b + FADE + .01)}{{opacity:0}}"
        css += f"#p{i}{{animation:p{i} {total}s infinite}}@keyframes p{i}{{" + (
            "0%,100%{opacity:1}" if i == 0 else f"0%,{at(a)}{{opacity:0}}{at(a + FADE)}{{opacity:1}}{out}100%{{opacity:0}}") + "}"
        x, y = w / 2 + (number - 5.5) * 18, h - 16
        dots.append(f'<circle cx="{x}" cy="{y}" r="3.2" fill="#fff" opacity=".4"/><circle id="n{number}"{hidden} cx="{x}" cy="{y}" r="5" fill="#fff"/>')
        css += f"#n{number}{{animation:n {total}s {a - total if a else 0:.1f}s steps(1) infinite}}"
    return "".join(photos + dots), css + f"@keyframes n{{0%{{opacity:1}}{100 / n:.0f}%,100%{{opacity:0}}}}"


def model(words, w, h, folder, pen):
    """Left a photograph, right what the model made from one other photograph."""
    half, o = (w - 3) / 2, []
    for i, file in enumerate(("0", "new")):
        photo = Image.open(folder / f"media/v3/line-9-{file}.webp").convert("RGB")
        tall = min(140, 140 * h / half)
        photo = photo.crop((round(70 - tall * half / h / 2), 0, round(70 + tall * half / h / 2), round(tall)))
        x, label = i * (half + 3), words[2 + i]
        o.append(f'<image x="{x}" width="{half}" height="{h}" preserveAspectRatio="none" href="{embed(photo, (photo.width * 3, photo.height * 3), 88)}"/>'
                 f'<rect x="{x + 10}" y="{h - 36}" width="{pen.width(label, 13.5, 600) + 18:.1f}" height="26" rx="4" fill="#0d1117" opacity=".82"/>'
                 + pen.draw(label, x + 19, h - 18, 13.5, "#ffffff", 600))
    return f'<rect width="{w}" height="{h}" fill="#0d1117"/>' + "".join(o), ""


def hyperlab(words, w, h, shot, pen):
    """The middle of the real window: three regions, a map and their spectra."""
    photo = Image.open(shot).convert("RGB")
    photo = photo.crop((19, 930 - round(1317 * h / w), 1336, 930))
    return f'<image width="{w}" height="{h}" href="{embed(photo, (w * 2, h * 2), 84)}"/>', ""


def so101(words, w, h, arm, pen):
    photo = Image.open(arm).convert("RGBA")
    return f'<rect width="{w}" height="{h}" fill="var(--drum)"/><image width="{w}" height="{h}" href="{embed(photo, (w * 2, h * 2), 86)}"/>', ""


def card(picture, words, source, wide, right, pen):
    w, h = (411, 231) if wide else (308, 173)
    drawn, css = picture(words, w, h, source, pen)
    line, y = text(pen, words[1], 0, h + 49, w, 14.5, "soft", 450)
    if y > h + 70: raise ValueError(f"Too long for one line: {words[1]}")
    body = (f'<clipPath id="c"><rect width="{w}" height="{h}" rx="8"/></clipPath><g clip-path="url(#c)">{drawn}</g>'
            f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="7.5" fill="none" stroke="var(--line)"/>'
            + pen.draw(words[0], 0, h + 27, 17, "link", 600) + line)
    return page(w + GAP if wide else w, h + 78, words[0], f'<g transform="translate({GAP if wide and right else 0} 0)">{body}</g>', words[1], css)


if __name__ == "__main__":
    site, hyper = (type(ROOT)(p) for p in sys.argv[1:3])
    pen, second = Type(), site / "public/lab/second-light"
    pictures = [("light", light, second), ("model", model, second), ("hyperlab", hyperlab, hyper / "docs/assets/workbench-overview.png"),
                ("so101", so101, ROOT / "scripts/blender/arm.webp")]
    for lang in CARDS:
        for wide in (True, False):
            shape = "wide" if wide else "narrow"
            for key in PARTS[lang]:
                save(f"part-{key}-{lang}-{shape}.svg", part(key, lang, wide, pen))
            for key, name in ACTIONS[lang].items():
                save(f"do-{key}-{lang}-{shape}.svg", action(name, wide, key == "open", key == "find", pen))
            for i, (key, picture, source) in enumerate(pictures):
                save(f"{key}-{lang}-{shape}.svg", card(picture, CARDS[lang][key], source, wide, i % 2, pen))
