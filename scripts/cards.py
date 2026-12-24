"""Draw the project rows. Writes assets/card-{project}-{en,zh}-{wide,narrow}-{light,dark}.svg.

One row, one link: picture, name, one sentence, what works, and the action.
Blue is used only for what can be clicked, amber only to draw the eye in a picture.
Needs: pip install fonttools brotli
"""

from engine import ROOT, THEMES, Type

CARDS = {
    "light": {
        "en": ("Second Light", "Some flaws only show under the right light. Find them.",
               [("", "Real photographs of metal parts under ten lights")], "Play the game"),
        "zh": ("Second Light", "有些缺陷只在合适的光线下才会出现。移动光线，把它们找出来。",
               [("", "真实金属零件照片，每个零件十种光线")], "开始游戏"),
    },
    "hyperlab": {
        "en": ("HyperLab", "Compare regions in images and spectral data, and export figures that link to their source.",
               [("done", "analysis on synthetic data"), ("open", "camera calibration, material interpretation")], "View the code"),
        "zh": ("HyperLab", "比较图像和光谱数据中的不同区域，导出能追溯到原始数据的图。",
               [("done", "合成数据上的分析流程"), ("open", "相机标定、材料判读")], "查看代码"),
    },
    "so101": {
        "en": ("SO101 learning lab", "Teach a small robot arm by showing it what to do. Built on LeLab and LeRobot.",
               [("done", "two-camera recording, resuming training"), ("open", "picking and sorting on its own")], "View the code"),
        "zh": ("SO101 学习实验室", "通过示范教一台小型机械臂，基于 LeLab 和 LeRobot。",
               [("done", "双相机录制、恢复训练"), ("open", "自主抓取和分拣")], "查看代码"),
    },
}
STATE = {"en": {"done": "Tested: ", "open": "Not yet: ", "": ""}, "zh": {"done": "已验证：", "open": "未验证：", "": ""}}


def picture(project, c):
    """Line drawing on a 200 by 136 field."""
    ink, soft, amber = c["ink"], c["soft"], c["amber"]
    o = [f'<rect width="200" height="136" rx="8" fill="{c["drum"]}"/>',
         f'<g fill="none" stroke="{ink}" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round">']
    if project == "light":
        o.append(f'<path d="M34 24 176 66 128 128 70 128Z" fill="{amber}" stroke="none" opacity=".2"/>'
                 f'<path d="M50 116 98 38Q106 28 114 38L160 116Z"/><path d="M50 116 34 104 84 26Q92 16 104 28"/>'
                 f'<path d="M160 116 174 98 164 88"/><path d="M96 66 76 98" stroke="{soft}"/>'
                 f'<path d="M66 60Q74 70 70 90" stroke="{amber}" stroke-width="3.5"/>'
                 f'<circle cx="30" cy="22" r="8" fill="{amber}" stroke="none"/>')
    elif project == "hyperlab":
        for i, colour in enumerate((amber, soft, ink)):
            x = 20 + i * 28
            o.append(f'<rect x="{x}" y="24" width="20" height="88" rx="2" stroke="{soft}" stroke-width="1.5"/>'
                     f'<rect x="{x + 4}" y="{40 + i * 12}" width="12" height="26" stroke="{colour}"/>')
        o.append(f'<path d="M116 24V112H184" stroke="{soft}" stroke-width="1.5"/>'
                 f'<path d="M122 98C136 92 138 40 150 40S166 86 182 90" stroke="{amber}"/>'
                 f'<path d="M122 104C140 100 146 58 158 58S172 92 182 98" stroke="{soft}"/>'
                 f'<path d="M122 92C132 88 134 70 144 70S162 100 182 104"/>')
    else:
        for flip, colour in ((False, soft), (True, ink)):
            t = ' transform="translate(200 0) scale(-1 1)"' if flip else ""
            o.append(f'<g stroke="{colour}"{t}><path d="M22 114H58"/><path d="M40 114V84L62 48 88 62" stroke-width="5"/>'
                     f'<path d="M88 62 92 74M88 62 100 68"/>'
                     + "".join(f'<circle cx="{x}" cy="{y}" r="5" fill="{c["drum"]}"/>' for x, y in ((40, 84), (62, 48), (88, 62))) + "</g>")
        o.append(f'<rect x="112" y="100" width="14" height="14" stroke="{amber}"/><path d="M76 114H150" stroke="{soft}" stroke-width="1.5"/>')
    return "".join(o) + "</g>"


def svg(project, lang, shape, theme, type_):
    c, wide = THEMES[theme], shape == "wide"
    name, text, facts, action = CARDS[project][lang]
    W = 680 if wide else 340
    scale = 1 if wide else .5
    left = 224 if wide else 0
    # The first row sits under a heading that already has a rule.
    o = [] if project == "light" else [f'<path d="M0 .5H{W}" stroke="{c["line"]}"/>']
    o += [f'<g transform="translate(0 16) scale({scale})">{picture(project, c)}</g>']
    if wide:
        o.append(type_.draw(name, left, 38, 21, c["ink"], 650))
        y, size = 74, 15.5
        room = W - left
    else:
        o.append(type_.draw(name, 116, 56, 19, c["ink"], 650))
        y, size = 112, 15.5
        room = W
    for row in type_.wrap(text, size, room):
        o.append(type_.draw(row, left, y, size, c["ink"], 400))
        y += 22
    y += 4
    button = type_.width(action, 14.5, 600) + 28
    for kind, fact in facts:
        x = left
        if kind:
            fill = c["ink"] if kind == "done" else "none"
            o.append(f'<circle cx="{left + 5}" cy="{y - 4.5}" r="4" fill="{fill}" stroke="{c["ink"] if kind == "done" else c["soft"]}" stroke-width="1.5"/>')
            x += 17
        for row in type_.wrap(STATE[lang][kind] + fact, 14, W - x):
            o.append(type_.draw(row, x, y, 14, c["soft"], 450))
            y += 20
    top = 14 if wide else y - 4
    bx = W - button - 1 if wide else 1
    o.append(f'<rect x="{bx:.1f}" y="{top}" width="{button:.1f}" height="36" rx="6" fill="{c["paper"]}" stroke="{c["link"]}" stroke-width="1.5"/>')
    o.append(type_.draw(action, bx + 14, top + 23, 14.5, c["link"], 600))
    H = 168 if wide else top + 52
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" width="{1200 if wide else 700}" height="{H * (1200 if wide else 700) / W:.0f}" role="img" aria-labelledby="t">'
            f'<title id="t">{name}</title><rect width="{W}" height="{H}" fill="{c["paper"]}"/>{"".join(o)}</svg>\n')


if __name__ == "__main__":
    pen = Type()
    for project in CARDS:
        for lang in ("en", "zh"):
            for shape in ("wide", "narrow"):
                for theme in THEMES:
                    (ROOT / "assets" / f"card-{project}-{lang}-{shape}-{theme}.svg").write_text(
                        svg(project, lang, shape, theme, pen), encoding="utf-8")
