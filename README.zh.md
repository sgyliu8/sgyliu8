<a href="https://sgyliu8.github.io/sgyliu8/#lang=zh">
<picture>
  <source media="(max-width: 880px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-zh-narrow-dark.svg">
  <source media="(max-width: 880px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-zh-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-zh-wide-dark.svg">
  <img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-zh-wide-light.svg" width="100%" alt="带两个燃烧室的燃气轮机截面。气体进口 15 °C，压气机后 575 °C，第一燃烧室后 1250 °C，高压涡轮后 1030 °C，第二燃烧室后回到 1250 °C，排气 555 °C。">
</picture>
</a>

# 刘杨博士，CEng

**深耕燃气轮机，让 AI 解决工程问题。**

我把燃气轮机物理、测量和机器学习结合起来，做工程师能核对、能使用的工具。

[网站](https://sgyliu8.github.io/zh/) &nbsp;&nbsp; [简历](https://sgyliu8.github.io/zh/cv/) &nbsp;&nbsp; [English](README.md)

这台发动机烧两次燃料，每个涡轮之前各一次。这类发动机是我在克兰菲尔德大学的博士课题。

**[亲手操作这台发动机](https://sgyliu8.github.io/sgyliu8/#lang=zh)**：跟着燃气走，改变压比和温度，熄灭一个燃烧室。

<details>
<summary><b>关掉第二个燃烧室</b></summary>
<br>
<picture>
  <source media="(max-width: 880px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-zh-narrow-dark.svg">
  <source media="(max-width: 880px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-zh-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-zh-wide-dark.svg">
  <img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-zh-wide-light.svg" width="100%" alt="同一台燃气轮机，第二燃烧室熄火。两个涡轮之间保持 1030 °C，排气 435 °C。虚线是点火时的温度。">
</picture>

| | 两个燃烧室 | 只用第一个 |
| --- | ---: | ---: |
| 每千克空气做功 | 487 kJ | 372 kJ |
| 效率 | 47% | 48% |
| 排气温度 | 555 °C | 435 °C |

第二个燃烧室让做功增加 31%，效率几乎不变。排气更热，也有利于后面的蒸汽循环。

这是设计点的教科书式对比，不是真实机型，也不是部分负荷预测。假设写在 [cycle.py](scripts/cycle.py) 里。

</details>

## 找划痕

这个金属支架有损伤。换几盏灯，把它找出来。

<details name="light" open>
<summary><b>5 号灯</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-5.webp" width="100%" alt="昏暗光线下的弯折金属支架，左侧面很暗，看起来完好。">
</details>

<details name="light">
<summary><b>8 号灯</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-8.webp" width="100%" alt="同一个支架，边缘发亮，左侧面仍然偏暗，槽口附近隐约有一条线。">
</details>

<details name="light">
<summary><b>3 号灯</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-3.webp" width="100%" alt="同一个支架在更亮的光线下，左侧面露出一条细长的弯曲划痕。">
</details>

<details name="light">
<summary><b>告诉我在哪</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-outlined.webp" width="100%" alt="3 号灯下的照片，左侧面槽口上方附近的划痕已框出。">
</details>

太简单？去玩完整版游戏 [Second Light](https://sgyliu8.github.io/lab/second-light/)。

<sub>照片来自 <a href="https://arxiv.org/abs/2505.10996">M²AD</a>，Apache 2.0 许可，经过裁剪和标注。</sub>

## 项目

**[HyperLab](https://github.com/sgyliu8/Hyper)** 是处理图像和光谱数据的桌面工作台：框选区域、相互比较，导出能追溯到原始数据的图。<br>
已验证：合成数据上的分析流程。尚未验证：相机标定和材料判读。

<details>
<summary><b>看看 HyperLab</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/Hyper/HEAD/docs/assets/workbench-overview.png" width="100%" alt="HyperLab 窗口：合成涂层样板上的三个区域、主成分图和光谱曲线。">
</details>

**[SO101 学习实验室](https://github.com/sgyliu8/LeRobot)** 通过示范来教一台小型机械臂，基于 LeLab 和 LeRobot。<br>
已验证：双相机录制、数据回读和恢复训练。尚未验证：自主抓取和分拣。

## 论文与专利

- [Off-design performance control and simulation for gas turbine engines with sequential combustors](https://doi.org/10.1177/09576509251327695)，Journal of Power and Energy，2025
- [Performance simulation and off-design performance control of reheat gas turbine engines](https://doi.org/10.1115/GT2024-124937)，ASME Turbo Expo，2024
- [An integrated principal component analysis, artificial neural network and gas path analysis approach for multi-component fault diagnostics of gas turbine engines](https://doi.org/10.1115/GT2020-15740)，ASME Turbo Expo，2020
- [Sensor system for a rotating gear wheel](https://patents.google.com/patent/WO2025108683A1/en)，已公布的 PCT 申请，2025
- [Vibration damping component for a drone and drone with the same](https://patents.google.com/patent/CN205872433U/en)，已授权的中国实用新型，2017

## 最近更新

<!-- activity:start -->
- [网站](https://sgyliu8.github.io/zh/)：2026 年 12 月 7 日
- SO101 实验室：[Pin bootstrap fixtures to upstream Git object format](https://github.com/sgyliu8/LeRobot/commit/f3c4416d497cf8798628d061cf7ffac865835313)，2026 年 10 月 13 日
- HyperLab：[Refresh workbench overview and repair offline packaging checks](https://github.com/sgyliu8/Hyper/commit/ebb1a50fd1d69b2460e9696c350bd666febf53eb)，2026 年 9 月 12 日
<!-- activity:end -->
