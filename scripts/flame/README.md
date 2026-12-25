# 第一燃烧室的计算

页面上的流场图和“从贫到富”的曲线都由这里算出，没有手工修改。

    pip install cantera numpy scipy pillow matplotlib
    python mixture.py 0 .40 .50 1.0           火焰温度、NOx 和 CO
    python case.py weak swirl=0.35            写出一个 OpenFOAM 算例（1912 版）
    (cd weak; blockMesh; setFields; XiFoam)   每个算例约 20 到 60 分钟
                                              页面的三档：swirl=0.35、1.4、1.8（算到 40、90、90 毫秒）
    python field.py ../../docs/flame.webp WEAK STRONG OVER

| 文件 | 内容 |
| --- | --- |
| `case.py` | 网格、边界、燃气性质（由 Cantera 算出）和求解设置 |
| `look.py` | 看一个算例：温度、流线、轴向和旋转速度 |
| `field.py` | 三个算例合成一张 20 KB 的小图，页面用 `docs/field.js` 读回数值 |
| `compare.py` | 同样的算法用在一台小型实验燃烧器上，和测得的速度比 |
| `pipe.py` | 同样的网格和湍流模型算一段冷水旋流，和公开的测量表比 |
| `mixture.py` | 从贫到富：平衡温度，搅拌反应器加平推流的 NOx |

二维轴对称带旋流，k–ω SST 湍流模型，Weller 的火焰速度封闭。只给时间平均的流场，没有旋进涡核，也没有振荡。

起始状态会影响结果：一开始就充满热气，中间不会出现回流；先算冷流，等回流形成后再点火，才有机会留住它。实验燃烧器也按这个顺序算。

对照结论写在 `docs/design.md`：不点火时回流强度对，点火后偏弱，所以页面只给规律，不给数值。
