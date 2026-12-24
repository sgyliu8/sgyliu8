"""Draw the three engine buttons, the fold labels and the two tools, HyperLab and the SO101 lab.

Writes assets/{do,fold,hyperlab,so101}-*.svg. Blue is used only for what can be clicked.
The HyperLab figure is computed, not drawn: it rebuilds the synthetic scene of
github.com/sgyliu8/Hyper/blob/main/examples/generate_coating_demo.py with the same seed.
Needs: pip install fonttools brotli numpy pillow
"""
import base64
import io

import numpy as np
from PIL import Image

from draw import Type, button, fact, line, page, save, text

LEAD = 12                           # room above the two tools, which follow the last project closely
GAP = 12                            # between two pictures that stand side by side; it is part of the drawings
ACTIONS = {
    "en": [("how", "How it works", "Follow the gas through the engine"),
           ("run", "Run it", "Three levers, one day in 90 seconds"),
           ("find", "Find the fault", "Seven gauges, you vs an algorithm")],
    "zh": [("how", "看原理", "跟着气流走一遍"), ("run", "开机", "三根拉杆，90 秒过完一天"), ("find", "找故障", "七块仪表，你和算法比一比")],
}
FOLDS = {"en": [("rotor", "Turn the rotor in 3D"), ("scratch", "Where is the scratch?")],
         "zh": [("rotor", "转一转 3D 转子"), ("scratch", "划痕在哪？")]}
HYPERLAB = {
    "en": dict(name="HyperLab", text="A Windows workbench for images and spectra: compare regions, export figures that link to their source.",
               at="Almost alike at 760 nm", mark="Synthetic example",
               done="analysis on synthetic data", open="camera calibration, material interpretation", action="See the workbench"),
    "zh": dict(name="HyperLab", text="Windows 工作台：比较图像和光谱数据中的不同区域，|导出可追溯来源的图。",
               at="760 nm 处几乎一样", mark="合成示例",
               done="合成数据上的分析", open="相机标定、材料解释", action="看看工作台"),
}
SO101 = {
    "en": dict(name="SO101 learning lab", text="Show a small robot arm a task, record it, and train on the recordings. Built on LeLab and LeRobot.",
               steps=[("Seven recordings, two cameras", "Tested: read back in full"), ("Training resumed after a stop", "Tested: step 1000 to 1002"),
                      ("One recording replayed", "Tested: on a simulated arm"), ("Picking and sorting on its own", "Not yet")],
               action="See what was verified"),
    "zh": dict(name="SO101 学习实验台", text="给小型机械臂做示范，用录下的数据训练它。|基于 LeLab 和 LeRobot。",
               steps=[("七段录制数据，双相机", "已验证：完整读回"), ("训练断点恢复", "已验证：第 1000 步到第 1002 步"),
                      ("回放一段录制的动作", "已验证：在模拟机械臂上"), ("自主抓取和分拣", "尚未做到")],
               action="看看验证了什么"),
}


def action(name, words, wide, solid, last, pen):
    """One of three equal buttons. The gap is inside the drawing: beside it on a wide screen, below it on a phone."""
    w, h = (274, 62) if wide else (308, 62)
    face, ink, soft = ("var(--button)", "#ffffff", "#ffffff") if solid else ("var(--paper)", "link", "soft")
    edge = "" if solid else ' stroke="var(--link)" stroke-width="1.5"'
    body = (f'<rect x="1" y="1" width="{w - 2}" height="{h - 2}" rx="6" fill="{face}"{edge}/>'
            + pen.draw(name, 15, 26, 16, ink, 600) + pen.draw(words, 15, 47, 14, soft, 400))
    return page(w if last or not wide else w + GAP, h if last or wide else h + 8, name, body)


def fold(words, pen):
    """The label of a closed section; its middle lines up with GitHub's triangle."""
    return page(round(pen.width(words, 15, 600)) + 8, 28, words, pen.draw(words, 4, 16.5, 15, "link", 600))


# HyperLab ----------------------------------------------------------------------------------------

