# 发动机和机械臂的模型

主页上的发动机和 3D 页面里的发动机是同一个模型，由这里的脚本在 Blender 里建成，没有手工修改的文件。
外形来自 `scripts/shape.py` 的两条轮廓线，气流温度来自 `scripts/cycle.py`。这是教科书式的发动机，不照搬任何真实机型。

    pip install bpy numpy pillow          Blender 的 Python 模块，测试过 5.3
    sh build.sh                           3D 页面用的十个 .glb 文件和 docs/three.js
    python assemble.py hero /tmp/look.png 快速看一眼
    python check.py                       自查：转动件不碰静止件、面朝外、面数不超

| 文件 | 内容 |
| --- | --- |
| `kit.py` | 公用工具：材质、旋转体、叶片、螺栓、灯光、导出 |
| `compressor.py` | 进气导叶、三排可转静叶和它们的联动机构、12 级压气机 |
| `bearings.py` | 前后支撑轴承、推力轴承、密封、进出油管 |
| `burners.py` | 两圈燃烧室、火焰、燃料管 |
| `turbine.py` | 5 级涡轮、转轴、排气锥 |
| `air.py` | 冷却空气管；空气、燃料和燃烧室气流的路线 |
| `housing.py` | 上下两半外壳、法兰、螺栓、支座 |
| `oil.py` | 滑油系统：油箱、油泵、冷却器、过滤器、阀门和管路 |
| `exhibits.py` | 四个单独的叶片，其中两个能打开看内部 |
| `exhibit_journal.py`、`exhibit_thrust.py` | 能打开的支撑轴承和推力轴承 |
| `exhibit_tip.py`、`exhibit_rows.py` | 叶顶和外环；压气机叶片和涡轮叶片各一排 |
| `exhibit_burner.py` | 第一燃烧室的一个燃烧器：两片半锥、燃气孔、冷却壁、阻尼器 |
| `exhibit_liner.py` | 同一个燃烧器的另一种壁：每排 50 个冷却孔，共 32 排，可在外面再加一层板；孔径放大三倍 |
| `exhibit_flutter.py` | 第一级压气机轮：26 片叶片、燕尾叶根、锁片、轮盘、平衡块 |
| `assemble.py` | 组装、出图、导出 |
| `spin.py`、`weave.py` | 主页的转动画面 |
| `arm.py` | SO101 机械臂的渲染图，零件来自 SO-ARM100（Apache 2.0），这里不存 |

主页的四张图，中间的几十张大图放在仓库外面：

    python spin.py /tmp/wide 1692 700 24 24
    python spin.py /tmp/phone 900 560 32 24 phone
    python weave.py /tmp/wide ../../assets/engine.webp ../../assets/engine-still.webp
    python weave.py /tmp/phone ../../assets/engine-small.webp ../../assets/engine-small-still.webp

转子每圈叶片各走整数个叶距，所以最后一帧接得上第一帧。整机只存一次，之后每帧只存转子，外壳不会闪，文件也小。

机械臂的图（先取得 SO-ARM100 仓库）：

    SO101=路径/SO-ARM100/Simulation/SO101 python arm.py arm.webp

之后运行 `scripts/cards.py`，把它放进主页的卡片。

`docs/engine.webp` 和 `docs/engine-small.webp` 是 3D 页面加载前显示的图，截自页面本身。
