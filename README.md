<a href="https://sgyliu8.github.io/sgyliu8/#lang=en">
<picture>
  <source media="(max-width: 880px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-en-narrow-dark.svg">
  <source media="(max-width: 880px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-en-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-en-wide-dark.svg">
  <img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-on-en-wide-light.svg" width="100%" alt="Section through a gas turbine with two burners. The gas goes from 15 °C at the inlet to 575 °C after the compressor, 1250 °C after the first burner, 1030 °C after the first turbine, 1250 °C again after the second burner and 555 °C at the exhaust.">
</picture>
</a>

# Dr Yang Liu, CEng

**Gas-turbine expertise. AI for engineering.**

I combine gas-turbine physics, measurement and machine learning to build tools that engineers can check and use.

[Website](https://sgyliu8.github.io/) &nbsp;&nbsp; [CV](https://sgyliu8.github.io/cv/) &nbsp;&nbsp; [中文](README.zh.md)

This engine burns fuel twice, once before each turbine. Engines like it were the subject of my PhD at Cranfield.

**[Run the engine yourself](https://sgyliu8.github.io/sgyliu8/#lang=en)**: follow the gas, change the pressure and temperature, put out a burner.

<details>
<summary><b>Switch off the second burner</b></summary>
<br>
<picture>
  <source media="(max-width: 880px) and (prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-en-narrow-dark.svg">
  <source media="(max-width: 880px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-en-narrow-light.svg">
  <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-en-wide-dark.svg">
  <img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-off-en-wide-light.svg" width="100%" alt="The same gas turbine with the second burner off. The gas stays at 1030 °C between the turbines and leaves at 435 °C. A dashed line shows the temperature with the burner lit.">
</picture>

| | Both burners | First burner only |
| --- | ---: | ---: |
| Work per kg of air | 487 kJ | 372 kJ |
| Efficiency | 47% | 48% |
| Exhaust | 555 °C | 435 °C |

The second burner adds 31% more work for almost the same efficiency. The hotter exhaust can also drive a better steam cycle.

This is a textbook comparison at the design point, not a real engine or a part-load prediction. The assumptions are in [cycle.py](scripts/cycle.py).

</details>

## Find the scratch

This metal holder is damaged. Change the light until you see it.

<details name="light" open>
<summary><b>Light 5</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-5.webp" width="100%" alt="A bent metal holder in dim light. Its left face is dark and looks undamaged.">
</details>

<details name="light">
<summary><b>Light 8</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-8.webp" width="100%" alt="The same holder with bright edges. The left face is still dark, with a faint line near the slot.">
</details>

<details name="light">
<summary><b>Light 3</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-3.webp" width="100%" alt="The same holder in brighter light. A fine curved scratch is visible on its left face.">
</details>

<details name="light">
<summary><b>Show me the scratch</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/part-outlined.webp" width="100%" alt="The photograph under light 3 with the scratch outlined, on the left face near the top of the slot.">
</details>

Found it too fast? [Play Second Light](https://sgyliu8.github.io/lab/second-light/), the full game.

<sub>Photographs from <a href="https://arxiv.org/abs/2505.10996">M²AD</a>, Apache 2.0, cropped and outlined.</sub>

## Projects

**[HyperLab](https://github.com/sgyliu8/Hyper)** is a desktop workbench for imaging and spectral data. Mark regions, compare them, and export figures that keep a link to their source.<br>
Tested: analysis workflows on synthetic data. Not yet: camera calibration and material interpretation.

<details>
<summary><b>See HyperLab</b></summary>
<br>
<img src="https://raw.githubusercontent.com/sgyliu8/Hyper/HEAD/docs/assets/workbench-overview.png" width="100%" alt="The HyperLab window with three marked regions on a synthetic coating panel, a principal-component map and spectral curves.">
</details>

**[SO101 learning lab](https://github.com/sgyliu8/LeRobot)** teaches a small robot arm by demonstration, built on LeLab and LeRobot.<br>
Tested: two-camera recording, data readback and resuming training. Not yet: picking and sorting on its own.

## Papers and patents

- [Off-design performance control and simulation for gas turbine engines with sequential combustors](https://doi.org/10.1177/09576509251327695), Journal of Power and Energy, 2025
- [Performance simulation and off-design performance control of reheat gas turbine engines](https://doi.org/10.1115/GT2024-124937), ASME Turbo Expo, 2024
- [An integrated principal component analysis, artificial neural network and gas path analysis approach for multi-component fault diagnostics of gas turbine engines](https://doi.org/10.1115/GT2020-15740), ASME Turbo Expo, 2020
- [Sensor system for a rotating gear wheel](https://patents.google.com/patent/WO2025108683A1/en), published PCT application, 2025
- [Vibration damping component for a drone and drone with the same](https://patents.google.com/patent/CN205872433U/en), granted Chinese utility model, 2017

## Latest changes

<!-- activity:start -->
- [Website](https://sgyliu8.github.io/): 7 December 2026
- SO101 lab: [Pin bootstrap fixtures to upstream Git object format](https://github.com/sgyliu8/LeRobot/commit/f3c4416d497cf8798628d061cf7ffac865835313), 13 October 2026
- HyperLab: [Refresh workbench overview and repair offline packaging checks](https://github.com/sgyliu8/Hyper/commit/ebb1a50fd1d69b2460e9696c350bd666febf53eb), 12 September 2026
<!-- activity:end -->