def panels():
    """The three panels of the synthetic scene: mean spectra, and what a camera sees at 760 nm."""
    rng, wave = np.random.default_rng(42), np.linspace(450, 900, 61)
    h, w = 192, 288
    y = np.mgrid[:h, :w][0]
    base = 380 + 850 * np.exp(-((wave - 670) / 115) ** 2)
    spectra = [base, .82 * base + 320 * np.exp(-((wave - 790) / 48) ** 2), 1.08 * base - 230 * np.exp(-((wave - 610) / 45) ** 2)]
    at760 = int(np.abs(wave - 760).argmin())
    textures = [1 + .035 * np.sin(y / 8) + rng.normal(0, .018, (h, w)) + .10 * (y / h - .5) for _ in spectra]
    noise = rng.normal(0, 4, (h, w, len(wave)))[:, :, at760] + 80
    seen = [np.round(texture * s[at760] + noise)[22:172, 18 + 90 * i:90 + 90 * i] for i, (texture, s) in enumerate(zip(textures, spectra))]
    return wave, [s + 80 for s in spectra], seen


def grey(values, scale):
    """Embed an array as a small picture, one shared grey scale for all."""
    image = Image.fromarray(np.clip(values * 255 / scale, 0, 255).astype(np.uint8)).quantize(48)
    data = io.BytesIO()
    image.save(data, "PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(data.getvalue()).decode()


def spectra_figure(words, W, y, pen):
    """The panels as seen at one wavelength, and their full curves. A line joins the two at 760 nm."""
    wave, spectra, seen = panels()
    each, tall, px = (44, 126, 3) if W > 350 else (30, 112, 2)
    left, y0 = 3 * each + 34, y + 18 + tall
    X = lambda nm: left + (nm - 450) / 450 * (W - left)
    Y = lambda v: y0 - (v - 300) / 1290 * tall
    o = [pen.draw(words["at"], 0, y + 9, 13, "ink", 600)]
    for i, values in enumerate(seen):
        x = i * (each + 4)
        crop = values[:-(-tall // px), 36:36 + -(-each // px)]      # clear of the stripe drawn on panel B
        o.append(f'<svg x="{x}" y="{y + 18}" width="{each}" height="{tall}"><image width="{crop.shape[1] * px}" height="{crop.shape[0] * px}" '
                 f'style="image-rendering:pixelated" href="{grey(crop, 1500)}"/></svg>')
        o.append(pen.draw("ABC"[i], x + each / 2, y + 36, 14, "#0d1117", 700, "middle"))
    at = X(760)
    o.append(f'<path d="M{pen.width(words["at"], 13, 600) + 8:.1f} {y + 4.5}H{at:.1f}V{y0}" fill="none" stroke="var(--soft)" stroke-width="1.2"/>'
             f'<path d="M{left} {y0}H{W}" stroke="var(--ink)" stroke-width="1.5"/>')
    curves = [("A", 595, -8, -8, 'stroke="var(--soft)" stroke-width="2.2"'),
              ("C", 690, -4, -7, 'stroke="var(--soft)" stroke-width="2.2" stroke-dasharray="6 3.5"'),
              ("B", 812, 11, -5, 'stroke="var(--ink)" stroke-width="3.6"')]       # B is the one that differs
    for name, nm, dx, dy, style in curves:
        spectrum = spectra["ABC".index(name)]
        o.append(f'<path d="{line([(X(w), Y(v)) for w, v in zip(wave, spectrum)])}" fill="none" {style} stroke-linejoin="round"/>')
        o.append(pen.draw(name, X(nm) + dx, Y(np.interp(nm, wave, spectrum)) + dy, 14, "ink", 700, "middle"))
    o += [f'<circle cx="{at:.1f}" cy="{Y(np.interp(760, wave, s)):.1f}" r="3.2" fill="var(--ink)" stroke="var(--paper)" stroke-width="1.2"/>' for s in spectra]
    for nm, anchor in ((450, "start"), (760, "middle"), (900, "end")):
        o.append(pen.draw(f"{nm} nm" if nm == 450 else str(nm), X(nm), y0 + 17, 12.5, "soft", 450, anchor))
    o.append(pen.draw(words["mark"], 0, y0 + 17, 12.5, "soft", 450))
    return "".join(o), y0 + 46


# SO101 -------------------------------------------------------------------------------------------

def arm(x, y, size, planned=False):
    """The small robot arm, standing at x, y. Dashed when it stands for something it cannot do yet."""
    links, claw = "M0-14 14-50 48-44 54.5-34", "M56.5-17.5 51.8-24.8 64.2-33.2 69-26"
    joints = "".join(f'<circle cx="{a}" cy="{b}" r="{2.5 if planned else 4}" fill="var(--paper)" stroke-dasharray="none"/>' for a, b in ((0, -14), (14, -50), (48, -44)))
    foot = "M-13 0-9-11H9L13 0Z"
    body = f'<path d="{links}{foot}{claw}"/>' if planned else (
        f'<path d="{links}" stroke-width="10"/><path d="{links}" stroke="var(--drum)" stroke-width="6.5"/><path d="{foot}" fill="var(--drum)"/><path d="{claw}" stroke-width="2.4"/>')
    cubes = "".join(f"M{a} -11h11v11h-11Z" for a in ((30, 46, 62) if planned else (58,)))
    return (f'<g transform="translate({x} {y}) scale({size})" fill="none" stroke="var(--{"soft" if planned else "ink"})" stroke-width="1.6" stroke-linejoin="round" stroke-linecap="round"'
            f'{" stroke-dasharray=" + chr(34) + "4 3" + chr(34) if planned else ""}>{body}{joints}<path d="{cubes}"/></g>')


def steps_figure(words, W, y, pen):
    """What has been shown to work, in order; the line turns to dashes where that ends."""
    left, step, size, letters = (112, 44, 1, 14.5) if W > 350 else (80, 44, .84, 13.5)
    ys = [y + 8 + step * i for i in range(4)]
    o = [f'<path d="M{left} {ys[0]}V{ys[2]}" stroke="var(--ink)" stroke-width="2.4"/><path d="M{left} {ys[2] + 9}V{ys[3] - 6}" stroke="var(--ink)" stroke-width="1.6" stroke-dasharray="4 4"/>']
    for i, (at, (name, state)) in enumerate(zip(ys, words["steps"])):
        done = i < 3
        o.append(f'<circle cx="{left}" cy="{at}" r="4.6" fill="var(--{"ink" if done else "paper"})" stroke="var(--ink)" stroke-width="1.8"/>')
        o.append(pen.draw(name, left + 15, at + 5, letters, "ink", 600) + pen.draw(state, left + 15, at + 23, 13, "soft", 450))
    o.append(arm(14 * size, ys[0] + 62, size) + arm(14 * size, ys[3] + 18, size, True))
    return "".join(o), ys[3] + 47


def tool(words, wide, right, pen):
    """One of the two tools. Side by side on a wide screen, where the two buttons share a line."""
    W = 405 if wide else 308
    drawn, y = text(pen, words["text"] if wide else words["text"].replace("|", ""), 0, 44, W, 15)
    o = [pen.draw(words["name"], 0, 18, 18, "ink", 600), drawn]
    figure, y = (steps_figure if "steps" in words else spectra_figure)(words, W, max(y, 86) + 6, pen)
    o.append(figure)
    if "done" in words:
        for done in (True, False):
            drawn, y = fact(pen, words["lang"], done, words["done" if done else "open"], 0, y, W)
            o.append(drawn)
        y += 2
    y = 316 if wide else y - 4
    o.append(button(pen, words["action"], 0, y))
    return page(423 if wide else W, y + LEAD + (38 if wide else 46), words["name"], f'<g transform="translate({18 if wide and right else 0} {LEAD})">{"".join(o)}</g>', words["text"])


if __name__ == "__main__":
    pen = Type()
    for lang in ACTIONS:
        for wide in (True, False):
            shape = "wide" if wide else "narrow"
            for key, name, words in ACTIONS[lang]:
                save(f"do-{key}-{lang}-{shape}.svg", action(name, words, wide, key == "run", key == "find", pen))
            save(f"hyperlab-{lang}-{shape}.svg", tool(HYPERLAB[lang] | {"lang": lang}, wide, False, pen))
            save(f"so101-{lang}-{shape}.svg", tool(SO101[lang], wide, True, pen))
        for key, words in FOLDS[lang]:
            save(f"fold-{key}-{lang}.svg", fold(words, pen))
