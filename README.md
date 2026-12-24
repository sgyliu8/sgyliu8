# Dr Yang Liu, CEng

### My PhD was on gas turbines that burn fuel twice. Now I build AI tools that engineers can check.

[Website](https://sgyliu8.github.io/) &emsp; [CV](https://sgyliu8.github.io/cv/) &emsp; [Contact](https://sgyliu8.github.io/#contact) &emsp; [中文](README.zh.md)

<a href="https://sgyliu8.github.io/sgyliu8/#lang=en"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/engine-en-wide.svg" width="100%" align="top" alt="Section through a gas turbine that burns fuel twice, coloured by gas temperature. Air enters at 15 °C, leaves the compressor at 575 °C, the first burner at 1250 °C, the HP turbine at 1030 °C, the second burner at 1250 °C and the LP turbine at 555 °C. Ideal textbook cycle, pressure ratio 30, not a real engine."></picture></a>
<a href="https://sgyliu8.github.io/sgyliu8/#lang=en"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-how-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-how-en-wide.svg" width="33.8%" align="top" alt="How it works. Follow the gas through the engine."></picture></a><a href="https://sgyliu8.github.io/sgyliu8/#lang=en&amp;mode=run"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-run-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-run-en-wide.svg" width="33.8%" align="top" alt="Run it. Three levers, one day in 90 seconds."></picture></a><a href="https://sgyliu8.github.io/sgyliu8/#lang=en&amp;mode=find&amp;game=today"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-find-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/do-find-en-wide.svg" width="32.38%" align="top" alt="Find the fault. Seven gauges, you versus an algorithm. The same five engines for everyone today."></picture></a>

<details>
<summary><picture><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/fold-rotor-en.svg" height="28" align="middle" alt="Turn the rotor in 3D"></picture></summary>

<!-- rotor:start -->

```stl
solid rotor
facet normal .67 -.72 -.16
outer loop
vertex -42 4.5 30
vertex -37.8 7.6 33.6
vertex -42 4 31.9
endloop
endfacet
facet normal .67 -.72 -.16
outer loop
vertex -42 4.5 30
vertex -37.8 8.4 30
vertex -37.8 7.6 33.6
endloop
endfacet
facet normal .22 -.95 -.22
outer loop
vertex -37.8 8.4 30
vertex -23.5 10.6 35.1
vertex -37.8 7.6 33.6
endloop
endfacet
facet normal .22 -.95 -.22
outer loop
vertex -37.8 8.4 30
vertex -23.5 11.8 30
vertex -23.5 10.6 35.1
endloop
endfacet
facet normal .07 -.97 -.22
outer loop
vertex -23.5 11.8 30
vertex -7.6 11.6 35.6
vertex -23.5 10.6 35.1
endloop
endfacet
facet normal .07 -.97 -.22
outer loop
vertex -23.5 11.8 30
vertex -7.6 12.9 30
vertex -7.6 11.6 35.6
endloop
endfacet
facet normal -.11 -.97 -.22
outer loop
vertex -7.6 12.9 30
vertex 2.5 10.6 35.1
vertex -7.6 11.6 35.6
endloop
endfacet
facet normal -.11 -.97 -.22
outer loop
vertex -7.6 12.9 30
vertex 2.5 11.8 30
vertex 2.5 10.6 35.1
endloop
endfacet
facet normal -.02 -.97 -.22
outer loop
vertex 2.5 11.8 30
vertex 34.4 10.1 34.9
vertex 2.5 10.6 35.1
endloop
endfacet
facet normal -.02 -.97 -.22
outer loop
vertex 2.5 11.8 30
vertex 34.4 11.2 30
vertex 34.4 10.1 34.9
endloop
endfacet
facet normal -.76 -.63 -.14
outer loop
vertex 34.4 11.2 30
vertex 38.6 5.5 32.7
vertex 34.4 10.1 34.9
endloop
endfacet
facet normal -.76 -.63 -.14
outer loop
vertex 34.4 11.2 30
vertex 38.6 6.2 30
vertex 38.6 5.5 32.7
endloop
endfacet
facet normal -.7 -.7 -.16
outer loop
vertex 38.6 6.2 30
vertex 42 2.5 31.2
vertex 38.6 5.5 32.7
endloop
endfacet
facet normal -.7 -.7 -.16
outer loop
vertex 38.6 6.2 30
vertex 42 2.8 30
vertex 42 2.5 31.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 4.5 30
vertex -42 4 31.9
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 2.5 31.2
vertex 42 2.8 30
endloop
endfacet
facet normal .67 -.58 -.46
outer loop
vertex -42 4 31.9
vertex -37.8 5.2 36.6
vertex -42 2.8 33.5
endloop
endfacet
facet normal .67 -.58 -.46
outer loop
vertex -42 4 31.9
vertex -37.8 7.6 33.6
vertex -37.8 5.2 36.6
endloop
endfacet
facet normal .22 -.76 -.61
outer loop
vertex -37.8 7.6 33.6
vertex -23.5 7.3 39.2
vertex -37.8 5.2 36.6
endloop
endfacet
facet normal .22 -.76 -.61
outer loop
vertex -37.8 7.6 33.6
vertex -23.5 10.6 35.1
vertex -23.5 7.3 39.2
endloop
endfacet
facet normal .07 -.78 -.62
outer loop
vertex -23.5 10.6 35.1
vertex -7.6 8 40.1
vertex -23.5 7.3 39.2
endloop
endfacet
facet normal .07 -.78 -.62
outer loop
vertex -23.5 10.6 35.1
vertex -7.6 11.6 35.6
vertex -7.6 8 40.1
endloop
endfacet
facet normal -.11 -.78 -.62
outer loop
vertex -7.6 11.6 35.6
vertex 2.5 7.3 39.2
vertex -7.6 8 40.1
endloop
endfacet
facet normal -.11 -.78 -.62
outer loop
vertex -7.6 11.6 35.6
vertex 2.5 10.6 35.1
vertex 2.5 7.3 39.2
endloop
endfacet
facet normal -.02 -.78 -.62
outer loop
vertex 2.5 10.6 35.1
vertex 34.4 7 38.8
vertex 2.5 7.3 39.2
endloop
endfacet
facet normal -.02 -.78 -.62
outer loop
vertex 2.5 10.6 35.1
vertex 34.4 10.1 34.9
vertex 34.4 7 38.8
endloop
endfacet
facet normal -.76 -.51 -.41
outer loop
vertex 34.4 10.1 34.9
vertex 38.6 3.8 34.8
vertex 34.4 7 38.8
endloop
endfacet
facet normal -.76 -.51 -.41
outer loop
vertex 34.4 10.1 34.9
vertex 38.6 5.5 32.7
vertex 38.6 3.8 34.8
endloop
endfacet
facet normal -.7 -.56 -.45
outer loop
vertex 38.6 5.5 32.7
vertex 42 1.7 32.2
vertex 38.6 3.8 34.8
endloop
endfacet
facet normal -.7 -.56 -.45
outer loop
vertex 38.6 5.5 32.7
vertex 42 2.5 31.2
vertex 42 1.7 32.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 4 31.9
vertex -42 2.8 33.5
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 1.7 32.2
vertex 42 2.5 31.2
endloop
endfacet
facet normal .67 -.32 -.67
outer loop
vertex -42 2.8 33.5
vertex -37.8 1.9 38.2
vertex -42 1 34.4
endloop
endfacet
facet normal .67 -.32 -.67
outer loop
vertex -42 2.8 33.5
vertex -37.8 5.2 36.6
vertex -37.8 1.9 38.2
endloop
endfacet
facet normal .22 -.42 -.88
outer loop
vertex -37.8 5.2 36.6
vertex -23.5 2.6 41.5
vertex -37.8 1.9 38.2
endloop
endfacet
facet normal .22 -.42 -.88
outer loop
vertex -37.8 5.2 36.6
vertex -23.5 7.3 39.2
vertex -23.5 2.6 41.5
endloop
endfacet
facet normal .07 -.43 -.9
outer loop
vertex -23.5 7.3 39.2
vertex -7.6 2.9 42.6
vertex -23.5 2.6 41.5
endloop
endfacet
facet normal .07 -.43 -.9
outer loop
vertex -23.5 7.3 39.2
vertex -7.6 8 40.1
vertex -7.6 2.9 42.6
endloop
endfacet
facet normal -.11 -.43 -.9
outer loop
vertex -7.6 8 40.1
vertex 2.5 2.6 41.5
vertex -7.6 2.9 42.6
endloop
endfacet
facet normal -.11 -.43 -.9
outer loop
vertex -7.6 8 40.1
vertex 2.5 7.3 39.2
vertex 2.5 2.6 41.5
endloop
endfacet
facet normal -.02 -.43 -.9
outer loop
vertex 2.5 7.3 39.2
vertex 34.4 2.5 40.9
vertex 2.5 2.6 41.5
endloop
endfacet
facet normal -.02 -.43 -.9
outer loop
vertex 2.5 7.3 39.2
vertex 34.4 7 38.8
vertex 34.4 2.5 40.9
endloop
endfacet
facet normal -.76 -.28 -.59
outer loop
vertex 34.4 7 38.8
vertex 38.6 1.4 36
vertex 34.4 2.5 40.9
endloop
endfacet
facet normal -.76 -.28 -.59
outer loop
vertex 34.4 7 38.8
vertex 38.6 3.8 34.8
vertex 38.6 1.4 36
endloop
endfacet
facet normal -.7 -.31 -.65
outer loop
vertex 38.6 3.8 34.8
vertex 42 .6 32.7
vertex 38.6 1.4 36
endloop
endfacet
facet normal -.7 -.31 -.65
outer loop
vertex 38.6 3.8 34.8
vertex 42 1.7 32.2
vertex 42 .6 32.7
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 2.8 33.5
vertex -42 1 34.4
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 .6 32.7
vertex 42 1.7 32.2
endloop
endfacet
facet normal .67 0 -.74
outer loop
vertex -42 1 34.4
vertex -37.8 -1.9 38.2
vertex -42 -1 34.4
endloop
endfacet
facet normal .67 0 -.74
outer loop
vertex -42 1 34.4
vertex -37.8 1.9 38.2
vertex -37.8 -1.9 38.2
endloop
endfacet
facet normal .22 0 -.97
outer loop
vertex -37.8 1.9 38.2
vertex -23.5 -2.6 41.5
vertex -37.8 -1.9 38.2
endloop
endfacet
facet normal .22 0 -.97
outer loop
vertex -37.8 1.9 38.2
vertex -23.5 2.6 41.5
vertex -23.5 -2.6 41.5
endloop
endfacet
facet normal .07 0 -1
outer loop
vertex -23.5 2.6 41.5
vertex -7.6 -2.9 42.6
vertex -23.5 -2.6 41.5
endloop
endfacet
facet normal .07 0 -1
outer loop
vertex -23.5 2.6 41.5
vertex -7.6 2.9 42.6
vertex -7.6 -2.9 42.6
endloop
endfacet
facet normal -.11 0 -.99
outer loop
vertex -7.6 2.9 42.6
vertex 2.5 -2.6 41.5
vertex -7.6 -2.9 42.6
endloop
endfacet
facet normal -.11 0 -.99
outer loop
vertex -7.6 2.9 42.6
vertex 2.5 2.6 41.5
vertex 2.5 -2.6 41.5
endloop
endfacet
facet normal -.02 0 -1
outer loop
vertex 2.5 2.6 41.5
vertex 34.4 -2.5 40.9
vertex 2.5 -2.6 41.5
endloop
endfacet
facet normal -.02 0 -1
outer loop
vertex 2.5 2.6 41.5
vertex 34.4 2.5 40.9
vertex 34.4 -2.5 40.9
endloop
endfacet
facet normal -.76 0 -.65
outer loop
vertex 34.4 2.5 40.9
vertex 38.6 -1.4 36
vertex 34.4 -2.5 40.9
endloop
endfacet
facet normal -.76 0 -.65
outer loop
vertex 34.4 2.5 40.9
vertex 38.6 1.4 36
vertex 38.6 -1.4 36
endloop
endfacet
facet normal -.7 0 -.72
outer loop
vertex 38.6 1.4 36
vertex 42 -.6 32.7
vertex 38.6 -1.4 36
endloop
endfacet
facet normal -.7 0 -.72
outer loop
vertex 38.6 1.4 36
vertex 42 .6 32.7
vertex 42 -.6 32.7
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 1 34.4
vertex -42 -1 34.4
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -.6 32.7
vertex 42 .6 32.7
endloop
endfacet
facet normal .67 .32 -.67
outer loop
vertex -42 -1 34.4
vertex -37.8 -5.2 36.6
vertex -42 -2.8 33.5
endloop
endfacet
facet normal .67 .32 -.67
outer loop
vertex -42 -1 34.4
vertex -37.8 -1.9 38.2
vertex -37.8 -5.2 36.6
endloop
endfacet
facet normal .22 .42 -.88
outer loop
vertex -37.8 -1.9 38.2
vertex -23.5 -7.3 39.2
vertex -37.8 -5.2 36.6
endloop
endfacet
facet normal .22 .42 -.88
outer loop
vertex -37.8 -1.9 38.2
vertex -23.5 -2.6 41.5
vertex -23.5 -7.3 39.2
endloop
endfacet
facet normal .07 .43 -.9
outer loop
vertex -23.5 -2.6 41.5
vertex -7.6 -8 40.1
vertex -23.5 -7.3 39.2
endloop
endfacet
facet normal .07 .43 -.9
outer loop
vertex -23.5 -2.6 41.5
vertex -7.6 -2.9 42.6
vertex -7.6 -8 40.1
endloop
endfacet
facet normal -.11 .43 -.9
outer loop
vertex -7.6 -2.9 42.6
vertex 2.5 -7.3 39.2
vertex -7.6 -8 40.1
endloop
endfacet
facet normal -.11 .43 -.9
outer loop
vertex -7.6 -2.9 42.6
vertex 2.5 -2.6 41.5
vertex 2.5 -7.3 39.2
endloop
endfacet
facet normal -.02 .43 -.9
outer loop
vertex 2.5 -2.6 41.5
vertex 34.4 -7 38.8
vertex 2.5 -7.3 39.2
endloop
endfacet
facet normal -.02 .43 -.9
outer loop
vertex 2.5 -2.6 41.5
vertex 34.4 -2.5 40.9
vertex 34.4 -7 38.8
endloop
endfacet
facet normal -.76 .28 -.59
outer loop
vertex 34.4 -2.5 40.9
vertex 38.6 -3.8 34.8
vertex 34.4 -7 38.8
endloop
endfacet
facet normal -.76 .28 -.59
outer loop
vertex 34.4 -2.5 40.9
vertex 38.6 -1.4 36
vertex 38.6 -3.8 34.8
endloop
endfacet
facet normal -.7 .31 -.65
outer loop
vertex 38.6 -1.4 36
vertex 42 -1.7 32.2
vertex 38.6 -3.8 34.8
endloop
endfacet
facet normal -.7 .31 -.65
outer loop
vertex 38.6 -1.4 36
vertex 42 -.6 32.7
vertex 42 -1.7 32.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -1 34.4
vertex -42 -2.8 33.5
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -1.7 32.2
vertex 42 -.6 32.7
endloop
endfacet
facet normal .67 .58 -.46
outer loop
vertex -42 -2.8 33.5
vertex -37.8 -7.6 33.6
vertex -42 -4 31.9
endloop
endfacet
facet normal .67 .58 -.46
outer loop
vertex -42 -2.8 33.5
vertex -37.8 -5.2 36.6
vertex -37.8 -7.6 33.6
endloop
endfacet
facet normal .22 .76 -.61
outer loop
vertex -37.8 -5.2 36.6
vertex -23.5 -10.6 35.1
vertex -37.8 -7.6 33.6
endloop
endfacet
facet normal .22 .76 -.61
outer loop
vertex -37.8 -5.2 36.6
vertex -23.5 -7.3 39.2
vertex -23.5 -10.6 35.1
endloop
endfacet
facet normal .07 .78 -.62
outer loop
vertex -23.5 -7.3 39.2
vertex -7.6 -11.6 35.6
vertex -23.5 -10.6 35.1
endloop
endfacet
facet normal .07 .78 -.62
outer loop
vertex -23.5 -7.3 39.2
vertex -7.6 -8 40.1
vertex -7.6 -11.6 35.6
endloop
endfacet
facet normal -.11 .78 -.62
outer loop
vertex -7.6 -8 40.1
vertex 2.5 -10.6 35.1
vertex -7.6 -11.6 35.6
endloop
endfacet
facet normal -.11 .78 -.62
outer loop
vertex -7.6 -8 40.1
vertex 2.5 -7.3 39.2
vertex 2.5 -10.6 35.1
endloop
endfacet
facet normal -.02 .78 -.62
outer loop
vertex 2.5 -7.3 39.2
vertex 34.4 -10.1 34.9
vertex 2.5 -10.6 35.1
endloop
endfacet
facet normal -.02 .78 -.62
outer loop
vertex 2.5 -7.3 39.2
vertex 34.4 -7 38.8
vertex 34.4 -10.1 34.9
endloop
endfacet
facet normal -.76 .51 -.41
outer loop
vertex 34.4 -7 38.8
vertex 38.6 -5.5 32.7
vertex 34.4 -10.1 34.9
endloop
endfacet
facet normal -.76 .51 -.41
outer loop
vertex 34.4 -7 38.8
vertex 38.6 -3.8 34.8
vertex 38.6 -5.5 32.7
endloop
endfacet
facet normal -.7 .56 -.45
outer loop
vertex 38.6 -3.8 34.8
vertex 42 -2.5 31.2
vertex 38.6 -5.5 32.7
endloop
endfacet
facet normal -.7 .56 -.45
outer loop
vertex 38.6 -3.8 34.8
vertex 42 -1.7 32.2
vertex 42 -2.5 31.2
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -2.8 33.5
vertex -42 -4 31.9
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -2.5 31.2
vertex 42 -1.7 32.2
endloop
endfacet
facet normal .67 .72 -.16
outer loop
vertex -42 -4 31.9
vertex -37.8 -8.4 30
vertex -42 -4.5 30
endloop
endfacet
facet normal .67 .72 -.16
outer loop
vertex -42 -4 31.9
vertex -37.8 -7.6 33.6
vertex -37.8 -8.4 30
endloop
endfacet
facet normal .22 .95 -.22
outer loop
vertex -37.8 -7.6 33.6
vertex -23.5 -11.8 30
vertex -37.8 -8.4 30
endloop
endfacet
facet normal .22 .95 -.22
outer loop
vertex -37.8 -7.6 33.6
vertex -23.5 -10.6 35.1
vertex -23.5 -11.8 30
endloop
endfacet
facet normal .07 .97 -.22
outer loop
vertex -23.5 -10.6 35.1
vertex -7.6 -12.9 30
vertex -23.5 -11.8 30
endloop
endfacet
facet normal .07 .97 -.22
outer loop
vertex -23.5 -10.6 35.1
vertex -7.6 -11.6 35.6
vertex -7.6 -12.9 30
endloop
endfacet
facet normal -.11 .97 -.22
outer loop
vertex -7.6 -11.6 35.6
vertex 2.5 -11.8 30
vertex -7.6 -12.9 30
endloop
endfacet
facet normal -.11 .97 -.22
outer loop
vertex -7.6 -11.6 35.6
vertex 2.5 -10.6 35.1
vertex 2.5 -11.8 30
endloop
endfacet
facet normal -.02 .97 -.22
outer loop
vertex 2.5 -10.6 35.1
vertex 34.4 -11.2 30
vertex 2.5 -11.8 30
endloop
endfacet
facet normal -.02 .97 -.22
outer loop
vertex 2.5 -10.6 35.1
vertex 34.4 -10.1 34.9
vertex 34.4 -11.2 30
endloop
endfacet
facet normal -.76 .63 -.14
outer loop
vertex 34.4 -10.1 34.9
vertex 38.6 -6.2 30
vertex 34.4 -11.2 30
endloop
endfacet
facet normal -.76 .63 -.14
outer loop
vertex 34.4 -10.1 34.9
vertex 38.6 -5.5 32.7
vertex 38.6 -6.2 30
endloop
endfacet
facet normal -.7 .7 -.16
outer loop
vertex 38.6 -5.5 32.7
vertex 42 -2.8 30
vertex 38.6 -6.2 30
endloop
endfacet
facet normal -.7 .7 -.16
outer loop
vertex 38.6 -5.5 32.7
vertex 42 -2.5 31.2
vertex 42 -2.8 30
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -4 31.9
vertex -42 -4.5 30
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -2.8 30
vertex 42 -2.5 31.2
endloop
endfacet
facet normal .67 .72 .16
outer loop
vertex -42 -4.5 30
vertex -37.8 -7.6 26.4
vertex -42 -4 28.1
endloop
endfacet
facet normal .67 .72 .16
outer loop
vertex -42 -4.5 30
vertex -37.8 -8.4 30
vertex -37.8 -7.6 26.4
endloop
endfacet
facet normal .22 .95 .22
outer loop
vertex -37.8 -8.4 30
vertex -23.5 -10.6 24.9
vertex -37.8 -7.6 26.4
endloop
endfacet
facet normal .22 .95 .22
outer loop
vertex -37.8 -8.4 30
vertex -23.5 -11.8 30
vertex -23.5 -10.6 24.9
endloop
endfacet
facet normal .07 .97 .22
outer loop
vertex -23.5 -11.8 30
vertex -7.6 -11.6 24.4
vertex -23.5 -10.6 24.9
endloop
endfacet
facet normal .07 .97 .22
outer loop
vertex -23.5 -11.8 30
vertex -7.6 -12.9 30
vertex -7.6 -11.6 24.4
endloop
endfacet
facet normal -.11 .97 .22
outer loop
vertex -7.6 -12.9 30
vertex 2.5 -10.6 24.9
vertex -7.6 -11.6 24.4
endloop
endfacet
facet normal -.11 .97 .22
outer loop
vertex -7.6 -12.9 30
vertex 2.5 -11.8 30
vertex 2.5 -10.6 24.9
endloop
endfacet
facet normal -.02 .97 .22
outer loop
vertex 2.5 -11.8 30
vertex 34.4 -10.1 25.1
vertex 2.5 -10.6 24.9
endloop
endfacet
facet normal -.02 .97 .22
outer loop
vertex 2.5 -11.8 30
vertex 34.4 -11.2 30
vertex 34.4 -10.1 25.1
endloop
endfacet
facet normal -.76 .63 .14
outer loop
vertex 34.4 -11.2 30
vertex 38.6 -5.5 27.3
vertex 34.4 -10.1 25.1
endloop
endfacet
facet normal -.76 .63 .14
outer loop
vertex 34.4 -11.2 30
vertex 38.6 -6.2 30
vertex 38.6 -5.5 27.3
endloop
endfacet
facet normal -.7 .7 .16
outer loop
vertex 38.6 -6.2 30
vertex 42 -2.5 28.8
vertex 38.6 -5.5 27.3
endloop
endfacet
facet normal -.7 .7 .16
outer loop
vertex 38.6 -6.2 30
vertex 42 -2.8 30
vertex 42 -2.5 28.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -4.5 30
vertex -42 -4 28.1
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -2.5 28.8
vertex 42 -2.8 30
endloop
endfacet
facet normal .67 .58 .46
outer loop
vertex -42 -4 28.1
vertex -37.8 -5.2 23.4
vertex -42 -2.8 26.5
endloop
endfacet
facet normal .67 .58 .46
outer loop
vertex -42 -4 28.1
vertex -37.8 -7.6 26.4
vertex -37.8 -5.2 23.4
endloop
endfacet
facet normal .22 .76 .61
outer loop
vertex -37.8 -7.6 26.4
vertex -23.5 -7.3 20.8
vertex -37.8 -5.2 23.4
endloop
endfacet
facet normal .22 .76 .61
outer loop
vertex -37.8 -7.6 26.4
vertex -23.5 -10.6 24.9
vertex -23.5 -7.3 20.8
endloop
endfacet
facet normal .07 .78 .62
outer loop
vertex -23.5 -10.6 24.9
vertex -7.6 -8 19.9
vertex -23.5 -7.3 20.8
endloop
endfacet
facet normal .07 .78 .62
outer loop
vertex -23.5 -10.6 24.9
vertex -7.6 -11.6 24.4
vertex -7.6 -8 19.9
endloop
endfacet
facet normal -.11 .78 .62
outer loop
vertex -7.6 -11.6 24.4
vertex 2.5 -7.3 20.8
vertex -7.6 -8 19.9
endloop
endfacet
facet normal -.11 .78 .62
outer loop
vertex -7.6 -11.6 24.4
vertex 2.5 -10.6 24.9
vertex 2.5 -7.3 20.8
endloop
endfacet
facet normal -.02 .78 .62
outer loop
vertex 2.5 -10.6 24.9
vertex 34.4 -7 21.2
vertex 2.5 -7.3 20.8
endloop
endfacet
facet normal -.02 .78 .62
outer loop
vertex 2.5 -10.6 24.9
vertex 34.4 -10.1 25.1
vertex 34.4 -7 21.2
endloop
endfacet
facet normal -.76 .51 .41
outer loop
vertex 34.4 -10.1 25.1
vertex 38.6 -3.8 25.2
vertex 34.4 -7 21.2
endloop
endfacet
facet normal -.76 .51 .41
outer loop
vertex 34.4 -10.1 25.1
vertex 38.6 -5.5 27.3
vertex 38.6 -3.8 25.2
endloop
endfacet
facet normal -.7 .56 .45
outer loop
vertex 38.6 -5.5 27.3
vertex 42 -1.7 27.8
vertex 38.6 -3.8 25.2
endloop
endfacet
facet normal -.7 .56 .45
outer loop
vertex 38.6 -5.5 27.3
vertex 42 -2.5 28.8
vertex 42 -1.7 27.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -4 28.1
vertex -42 -2.8 26.5
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -1.7 27.8
vertex 42 -2.5 28.8
endloop
endfacet
facet normal .67 .32 .67
outer loop
vertex -42 -2.8 26.5
vertex -37.8 -1.9 21.8
vertex -42 -1 25.6
endloop
endfacet
facet normal .67 .32 .67
outer loop
vertex -42 -2.8 26.5
vertex -37.8 -5.2 23.4
vertex -37.8 -1.9 21.8
endloop
endfacet
facet normal .22 .42 .88
outer loop
vertex -37.8 -5.2 23.4
vertex -23.5 -2.6 18.5
vertex -37.8 -1.9 21.8
endloop
endfacet
facet normal .22 .42 .88
outer loop
vertex -37.8 -5.2 23.4
vertex -23.5 -7.3 20.8
vertex -23.5 -2.6 18.5
endloop
endfacet
facet normal .07 .43 .9
outer loop
vertex -23.5 -7.3 20.8
vertex -7.6 -2.9 17.4
vertex -23.5 -2.6 18.5
endloop
endfacet
facet normal .07 .43 .9
outer loop
vertex -23.5 -7.3 20.8
vertex -7.6 -8 19.9
vertex -7.6 -2.9 17.4
endloop
endfacet
facet normal -.11 .43 .9
outer loop
vertex -7.6 -8 19.9
vertex 2.5 -2.6 18.5
vertex -7.6 -2.9 17.4
endloop
endfacet
facet normal -.11 .43 .9
outer loop
vertex -7.6 -8 19.9
vertex 2.5 -7.3 20.8
vertex 2.5 -2.6 18.5
endloop
endfacet
facet normal -.02 .43 .9
outer loop
vertex 2.5 -7.3 20.8
vertex 34.4 -2.5 19.1
vertex 2.5 -2.6 18.5
endloop
endfacet
facet normal -.02 .43 .9
outer loop
vertex 2.5 -7.3 20.8
vertex 34.4 -7 21.2
vertex 34.4 -2.5 19.1
endloop
endfacet
facet normal -.76 .28 .59
outer loop
vertex 34.4 -7 21.2
vertex 38.6 -1.4 24
vertex 34.4 -2.5 19.1
endloop
endfacet
facet normal -.76 .28 .59
outer loop
vertex 34.4 -7 21.2
vertex 38.6 -3.8 25.2
vertex 38.6 -1.4 24
endloop
endfacet
facet normal -.7 .31 .65
outer loop
vertex 38.6 -3.8 25.2
vertex 42 -.6 27.3
vertex 38.6 -1.4 24
endloop
endfacet
facet normal -.7 .31 .65
outer loop
vertex 38.6 -3.8 25.2
vertex 42 -1.7 27.8
vertex 42 -.6 27.3
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -2.8 26.5
vertex -42 -1 25.6
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 -.6 27.3
vertex 42 -1.7 27.8
endloop
endfacet
facet normal .67 0 .74
outer loop
vertex -42 -1 25.6
vertex -37.8 1.9 21.8
vertex -42 1 25.6
endloop
endfacet
facet normal .67 0 .74
outer loop
vertex -42 -1 25.6
vertex -37.8 -1.9 21.8
vertex -37.8 1.9 21.8
endloop
endfacet
facet normal .22 0 .97
outer loop
vertex -37.8 -1.9 21.8
vertex -23.5 2.6 18.5
vertex -37.8 1.9 21.8
endloop
endfacet
facet normal .22 0 .97
outer loop
vertex -37.8 -1.9 21.8
vertex -23.5 -2.6 18.5
vertex -23.5 2.6 18.5
endloop
endfacet
facet normal .07 0 1
outer loop
vertex -23.5 -2.6 18.5
vertex -7.6 2.9 17.4
vertex -23.5 2.6 18.5
endloop
endfacet
facet normal .07 0 1
outer loop
vertex -23.5 -2.6 18.5
vertex -7.6 -2.9 17.4
vertex -7.6 2.9 17.4
endloop
endfacet
facet normal -.11 0 .99
outer loop
vertex -7.6 -2.9 17.4
vertex 2.5 2.6 18.5
vertex -7.6 2.9 17.4
endloop
endfacet
facet normal -.11 0 .99
outer loop
vertex -7.6 -2.9 17.4
vertex 2.5 -2.6 18.5
vertex 2.5 2.6 18.5
endloop
endfacet
facet normal -.02 0 1
outer loop
vertex 2.5 -2.6 18.5
vertex 34.4 2.5 19.1
vertex 2.5 2.6 18.5
endloop
endfacet
facet normal -.02 0 1
outer loop
vertex 2.5 -2.6 18.5
vertex 34.4 -2.5 19.1
vertex 34.4 2.5 19.1
endloop
endfacet
facet normal -.76 0 .65
outer loop
vertex 34.4 -2.5 19.1
vertex 38.6 1.4 24
vertex 34.4 2.5 19.1
endloop
endfacet
facet normal -.76 0 .65
outer loop
vertex 34.4 -2.5 19.1
vertex 38.6 -1.4 24
vertex 38.6 1.4 24
endloop
endfacet
facet normal -.7 0 .72
outer loop
vertex 38.6 -1.4 24
vertex 42 .6 27.3
vertex 38.6 1.4 24
endloop
endfacet
facet normal -.7 0 .72
outer loop
vertex 38.6 -1.4 24
vertex 42 -.6 27.3
vertex 42 .6 27.3
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 -1 25.6
vertex -42 1 25.6
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 .6 27.3
vertex 42 -.6 27.3
endloop
endfacet
facet normal .67 -.32 .67
outer loop
vertex -42 1 25.6
vertex -37.8 5.2 23.4
vertex -42 2.8 26.5
endloop
endfacet
facet normal .67 -.32 .67
outer loop
vertex -42 1 25.6
vertex -37.8 1.9 21.8
vertex -37.8 5.2 23.4
endloop
endfacet
facet normal .22 -.42 .88
outer loop
vertex -37.8 1.9 21.8
vertex -23.5 7.3 20.8
vertex -37.8 5.2 23.4
endloop
endfacet
facet normal .22 -.42 .88
outer loop
vertex -37.8 1.9 21.8
vertex -23.5 2.6 18.5
vertex -23.5 7.3 20.8
endloop
endfacet
facet normal .07 -.43 .9
outer loop
vertex -23.5 2.6 18.5
vertex -7.6 8 19.9
vertex -23.5 7.3 20.8
endloop
endfacet
facet normal .07 -.43 .9
outer loop
vertex -23.5 2.6 18.5
vertex -7.6 2.9 17.4
vertex -7.6 8 19.9
endloop
endfacet
facet normal -.11 -.43 .9
outer loop
vertex -7.6 2.9 17.4
vertex 2.5 7.3 20.8
vertex -7.6 8 19.9
endloop
endfacet
facet normal -.11 -.43 .9
outer loop
vertex -7.6 2.9 17.4
vertex 2.5 2.6 18.5
vertex 2.5 7.3 20.8
endloop
endfacet
facet normal -.02 -.43 .9
outer loop
vertex 2.5 2.6 18.5
vertex 34.4 7 21.2
vertex 2.5 7.3 20.8
endloop
endfacet
facet normal -.02 -.43 .9
outer loop
vertex 2.5 2.6 18.5
vertex 34.4 2.5 19.1
vertex 34.4 7 21.2
endloop
endfacet
facet normal -.76 -.28 .59
outer loop
vertex 34.4 2.5 19.1
vertex 38.6 3.8 25.2
vertex 34.4 7 21.2
endloop
endfacet
facet normal -.76 -.28 .59
outer loop
vertex 34.4 2.5 19.1
vertex 38.6 1.4 24
vertex 38.6 3.8 25.2
endloop
endfacet
facet normal -.7 -.31 .65
outer loop
vertex 38.6 1.4 24
vertex 42 1.7 27.8
vertex 38.6 3.8 25.2
endloop
endfacet
facet normal -.7 -.31 .65
outer loop
vertex 38.6 1.4 24
vertex 42 .6 27.3
vertex 42 1.7 27.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 1 25.6
vertex -42 2.8 26.5
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 1.7 27.8
vertex 42 .6 27.3
endloop
endfacet
facet normal .67 -.58 .46
outer loop
vertex -42 2.8 26.5
vertex -37.8 7.6 26.4
vertex -42 4 28.1
endloop
endfacet
facet normal .67 -.58 .46
outer loop
vertex -42 2.8 26.5
vertex -37.8 5.2 23.4
vertex -37.8 7.6 26.4
endloop
endfacet
facet normal .22 -.76 .61
outer loop
vertex -37.8 5.2 23.4
vertex -23.5 10.6 24.9
vertex -37.8 7.6 26.4
endloop
endfacet
facet normal .22 -.76 .61
outer loop
vertex -37.8 5.2 23.4
vertex -23.5 7.3 20.8
vertex -23.5 10.6 24.9
endloop
endfacet
facet normal .07 -.78 .62
outer loop
vertex -23.5 7.3 20.8
vertex -7.6 11.6 24.4
vertex -23.5 10.6 24.9
endloop
endfacet
facet normal .07 -.78 .62
outer loop
vertex -23.5 7.3 20.8
vertex -7.6 8 19.9
vertex -7.6 11.6 24.4
endloop
endfacet
facet normal -.11 -.78 .62
outer loop
vertex -7.6 8 19.9
vertex 2.5 10.6 24.9
vertex -7.6 11.6 24.4
endloop
endfacet
facet normal -.11 -.78 .62
outer loop
vertex -7.6 8 19.9
vertex 2.5 7.3 20.8
vertex 2.5 10.6 24.9
endloop
endfacet
facet normal -.02 -.78 .62
outer loop
vertex 2.5 7.3 20.8
vertex 34.4 10.1 25.1
vertex 2.5 10.6 24.9
endloop
endfacet
facet normal -.02 -.78 .62
outer loop
vertex 2.5 7.3 20.8
vertex 34.4 7 21.2
vertex 34.4 10.1 25.1
endloop
endfacet
facet normal -.76 -.51 .41
outer loop
vertex 34.4 7 21.2
vertex 38.6 5.5 27.3
vertex 34.4 10.1 25.1
endloop
endfacet
facet normal -.76 -.51 .41
outer loop
vertex 34.4 7 21.2
vertex 38.6 3.8 25.2
vertex 38.6 5.5 27.3
endloop
endfacet
facet normal -.7 -.56 .45
outer loop
vertex 38.6 3.8 25.2
vertex 42 2.5 28.8
vertex 38.6 5.5 27.3
endloop
endfacet
facet normal -.7 -.56 .45
outer loop
vertex 38.6 3.8 25.2
vertex 42 1.7 27.8
vertex 42 2.5 28.8
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 2.8 26.5
vertex -42 4 28.1
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 2.5 28.8
vertex 42 1.7 27.8
endloop
endfacet
facet normal .67 -.72 .16
outer loop
vertex -42 4 28.1
vertex -37.8 8.4 30
vertex -42 4.5 30
endloop
endfacet
facet normal .67 -.72 .16
outer loop
vertex -42 4 28.1
vertex -37.8 7.6 26.4
vertex -37.8 8.4 30
endloop
endfacet
facet normal .22 -.95 .22
outer loop
vertex -37.8 7.6 26.4
vertex -23.5 11.8 30
vertex -37.8 8.4 30
endloop
endfacet
facet normal .22 -.95 .22
outer loop
vertex -37.8 7.6 26.4
vertex -23.5 10.6 24.9
vertex -23.5 11.8 30
endloop
endfacet
facet normal .07 -.97 .22
outer loop
vertex -23.5 10.6 24.9
vertex -7.6 12.9 30
vertex -23.5 11.8 30
endloop
endfacet
facet normal .07 -.97 .22
outer loop
vertex -23.5 10.6 24.9
vertex -7.6 11.6 24.4
vertex -7.6 12.9 30
endloop
endfacet
facet normal -.11 -.97 .22
outer loop
vertex -7.6 11.6 24.4
vertex 2.5 11.8 30
vertex -7.6 12.9 30
endloop
endfacet
facet normal -.11 -.97 .22
outer loop
vertex -7.6 11.6 24.4
vertex 2.5 10.6 24.9
vertex 2.5 11.8 30
endloop
endfacet
facet normal -.02 -.97 .22
outer loop
vertex 2.5 10.6 24.9
vertex 34.4 11.2 30
vertex 2.5 11.8 30
endloop
endfacet
facet normal -.02 -.97 .22
outer loop
vertex 2.5 10.6 24.9
vertex 34.4 10.1 25.1
vertex 34.4 11.2 30
endloop
endfacet
facet normal -.76 -.63 .14
outer loop
vertex 34.4 10.1 25.1
vertex 38.6 6.2 30
vertex 34.4 11.2 30
endloop
endfacet
facet normal -.76 -.63 .14
outer loop
vertex 34.4 10.1 25.1
vertex 38.6 5.5 27.3
vertex 38.6 6.2 30
endloop
endfacet
facet normal -.7 -.7 .16
outer loop
vertex 38.6 5.5 27.3
vertex 42 2.8 30
vertex 38.6 6.2 30
endloop
endfacet
facet normal -.7 -.7 .16
outer loop
vertex 38.6 5.5 27.3
vertex 42 2.5 28.8
vertex 42 2.8 30
endloop
endfacet
facet normal 1 0 0
outer loop
vertex -42 0 30
vertex -42 4 28.1
vertex -42 4.5 30
endloop
endfacet
facet normal -1 0 0
outer loop
vertex 42 0 30
vertex 42 2.8 30
vertex 42 2.5 28.8
endloop
endfacet
facet normal -.42 -.03 .91
outer loop
vertex -36.8 9 29.5
vertex -34.6 9 30.5
vertex -35 26 30.9
endloop
endfacet
facet normal -.79 .03 .62
outer loop
vertex -36.8 9 29.5
vertex -35 26 30.9
vertex -36.4 26 29.1
endloop
endfacet
facet normal .42 .03 -.91
outer loop
vertex -36.8 9 29.5
vertex -35 26 30.9
vertex -34.6 9 30.5
endloop
endfacet
facet normal .79 -.03 -.62
outer loop
vertex -36.8 9 29.5
vertex -36.4 26 29.1
vertex -35 26 30.9
endloop
endfacet
facet normal -.42 -.48 .77
outer loop
vertex -36.8 8.1 34.1
vertex -34.6 7.6 34.9
vertex -35 22.1 43.8
endloop
endfacet
facet normal -.79 -.28 .55
outer loop
vertex -36.8 8.1 34.1
vertex -35 22.1 43.8
vertex -36.4 23 42.2
endloop
endfacet
facet normal .42 .48 -.77
outer loop
vertex -36.8 8.1 34.1
vertex -35 22.1 43.8
vertex -34.6 7.6 34.9
endloop
endfacet
facet normal .79 .28 -.55
outer loop
vertex -36.8 8.1 34.1
vertex -36.4 23 42.2
vertex -35 22.1 43.8
endloop
endfacet
facet normal -.42 -.8 .43
outer loop
vertex -36.8 4.9 37.6
vertex -34.6 4.1 38.1
vertex -35 12.2 53
endloop
endfacet
facet normal -.79 -.52 .33
outer loop
vertex -36.8 4.9 37.6
vertex -35 12.2 53
vertex -36.4 13.8 52.1
endloop
endfacet
facet normal .42 .8 -.43
outer loop
vertex -36.8 4.9 37.6
vertex -35 12.2 53
vertex -34.6 4.1 38.1
endloop
endfacet
facet normal .79 .52 -.33
outer loop
vertex -36.8 4.9 37.6
vertex -36.4 13.8 52.1
vertex -35 12.2 53
endloop
endfacet
facet normal -.42 -.91 -.03
outer loop
vertex -36.8 .5 39
vertex -34.6 -.5 39
vertex -35 -.9 56
endloop
endfacet
facet normal -.79 -.62 .03
outer loop
vertex -36.8 .5 39
vertex -35 -.9 56
vertex -36.4 .9 56
endloop
endfacet
facet normal .42 .91 .03
outer loop
vertex -36.8 .5 39
vertex -35 -.9 56
vertex -34.6 -.5 39
endloop
endfacet
facet normal .79 .62 -.03
outer loop
vertex -36.8 .5 39
vertex -36.4 .9 56
vertex -35 -.9 56
endloop
endfacet
facet normal -.42 -.77 -.48
outer loop
vertex -36.8 -4.1 38.1
vertex -34.6 -4.9 37.6
vertex -35 -13.8 52.1
endloop
endfacet
facet normal -.79 -.55 -.28
outer loop
vertex -36.8 -4.1 38.1
vertex -35 -13.8 52.1
vertex -36.4 -12.2 53
endloop
endfacet
facet normal .42 .77 .48
outer loop
vertex -36.8 -4.1 38.1
vertex -35 -13.8 52.1
vertex -34.6 -4.9 37.6
endloop
endfacet
facet normal .79 .55 .28
outer loop
vertex -36.8 -4.1 38.1
vertex -36.4 -12.2 53
vertex -35 -13.8 52.1
endloop
endfacet
facet normal -.42 -.43 -.8
outer loop
vertex -36.8 -7.6 34.9
vertex -34.6 -8.1 34.1
vertex -35 -23 42.2
endloop
endfacet
facet normal -.79 -.33 -.52
outer loop
vertex -36.8 -7.6 34.9
vertex -35 -23 42.2
vertex -36.4 -22.1 43.8
endloop
endfacet
facet normal .42 .43 .8
outer loop
vertex -36.8 -7.6 34.9
vertex -35 -23 42.2
vertex -34.6 -8.1 34.1
endloop
endfacet
facet normal .79 .33 .52
outer loop
vertex -36.8 -7.6 34.9
vertex -36.4 -22.1 43.8
vertex -35 -23 42.2
endloop
endfacet
facet normal -.42 .03 -.91
outer loop
vertex -36.8 -9 30.5
vertex -34.6 -9 29.5
vertex -35 -26 29.1
endloop
endfacet
facet normal -.79 -.03 -.62
outer loop
vertex -36.8 -9 30.5
vertex -35 -26 29.1
vertex -36.4 -26 30.9
endloop
endfacet
facet normal .42 -.03 .91
outer loop
vertex -36.8 -9 30.5
vertex -35 -26 29.1
vertex -34.6 -9 29.5
endloop
endfacet
facet normal .79 .03 .62
outer loop
vertex -36.8 -9 30.5
vertex -36.4 -26 30.9
vertex -35 -26 29.1
endloop
endfacet
facet normal -.42 .48 -.77
outer loop
vertex -36.8 -8.1 25.9
vertex -34.6 -7.6 25.1
vertex -35 -22.1 16.2
endloop
endfacet
facet normal -.79 .28 -.55
outer loop
vertex -36.8 -8.1 25.9
vertex -35 -22.1 16.2
vertex -36.4 -23 17.8
endloop
endfacet
facet normal .42 -.48 .77
outer loop
vertex -36.8 -8.1 25.9
vertex -35 -22.1 16.2
vertex -34.6 -7.6 25.1
endloop
endfacet
facet normal .79 -.28 .55
outer loop
vertex -36.8 -8.1 25.9
vertex -36.4 -23 17.8
vertex -35 -22.1 16.2
endloop
endfacet
facet normal -.42 .8 -.43
outer loop
vertex -36.8 -4.9 22.4
vertex -34.6 -4.1 21.9
vertex -35 -12.2 7
endloop
endfacet
facet normal -.79 .52 -.33
outer loop
vertex -36.8 -4.9 22.4
vertex -35 -12.2 7
vertex -36.4 -13.8 7.9
endloop
endfacet
facet normal .42 -.8 .43
outer loop
vertex -36.8 -4.9 22.4
vertex -35 -12.2 7
vertex -34.6 -4.1 21.9
endloop
endfacet
facet normal .79 -.52 .33
outer loop
vertex -36.8 -4.9 22.4
vertex -36.4 -13.8 7.9
vertex -35 -12.2 7
endloop
endfacet
facet normal -.42 .91 .03
outer loop
vertex -36.8 -.5 21
vertex -34.6 .5 21
vertex -35 .9 4
endloop
endfacet
facet normal -.79 .62 -.03
outer loop
vertex -36.8 -.5 21
vertex -35 .9 4
vertex -36.4 -.9 4
endloop
endfacet
facet normal .42 -.91 -.03
outer loop
vertex -36.8 -.5 21
vertex -35 .9 4
vertex -34.6 .5 21
endloop
endfacet
facet normal .79 -.62 .03
outer loop
vertex -36.8 -.5 21
vertex -36.4 -.9 4
vertex -35 .9 4
endloop
endfacet
facet normal -.42 .77 .48
outer loop
vertex -36.8 4.1 21.9
vertex -34.6 4.9 22.4
vertex -35 13.8 7.9
endloop
endfacet
facet normal -.79 .55 .28
outer loop
vertex -36.8 4.1 21.9
vertex -35 13.8 7.9
vertex -36.4 12.2 7
endloop
endfacet
facet normal .42 -.77 -.48
outer loop
vertex -36.8 4.1 21.9
vertex -35 13.8 7.9
vertex -34.6 4.9 22.4
endloop
endfacet
facet normal .79 -.55 -.28
outer loop
vertex -36.8 4.1 21.9
vertex -36.4 12.2 7
vertex -35 13.8 7.9
endloop
endfacet
facet normal -.42 .43 .8
outer loop
vertex -36.8 7.6 25.1
vertex -34.6 8.1 25.9
vertex -35 23 17.8
endloop
endfacet
facet normal -.79 .33 .52
outer loop
vertex -36.8 7.6 25.1
vertex -35 23 17.8
vertex -36.4 22.1 16.2
endloop
endfacet
facet normal .42 -.43 -.8
outer loop
vertex -36.8 7.6 25.1
vertex -35 23 17.8
vertex -34.6 8.1 25.9
endloop
endfacet
facet normal .79 -.33 -.52
outer loop
vertex -36.8 7.6 25.1
vertex -36.4 22.1 16.2
vertex -35 23 17.8
endloop
endfacet
facet normal -.42 -.21 .88
outer loop
vertex -33.9 9.7 31.4
vertex -31.8 9.5 32.4
vertex -32.1 24.7 35.8
endloop
endfacet
facet normal -.79 -.08 .61
outer loop
vertex -33.9 9.7 31.4
vertex -32.1 24.7 35.8
vertex -33.6 25 34
endloop
endfacet
facet normal .42 .21 -.88
outer loop
vertex -33.9 9.7 31.4
vertex -32.1 24.7 35.8
vertex -31.8 9.5 32.4
endloop
endfacet
facet normal .79 .08 -.61
outer loop
vertex -33.9 9.7 31.4
vertex -33.6 25 34
vertex -32.1 24.7 35.8
endloop
endfacet
facet normal -.42 -.62 .66
outer loop
vertex -33.9 7.7 36.1
vertex -31.8 7.1 36.8
vertex -32.1 18.5 47.3
endloop
endfacet
facet normal -.79 -.38 .49
outer loop
vertex -33.9 7.7 36.1
vertex -32.1 18.5 47.3
vertex -33.6 19.7 45.9
endloop
endfacet
facet normal .42 .62 -.66
outer loop
vertex -33.9 7.7 36.1
vertex -32.1 18.5 47.3
vertex -31.8 7.1 36.8
endloop
endfacet
facet normal .79 .38 -.49
outer loop
vertex -33.9 7.7 36.1
vertex -33.6 19.7 45.9
vertex -32.1 18.5 47.3
endloop
endfacet
facet normal -.42 -.87 .26
outer loop
vertex -33.9 3.6 39.1
vertex -31.8 2.7 39.4
vertex -32.1 7.3 54.2
endloop
endfacet
facet normal -.79 -.57 .23
outer loop
vertex -33.9 3.6 39.1
vertex -32.1 7.3 54.2
vertex -33.6 9.1 53.6
endloop
endfacet
facet normal .42 .87 -.26
outer loop
vertex -33.9 3.6 39.1
vertex -32.1 7.3 54.2
vertex -31.8 2.7 39.4
endloop
endfacet
facet normal .79 .57 -.23
outer loop
vertex -33.9 3.6 39.1
vertex -33.6 9.1 53.6
vertex -32.1 7.3 54.2
endloop
endfacet
facet normal -.42 -.88 -.21
outer loop
vertex -33.9 -1.4 39.7
vertex -31.8 -2.4 39.5
vertex -32.1 -5.8 54.7
endloop
endfacet
facet normal -.79 -.61 -.08
outer loop
vertex -33.9 -1.4 39.7
vertex -32.1 -5.8 54.7
vertex -33.6 -4 55
endloop
endfacet
facet normal .42 .88 .21
outer loop
vertex -33.9 -1.4 39.7
vertex -32.1 -5.8 54.7
vertex -31.8 -2.4 39.5
endloop
endfacet
facet normal .79 .61 .08
outer loop
vertex -33.9 -1.4 39.7
vertex -33.6 -4 55
vertex -32.1 -5.8 54.7
endloop
endfacet
facet normal -.42 -.66 -.62
outer loop
vertex -33.9 -6.1 37.7
vertex -31.8 -6.8 37.1
vertex -32.1 -17.3 48.5
endloop
endfacet
facet normal -.79 -.49 -.38
outer loop
vertex -33.9 -6.1 37.7
vertex -32.1 -17.3 48.5
vertex -33.6 -15.9 49.7
endloop
endfacet
facet normal .42 .66 .62
outer loop
vertex -33.9 -6.1 37.7
vertex -32.1 -17.3 48.5
vertex -31.8 -6.8 37.1
endloop
endfacet
facet normal .79 .49 .38
outer loop
vertex -33.9 -6.1 37.7
vertex -33.6 -15.9 49.7
vertex -32.1 -17.3 48.5
endloop
endfacet
facet normal -.42 -.26 -.87
outer loop
vertex -33.9 -9.1 33.6
vertex -31.8 -9.4 32.7
vertex -32.1 -24.2 37.3
endloop
endfacet
facet normal -.79 -.23 -.57
outer loop
vertex -33.9 -9.1 33.6
vertex -32.1 -24.2 37.3
vertex -33.6 -23.6 39.1
endloop
endfacet
facet normal .42 .26 .87
outer loop
vertex -33.9 -9.1 33.6
vertex -32.1 -24.2 37.3
vertex -31.8 -9.4 32.7
endloop
endfacet
facet normal .79 .23 .57
outer loop
vertex -33.9 -9.1 33.6
vertex -33.6 -23.6 39.1
vertex -32.1 -24.2 37.3
endloop
endfacet
facet normal -.42 .21 -.88
outer loop
vertex -33.9 -9.7 28.6
vertex -31.8 -9.5 27.6
vertex -32.1 -24.7 24.2
endloop
endfacet
facet normal -.79 .08 -.61
outer loop
vertex -33.9 -9.7 28.6
vertex -32.1 -24.7 24.2
vertex -33.6 -25 26
endloop
endfacet
facet normal .42 -.21 .88
outer loop
vertex -33.9 -9.7 28.6
vertex -32.1 -24.7 24.2
vertex -31.8 -9.5 27.6
endloop
endfacet
facet normal .79 -.08 .61
outer loop
vertex -33.9 -9.7 28.6
vertex -33.6 -25 26
vertex -32.1 -24.7 24.2
endloop
endfacet
facet normal -.42 .62 -.66
outer loop
vertex -33.9 -7.7 23.9
vertex -31.8 -7.1 23.2
vertex -32.1 -18.5 12.7
endloop
endfacet
facet normal -.79 .38 -.49
outer loop
vertex -33.9 -7.7 23.9
vertex -32.1 -18.5 12.7
vertex -33.6 -19.7 14.1
endloop
endfacet
facet normal .42 -.62 .66
outer loop
vertex -33.9 -7.7 23.9
vertex -32.1 -18.5 12.7
vertex -31.8 -7.1 23.2
endloop
endfacet
facet normal .79 -.38 .49
outer loop
vertex -33.9 -7.7 23.9
vertex -33.6 -19.7 14.1
vertex -32.1 -18.5 12.7
endloop
endfacet
facet normal -.42 .87 -.26
outer loop
vertex -33.9 -3.6 20.9
vertex -31.8 -2.7 20.6
vertex -32.1 -7.3 5.8
endloop
endfacet
facet normal -.79 .57 -.23
outer loop
vertex -33.9 -3.6 20.9
vertex -32.1 -7.3 5.8
vertex -33.6 -9.1 6.4
endloop
endfacet
facet normal .42 -.87 .26
outer loop
vertex -33.9 -3.6 20.9
vertex -32.1 -7.3 5.8
vertex -31.8 -2.7 20.6
endloop
endfacet
facet normal .79 -.57 .23
outer loop
vertex -33.9 -3.6 20.9
vertex -33.6 -9.1 6.4
vertex -32.1 -7.3 5.8
endloop
endfacet
facet normal -.42 .88 .21
outer loop
vertex -33.9 1.4 20.3
vertex -31.8 2.4 20.5
vertex -32.1 5.8 5.3
endloop
endfacet
facet normal -.79 .61 .08
outer loop
vertex -33.9 1.4 20.3
vertex -32.1 5.8 5.3
vertex -33.6 4 5
endloop
endfacet
facet normal .42 -.88 -.21
outer loop
vertex -33.9 1.4 20.3
vertex -32.1 5.8 5.3
vertex -31.8 2.4 20.5
endloop
endfacet
facet normal .79 -.61 -.08
outer loop
vertex -33.9 1.4 20.3
vertex -33.6 4 5
vertex -32.1 5.8 5.3
endloop
endfacet
facet normal -.42 .66 .62
outer loop
vertex -33.9 6.1 22.3
vertex -31.8 6.8 22.9
vertex -32.1 17.3 11.5
endloop
endfacet
facet normal -.79 .49 .38
outer loop
vertex -33.9 6.1 22.3
vertex -32.1 17.3 11.5
vertex -33.6 15.9 10.3
endloop
endfacet
facet normal .42 -.66 -.62
outer loop
vertex -33.9 6.1 22.3
vertex -32.1 17.3 11.5
vertex -31.8 6.8 22.9
endloop
endfacet
facet normal .79 -.49 -.38
outer loop
vertex -33.9 6.1 22.3
vertex -33.6 15.9 10.3
vertex -32.1 17.3 11.5
endloop
endfacet
facet normal -.42 .26 .87
outer loop
vertex -33.9 9.1 26.4
vertex -31.8 9.4 27.3
vertex -32.1 24.2 22.7
endloop
endfacet
facet normal -.79 .23 .57
outer loop
vertex -33.9 9.1 26.4
vertex -32.1 24.2 22.7
vertex -33.6 23.6 20.9
endloop
endfacet
facet normal .42 -.26 -.87
outer loop
vertex -33.9 9.1 26.4
vertex -32.1 24.2 22.7
vertex -31.8 9.4 27.3
endloop
endfacet
facet normal .79 -.23 -.57
outer loop
vertex -33.9 9.1 26.4
vertex -33.6 23.6 20.9
vertex -32.1 24.2 22.7
endloop
endfacet
facet normal -.42 -.38 .82
outer loop
vertex -31.1 9.9 33.5
vertex -29 9.5 34.4
vertex -29.3 22.2 40.1
endloop
endfacet
facet normal -.79 -.2 .58
outer loop
vertex -31.1 9.9 33.5
vertex -29.3 22.2 40.1
vertex -30.7 22.9 38.4
endloop
endfacet
facet normal .42 .38 -.82
outer loop
vertex -31.1 9.9 33.5
vertex -29.3 22.2 40.1
vertex -29 9.5 34.4
endloop
endfacet
facet normal .79 .2 -.58
outer loop
vertex -31.1 9.9 33.5
vertex -30.7 22.9 38.4
vertex -29.3 22.2 40.1
endloop
endfacet
facet normal -.42 -.74 .52
outer loop
vertex -31.1 6.8 38
vertex -29 6 38.6
vertex -29.3 14.2 49.9
endloop
endfacet
facet normal -.79 -.46 .41
outer loop
vertex -31.1 6.8 38
vertex -29.3 14.2 49.9
vertex -30.7 15.7 48.7
endloop
endfacet
facet normal .42 .74 -.52
outer loop
vertex -31.1 6.8 38
vertex -29.3 14.2 49.9
vertex -29 6 38.6
endloop
endfacet
facet normal .79 .46 -.41
outer loop
vertex -31.1 6.8 38
vertex -30.7 15.7 48.7
vertex -29.3 14.2 49.9
endloop
endfacet
facet normal -.42 -.9 .08
outer loop
vertex -31.1 1.9 40.3
vertex -29 .9 40.5
vertex -29.3 2.4 54.3
endloop
endfacet
facet normal -.79 -.6 .12
outer loop
vertex -31.1 1.9 40.3
vertex -29.3 2.4 54.3
vertex -30.7 4.2 54.1
endloop
endfacet
facet normal .42 .9 -.08
outer loop
vertex -31.1 1.9 40.3
vertex -29.3 2.4 54.3
vertex -29 .9 40.5
endloop
endfacet
facet normal .79 .6 -.12
outer loop
vertex -31.1 1.9 40.3
vertex -30.7 4.2 54.1
vertex -29.3 2.4 54.3
endloop
endfacet
facet normal -.42 -.82 -.38
outer loop
vertex -31.1 -3.5 39.9
vertex -29 -4.4 39.5
vertex -29.3 -10.1 52.2
endloop
endfacet
facet normal -.79 -.58 -.2
outer loop
vertex -31.1 -3.5 39.9
vertex -29.3 -10.1 52.2
vertex -30.7 -8.4 52.9
endloop
endfacet
facet normal .42 .82 .38
outer loop
vertex -31.1 -3.5 39.9
vertex -29.3 -10.1 52.2
vertex -29 -4.4 39.5
endloop
endfacet
facet normal .79 .58 .2
outer loop
vertex -31.1 -3.5 39.9
vertex -30.7 -8.4 52.9
vertex -29.3 -10.1 52.2
endloop
endfacet
facet normal -.42 -.52 -.74
outer loop
vertex -31.1 -8 36.8
vertex -29 -8.6 36
vertex -29.3 -19.9 44.2
endloop
endfacet
facet normal -.79 -.41 -.46
outer loop
vertex -31.1 -8 36.8
vertex -29.3 -19.9 44.2
vertex -30.7 -18.7 45.7
endloop
endfacet
facet normal .42 .52 .74
outer loop
vertex -31.1 -8 36.8
vertex -29.3 -19.9 44.2
vertex -29 -8.6 36
endloop
endfacet
facet normal .79 .41 .46
outer loop
vertex -31.1 -8 36.8
vertex -30.7 -18.7 45.7
vertex -29.3 -19.9 44.2
endloop
endfacet
facet normal -.42 -.08 -.9
outer loop
vertex -31.1 -10.3 31.9
vertex -29 -10.5 30.9
vertex -29.3 -24.3 32.4
endloop
endfacet
facet normal -.79 -.12 -.6
outer loop
vertex -31.1 -10.3 31.9
vertex -29.3 -24.3 32.4
vertex -30.7 -24.1 34.2
endloop
endfacet
facet normal .42 .08 .9
outer loop
vertex -31.1 -10.3 31.9
vertex -29.3 -24.3 32.4
vertex -29 -10.5 30.9
endloop
endfacet
facet normal .79 .12 .6
outer loop
vertex -31.1 -10.3 31.9
vertex -30.7 -24.1 34.2
vertex -29.3 -24.3 32.4
endloop
endfacet
facet normal -.42 .38 -.82
outer loop
vertex -31.1 -9.9 26.5
vertex -29 -9.5 25.6
vertex -29.3 -22.2 19.9
endloop
endfacet
facet normal -.79 .2 -.58
outer loop
vertex -31.1 -9.9 26.5
vertex -29.3 -22.2 19.9
vertex -30.7 -22.9 21.6
endloop
endfacet
facet normal .42 -.38 .82
outer loop
vertex -31.1 -9.9 26.5
vertex -29.3 -22.2 19.9
vertex -29 -9.5 25.6
endloop
endfacet
facet normal .79 -.2 .58
outer loop
vertex -31.1 -9.9 26.5
vertex -30.7 -22.9 21.6
vertex -29.3 -22.2 19.9
endloop
endfacet
facet normal -.42 .74 -.52
outer loop
vertex -31.1 -6.8 22
vertex -29 -6 21.4
vertex -29.3 -14.2 10.1
endloop
endfacet
facet normal -.79 .46 -.41
outer loop
vertex -31.1 -6.8 22
vertex -29.3 -14.2 10.1
vertex -30.7 -15.7 11.3
endloop
endfacet
facet normal .42 -.74 .52
outer loop
vertex -31.1 -6.8 22
vertex -29.3 -14.2 10.1
vertex -29 -6 21.4
endloop
endfacet
facet normal .79 -.46 .41
outer loop
vertex -31.1 -6.8 22
vertex -30.7 -15.7 11.3
vertex -29.3 -14.2 10.1
endloop
endfacet
facet normal -.42 .9 -.08
outer loop
vertex -31.1 -1.9 19.7
vertex -29 -.9 19.5
vertex -29.3 -2.4 5.7
endloop
endfacet
facet normal -.79 .6 -.12
outer loop
vertex -31.1 -1.9 19.7
vertex -29.3 -2.4 5.7
vertex -30.7 -4.2 5.9
endloop
endfacet
facet normal .42 -.9 .08
outer loop
vertex -31.1 -1.9 19.7
vertex -29.3 -2.4 5.7
vertex -29 -.9 19.5
endloop
endfacet
facet normal .79 -.6 .12
outer loop
vertex -31.1 -1.9 19.7
vertex -30.7 -4.2 5.9
vertex -29.3 -2.4 5.7
endloop
endfacet
facet normal -.42 .82 .38
outer loop
vertex -31.1 3.5 20.1
vertex -29 4.4 20.5
vertex -29.3 10.1 7.8
endloop
endfacet
facet normal -.79 .58 .2
outer loop
vertex -31.1 3.5 20.1
vertex -29.3 10.1 7.8
vertex -30.7 8.4 7.1
endloop
endfacet
facet normal .42 -.82 -.38
outer loop
vertex -31.1 3.5 20.1
vertex -29.3 10.1 7.8
vertex -29 4.4 20.5
endloop
endfacet
facet normal .79 -.58 -.2
outer loop
vertex -31.1 3.5 20.1
vertex -30.7 8.4 7.1
vertex -29.3 10.1 7.8
endloop
endfacet
facet normal -.42 .52 .74
outer loop
vertex -31.1 8 23.2
vertex -29 8.6 24
vertex -29.3 19.9 15.8
endloop
endfacet
facet normal -.79 .41 .46
outer loop
vertex -31.1 8 23.2
vertex -29.3 19.9 15.8
vertex -30.7 18.7 14.3
endloop
endfacet
facet normal .42 -.52 -.74
outer loop
vertex -31.1 8 23.2
vertex -29.3 19.9 15.8
vertex -29 8.6 24
endloop
endfacet
facet normal .79 -.41 -.46
outer loop
vertex -31.1 8 23.2
vertex -30.7 18.7 14.3
vertex -29.3 19.9 15.8
endloop
endfacet
facet normal -.42 .08 .9
outer loop
vertex -31.1 10.3 28.1
vertex -29 10.5 29.1
vertex -29.3 24.3 27.6
endloop
endfacet
facet normal -.79 .12 .6
outer loop
vertex -31.1 10.3 28.1
vertex -29.3 24.3 27.6
vertex -30.7 24.1 25.8
endloop
endfacet
facet normal .42 -.08 -.9
outer loop
vertex -31.1 10.3 28.1
vertex -29.3 24.3 27.6
vertex -29 10.5 29.1
endloop
endfacet
facet normal .79 -.12 -.6
outer loop
vertex -31.1 10.3 28.1
vertex -30.7 24.1 25.8
vertex -29.3 24.3 27.6
endloop
endfacet
facet normal -.42 -.53 .73
outer loop
vertex -28.2 9.6 35.7
vertex -26.1 9 36.5
vertex -26.5 19 43.6
endloop
endfacet
facet normal -.79 -.3 .54
outer loop
vertex -28.2 9.6 35.7
vertex -26.5 19 43.6
vertex -27.9 20 42.1
endloop
endfacet
facet normal .42 .53 -.73
outer loop
vertex -28.2 9.6 35.7
vertex -26.5 19 43.6
vertex -26.1 9 36.5
endloop
endfacet
facet normal .79 .3 -.54
outer loop
vertex -28.2 9.6 35.7
vertex -27.9 20 42.1
vertex -26.5 19 43.6
endloop
endfacet
facet normal -.42 -.83 .37
outer loop
vertex -28.2 5.4 39.7
vertex -26.1 4.5 40.1
vertex -26.5 9.7 51.3
endloop
endfacet
facet normal -.79 -.53 .32
outer loop
vertex -28.2 5.4 39.7
vertex -26.5 9.7 51.3
vertex -27.9 11.3 50.5
endloop
endfacet
facet normal .42 .83 -.37
outer loop
vertex -28.2 5.4 39.7
vertex -26.5 9.7 51.3
vertex -26.1 4.5 40.1
endloop
endfacet
facet normal .79 .53 -.32
outer loop
vertex -28.2 5.4 39.7
vertex -27.9 11.3 50.5
vertex -26.5 9.7 51.3
endloop
endfacet
facet normal -.42 -.9 -.1
outer loop
vertex -28.2 -.1 41.1
vertex -26.1 -1.1 41.1
vertex -26.5 -2.3 53.3
endloop
endfacet
facet normal -.79 -.62 .01
outer loop
vertex -28.2 -.1 41.1
vertex -26.5 -2.3 53.3
vertex -27.9 -.4 53.4
endloop
endfacet
facet normal .42 .9 .1
outer loop
vertex -28.2 -.1 41.1
vertex -26.5 -2.3 53.3
vertex -26.1 -1.1 41.1
endloop
endfacet
facet normal .79 .62 -.01
outer loop
vertex -28.2 -.1 41.1
vertex -27.9 -.4 53.4
vertex -26.5 -2.3 53.3
endloop
endfacet
facet normal -.42 -.73 -.53
outer loop
vertex -28.2 -5.7 39.6
vertex -26.1 -6.5 39
vertex -26.5 -13.6 49
endloop
endfacet
facet normal -.79 -.54 -.3
outer loop
vertex -28.2 -5.7 39.6
vertex -26.5 -13.6 49
vertex -27.9 -12.1 50
endloop
endfacet
facet normal .42 .73 .53
outer loop
vertex -28.2 -5.7 39.6
vertex -26.5 -13.6 49
vertex -26.1 -6.5 39
endloop
endfacet
facet normal .79 .54 .3
outer loop
vertex -28.2 -5.7 39.6
vertex -27.9 -12.1 50
vertex -26.5 -13.6 49
endloop
endfacet
facet normal -.42 -.37 -.83
outer loop
vertex -28.2 -9.7 35.4
vertex -26.1 -10.1 34.5
vertex -26.5 -21.3 39.7
endloop
endfacet
facet normal -.79 -.32 -.53
outer loop
vertex -28.2 -9.7 35.4
vertex -26.5 -21.3 39.7
vertex -27.9 -20.5 41.3
endloop
endfacet
facet normal .42 .37 .83
outer loop
vertex -28.2 -9.7 35.4
vertex -26.5 -21.3 39.7
vertex -26.1 -10.1 34.5
endloop
endfacet
facet normal .79 .32 .53
outer loop
vertex -28.2 -9.7 35.4
vertex -27.9 -20.5 41.3
vertex -26.5 -21.3 39.7
endloop
endfacet
facet normal -.42 .1 -.9
outer loop
vertex -28.2 -11.1 29.9
vertex -26.1 -11.1 28.9
vertex -26.5 -23.3 27.7
endloop
endfacet
facet normal -.79 -.01 -.62
outer loop
vertex -28.2 -11.1 29.9
vertex -26.5 -23.3 27.7
vertex -27.9 -23.4 29.6
endloop
endfacet
facet normal .42 -.1 .9
outer loop
vertex -28.2 -11.1 29.9
vertex -26.5 -23.3 27.7
vertex -26.1 -11.1 28.9
endloop
endfacet
facet normal .79 .01 .62
outer loop
vertex -28.2 -11.1 29.9
vertex -27.9 -23.4 29.6
vertex -26.5 -23.3 27.7
endloop
endfacet
facet normal -.42 .53 -.73
outer loop
vertex -28.2 -9.6 24.3
vertex -26.1 -9 23.5
vertex -26.5 -19 16.4
endloop
endfacet
facet normal -.79 .3 -.54
outer loop
vertex -28.2 -9.6 24.3
vertex -26.5 -19 16.4
vertex -27.9 -20 17.9
endloop
endfacet
facet normal .42 -.53 .73
outer loop
vertex -28.2 -9.6 24.3
vertex -26.5 -19 16.4
vertex -26.1 -9 23.5
endloop
endfacet
facet normal .79 -.3 .54
outer loop
vertex -28.2 -9.6 24.3
vertex -27.9 -20 17.9
vertex -26.5 -19 16.4
endloop
endfacet
facet normal -.42 .83 -.37
outer loop
vertex -28.2 -5.4 20.3
vertex -26.1 -4.5 19.9
vertex -26.5 -9.7 8.7
endloop
endfacet
facet normal -.79 .53 -.32
outer loop
vertex -28.2 -5.4 20.3
vertex -26.5 -9.7 8.7
vertex -27.9 -11.3 9.5
endloop
endfacet
facet normal .42 -.83 .37
outer loop
vertex -28.2 -5.4 20.3
vertex -26.5 -9.7 8.7
vertex -26.1 -4.5 19.9
endloop
endfacet
facet normal .79 -.53 .32
outer loop
vertex -28.2 -5.4 20.3
vertex -27.9 -11.3 9.5
vertex -26.5 -9.7 8.7
endloop
endfacet
facet normal -.42 .9 .1
outer loop
vertex -28.2 .1 18.9
vertex -26.1 1.1 18.9
vertex -26.5 2.3 6.7
endloop
endfacet
facet normal -.79 .62 -.01
outer loop
vertex -28.2 .1 18.9
vertex -26.5 2.3 6.7
vertex -27.9 .4 6.6
endloop
endfacet
facet normal .42 -.9 -.1
outer loop
vertex -28.2 .1 18.9
vertex -26.5 2.3 6.7
vertex -26.1 1.1 18.9
endloop
endfacet
facet normal .79 -.62 .01
outer loop
vertex -28.2 .1 18.9
vertex -27.9 .4 6.6
vertex -26.5 2.3 6.7
endloop
endfacet
facet normal -.42 .73 .53
outer loop
vertex -28.2 5.7 20.4
vertex -26.1 6.5 21
vertex -26.5 13.6 11
endloop
endfacet
facet normal -.79 .54 .3
outer loop
vertex -28.2 5.7 20.4
vertex -26.5 13.6 11
vertex -27.9 12.1 10
endloop
endfacet
facet normal .42 -.73 -.53
outer loop
vertex -28.2 5.7 20.4
vertex -26.5 13.6 11
vertex -26.1 6.5 21
endloop
endfacet
facet normal .79 -.54 -.3
outer loop
vertex -28.2 5.7 20.4
vertex -27.9 12.1 10
vertex -26.5 13.6 11
endloop
endfacet
facet normal -.42 .37 .83
outer loop
vertex -28.2 9.7 24.6
vertex -26.1 10.1 25.5
vertex -26.5 21.3 20.3
endloop
endfacet
facet normal -.79 .32 .53
outer loop
vertex -28.2 9.7 24.6
vertex -26.5 21.3 20.3
vertex -27.9 20.5 18.7
endloop
endfacet
facet normal .42 -.37 -.83
outer loop
vertex -28.2 9.7 24.6
vertex -26.5 21.3 20.3
vertex -26.1 10.1 25.5
endloop
endfacet
facet normal .79 -.32 -.53
outer loop
vertex -28.2 9.7 24.6
vertex -27.9 20.5 18.7
vertex -26.5 21.3 20.3
endloop
endfacet
facet normal -.42 -.1 .9
outer loop
vertex -28.2 11.1 30.1
vertex -26.1 11.1 31.1
vertex -26.5 23.3 32.3
endloop
endfacet
facet normal -.79 .01 .62
outer loop
vertex -28.2 11.1 30.1
vertex -26.5 23.3 32.3
vertex -27.9 23.4 30.4
endloop
endfacet
facet normal .42 .1 -.9
outer loop
vertex -28.2 11.1 30.1
vertex -26.5 23.3 32.3
vertex -26.1 11.1 31.1
endloop
endfacet
facet normal .79 -.01 -.62
outer loop
vertex -28.2 11.1 30.1
vertex -27.9 23.4 30.4
vertex -26.5 23.3 32.3
endloop
endfacet
facet normal -.42 -.67 .61
outer loop
vertex -25.4 8.6 37.8
vertex -23.3 7.9 38.5
vertex -23.6 15.3 46.2
endloop
endfacet
facet normal -.79 -.39 .47
outer loop
vertex -25.4 8.6 37.8
vertex -23.6 15.3 46.2
vertex -25.1 16.6 44.9
endloop
endfacet
facet normal .42 .67 -.61
outer loop
vertex -25.4 8.6 37.8
vertex -23.6 15.3 46.2
vertex -23.3 7.9 38.5
endloop
endfacet
facet normal .79 .39 -.47
outer loop
vertex -25.4 8.6 37.8
vertex -25.1 16.6 44.9
vertex -23.6 15.3 46.2
endloop
endfacet
facet normal -.42 -.89 .2
outer loop
vertex -25.4 3.6 41
vertex -23.3 2.6 41.3
vertex -23.6 5.1 51.7
endloop
endfacet
facet normal -.79 -.58 .21
outer loop
vertex -25.4 3.6 41
vertex -23.6 5.1 51.7
vertex -25.1 6.9 51.2
endloop
endfacet
facet normal .42 .89 -.2
outer loop
vertex -25.4 3.6 41
vertex -23.6 5.1 51.7
vertex -23.3 2.6 41.3
endloop
endfacet
facet normal .79 .58 -.21
outer loop
vertex -25.4 3.6 41
vertex -25.1 6.9 51.2
vertex -23.6 5.1 51.7
endloop
endfacet
facet normal -.42 -.86 -.27
outer loop
vertex -25.4 -2.4 41.4
vertex -23.3 -3.4 41.1
vertex -23.6 -6.4 51.3
endloop
endfacet
facet normal -.79 -.61 -.1
outer loop
vertex -25.4 -2.4 41.4
vertex -23.6 -6.4 51.3
vertex -25.1 -4.6 51.8
endloop
endfacet
facet normal .42 .86 .27
outer loop
vertex -25.4 -2.4 41.4
vertex -23.6 -6.4 51.3
vertex -23.3 -3.4 41.1
endloop
endfacet
facet normal .79 .61 .1
outer loop
vertex -25.4 -2.4 41.4
vertex -25.1 -4.6 51.8
vertex -23.6 -6.4 51.3
endloop
endfacet
facet normal -.42 -.61 -.67
outer loop
vertex -25.4 -7.8 38.6
vertex -23.3 -8.5 37.9
vertex -23.6 -16.2 45.3
endloop
endfacet
facet normal -.79 -.47 -.39
outer loop
vertex -25.4 -7.8 38.6
vertex -23.6 -16.2 45.3
vertex -25.1 -14.9 46.6
endloop
endfacet
facet normal .42 .61 .67
outer loop
vertex -25.4 -7.8 38.6
vertex -23.6 -16.2 45.3
vertex -23.3 -8.5 37.9
endloop
endfacet
facet normal .79 .47 .39
outer loop
vertex -25.4 -7.8 38.6
vertex -25.1 -14.9 46.6
vertex -23.6 -16.2 45.3
endloop
endfacet
facet normal -.42 -.2 -.89
outer loop
vertex -25.4 -11 33.6
vertex -23.3 -11.3 32.6
vertex -23.6 -21.7 35.1
endloop
endfacet
facet normal -.79 -.21 -.58
outer loop
vertex -25.4 -11 33.6
vertex -23.6 -21.7 35.1
vertex -25.1 -21.2 36.9
endloop
endfacet
facet normal .42 .2 .89
outer loop
vertex -25.4 -11 33.6
vertex -23.6 -21.7 35.1
vertex -23.3 -11.3 32.6
endloop
endfacet
facet normal .79 .21 .58
outer loop
vertex -25.4 -11 33.6
vertex -25.1 -21.2 36.9
vertex -23.6 -21.7 35.1
endloop
endfacet
facet normal -.42 .27 -.86
outer loop
vertex -25.4 -11.4 27.6
vertex -23.3 -11.1 26.6
vertex -23.6 -21.3 23.6
endloop
endfacet
facet normal -.79 .1 -.61
outer loop
vertex -25.4 -11.4 27.6
vertex -23.6 -21.3 23.6
vertex -25.1 -21.8 25.4
endloop
endfacet
facet normal .42 -.27 .86
outer loop
vertex -25.4 -11.4 27.6
vertex -23.6 -21.3 23.6
vertex -23.3 -11.1 26.6
endloop
endfacet
facet normal .79 -.1 .61
outer loop
vertex -25.4 -11.4 27.6
vertex -25.1 -21.8 25.4
vertex -23.6 -21.3 23.6
endloop
endfacet
facet normal -.42 .67 -.61
outer loop
vertex -25.4 -8.6 22.2
vertex -23.3 -7.9 21.5
vertex -23.6 -15.3 13.8
endloop
endfacet
facet normal -.79 .39 -.47
outer loop
vertex -25.4 -8.6 22.2
vertex -23.6 -15.3 13.8
vertex -25.1 -16.6 15.1
endloop
endfacet
facet normal .42 -.67 .61
outer loop
vertex -25.4 -8.6 22.2
vertex -23.6 -15.3 13.8
vertex -23.3 -7.9 21.5
endloop
endfacet
facet normal .79 -.39 .47
outer loop
vertex -25.4 -8.6 22.2
vertex -25.1 -16.6 15.1
vertex -23.6 -15.3 13.8
endloop
endfacet
facet normal -.42 .89 -.2
outer loop
vertex -25.4 -3.6 19
vertex -23.3 -2.6 18.7
vertex -23.6 -5.1 8.3
endloop
endfacet
facet normal -.79 .58 -.21
outer loop
vertex -25.4 -3.6 19
vertex -23.6 -5.1 8.3
vertex -25.1 -6.9 8.8
endloop
endfacet
facet normal .42 -.89 .2
outer loop
vertex -25.4 -3.6 19
vertex -23.6 -5.1 8.3
vertex -23.3 -2.6 18.7
endloop
endfacet
facet normal .79 -.58 .21
outer loop
vertex -25.4 -3.6 19
vertex -25.1 -6.9 8.8
vertex -23.6 -5.1 8.3
endloop
endfacet
facet normal -.42 .86 .27
outer loop
vertex -25.4 2.4 18.6
vertex -23.3 3.4 18.9
vertex -23.6 6.4 8.7
endloop
endfacet
facet normal -.79 .61 .1
outer loop
vertex -25.4 2.4 18.6
vertex -23.6 6.4 8.7
vertex -25.1 4.6 8.2
endloop
endfacet
facet normal .42 -.86 -.27
outer loop
vertex -25.4 2.4 18.6
vertex -23.6 6.4 8.7
vertex -23.3 3.4 18.9
endloop
endfacet
facet normal .79 -.61 -.1
outer loop
vertex -25.4 2.4 18.6
vertex -25.1 4.6 8.2
vertex -23.6 6.4 8.7
endloop
endfacet
facet normal -.42 .61 .67
outer loop
vertex -25.4 7.8 21.4
vertex -23.3 8.5 22.1
vertex -23.6 16.2 14.7
endloop
endfacet
facet normal -.79 .47 .39
outer loop
vertex -25.4 7.8 21.4
vertex -23.6 16.2 14.7
vertex -25.1 14.9 13.4
endloop
endfacet
facet normal .42 -.61 -.67
outer loop
vertex -25.4 7.8 21.4
vertex -23.6 16.2 14.7
vertex -23.3 8.5 22.1
endloop
endfacet
facet normal .79 -.47 -.39
outer loop
vertex -25.4 7.8 21.4
vertex -25.1 14.9 13.4
vertex -23.6 16.2 14.7
endloop
endfacet
facet normal -.42 .2 .89
outer loop
vertex -25.4 11 26.4
vertex -23.3 11.3 27.4
vertex -23.6 21.7 24.9
endloop
endfacet
facet normal -.79 .21 .58
outer loop
vertex -25.4 11 26.4
vertex -23.6 21.7 24.9
vertex -25.1 21.2 23.1
endloop
endfacet
facet normal .42 -.2 -.89
outer loop
vertex -25.4 11 26.4
vertex -23.6 21.7 24.9
vertex -23.3 11.3 27.4
endloop
endfacet
facet normal .79 -.21 -.58
outer loop
vertex -25.4 11 26.4
vertex -25.1 21.2 23.1
vertex -23.6 21.7 24.9
endloop
endfacet
facet normal -.42 -.27 .86
outer loop
vertex -25.4 11.4 32.4
vertex -23.3 11.1 33.4
vertex -23.6 21.3 36.4
endloop
endfacet
facet normal -.79 -.1 .61
outer loop
vertex -25.4 11.4 32.4
vertex -23.6 21.3 36.4
vertex -25.1 21.8 34.6
endloop
endfacet
facet normal .42 .27 -.86
outer loop
vertex -25.4 11.4 32.4
vertex -23.6 21.3 36.4
vertex -23.3 11.1 33.4
endloop
endfacet
facet normal .79 .1 -.61
outer loop
vertex -25.4 11.4 32.4
vertex -25.1 21.8 34.6
vertex -23.6 21.3 36.4
endloop
endfacet
facet normal -.42 -.78 .46
outer loop
vertex -22.6 7.2 39.6
vertex -20.4 6.4 40.2
vertex -20.8 11.2 47.9
endloop
endfacet
facet normal -.79 -.47 .4
outer loop
vertex -22.6 7.2 39.6
vertex -20.8 11.2 47.9
vertex -22.2 12.7 46.9
endloop
endfacet
facet normal .42 .78 -.46
outer loop
vertex -22.6 7.2 39.6
vertex -20.8 11.2 47.9
vertex -20.4 6.4 40.2
endloop
endfacet
facet normal .79 .47 -.4
outer loop
vertex -22.6 7.2 39.6
vertex -22.2 12.7 46.9
vertex -20.8 11.2 47.9
endloop
endfacet
facet normal -.42 -.91 .01
outer loop
vertex -22.6 1.4 42
vertex -20.4 .4 42
vertex -20.8 .7 51.1
endloop
endfacet
facet normal -.79 -.61 .11
outer loop
vertex -22.6 1.4 42
vertex -20.8 .7 51.1
vertex -22.2 2.6 51
endloop
endfacet
facet normal .42 .91 -.01
outer loop
vertex -22.6 1.4 42
vertex -20.8 .7 51.1
vertex -20.4 .4 42
endloop
endfacet
facet normal .79 .61 -.11
outer loop
vertex -22.6 1.4 42
vertex -22.2 2.6 51
vertex -20.8 .7 51.1
endloop
endfacet
facet normal -.42 -.79 -.44
outer loop
vertex -22.6 -4.7 41.1
vertex -20.4 -5.6 40.6
vertex -20.8 -9.9 48.6
endloop
endfacet
facet normal -.79 -.58 -.21
outer loop
vertex -22.6 -4.7 41.1
vertex -20.8 -9.9 48.6
vertex -22.2 -8.2 49.4
endloop
endfacet
facet normal .42 .79 .44
outer loop
vertex -22.6 -4.7 41.1
vertex -20.8 -9.9 48.6
vertex -20.4 -5.6 40.6
endloop
endfacet
facet normal .79 .58 .21
outer loop
vertex -22.6 -4.7 41.1
vertex -22.2 -8.2 49.4
vertex -20.8 -9.9 48.6
endloop
endfacet
facet normal -.42 -.46 -.78
outer loop
vertex -22.6 -9.6 37.2
vertex -20.4 -10.2 36.4
vertex -20.8 -17.9 41.2
endloop
endfacet
facet normal -.79 -.4 -.47
outer loop
vertex -22.6 -9.6 37.2
vertex -20.8 -17.9 41.2
vertex -22.2 -16.9 42.7
endloop
endfacet
facet normal .42 .46 .78
outer loop
vertex -22.6 -9.6 37.2
vertex -20.8 -17.9 41.2
vertex -20.4 -10.2 36.4
endloop
endfacet
facet normal .79 .4 .47
outer loop
vertex -22.6 -9.6 37.2
vertex -22.2 -16.9 42.7
vertex -20.8 -17.9 41.2
endloop
endfacet
facet normal -.42 -.01 -.91
outer loop
vertex -22.6 -12 31.4
vertex -20.4 -12 30.4
vertex -20.8 -21.1 30.7
endloop
endfacet
facet normal -.79 -.11 -.61
outer loop
vertex -22.6 -12 31.4
vertex -20.8 -21.1 30.7
vertex -22.2 -21 32.6
endloop
endfacet
facet normal .42 .01 .91
outer loop
vertex -22.6 -12 31.4
vertex -20.8 -21.1 30.7
vertex -20.4 -12 30.4
endloop
endfacet
facet normal .79 .11 .61
outer loop
vertex -22.6 -12 31.4
vertex -22.2 -21 32.6
vertex -20.8 -21.1 30.7
endloop
endfacet
facet normal -.42 .44 -.79
outer loop
vertex -22.6 -11.1 25.3
vertex -20.4 -10.6 24.4
vertex -20.8 -18.6 20.1
endloop
endfacet
facet normal -.79 .21 -.58
outer loop
vertex -22.6 -11.1 25.3
vertex -20.8 -18.6 20.1
vertex -22.2 -19.4 21.8
endloop
endfacet
facet normal .42 -.44 .79
outer loop
vertex -22.6 -11.1 25.3
vertex -20.8 -18.6 20.1
vertex -20.4 -10.6 24.4
endloop
endfacet
facet normal .79 -.21 .58
outer loop
vertex -22.6 -11.1 25.3
vertex -22.2 -19.4 21.8
vertex -20.8 -18.6 20.1
endloop
endfacet
facet normal -.42 .78 -.46
outer loop
vertex -22.6 -7.2 20.4
vertex -20.4 -6.4 19.8
vertex -20.8 -11.2 12.1
endloop
endfacet
facet normal -.79 .47 -.4
outer loop
vertex -22.6 -7.2 20.4
vertex -20.8 -11.2 12.1
vertex -22.2 -12.7 13.1
endloop
endfacet
facet normal .42 -.78 .46
outer loop
vertex -22.6 -7.2 20.4
vertex -20.8 -11.2 12.1
vertex -20.4 -6.4 19.8
endloop
endfacet
facet normal .79 -.47 .4
outer loop
vertex -22.6 -7.2 20.4
vertex -22.2 -12.7 13.1
vertex -20.8 -11.2 12.1
endloop
endfacet
facet normal -.42 .91 -.01
outer loop
vertex -22.6 -1.4 18
vertex -20.4 -.4 18
vertex -20.8 -.7 8.9
endloop
endfacet
facet normal -.79 .61 -.11
outer loop
vertex -22.6 -1.4 18
vertex -20.8 -.7 8.9
vertex -22.2 -2.6 9
endloop
endfacet
facet normal .42 -.91 .01
outer loop
vertex -22.6 -1.4 18
vertex -20.8 -.7 8.9
vertex -20.4 -.4 18
endloop
endfacet
facet normal .79 -.61 .11
outer loop
vertex -22.6 -1.4 18
vertex -22.2 -2.6 9
vertex -20.8 -.7 8.9
endloop
endfacet
facet normal -.42 .79 .44
outer loop
vertex -22.6 4.7 18.9
vertex -20.4 5.6 19.4
vertex -20.8 9.9 11.4
endloop
endfacet
facet normal -.79 .58 .21
outer loop
vertex -22.6 4.7 18.9
vertex -20.8 9.9 11.4
vertex -22.2 8.2 10.6
endloop
endfacet
facet normal .42 -.79 -.44
outer loop
vertex -22.6 4.7 18.9
vertex -20.8 9.9 11.4
vertex -20.4 5.6 19.4
endloop
endfacet
facet normal .79 -.58 -.21
outer loop
vertex -22.6 4.7 18.9
vertex -22.2 8.2 10.6
vertex -20.8 9.9 11.4
endloop
endfacet
facet normal -.42 .46 .78
outer loop
vertex -22.6 9.6 22.8
vertex -20.4 10.2 23.6
vertex -20.8 17.9 18.8
endloop
endfacet
facet normal -.79 .4 .47
outer loop
vertex -22.6 9.6 22.8
vertex -20.8 17.9 18.8
vertex -22.2 16.9 17.3
endloop
endfacet
facet normal .42 -.46 -.78
outer loop
vertex -22.6 9.6 22.8
vertex -20.8 17.9 18.8
vertex -20.4 10.2 23.6
endloop
endfacet
facet normal .79 -.4 -.47
outer loop
vertex -22.6 9.6 22.8
vertex -22.2 16.9 17.3
vertex -20.8 17.9 18.8
endloop
endfacet
facet normal -.42 .01 .91
outer loop
vertex -22.6 12 28.6
vertex -20.4 12 29.6
vertex -20.8 21.1 29.3
endloop
endfacet
facet normal -.79 .11 .61
outer loop
vertex -22.6 12 28.6
vertex -20.8 21.1 29.3
vertex -22.2 21 27.4
endloop
endfacet
facet normal .42 -.01 -.91
outer loop
vertex -22.6 12 28.6
vertex -20.8 21.1 29.3
vertex -20.4 12 29.6
endloop
endfacet
facet normal .79 -.11 -.61
outer loop
vertex -22.6 12 28.6
vertex -22.2 21 27.4
vertex -20.8 21.1 29.3
endloop
endfacet
facet normal -.42 -.44 .79
outer loop
vertex -22.6 11.1 34.7
vertex -20.4 10.6 35.6
vertex -20.8 18.6 39.9
endloop
endfacet
facet normal -.79 -.21 .58
outer loop
vertex -22.6 11.1 34.7
vertex -20.8 18.6 39.9
vertex -22.2 19.4 38.2
endloop
endfacet
facet normal .42 .44 -.79
outer loop
vertex -22.6 11.1 34.7
vertex -20.8 18.6 39.9
vertex -20.4 10.6 35.6
endloop
endfacet
facet normal .79 .21 -.58
outer loop
vertex -22.6 11.1 34.7
vertex -22.2 19.4 38.2
vertex -20.8 18.6 39.9
endloop
endfacet
facet normal -.42 -.86 .29
outer loop
vertex -19.7 5.4 41.1
vertex -17.6 4.5 41.5
vertex -17.9 7.1 48.6
endloop
endfacet
facet normal -.79 -.54 .31
outer loop
vertex -19.7 5.4 41.1
vertex -17.9 7.1 48.6
vertex -19.4 8.8 47.9
endloop
endfacet
facet normal .42 .86 -.29
outer loop
vertex -19.7 5.4 41.1
vertex -17.9 7.1 48.6
vertex -17.6 4.5 41.5
endloop
endfacet
facet normal .79 .54 -.31
outer loop
vertex -19.7 5.4 41.1
vertex -19.4 8.8 47.9
vertex -17.9 7.1 48.6
endloop
endfacet
facet normal -.42 -.89 -.17
outer loop
vertex -19.7 -.9 42.3
vertex -17.6 -1.9 42.2
vertex -17.9 -3.2 49.7
endloop
endfacet
facet normal -.79 -.62 0
outer loop
vertex -19.7 -.9 42.3
vertex -17.9 -3.2 49.7
vertex -19.4 -1.4 49.9
endloop
endfacet
facet normal .42 .89 .17
outer loop
vertex -19.7 -.9 42.3
vertex -17.9 -3.2 49.7
vertex -17.6 -1.9 42.2
endloop
endfacet
facet normal .79 .62 0
outer loop
vertex -19.7 -.9 42.3
vertex -19.4 -1.4 49.9
vertex -17.9 -3.2 49.7
endloop
endfacet
facet normal -.42 -.68 -.6
outer loop
vertex -19.7 -7 40.2
vertex -17.6 -7.8 39.6
vertex -17.9 -12.6 45.4
endloop
endfacet
facet normal -.79 -.54 -.31
outer loop
vertex -19.7 -7 40.2
vertex -17.9 -12.6 45.4
vertex -19.4 -11.1 46.5
endloop
endfacet
facet normal .42 .68 .6
outer loop
vertex -19.7 -7 40.2
vertex -17.9 -12.6 45.4
vertex -17.6 -7.8 39.6
endloop
endfacet
facet normal .79 .54 .31
outer loop
vertex -19.7 -7 40.2
vertex -19.4 -11.1 46.5
vertex -17.9 -12.6 45.4
endloop
endfacet
facet normal -.42 -.29 -.86
outer loop
vertex -19.7 -11.1 35.4
vertex -17.6 -11.5 34.5
vertex -17.9 -18.6 37.1
endloop
endfacet
facet normal -.79 -.31 -.54
outer loop
vertex -19.7 -11.1 35.4
vertex -17.9 -18.6 37.1
vertex -19.4 -17.9 38.8
endloop
endfacet
facet normal .42 .29 .86
outer loop
vertex -19.7 -11.1 35.4
vertex -17.9 -18.6 37.1
vertex -17.6 -11.5 34.5
endloop
endfacet
facet normal .79 .31 .54
outer loop
vertex -19.7 -11.1 35.4
vertex -19.4 -17.9 38.8
vertex -17.9 -18.6 37.1
endloop
endfacet
facet normal -.42 .17 -.89
outer loop
vertex -19.7 -12.3 29.1
vertex -17.6 -12.2 28.1
vertex -17.9 -19.7 26.8
endloop
endfacet
facet normal -.79 0 -.62
outer loop
vertex -19.7 -12.3 29.1
vertex -17.9 -19.7 26.8
vertex -19.4 -19.9 28.6
endloop
endfacet
facet normal .42 -.17 .89
outer loop
vertex -19.7 -12.3 29.1
vertex -17.9 -19.7 26.8
vertex -17.6 -12.2 28.1
endloop
endfacet
facet normal .79 0 .62
outer loop
vertex -19.7 -12.3 29.1
vertex -19.4 -19.9 28.6
vertex -17.9 -19.7 26.8
endloop
endfacet
facet normal -.42 .6 -.68
outer loop
vertex -19.7 -10.2 23
vertex -17.6 -9.6 22.2
vertex -17.9 -15.4 17.4
endloop
endfacet
facet normal -.79 .31 -.54
outer loop
vertex -19.7 -10.2 23
vertex -17.9 -15.4 17.4
vertex -19.4 -16.5 18.9
endloop
endfacet
facet normal .42 -.6 .68
outer loop
vertex -19.7 -10.2 23
vertex -17.9 -15.4 17.4
vertex -17.6 -9.6 22.2
endloop
endfacet
facet normal .79 -.31 .54
outer loop
vertex -19.7 -10.2 23
vertex -19.4 -16.5 18.9
vertex -17.9 -15.4 17.4
endloop
endfacet
facet normal -.42 .86 -.29
outer loop
vertex -19.7 -5.4 18.9
vertex -17.6 -4.5 18.5
vertex -17.9 -7.1 11.4
endloop
endfacet
facet normal -.79 .54 -.31
outer loop
vertex -19.7 -5.4 18.9
vertex -17.9 -7.1 11.4
vertex -19.4 -8.8 12.1
endloop
endfacet
facet normal .42 -.86 .29
outer loop
vertex -19.7 -5.4 18.9
vertex -17.9 -7.1 11.4
vertex -17.6 -4.5 18.5
endloop
endfacet
facet normal .79 -.54 .31
outer loop
vertex -19.7 -5.4 18.9
vertex -19.4 -8.8 12.1
vertex -17.9 -7.1 11.4
endloop
endfacet
facet normal -.42 .89 .17
outer loop
vertex -19.7 .9 17.7
vertex -17.6 1.9 17.8
vertex -17.9 3.2 10.3
endloop
endfacet
facet normal -.79 .62 0
outer loop
vertex -19.7 .9 17.7
vertex -17.9 3.2 10.3
vertex -19.4 1.4 10.1
endloop
endfacet
facet normal .42 -.89 -.17
outer loop
vertex -19.7 .9 17.7
vertex -17.9 3.2 10.3
vertex -17.6 1.9 17.8
endloop
endfacet
facet normal .79 -.62 0
outer loop
vertex -19.7 .9 17.7
vertex -19.4 1.4 10.1
vertex -17.9 3.2 10.3
endloop
endfacet
facet normal -.42 .68 .6
outer loop
vertex -19.7 7 19.8
vertex -17.6 7.8 20.4
vertex -17.9 12.6 14.6
endloop
endfacet
facet normal -.79 .54 .31
outer loop
vertex -19.7 7 19.8
vertex -17.9 12.6 14.6
vertex -19.4 11.1 13.5
endloop
endfacet
facet normal .42 -.68 -.6
outer loop
vertex -19.7 7 19.8
vertex -17.9 12.6 14.6
vertex -17.6 7.8 20.4
endloop
endfacet
facet normal .79 -.54 -.31
outer loop
vertex -19.7 7 19.8
vertex -19.4 11.1 13.5
vertex -17.9 12.6 14.6
endloop
endfacet
facet normal -.42 .29 .86
outer loop
vertex -19.7 11.1 24.6
vertex -17.6 11.5 25.5
vertex -17.9 18.6 22.9
endloop
endfacet
facet normal -.79 .31 .54
outer loop
vertex -19.7 11.1 24.6
vertex -17.9 18.6 22.9
vertex -19.4 17.9 21.2
endloop
endfacet
facet normal .42 -.29 -.86
outer loop
vertex -19.7 11.1 24.6
vertex -17.9 18.6 22.9
vertex -17.6 11.5 25.5
endloop
endfacet
facet normal .79 -.31 -.54
outer loop
vertex -19.7 11.1 24.6
vertex -19.4 17.9 21.2
vertex -17.9 18.6 22.9
endloop
endfacet
facet normal -.42 -.17 .89
outer loop
vertex -19.7 12.3 30.9
vertex -17.6 12.2 31.9
vertex -17.9 19.7 33.2
endloop
endfacet
facet normal -.79 0 .62
outer loop
vertex -19.7 12.3 30.9
vertex -17.9 19.7 33.2
vertex -19.4 19.9 31.4
endloop
endfacet
facet normal .42 .17 -.89
outer loop
vertex -19.7 12.3 30.9
vertex -17.9 19.7 33.2
vertex -17.6 12.2 31.9
endloop
endfacet
facet normal .79 0 -.62
outer loop
vertex -19.7 12.3 30.9
vertex -19.4 19.9 31.4
vertex -17.9 19.7 33.2
endloop
endfacet
facet normal -.42 -.6 .68
outer loop
vertex -19.7 10.2 37
vertex -17.6 9.6 37.8
vertex -17.9 15.4 42.6
endloop
endfacet
facet normal -.79 -.31 .54
outer loop
vertex -19.7 10.2 37
vertex -17.9 15.4 42.6
vertex -19.4 16.5 41.1
endloop
endfacet
facet normal .42 .6 -.68
outer loop
vertex -19.7 10.2 37
vertex -17.9 15.4 42.6
vertex -17.6 9.6 37.8
endloop
endfacet
facet normal .79 .31 -.54
outer loop
vertex -19.7 10.2 37
vertex -19.4 16.5 41.1
vertex -17.9 15.4 42.6
endloop
endfacet
facet normal -.42 -.9 .11
outer loop
vertex -16.9 3.2 42.2
vertex -14.8 2.2 42.4
vertex -15.1 3.1 48.5
endloop
endfacet
facet normal -.78 -.58 .22
outer loop
vertex -16.9 3.2 42.2
vertex -15.1 3.1 48.5
vertex -16.5 4.9 48.1
endloop
endfacet
facet normal .42 .9 -.11
outer loop
vertex -16.9 3.2 42.2
vertex -15.1 3.1 48.5
vertex -14.8 2.2 42.4
endloop
endfacet
facet normal .78 .58 -.22
outer loop
vertex -16.9 3.2 42.2
vertex -16.5 4.9 48.1
vertex -15.1 3.1 48.5
endloop
endfacet
facet normal -.42 -.83 -.36
outer loop
vertex -16.9 -3.4 42.2
vertex -14.8 -4.3 41.9
vertex -15.1 -6.6 47.6
endloop
endfacet
facet normal -.78 -.61 -.1
outer loop
vertex -16.9 -3.4 42.2
vertex -15.1 -6.6 47.6
vertex -16.5 -4.8 48.2
endloop
endfacet
facet normal .42 .83 .36
outer loop
vertex -16.9 -3.4 42.2
vertex -15.1 -6.6 47.6
vertex -14.8 -4.3 41.9
endloop
endfacet
facet normal .78 .61 .1
outer loop
vertex -16.9 -3.4 42.2
vertex -16.5 -4.8 48.2
vertex -15.1 -6.6 47.6
endloop
endfacet
facet normal -.42 -.54 -.73
outer loop
vertex -16.9 -9 38.9
vertex -14.8 -9.7 38.1
vertex -15.1 -14.5 41.9
endloop
endfacet
facet normal -.78 -.48 -.4
outer loop
vertex -16.9 -9 38.9
vertex -15.1 -14.5 41.9
vertex -16.5 -13.3 43.3
endloop
endfacet
facet normal .42 .54 .73
outer loop
vertex -16.9 -9 38.9
vertex -15.1 -14.5 41.9
vertex -14.8 -9.7 38.1
endloop
endfacet
facet normal .78 .48 .4
outer loop
vertex -16.9 -9 38.9
vertex -16.5 -13.3 43.3
vertex -15.1 -14.5 41.9
endloop
endfacet
facet normal -.42 -.11 -.9
outer loop
vertex -16.9 -12.2 33.2
vertex -14.8 -12.4 32.2
vertex -15.1 -18.5 33.1
endloop
endfacet
facet normal -.78 -.22 -.58
outer loop
vertex -16.9 -12.2 33.2
vertex -15.1 -18.5 33.1
vertex -16.5 -18.1 34.9
endloop
endfacet
facet normal .42 .11 .9
outer loop
vertex -16.9 -12.2 33.2
vertex -15.1 -18.5 33.1
vertex -14.8 -12.4 32.2
endloop
endfacet
facet normal .78 .22 .58
outer loop
vertex -16.9 -12.2 33.2
vertex -16.5 -18.1 34.9
vertex -15.1 -18.5 33.1
endloop
endfacet
facet normal -.42 .36 -.83
outer loop
vertex -16.9 -12.2 26.6
vertex -14.8 -11.9 25.7
vertex -15.1 -17.6 23.4
endloop
endfacet
facet normal -.78 .1 -.61
outer loop
vertex -16.9 -12.2 26.6
vertex -15.1 -17.6 23.4
vertex -16.5 -18.2 25.2
endloop
endfacet
facet normal .42 -.36 .83
outer loop
vertex -16.9 -12.2 26.6
vertex -15.1 -17.6 23.4
vertex -14.8 -11.9 25.7
endloop
endfacet
facet normal .78 -.1 .61
outer loop
vertex -16.9 -12.2 26.6
vertex -16.5 -18.2 25.2
vertex -15.1 -17.6 23.4
endloop
endfacet
facet normal -.42 .73 -.54
outer loop
vertex -16.9 -8.9 21
vertex -14.8 -8.1 20.3
vertex -15.1 -11.9 15.5
endloop
endfacet
facet normal -.78 .4 -.48
outer loop
vertex -16.9 -8.9 21
vertex -15.1 -11.9 15.5
vertex -16.5 -13.3 16.7
endloop
endfacet
facet normal .42 -.73 .54
outer loop
vertex -16.9 -8.9 21
vertex -15.1 -11.9 15.5
vertex -14.8 -8.1 20.3
endloop
endfacet
facet normal .78 -.4 .48
outer loop
vertex -16.9 -8.9 21
vertex -16.5 -13.3 16.7
vertex -15.1 -11.9 15.5
endloop
endfacet
facet normal -.42 .9 -.11
outer loop
vertex -16.9 -3.2 17.8
vertex -14.8 -2.2 17.6
vertex -15.1 -3.1 11.5
endloop
endfacet
facet normal -.78 .58 -.22
outer loop
vertex -16.9 -3.2 17.8
vertex -15.1 -3.1 11.5
vertex -16.5 -4.9 11.9
endloop
endfacet
facet normal .42 -.9 .11
outer loop
vertex -16.9 -3.2 17.8
vertex -15.1 -3.1 11.5
vertex -14.8 -2.2 17.6
endloop
endfacet
facet normal .78 -.58 .22
outer loop
vertex -16.9 -3.2 17.8
vertex -16.5 -4.9 11.9
vertex -15.1 -3.1 11.5
endloop
endfacet
facet normal -.42 .83 .36
outer loop
vertex -16.9 3.4 17.8
vertex -14.8 4.3 18.1
vertex -15.1 6.6 12.4
endloop
endfacet
facet normal -.78 .61 .1
outer loop
vertex -16.9 3.4 17.8
vertex -15.1 6.6 12.4
vertex -16.5 4.8 11.8
endloop
endfacet
facet normal .42 -.83 -.36
outer loop
vertex -16.9 3.4 17.8
vertex -15.1 6.6 12.4
vertex -14.8 4.3 18.1
endloop
endfacet
facet normal .78 -.61 -.1
outer loop
vertex -16.9 3.4 17.8
vertex -16.5 4.8 11.8
vertex -15.1 6.6 12.4
endloop
endfacet
facet normal -.42 .54 .73
outer loop
vertex -16.9 9 21.1
vertex -14.8 9.7 21.9
vertex -15.1 14.5 18.1
endloop
endfacet
facet normal -.78 .48 .4
outer loop
vertex -16.9 9 21.1
vertex -15.1 14.5 18.1
vertex -16.5 13.3 16.7
endloop
endfacet
facet normal .42 -.54 -.73
outer loop
vertex -16.9 9 21.1
vertex -15.1 14.5 18.1
vertex -14.8 9.7 21.9
endloop
endfacet
facet normal .78 -.48 -.4
outer loop
vertex -16.9 9 21.1
vertex -16.5 13.3 16.7
vertex -15.1 14.5 18.1
endloop
endfacet
facet normal -.42 .11 .9
outer loop
vertex -16.9 12.2 26.8
vertex -14.8 12.4 27.8
vertex -15.1 18.5 26.9
endloop
endfacet
facet normal -.78 .22 .58
outer loop
vertex -16.9 12.2 26.8
vertex -15.1 18.5 26.9
vertex -16.5 18.1 25.1
endloop
endfacet
facet normal .42 -.11 -.9
outer loop
vertex -16.9 12.2 26.8
vertex -15.1 18.5 26.9
vertex -14.8 12.4 27.8
endloop
endfacet
facet normal .78 -.22 -.58
outer loop
vertex -16.9 12.2 26.8
vertex -16.5 18.1 25.1
vertex -15.1 18.5 26.9
endloop
endfacet
facet normal -.42 -.36 .83
outer loop
vertex -16.9 12.2 33.4
vertex -14.8 11.9 34.3
vertex -15.1 17.6 36.6
endloop
endfacet
facet normal -.78 -.1 .61
outer loop
vertex -16.9 12.2 33.4
vertex -15.1 17.6 36.6
vertex -16.5 18.2 34.8
endloop
endfacet
facet normal .42 .36 -.83
outer loop
vertex -16.9 12.2 33.4
vertex -15.1 17.6 36.6
vertex -14.8 11.9 34.3
endloop
endfacet
facet normal .78 .1 -.61
outer loop
vertex -16.9 12.2 33.4
vertex -16.5 18.2 34.8
vertex -15.1 17.6 36.6
endloop
endfacet
facet normal -.42 -.73 .54
outer loop
vertex -16.9 8.9 39
vertex -14.8 8.1 39.7
vertex -15.1 11.9 44.5
endloop
endfacet
facet normal -.78 -.4 .48
outer loop
vertex -16.9 8.9 39
vertex -15.1 11.9 44.5
vertex -16.5 13.3 43.3
endloop
endfacet
facet normal .42 .73 -.54
outer loop
vertex -16.9 8.9 39
vertex -15.1 11.9 44.5
vertex -14.8 8.1 39.7
endloop
endfacet
facet normal .78 .4 -.48
outer loop
vertex -16.9 8.9 39
vertex -16.5 13.3 43.3
vertex -15.1 11.9 44.5
endloop
endfacet
facet normal -.42 -.9 -.09
outer loop
vertex -14.1 .8 42.8
vertex -11.9 -.2 42.8
vertex -12.3 -.6 47.7
endloop
endfacet
facet normal -.78 -.61 .12
outer loop
vertex -14.1 .8 42.8
vertex -12.3 -.6 47.7
vertex -13.7 1.3 47.7
endloop
endfacet
facet normal .42 .9 .09
outer loop
vertex -14.1 .8 42.8
vertex -12.3 -.6 47.7
vertex -11.9 -.2 42.8
endloop
endfacet
facet normal .78 .61 -.12
outer loop
vertex -14.1 .8 42.8
vertex -13.7 1.3 47.7
vertex -12.3 -.6 47.7
endloop
endfacet
facet normal -.42 -.74 -.53
outer loop
vertex -14.1 -5.7 41.4
vertex -11.9 -6.6 41
vertex -12.3 -9.3 45.1
endloop
endfacet
facet normal -.78 -.59 -.2
outer loop
vertex -14.1 -5.7 41.4
vertex -12.3 -9.3 45.1
vertex -13.7 -7.7 45.9
endloop
endfacet
facet normal .42 .74 .53
outer loop
vertex -14.1 -5.7 41.4
vertex -12.3 -9.3 45.1
vertex -11.9 -6.6 41
endloop
endfacet
facet normal .78 .59 .2
outer loop
vertex -14.1 -5.7 41.4
vertex -13.7 -7.7 45.9
vertex -12.3 -9.3 45.1
endloop
endfacet
facet normal -.42 -.37 -.83
outer loop
vertex -14.1 -10.7 37
vertex -11.9 -11.2 36.2
vertex -12.3 -15.6 38.4
endloop
endfacet
facet normal -.78 -.41 -.47
outer loop
vertex -14.1 -10.7 37
vertex -12.3 -15.6 38.4
vertex -13.7 -14.6 40
endloop
endfacet
facet normal .42 .37 .83
outer loop
vertex -14.1 -10.7 37
vertex -12.3 -15.6 38.4
vertex -11.9 -11.2 36.2
endloop
endfacet
facet normal .78 .41 .47
outer loop
vertex -14.1 -10.7 37
vertex -13.7 -14.6 40
vertex -12.3 -15.6 38.4
endloop
endfacet
facet normal -.42 .09 -.9
outer loop
vertex -14.1 -12.8 30.8
vertex -11.9 -12.8 29.8
vertex -12.3 -17.7 29.4
endloop
endfacet
facet normal -.78 -.12 -.61
outer loop
vertex -14.1 -12.8 30.8
vertex -12.3 -17.7 29.4
vertex -13.7 -17.7 31.3
endloop
endfacet
facet normal .42 -.09 .9
outer loop
vertex -14.1 -12.8 30.8
vertex -12.3 -17.7 29.4
vertex -11.9 -12.8 29.8
endloop
endfacet
facet normal .78 .12 .61
outer loop
vertex -14.1 -12.8 30.8
vertex -13.7 -17.7 31.3
vertex -12.3 -17.7 29.4
endloop
endfacet
facet normal -.42 .53 -.74
outer loop
vertex -14.1 -11.4 24.3
vertex -11.9 -11 23.4
vertex -12.3 -15.1 20.7
endloop
endfacet
facet normal -.78 .2 -.59
outer loop
vertex -14.1 -11.4 24.3
vertex -12.3 -15.1 20.7
vertex -13.7 -15.9 22.3
endloop
endfacet
facet normal .42 -.53 .74
outer loop
vertex -14.1 -11.4 24.3
vertex -12.3 -15.1 20.7
vertex -11.9 -11 23.4
endloop
endfacet
facet normal .78 -.2 .59
outer loop
vertex -14.1 -11.4 24.3
vertex -13.7 -15.9 22.3
vertex -12.3 -15.1 20.7
endloop
endfacet
facet normal -.42 .83 -.37
outer loop
vertex -14.1 -7 19.3
vertex -11.9 -6.2 18.8
vertex -12.3 -8.4 14.4
endloop
endfacet
facet normal -.78 .47 -.41
outer loop
vertex -14.1 -7 19.3
vertex -12.3 -8.4 14.4
vertex -13.7 -10 15.4
endloop
endfacet
facet normal .42 -.83 .37
outer loop
vertex -14.1 -7 19.3
vertex -12.3 -8.4 14.4
vertex -11.9 -6.2 18.8
endloop
endfacet
facet normal .78 -.47 .41
outer loop
vertex -14.1 -7 19.3
vertex -13.7 -10 15.4
vertex -12.3 -8.4 14.4
endloop
endfacet
facet normal -.42 .9 .09
outer loop
vertex -14.1 -.8 17.2
vertex -11.9 .2 17.2
vertex -12.3 .6 12.3
endloop
endfacet
facet normal -.78 .61 -.12
outer loop
vertex -14.1 -.8 17.2
vertex -12.3 .6 12.3
vertex -13.7 -1.3 12.3
endloop
endfacet
facet normal .42 -.9 -.09
outer loop
vertex -14.1 -.8 17.2
vertex -12.3 .6 12.3
vertex -11.9 .2 17.2
endloop
endfacet
facet normal .78 -.61 .12
outer loop
vertex -14.1 -.8 17.2
vertex -13.7 -1.3 12.3
vertex -12.3 .6 12.3
endloop
endfacet
facet normal -.42 .74 .53
outer loop
vertex -14.1 5.7 18.6
vertex -11.9 6.6 19
vertex -12.3 9.3 14.9
endloop
endfacet
facet normal -.78 .59 .2
outer loop
vertex -14.1 5.7 18.6
vertex -12.3 9.3 14.9
vertex -13.7 7.7 14.1
endloop
endfacet
facet normal .42 -.74 -.53
outer loop
vertex -14.1 5.7 18.6
vertex -12.3 9.3 14.9
vertex -11.9 6.6 19
endloop
endfacet
facet normal .78 -.59 -.2
outer loop
vertex -14.1 5.7 18.6
vertex -13.7 7.7 14.1
vertex -12.3 9.3 14.9
endloop
endfacet
facet normal -.42 .37 .83
outer loop
vertex -14.1 10.7 23
vertex -11.9 11.2 23.8
vertex -12.3 15.6 21.6
endloop
endfacet
facet normal -.78 .41 .47
outer loop
vertex -14.1 10.7 23
vertex -12.3 15.6 21.6
vertex -13.7 14.6 20
endloop
endfacet
facet normal .42 -.37 -.83
outer loop
vertex -14.1 10.7 23
vertex -12.3 15.6 21.6
vertex -11.9 11.2 23.8
endloop
endfacet
facet normal .78 -.41 -.47
outer loop
vertex -14.1 10.7 23
vertex -13.7 14.6 20
vertex -12.3 15.6 21.6
endloop
endfacet
facet normal -.42 -.09 .9
outer loop
vertex -14.1 12.8 29.2
vertex -11.9 12.8 30.2
vertex -12.3 17.7 30.6
endloop
endfacet
facet normal -.78 .12 .61
outer loop
vertex -14.1 12.8 29.2
vertex -12.3 17.7 30.6
vertex -13.7 17.7 28.7
endloop
endfacet
facet normal .42 .09 -.9
outer loop
vertex -14.1 12.8 29.2
vertex -12.3 17.7 30.6
vertex -11.9 12.8 30.2
endloop
endfacet
facet normal .78 -.12 -.61
outer loop
vertex -14.1 12.8 29.2
vertex -13.7 17.7 28.7
vertex -12.3 17.7 30.6
endloop
endfacet
facet normal -.42 -.53 .74
outer loop
vertex -14.1 11.4 35.7
vertex -11.9 11 36.6
vertex -12.3 15.1 39.3
endloop
endfacet
facet normal -.78 -.2 .59
outer loop
vertex -14.1 11.4 35.7
vertex -12.3 15.1 39.3
vertex -13.7 15.9 37.7
endloop
endfacet
facet normal .42 .53 -.74
outer loop
vertex -14.1 11.4 35.7
vertex -12.3 15.1 39.3
vertex -11.9 11 36.6
endloop
endfacet
facet normal .78 .2 -.59
outer loop
vertex -14.1 11.4 35.7
vertex -13.7 15.9 37.7
vertex -12.3 15.1 39.3
endloop
endfacet
facet normal -.42 -.83 .37
outer loop
vertex -14.1 7 40.7
vertex -11.9 6.2 41.2
vertex -12.3 8.4 45.6
endloop
endfacet
facet normal -.78 -.47 .41
outer loop
vertex -14.1 7 40.7
vertex -12.3 8.4 45.6
vertex -13.7 10 44.6
endloop
endfacet
facet normal .42 .83 -.37
outer loop
vertex -14.1 7 40.7
vertex -12.3 8.4 45.6
vertex -11.9 6.2 41.2
endloop
endfacet
facet normal .78 .47 -.41
outer loop
vertex -14.1 7 40.7
vertex -13.7 10 44.6
vertex -12.3 8.4 45.6
endloop
endfacet
facet normal -.42 -.86 -.29
outer loop
vertex -11.2 -1.7 42.8
vertex -9.1 -2.7 42.6
vertex -9.4 -3.8 46.3
endloop
endfacet
facet normal -.78 -.62 .03
outer loop
vertex -11.2 -1.7 42.8
vertex -9.4 -3.8 46.3
vertex -10.9 -2 46.6
endloop
endfacet
facet normal .42 .86 .29
outer loop
vertex -11.2 -1.7 42.8
vertex -9.4 -3.8 46.3
vertex -9.1 -2.7 42.6
endloop
endfacet
facet normal .78 .62 -.03
outer loop
vertex -11.2 -1.7 42.8
vertex -10.9 -2 46.6
vertex -9.4 -3.8 46.3
endloop
endfacet
facet normal -.42 -.6 -.68
outer loop
vertex -11.2 -7.9 40.2
vertex -9.1 -8.6 39.5
vertex -9.4 -11.4 42.2
endloop
endfacet
facet normal -.78 -.56 -.29
outer loop
vertex -11.2 -7.9 40.2
vertex -9.4 -11.4 42.2
vertex -10.9 -10 43.4
endloop
endfacet
facet normal .42 .6 .68
outer loop
vertex -11.2 -7.9 40.2
vertex -9.4 -11.4 42.2
vertex -9.1 -8.6 39.5
endloop
endfacet
facet normal .78 .56 .29
outer loop
vertex -11.2 -7.9 40.2
vertex -10.9 -10 43.4
vertex -9.4 -11.4 42.2
endloop
endfacet
facet normal -.42 -.18 -.89
outer loop
vertex -11.2 -11.9 34.9
vertex -9.1 -12.2 34
vertex -9.4 -16 34.9
endloop
endfacet
facet normal -.78 -.34 -.53
outer loop
vertex -11.2 -11.9 34.9
vertex -9.4 -16 34.9
vertex -10.9 -15.4 36.6
endloop
endfacet
facet normal .42 .18 .89
outer loop
vertex -11.2 -11.9 34.9
vertex -9.4 -16 34.9
vertex -9.1 -12.2 34
endloop
endfacet
facet normal .78 .34 .53
outer loop
vertex -11.2 -11.9 34.9
vertex -10.9 -15.4 36.6
vertex -9.4 -16 34.9
endloop
endfacet
facet normal -.42 .29 -.86
outer loop
vertex -11.2 -12.8 28.3
vertex -9.1 -12.6 27.3
vertex -9.4 -16.3 26.2
endloop
endfacet
facet normal -.78 -.03 -.62
outer loop
vertex -11.2 -12.8 28.3
vertex -9.4 -16.3 26.2
vertex -10.9 -16.6 28
endloop
endfacet
facet normal .42 -.29 .86
outer loop
vertex -11.2 -12.8 28.3
vertex -9.4 -16.3 26.2
vertex -9.1 -12.6 27.3
endloop
endfacet
facet normal .78 .03 .62
outer loop
vertex -11.2 -12.8 28.3
vertex -10.9 -16.6 28
vertex -9.4 -16.3 26.2
endloop
endfacet
facet normal -.42 .68 -.6
outer loop
vertex -11.2 -10.2 22.1
vertex -9.1 -9.5 21.4
vertex -9.4 -12.2 18.6
endloop
endfacet
facet normal -.78 .29 -.56
outer loop
vertex -11.2 -10.2 22.1
vertex -9.4 -12.2 18.6
vertex -10.9 -13.4 20
endloop
endfacet
facet normal .42 -.68 .6
outer loop
vertex -11.2 -10.2 22.1
vertex -9.4 -12.2 18.6
vertex -9.1 -9.5 21.4
endloop
endfacet
facet normal .78 -.29 .56
outer loop
vertex -11.2 -10.2 22.1
vertex -10.9 -13.4 20
vertex -9.4 -12.2 18.6
endloop
endfacet
facet normal -.42 .89 -.18
outer loop
vertex -11.2 -4.9 18.1
vertex -9.1 -4 17.8
vertex -9.4 -4.9 14
endloop
endfacet
facet normal -.78 .53 -.34
outer loop
vertex -11.2 -4.9 18.1
vertex -9.4 -4.9 14
vertex -10.9 -6.6 14.6
endloop
endfacet
facet normal .42 -.89 .18
outer loop
vertex -11.2 -4.9 18.1
vertex -9.4 -4.9 14
vertex -9.1 -4 17.8
endloop
endfacet
facet normal .78 -.53 .34
outer loop
vertex -11.2 -4.9 18.1
vertex -10.9 -6.6 14.6
vertex -9.4 -4.9 14
endloop
endfacet
facet normal -.42 .86 .29
outer loop
vertex -11.2 1.7 17.2
vertex -9.1 2.7 17.4
vertex -9.4 3.8 13.7
endloop
endfacet
facet normal -.78 .62 -.03
outer loop
vertex -11.2 1.7 17.2
vertex -9.4 3.8 13.7
vertex -10.9 2 13.4
endloop
endfacet
facet normal .42 -.86 -.29
outer loop
vertex -11.2 1.7 17.2
vertex -9.4 3.8 13.7
vertex -9.1 2.7 17.4
endloop
endfacet
facet normal .78 -.62 .03
outer loop
vertex -11.2 1.7 17.2
vertex -10.9 2 13.4
vertex -9.4 3.8 13.7
endloop
endfacet
facet normal -.42 .6 .68
outer loop
vertex -11.2 7.9 19.8
vertex -9.1 8.6 20.5
vertex -9.4 11.4 17.8
endloop
endfacet
facet normal -.78 .56 .29
outer loop
vertex -11.2 7.9 19.8
vertex -9.4 11.4 17.8
vertex -10.9 10 16.6
endloop
endfacet
facet normal .42 -.6 -.68
outer loop
vertex -11.2 7.9 19.8
vertex -9.4 11.4 17.8
vertex -9.1 8.6 20.5
endloop
endfacet
facet normal .78 -.56 -.29
outer loop
vertex -11.2 7.9 19.8
vertex -10.9 10 16.6
vertex -9.4 11.4 17.8
endloop
endfacet
facet normal -.42 .18 .89
outer loop
vertex -11.2 11.9 25.1
vertex -9.1 12.2 26
vertex -9.4 16 25.1
endloop
endfacet
facet normal -.78 .34 .53
outer loop
vertex -11.2 11.9 25.1
vertex -9.4 16 25.1
vertex -10.9 15.4 23.4
endloop
endfacet
facet normal .42 -.18 -.89
outer loop
vertex -11.2 11.9 25.1
vertex -9.4 16 25.1
vertex -9.1 12.2 26
endloop
endfacet
facet normal .78 -.34 -.53
outer loop
vertex -11.2 11.9 25.1
vertex -10.9 15.4 23.4
vertex -9.4 16 25.1
endloop
endfacet
facet normal -.42 -.29 .86
outer loop
vertex -11.2 12.8 31.7
vertex -9.1 12.6 32.7
vertex -9.4 16.3 33.8
endloop
endfacet
facet normal -.78 .03 .62
outer loop
vertex -11.2 12.8 31.7
vertex -9.4 16.3 33.8
vertex -10.9 16.6 32
endloop
endfacet
facet normal .42 .29 -.86
outer loop
vertex -11.2 12.8 31.7
vertex -9.4 16.3 33.8
vertex -9.1 12.6 32.7
endloop
endfacet
facet normal .78 -.03 -.62
outer loop
vertex -11.2 12.8 31.7
vertex -10.9 16.6 32
vertex -9.4 16.3 33.8
endloop
endfacet
facet normal -.42 -.68 .6
outer loop
vertex -11.2 10.2 37.9
vertex -9.1 9.5 38.6
vertex -9.4 12.2 41.4
endloop
endfacet
facet normal -.78 -.29 .56
outer loop
vertex -11.2 10.2 37.9
vertex -9.4 12.2 41.4
vertex -10.9 13.4 40
endloop
endfacet
facet normal .42 .68 -.6
outer loop
vertex -11.2 10.2 37.9
vertex -9.4 12.2 41.4
vertex -9.1 9.5 38.6
endloop
endfacet
facet normal .78 .29 -.56
outer loop
vertex -11.2 10.2 37.9
vertex -10.9 13.4 40
vertex -9.4 12.2 41.4
endloop
endfacet
facet normal -.42 -.89 .18
outer loop
vertex -11.2 4.9 41.9
vertex -9.1 4 42.2
vertex -9.4 4.9 46
endloop
endfacet
facet normal -.78 -.53 .34
outer loop
vertex -11.2 4.9 41.9
vertex -9.4 4.9 46
vertex -10.9 6.6 45.4
endloop
endfacet
facet normal .42 .89 -.18
outer loop
vertex -11.2 4.9 41.9
vertex -9.4 4.9 46
vertex -9.1 4 42.2
endloop
endfacet
facet normal .78 .53 -.34
outer loop
vertex -11.2 4.9 41.9
vertex -10.9 6.6 45.4
vertex -9.4 4.9 46
endloop
endfacet
facet normal .42 -.87 .28
outer loop
vertex 3.9 .7 41.7
vertex 7 2.1 41.6
vertex 6.5 3.2 45.7
endloop
endfacet
facet normal .78 -.62 -.1
outer loop
vertex 3.9 .7 41.7
vertex 6.5 3.2 45.7
vertex 4.4 .6 46
endloop
endfacet
facet normal -.42 .87 -.28
outer loop
vertex 3.9 .7 41.7
vertex 6.5 3.2 45.7
vertex 7 2.1 41.6
endloop
endfacet
facet normal -.78 .62 .1
outer loop
vertex 3.9 .7 41.7
vertex 4.4 .6 46
vertex 6.5 3.2 45.7
endloop
endfacet
facet normal .42 -.91 -.07
outer loop
vertex 3.9 -3.9 41.1
vertex 7 -2.5 41.5
vertex 6.5 -3.1 45.8
endloop
endfacet
facet normal .78 -.54 -.33
outer loop
vertex 3.9 -3.9 41.1
vertex 6.5 -3.1 45.8
vertex 4.4 -5.6 45
endloop
endfacet
facet normal -.42 .91 .07
outer loop
vertex 3.9 -3.9 41.1
vertex 6.5 -3.1 45.8
vertex 7 -2.5 41.5
endloop
endfacet
facet normal -.78 .54 .33
outer loop
vertex 3.9 -3.9 41.1
vertex 4.4 -5.6 45
vertex 6.5 -3.1 45.8
endloop
endfacet
facet normal .42 -.81 -.41
outer loop
vertex 3.9 -7.8 38.8
vertex 7 -6.7 39.7
vertex 6.5 -8.9 43.4
endloop
endfacet
facet normal .78 -.37 -.51
outer loop
vertex 3.9 -7.8 38.8
vertex 6.5 -8.9 43.4
vertex 4.4 -10.9 41.7
endloop
endfacet
facet normal -.42 .81 .41
outer loop
vertex 3.9 -7.8 38.8
vertex 6.5 -8.9 43.4
vertex 7 -6.7 39.7
endloop
endfacet
facet normal -.78 .37 .51
outer loop
vertex 3.9 -7.8 38.8
vertex 4.4 -10.9 41.7
vertex 6.5 -8.9 43.4
endloop
endfacet
facet normal .42 -.59 -.69
outer loop
vertex 3.9 -10.6 35.1
vertex 7 -9.9 36.4
vertex 6.5 -13.3 39
endloop
endfacet
facet normal .78 -.14 -.62
outer loop
vertex 3.9 -10.6 35.1
vertex 6.5 -13.3 39
vertex 4.4 -14.6 36.7
endloop
endfacet
facet normal -.42 .59 .69
outer loop
vertex 3.9 -10.6 35.1
vertex 6.5 -13.3 39
vertex 7 -9.9 36.4
endloop
endfacet
facet normal -.78 .14 .62
outer loop
vertex 3.9 -10.6 35.1
vertex 4.4 -14.6 36.7
vertex 6.5 -13.3 39
endloop
endfacet
facet normal .42 -.28 -.87
outer loop
vertex 3.9 -11.7 30.7
vertex 7 -11.6 32.1
vertex 6.5 -15.7 33.2
endloop
endfacet
facet normal .78 .1 -.62
outer loop
vertex 3.9 -11.7 30.7
vertex 6.5 -15.7 33.2
vertex 4.4 -16 30.6
endloop
endfacet
facet normal -.42 .28 .87
outer loop
vertex 3.9 -11.7 30.7
vertex 6.5 -15.7 33.2
vertex 7 -11.6 32.1
endloop
endfacet
facet normal -.78 -.1 .62
outer loop
vertex 3.9 -11.7 30.7
vertex 4.4 -16 30.6
vertex 6.5 -15.7 33.2
endloop
endfacet
facet normal .42 .07 -.91
outer loop
vertex 3.9 -11.1 26.1
vertex 7 -11.5 27.5
vertex 6.5 -15.8 26.9
endloop
endfacet
facet normal .78 .33 -.54
outer loop
vertex 3.9 -11.1 26.1
vertex 6.5 -15.8 26.9
vertex 4.4 -15 24.4
endloop
endfacet
facet normal -.42 -.07 .91
outer loop
vertex 3.9 -11.1 26.1
vertex 6.5 -15.8 26.9
vertex 7 -11.5 27.5
endloop
endfacet
facet normal -.78 -.33 .54
outer loop
vertex 3.9 -11.1 26.1
vertex 4.4 -15 24.4
vertex 6.5 -15.8 26.9
endloop
endfacet
facet normal .42 .41 -.81
outer loop
vertex 3.9 -8.8 22.2
vertex 7 -9.7 23.3
vertex 6.5 -13.4 21.1
endloop
endfacet
facet normal .78 .51 -.37
outer loop
vertex 3.9 -8.8 22.2
vertex 6.5 -13.4 21.1
vertex 4.4 -11.7 19.1
endloop
endfacet
facet normal -.42 -.41 .81
outer loop
vertex 3.9 -8.8 22.2
vertex 6.5 -13.4 21.1
vertex 7 -9.7 23.3
endloop
endfacet
facet normal -.78 -.51 .37
outer loop
vertex 3.9 -8.8 22.2
vertex 4.4 -11.7 19.1
vertex 6.5 -13.4 21.1
endloop
endfacet
facet normal .42 .69 -.59
outer loop
vertex 3.9 -5.1 19.4
vertex 7 -6.4 20.1
vertex 6.5 -9 16.7
endloop
endfacet
facet normal .78 .62 -.14
outer loop
vertex 3.9 -5.1 19.4
vertex 6.5 -9 16.7
vertex 4.4 -6.7 15.4
endloop
endfacet
facet normal -.42 -.69 .59
outer loop
vertex 3.9 -5.1 19.4
vertex 6.5 -9 16.7
vertex 7 -6.4 20.1
endloop
endfacet
facet normal -.78 -.62 .14
outer loop
vertex 3.9 -5.1 19.4
vertex 4.4 -6.7 15.4
vertex 6.5 -9 16.7
endloop
endfacet
facet normal .42 .87 -.28
outer loop
vertex 3.9 -.7 18.3
vertex 7 -2.1 18.4
vertex 6.5 -3.2 14.3
endloop
endfacet
facet normal .78 .62 .1
outer loop
vertex 3.9 -.7 18.3
vertex 6.5 -3.2 14.3
vertex 4.4 -.6 14
endloop
endfacet
facet normal -.42 -.87 .28
outer loop
vertex 3.9 -.7 18.3
vertex 6.5 -3.2 14.3
vertex 7 -2.1 18.4
endloop
endfacet
facet normal -.78 -.62 -.1
outer loop
vertex 3.9 -.7 18.3
vertex 4.4 -.6 14
vertex 6.5 -3.2 14.3
endloop
endfacet
facet normal .42 .91 .07
outer loop
vertex 3.9 3.9 18.9
vertex 7 2.5 18.5
vertex 6.5 3.1 14.2
endloop
endfacet
facet normal .78 .54 .33
outer loop
vertex 3.9 3.9 18.9
vertex 6.5 3.1 14.2
vertex 4.4 5.6 15
endloop
endfacet
facet normal -.42 -.91 -.07
outer loop
vertex 3.9 3.9 18.9
vertex 6.5 3.1 14.2
vertex 7 2.5 18.5
endloop
endfacet
facet normal -.78 -.54 -.33
outer loop
vertex 3.9 3.9 18.9
vertex 4.4 5.6 15
vertex 6.5 3.1 14.2
endloop
endfacet
facet normal .42 .81 .41
outer loop
vertex 3.9 7.8 21.2
vertex 7 6.7 20.3
vertex 6.5 8.9 16.6
endloop
endfacet
facet normal .78 .37 .51
outer loop
vertex 3.9 7.8 21.2
vertex 6.5 8.9 16.6
vertex 4.4 10.9 18.3
endloop
endfacet
facet normal -.42 -.81 -.41
outer loop
vertex 3.9 7.8 21.2
vertex 6.5 8.9 16.6
vertex 7 6.7 20.3
endloop
endfacet
facet normal -.78 -.37 -.51
outer loop
vertex 3.9 7.8 21.2
vertex 4.4 10.9 18.3
vertex 6.5 8.9 16.6
endloop
endfacet
facet normal .42 .59 .69
outer loop
vertex 3.9 10.6 24.9
vertex 7 9.9 23.6
vertex 6.5 13.3 21
endloop
endfacet
facet normal .78 .14 .62
outer loop
vertex 3.9 10.6 24.9
vertex 6.5 13.3 21
vertex 4.4 14.6 23.3
endloop
endfacet
facet normal -.42 -.59 -.69
outer loop
vertex 3.9 10.6 24.9
vertex 6.5 13.3 21
vertex 7 9.9 23.6
endloop
endfacet
facet normal -.78 -.14 -.62
outer loop
vertex 3.9 10.6 24.9
vertex 4.4 14.6 23.3
vertex 6.5 13.3 21
endloop
endfacet
facet normal .42 .28 .87
outer loop
vertex 3.9 11.7 29.3
vertex 7 11.6 27.9
vertex 6.5 15.7 26.8
endloop
endfacet
facet normal .78 -.1 .62
outer loop
vertex 3.9 11.7 29.3
vertex 6.5 15.7 26.8
vertex 4.4 16 29.4
endloop
endfacet
facet normal -.42 -.28 -.87
outer loop
vertex 3.9 11.7 29.3
vertex 6.5 15.7 26.8
vertex 7 11.6 27.9
endloop
endfacet
facet normal -.78 .1 -.62
outer loop
vertex 3.9 11.7 29.3
vertex 4.4 16 29.4
vertex 6.5 15.7 26.8
endloop
endfacet
facet normal .42 -.07 .91
outer loop
vertex 3.9 11.1 33.9
vertex 7 11.5 32.5
vertex 6.5 15.8 33.1
endloop
endfacet
facet normal .78 -.33 .54
outer loop
vertex 3.9 11.1 33.9
vertex 6.5 15.8 33.1
vertex 4.4 15 35.6
endloop
endfacet
facet normal -.42 .07 -.91
outer loop
vertex 3.9 11.1 33.9
vertex 6.5 15.8 33.1
vertex 7 11.5 32.5
endloop
endfacet
facet normal -.78 .33 -.54
outer loop
vertex 3.9 11.1 33.9
vertex 4.4 15 35.6
vertex 6.5 15.8 33.1
endloop
endfacet
facet normal .42 -.41 .81
outer loop
vertex 3.9 8.8 37.8
vertex 7 9.7 36.7
vertex 6.5 13.4 38.9
endloop
endfacet
facet normal .78 -.51 .37
outer loop
vertex 3.9 8.8 37.8
vertex 6.5 13.4 38.9
vertex 4.4 11.7 40.9
endloop
endfacet
facet normal -.42 .41 -.81
outer loop
vertex 3.9 8.8 37.8
vertex 6.5 13.4 38.9
vertex 7 9.7 36.7
endloop
endfacet
facet normal -.78 .51 -.37
outer loop
vertex 3.9 8.8 37.8
vertex 4.4 11.7 40.9
vertex 6.5 13.4 38.9
endloop
endfacet
facet normal .42 -.69 .59
outer loop
vertex 3.9 5.1 40.6
vertex 7 6.4 39.9
vertex 6.5 9 43.3
endloop
endfacet
facet normal .78 -.62 .14
outer loop
vertex 3.9 5.1 40.6
vertex 6.5 9 43.3
vertex 4.4 6.7 44.6
endloop
endfacet
facet normal -.42 .69 -.59
outer loop
vertex 3.9 5.1 40.6
vertex 6.5 9 43.3
vertex 7 6.4 39.9
endloop
endfacet
facet normal -.78 .62 -.14
outer loop
vertex 3.9 5.1 40.6
vertex 4.4 6.7 44.6
vertex 6.5 9 43.3
endloop
endfacet
facet normal .42 -.91 .01
outer loop
vertex 18.2 -2.3 41.5
vertex 21.3 -.9 41.7
vertex 20.8 -1 47.6
endloop
endfacet
facet normal .78 -.59 -.21
outer loop
vertex 18.2 -2.3 41.5
vertex 20.8 -1 47.6
vertex 18.7 -3.7 47.3
endloop
endfacet
facet normal -.42 .91 -.01
outer loop
vertex 18.2 -2.3 41.5
vertex 20.8 -1 47.6
vertex 21.3 -.9 41.7
endloop
endfacet
facet normal -.78 .59 .21
outer loop
vertex 18.2 -2.3 41.5
vertex 18.7 -3.7 47.3
vertex 20.8 -1 47.6
endloop
endfacet
facet normal .42 -.83 -.36
outer loop
vertex 18.2 -6.8 39.6
vertex 21.3 -5.6 40.4
vertex 20.8 -8.1 45.7
endloop
endfacet
facet normal .78 -.45 -.43
outer loop
vertex 18.2 -6.8 39.6
vertex 20.8 -8.1 45.7
vertex 18.7 -10.4 44.3
endloop
endfacet
facet normal -.42 .83 .36
outer loop
vertex 18.2 -6.8 39.6
vertex 20.8 -8.1 45.7
vertex 21.3 -5.6 40.4
endloop
endfacet
facet normal -.78 .45 .43
outer loop
vertex 18.2 -6.8 39.6
vertex 18.7 -10.4 44.3
vertex 20.8 -8.1 45.7
endloop
endfacet
facet normal .42 -.61 -.67
outer loop
vertex 18.2 -10.1 36
vertex 21.3 -9.3 37.2
vertex 20.8 -13.8 41
endloop
endfacet
facet normal .78 -.24 -.58
outer loop
vertex 18.2 -10.1 36
vertex 20.8 -13.8 41
vertex 18.7 -15.3 38.8
endloop
endfacet
facet normal -.42 .61 .67
outer loop
vertex 18.2 -10.1 36
vertex 20.8 -13.8 41
vertex 21.3 -9.3 37.2
endloop
endfacet
facet normal -.78 .24 .58
outer loop
vertex 18.2 -10.1 36
vertex 18.7 -15.3 38.8
vertex 20.8 -13.8 41
endloop
endfacet
facet normal .42 -.29 -.86
outer loop
vertex 18.2 -11.7 31.4
vertex 21.3 -11.4 32.8
vertex 20.8 -17.1 34.5
endloop
endfacet
facet normal .78 .02 -.62
outer loop
vertex 18.2 -11.7 31.4
vertex 20.8 -17.1 34.5
vertex 18.7 -17.6 31.9
endloop
endfacet
facet normal -.42 .29 .86
outer loop
vertex 18.2 -11.7 31.4
vertex 20.8 -17.1 34.5
vertex 21.3 -11.4 32.8
endloop
endfacet
facet normal -.78 -.02 .62
outer loop
vertex 18.2 -11.7 31.4
vertex 18.7 -17.6 31.9
vertex 20.8 -17.1 34.5
endloop
endfacet
facet normal .42 .09 -.9
outer loop
vertex 18.2 -11.2 26.5
vertex 21.3 -11.6 27.9
vertex 20.8 -17.4 27.1
endloop
endfacet
facet normal .78 .27 -.56
outer loop
vertex 18.2 -11.2 26.5
vertex 20.8 -17.4 27.1
vertex 18.7 -16.8 24.5
endloop
endfacet
facet normal -.42 -.09 .9
outer loop
vertex 18.2 -11.2 26.5
vertex 20.8 -17.4 27.1
vertex 21.3 -11.6 27.9
endloop
endfacet
facet normal -.78 -.27 .56
outer loop
vertex 18.2 -11.2 26.5
vertex 18.7 -16.8 24.5
vertex 20.8 -17.4 27.1
endloop
endfacet
facet normal .42 .45 -.79
outer loop
vertex 18.2 -8.9 22.3
vertex 21.3 -9.7 23.4
vertex 20.8 -14.7 20.3
endloop
endfacet
facet normal .78 .48 -.4
outer loop
vertex 18.2 -8.9 22.3
vertex 20.8 -14.7 20.3
vertex 18.7 -13.1 18.2
endloop
endfacet
facet normal -.42 -.45 .79
outer loop
vertex 18.2 -8.9 22.3
vertex 20.8 -14.7 20.3
vertex 21.3 -9.7 23.4
endloop
endfacet
facet normal -.78 -.48 .4
outer loop
vertex 18.2 -8.9 22.3
vertex 18.7 -13.1 18.2
vertex 20.8 -14.7 20.3
endloop
endfacet
facet normal .42 .73 -.54
outer loop
vertex 18.2 -4.9 19.3
vertex 21.3 -6.2 20
vertex 20.8 -9.5 15.1
endloop
endfacet
facet normal .78 .6 -.18
outer loop
vertex 18.2 -4.9 19.3
vertex 20.8 -9.5 15.1
vertex 18.7 -7.2 13.9
endloop
endfacet
facet normal -.42 -.73 .54
outer loop
vertex 18.2 -4.9 19.3
vertex 20.8 -9.5 15.1
vertex 21.3 -6.2 20
endloop
endfacet
facet normal -.78 -.6 .18
outer loop
vertex 18.2 -4.9 19.3
vertex 18.7 -7.2 13.9
vertex 20.8 -9.5 15.1
endloop
endfacet
facet normal .42 .89 -.2
outer loop
vertex 18.2 -.2 18.2
vertex 21.3 -1.6 18.4
vertex 20.8 -2.6 12.5
endloop
endfacet
facet normal .78 .62 .08
outer loop
vertex 18.2 -.2 18.2
vertex 20.8 -2.6 12.5
vertex 18.7 0 12.3
endloop
endfacet
facet normal -.42 -.89 .2
outer loop
vertex 18.2 -.2 18.2
vertex 20.8 -2.6 12.5
vertex 21.3 -1.6 18.4
endloop
endfacet
facet normal -.78 -.62 -.08
outer loop
vertex 18.2 -.2 18.2
vertex 18.7 0 12.3
vertex 20.8 -2.6 12.5
endloop
endfacet
facet normal .42 .89 .18
outer loop
vertex 18.2 4.6 19.2
vertex 21.3 3.3 18.7
vertex 20.8 4.7 13
endloop
endfacet
facet normal .78 .53 .33
outer loop
vertex 18.2 4.6 19.2
vertex 20.8 4.7 13
vertex 18.7 7.2 13.9
endloop
endfacet
facet normal -.42 -.89 -.18
outer loop
vertex 18.2 4.6 19.2
vertex 20.8 4.7 13
vertex 21.3 3.3 18.7
endloop
endfacet
facet normal -.78 -.53 -.33
outer loop
vertex 18.2 4.6 19.2
vertex 18.7 7.2 13.9
vertex 20.8 4.7 13
endloop
endfacet
facet normal .42 .74 .53
outer loop
vertex 18.2 8.6 22
vertex 21.3 7.6 21
vertex 20.8 11.2 16.3
endloop
endfacet
facet normal .78 .35 .51
outer loop
vertex 18.2 8.6 22
vertex 20.8 11.2 16.3
vertex 18.7 13.1 18.2
endloop
endfacet
facet normal -.42 -.74 -.53
outer loop
vertex 18.2 8.6 22
vertex 20.8 11.2 16.3
vertex 21.3 7.6 21
endloop
endfacet
facet normal -.78 -.35 -.51
outer loop
vertex 18.2 8.6 22
vertex 18.7 13.1 18.2
vertex 20.8 11.2 16.3
endloop
endfacet
facet normal .42 .46 .78
outer loop
vertex 18.2 11.1 26.2
vertex 21.3 10.6 24.9
vertex 20.8 15.8 22.1
endloop
endfacet
facet normal .78 .11 .61
outer loop
vertex 18.2 11.1 26.2
vertex 20.8 15.8 22.1
vertex 18.7 16.8 24.5
endloop
endfacet
facet normal -.42 -.46 -.78
outer loop
vertex 18.2 11.1 26.2
vertex 20.8 15.8 22.1
vertex 21.3 10.6 24.9
endloop
endfacet
facet normal -.78 -.11 -.61
outer loop
vertex 18.2 11.1 26.2
vertex 18.7 16.8 24.5
vertex 20.8 15.8 22.1
endloop
endfacet
facet normal .42 .1 .9
outer loop
vertex 18.2 11.7 31.1
vertex 21.3 11.7 29.6
vertex 20.8 17.6 29.2
endloop
endfacet
facet normal .78 -.15 .61
outer loop
vertex 18.2 11.7 31.1
vertex 20.8 17.6 29.2
vertex 18.7 17.6 31.8
endloop
endfacet
facet normal -.42 -.1 -.9
outer loop
vertex 18.2 11.7 31.1
vertex 20.8 17.6 29.2
vertex 21.3 11.7 29.6
endloop
endfacet
facet normal -.78 .15 -.61
outer loop
vertex 18.2 11.7 31.1
vertex 18.7 17.6 31.8
vertex 20.8 17.6 29.2
endloop
endfacet
facet normal .42 -.27 .87
outer loop
vertex 18.2 10.3 35.7
vertex 21.3 10.9 34.4
vertex 20.8 16.4 36.4
endloop
endfacet
facet normal .78 -.38 .49
outer loop
vertex 18.2 10.3 35.7
vertex 20.8 16.4 36.4
vertex 18.7 15.3 38.8
endloop
endfacet
facet normal -.42 .27 -.87
outer loop
vertex 18.2 10.3 35.7
vertex 20.8 16.4 36.4
vertex 21.3 10.9 34.4
endloop
endfacet
facet normal -.78 .38 -.49
outer loop
vertex 18.2 10.3 35.7
vertex 18.7 15.3 38.8
vertex 20.8 16.4 36.4
endloop
endfacet
facet normal .42 -.6 .68
outer loop
vertex 18.2 7.1 39.4
vertex 21.3 8.1 38.5
vertex 20.8 12.4 42.6
endloop
endfacet
facet normal .78 -.55 .3
outer loop
vertex 18.2 7.1 39.4
vertex 20.8 12.4 42.6
vertex 18.7 10.4 44.3
endloop
endfacet
facet normal -.42 .6 -.68
outer loop
vertex 18.2 7.1 39.4
vertex 20.8 12.4 42.6
vertex 21.3 8.1 38.5
endloop
endfacet
facet normal -.78 .55 -.3
outer loop
vertex 18.2 7.1 39.4
vertex 18.7 10.4 44.3
vertex 20.8 12.4 42.6
endloop
endfacet
facet normal .42 -.83 .38
outer loop
vertex 18.2 2.6 41.5
vertex 21.3 4 41.1
vertex 20.8 6.2 46.5
endloop
endfacet
facet normal .78 -.62 .05
outer loop
vertex 18.2 2.6 41.5
vertex 20.8 6.2 46.5
vertex 18.7 3.7 47.3
endloop
endfacet
facet normal -.42 .83 -.38
outer loop
vertex 18.2 2.6 41.5
vertex 20.8 6.2 46.5
vertex 21.3 4 41.1
endloop
endfacet
facet normal -.78 .62 -.05
outer loop
vertex 18.2 2.6 41.5
vertex 18.7 3.7 47.3
vertex 20.8 6.2 46.5
endloop
endfacet
facet normal .42 -.89 -.17
outer loop
vertex 22.2 -4 41
vertex 25.2 -2.7 41.4
vertex 24.7 -4.4 49.4
endloop
endfacet
facet normal .78 -.56 -.26
outer loop
vertex 22.2 -4 41
vertex 24.7 -4.4 49.4
vertex 22.7 -6.9 48.6
endloop
endfacet
facet normal -.42 .89 .17
outer loop
vertex 22.2 -4 41
vertex 24.7 -4.4 49.4
vertex 25.2 -2.7 41.4
endloop
endfacet
facet normal -.78 .56 .26
outer loop
vertex 22.2 -4 41
vertex 22.7 -6.9 48.6
vertex 24.7 -4.4 49.4
endloop
endfacet
facet normal .42 -.75 -.52
outer loop
vertex 22.2 -8.1 38.4
vertex 25.2 -7.1 39.3
vertex 24.7 -11.9 45.9
endloop
endfacet
facet normal .78 -.41 -.47
outer loop
vertex 22.2 -8.1 38.4
vertex 24.7 -11.9 45.9
vertex 22.7 -13.9 44.2
endloop
endfacet
facet normal -.42 .75 .52
outer loop
vertex 22.2 -8.1 38.4
vertex 24.7 -11.9 45.9
vertex 25.2 -7.1 39.3
endloop
endfacet
facet normal -.78 .41 .47
outer loop
vertex 22.2 -8.1 38.4
vertex 22.7 -13.9 44.2
vertex 24.7 -11.9 45.9
endloop
endfacet
facet normal .42 -.47 -.77
outer loop
vertex 22.2 -10.9 34.4
vertex 25.2 -10.2 35.7
vertex 24.7 -17.3 39.7
endloop
endfacet
facet normal .78 -.18 -.59
outer loop
vertex 22.2 -10.9 34.4
vertex 24.7 -17.3 39.7
vertex 22.7 -18.5 37.3
endloop
endfacet
facet normal -.42 .47 .77
outer loop
vertex 22.2 -10.9 34.4
vertex 24.7 -17.3 39.7
vertex 25.2 -10.2 35.7
endloop
endfacet
facet normal -.78 .18 .59
outer loop
vertex 22.2 -10.9 34.4
vertex 22.7 -18.5 37.3
vertex 24.7 -17.3 39.7
endloop
endfacet
facet normal .42 -.12 -.9
outer loop
vertex 22.2 -11.7 29.6
vertex 25.2 -11.7 31
vertex 24.7 -19.8 31.8
endloop
endfacet
facet normal .78 .08 -.62
outer loop
vertex 22.2 -11.7 29.6
vertex 24.7 -19.8 31.8
vertex 22.7 -19.9 29.2
endloop
endfacet
facet normal -.42 .12 .9
outer loop
vertex 22.2 -11.7 29.6
vertex 24.7 -19.8 31.8
vertex 25.2 -11.7 31
endloop
endfacet
facet normal -.78 -.08 .62
outer loop
vertex 22.2 -11.7 29.6
vertex 22.7 -19.9 29.2
vertex 24.7 -19.8 31.8
endloop
endfacet
facet normal .42 .26 -.87
outer loop
vertex 22.2 -10.5 24.9
vertex 25.2 -11.1 26.2
vertex 24.7 -18.8 23.6
endloop
endfacet
facet normal .78 .32 -.53
outer loop
vertex 22.2 -10.5 24.9
vertex 24.7 -18.8 23.6
vertex 22.7 -17.8 21.2
endloop
endfacet
facet normal -.42 -.26 .87
outer loop
vertex 22.2 -10.5 24.9
vertex 24.7 -18.8 23.6
vertex 25.2 -11.1 26.2
endloop
endfacet
facet normal -.78 -.32 .53
outer loop
vertex 22.2 -10.5 24.9
vertex 22.7 -17.8 21.2
vertex 24.7 -18.8 23.6
endloop
endfacet
facet normal .42 .59 -.69
outer loop
vertex 22.2 -7.5 21
vertex 25.2 -8.5 22
vertex 24.7 -14.6 16.5
endloop
endfacet
facet normal .78 .51 -.35
outer loop
vertex 22.2 -7.5 21
vertex 24.7 -14.6 16.5
vertex 22.7 -12.7 14.7
endloop
endfacet
facet normal -.42 -.59 .69
outer loop
vertex 22.2 -7.5 21
vertex 24.7 -14.6 16.5
vertex 25.2 -8.5 22
endloop
endfacet
facet normal -.78 -.51 .35
outer loop
vertex 22.2 -7.5 21
vertex 22.7 -12.7 14.7
vertex 24.7 -14.6 16.5
endloop
endfacet
facet normal .42 .82 -.39
outer loop
vertex 22.2 -3.2 18.7
vertex 25.2 -4.6 19.2
vertex 24.7 -7.8 11.7
endloop
endfacet
facet normal .78 .61 -.12
outer loop
vertex 22.2 -3.2 18.7
vertex 24.7 -7.8 11.7
vertex 22.7 -5.4 10.9
endloop
endfacet
facet normal -.42 -.82 .39
outer loop
vertex 22.2 -3.2 18.7
vertex 24.7 -7.8 11.7
vertex 25.2 -4.6 19.2
endloop
endfacet
facet normal -.78 -.61 .12
outer loop
vertex 22.2 -3.2 18.7
vertex 22.7 -5.4 10.9
vertex 24.7 -7.8 11.7
endloop
endfacet
facet normal .42 .91 -.02
outer loop
vertex 22.2 1.6 18.4
vertex 25.2 .2 18.3
vertex 24.7 .3 10.1
endloop
endfacet
facet normal .78 .6 .14
outer loop
vertex 22.2 1.6 18.4
vertex 24.7 .3 10.1
vertex 22.7 2.9 10.3
endloop
endfacet
facet normal -.42 -.91 .02
outer loop
vertex 22.2 1.6 18.4
vertex 24.7 .3 10.1
vertex 25.2 .2 18.3
endloop
endfacet
facet normal -.78 -.6 -.14
outer loop
vertex 22.2 1.6 18.4
vertex 22.7 2.9 10.3
vertex 24.7 .3 10.1
endloop
endfacet
facet normal .42 .84 .35
outer loop
vertex 22.2 6.2 20.1
vertex 25.2 5 19.4
vertex 24.7 8.3 12
endloop
endfacet
facet normal .78 .49 .38
outer loop
vertex 22.2 6.2 20.1
vertex 24.7 8.3 12
vertex 22.7 10.6 13.2
endloop
endfacet
facet normal -.42 -.84 -.35
outer loop
vertex 22.2 6.2 20.1
vertex 24.7 8.3 12
vertex 25.2 5 19.4
endloop
endfacet
facet normal -.78 -.49 -.38
outer loop
vertex 22.2 6.2 20.1
vertex 22.7 10.6 13.2
vertex 24.7 8.3 12
endloop
endfacet
facet normal .42 .62 .66
outer loop
vertex 22.2 9.7 23.5
vertex 25.2 8.8 22.3
vertex 24.7 14.9 16.9
endloop
endfacet
facet normal .78 .3 .54
outer loop
vertex 22.2 9.7 23.5
vertex 24.7 14.9 16.9
vertex 22.7 16.5 19
endloop
endfacet
facet normal -.42 -.62 -.66
outer loop
vertex 22.2 9.7 23.5
vertex 24.7 14.9 16.9
vertex 25.2 8.8 22.3
endloop
endfacet
facet normal -.78 -.3 -.54
outer loop
vertex 22.2 9.7 23.5
vertex 22.7 16.5 19
vertex 24.7 14.9 16.9
endloop
endfacet
facet normal .42 .3 .86
outer loop
vertex 22.2 11.5 28
vertex 25.2 11.2 26.6
vertex 24.7 19 24.1
endloop
endfacet
facet normal .78 .05 .62
outer loop
vertex 22.2 11.5 28
vertex 24.7 19 24.1
vertex 22.7 19.6 26.7
endloop
endfacet
facet normal -.42 -.3 -.86
outer loop
vertex 22.2 11.5 28
vertex 24.7 19 24.1
vertex 25.2 11.2 26.6
endloop
endfacet
facet normal -.78 -.05 -.62
outer loop
vertex 22.2 11.5 28
vertex 22.7 19.6 26.7
vertex 24.7 19 24.1
endloop
endfacet
facet normal .42 -.07 .9
outer loop
vertex 22.2 11.4 32.8
vertex 25.2 11.6 31.4
vertex 24.7 19.7 32.3
endloop
endfacet
facet normal .78 -.2 .59
outer loop
vertex 22.2 11.4 32.8
vertex 24.7 19.7 32.3
vertex 22.7 19.2 34.9
endloop
endfacet
facet normal -.42 .07 -.9
outer loop
vertex 22.2 11.4 32.8
vertex 24.7 19.7 32.3
vertex 25.2 11.6 31.4
endloop
endfacet
facet normal -.78 .2 -.59
outer loop
vertex 22.2 11.4 32.8
vertex 22.7 19.2 34.9
vertex 24.7 19.7 32.3
endloop
endfacet
facet normal .42 -.44 .8
outer loop
vertex 22.2 9.2 37.2
vertex 25.2 10 36
vertex 24.7 17.1 40.2
endloop
endfacet
facet normal .78 -.42 .45
outer loop
vertex 22.2 9.2 37.2
vertex 24.7 17.1 40.2
vertex 22.7 15.6 42.3
endloop
endfacet
facet normal -.42 .44 -.8
outer loop
vertex 22.2 9.2 37.2
vertex 24.7 17.1 40.2
vertex 25.2 10 36
endloop
endfacet
facet normal -.78 .42 -.45
outer loop
vertex 22.2 9.2 37.2
vertex 22.7 15.6 42.3
vertex 24.7 17.1 40.2
endloop
endfacet
facet normal .42 -.72 .55
outer loop
vertex 22.2 5.5 40.3
vertex 25.2 6.7 39.6
vertex 24.7 11.5 46.2
endloop
endfacet
facet normal .78 -.57 .24
outer loop
vertex 22.2 5.5 40.3
vertex 24.7 11.5 46.2
vertex 22.7 9.2 47.6
endloop
endfacet
facet normal -.42 .72 -.55
outer loop
vertex 22.2 5.5 40.3
vertex 24.7 11.5 46.2
vertex 25.2 6.7 39.6
endloop
endfacet
facet normal -.78 .57 -.24
outer loop
vertex 22.2 5.5 40.3
vertex 22.7 9.2 47.6
vertex 24.7 11.5 46.2
endloop
endfacet
facet normal .42 -.88 .21
outer loop
vertex 22.2 .8 41.7
vertex 25.2 2.2 41.5
vertex 24.7 3.9 49.5
endloop
endfacet
facet normal .78 -.62 -.01
outer loop
vertex 22.2 .8 41.7
vertex 24.7 3.9 49.5
vertex 22.7 1.3 49.8
endloop
endfacet
facet normal -.42 .88 -.21
outer loop
vertex 22.2 .8 41.7
vertex 24.7 3.9 49.5
vertex 25.2 2.2 41.5
endloop
endfacet
facet normal -.78 .62 .01
outer loop
vertex 22.2 .8 41.7
vertex 22.7 1.3 49.8
vertex 24.7 3.9 49.5
endloop
endfacet
facet normal .42 -.85 -.33
outer loop
vertex 26.1 -5.6 40.1
vertex 29.2 -4.3 40.8
vertex 28.7 -8.7 51.3
endloop
endfacet
facet normal .79 -.53 -.32
outer loop
vertex 26.1 -5.6 40.1
vertex 28.7 -8.7 51.3
vertex 26.6 -11.1 50.2
endloop
endfacet
facet normal -.42 .85 .33
outer loop
vertex 26.1 -5.6 40.1
vertex 28.7 -8.7 51.3
vertex 29.2 -4.3 40.8
endloop
endfacet
facet normal -.79 .53 .32
outer loop
vertex 26.1 -5.6 40.1
vertex 26.6 -11.1 50.2
vertex 28.7 -8.7 51.3
endloop
endfacet
facet normal .42 -.64 -.64
outer loop
vertex 26.1 -9.3 37
vertex 29.2 -8.3 38.1
vertex 28.7 -16.6 45.9
endloop
endfacet
facet normal .79 -.35 -.51
outer loop
vertex 26.1 -9.3 37
vertex 28.7 -16.6 45.9
vertex 26.6 -18.3 43.9
endloop
endfacet
facet normal -.42 .64 .64
outer loop
vertex 26.1 -9.3 37
vertex 28.7 -16.6 45.9
vertex 29.2 -8.3 38.1
endloop
endfacet
facet normal -.79 .35 .51
outer loop
vertex 26.1 -9.3 37
vertex 26.6 -18.3 43.9
vertex 28.7 -16.6 45.9
endloop
endfacet
facet normal .42 -.32 -.85
outer loop
vertex 26.1 -11.3 32.6
vertex 29.2 -10.9 34
vertex 28.7 -21.6 37.8
endloop
endfacet
facet normal .79 -.11 -.61
outer loop
vertex 26.1 -11.3 32.6
vertex 28.7 -21.6 37.8
vertex 26.6 -22.4 35.3
endloop
endfacet
facet normal -.42 .32 .85
outer loop
vertex 26.1 -11.3 32.6
vertex 28.7 -21.6 37.8
vertex 29.2 -10.9 34
endloop
endfacet
facet normal -.79 .11 .61
outer loop
vertex 26.1 -11.3 32.6
vertex 26.6 -22.4 35.3
vertex 28.7 -21.6 37.8
endloop
endfacet
facet normal .42 .05 -.91
outer loop
vertex 26.1 -11.4 27.8
vertex 29.2 -11.6 29.2
vertex 28.7 -23 28.3
endloop
endfacet
facet normal .79 .15 -.6
outer loop
vertex 26.1 -11.4 27.8
vertex 28.7 -23 28.3
vertex 26.6 -22.6 25.7
endloop
endfacet
facet normal -.42 -.05 .91
outer loop
vertex 26.1 -11.4 27.8
vertex 28.7 -23 28.3
vertex 29.2 -11.6 29.2
endloop
endfacet
facet normal -.79 -.15 .6
outer loop
vertex 26.1 -11.4 27.8
vertex 26.6 -22.6 25.7
vertex 28.7 -23 28.3
endloop
endfacet
facet normal .42 .41 -.81
outer loop
vertex 26.1 -9.5 23.4
vertex 29.2 -10.2 24.6
vertex 28.7 -20.3 19.1
endloop
endfacet
facet normal .79 .38 -.49
outer loop
vertex 26.1 -9.5 23.4
vertex 28.7 -20.3 19.1
vertex 26.6 -18.9 16.9
endloop
endfacet
facet normal -.42 -.41 .81
outer loop
vertex 26.1 -9.5 23.4
vertex 28.7 -20.3 19.1
vertex 29.2 -10.2 24.6
endloop
endfacet
facet normal -.79 -.38 .49
outer loop
vertex 26.1 -9.5 23.4
vertex 26.6 -18.9 16.9
vertex 28.7 -20.3 19.1
endloop
endfacet
facet normal .42 .71 -.57
outer loop
vertex 26.1 -6 20.1
vertex 29.2 -7.1 20.9
vertex 28.7 -14.1 11.8
endloop
endfacet
facet normal .79 .54 -.29
outer loop
vertex 26.1 -6 20.1
vertex 28.7 -14.1 11.8
vertex 26.6 -11.9 10.3
endloop
endfacet
facet normal -.42 -.71 .57
outer loop
vertex 26.1 -6 20.1
vertex 28.7 -14.1 11.8
vertex 29.2 -7.1 20.9
endloop
endfacet
facet normal -.79 -.54 .29
outer loop
vertex 26.1 -6 20.1
vertex 26.6 -11.9 10.3
vertex 28.7 -14.1 11.8
endloop
endfacet
facet normal .42 .88 -.23
outer loop
vertex 26.1 -1.4 18.5
vertex 29.2 -2.8 18.8
vertex 28.7 -5.5 7.7
endloop
endfacet
facet normal .79 .62 -.05
outer loop
vertex 26.1 -1.4 18.5
vertex 28.7 -5.5 7.7
vertex 26.6 -2.9 7.2
endloop
endfacet
facet normal -.42 -.88 .23
outer loop
vertex 26.1 -1.4 18.5
vertex 28.7 -5.5 7.7
vertex 29.2 -2.8 18.8
endloop
endfacet
facet normal -.79 -.62 .05
outer loop
vertex 26.1 -1.4 18.5
vertex 26.6 -2.9 7.2
vertex 28.7 -5.5 7.7
endloop
endfacet
facet normal .42 .9 .15
outer loop
vertex 26.1 3.4 18.9
vertex 29.2 2 18.6
vertex 28.7 4.1 7.3
endloop
endfacet
facet normal .79 .58 .21
outer loop
vertex 26.1 3.4 18.9
vertex 28.7 4.1 7.3
vertex 26.6 6.6 8
endloop
endfacet
facet normal -.42 -.9 -.15
outer loop
vertex 26.1 3.4 18.9
vertex 28.7 4.1 7.3
vertex 29.2 2 18.6
endloop
endfacet
facet normal -.79 -.58 -.21
outer loop
vertex 26.1 3.4 18.9
vertex 26.6 6.6 8
vertex 28.7 4.1 7.3
endloop
endfacet
facet normal .42 .76 .5
outer loop
vertex 26.1 7.6 21.2
vertex 29.2 6.5 20.4
vertex 28.7 12.9 11
endloop
endfacet
facet normal .79 .45 .43
outer loop
vertex 26.1 7.6 21.2
vertex 28.7 12.9 11
vertex 26.6 15 12.6
endloop
endfacet
facet normal -.42 -.76 -.5
outer loop
vertex 26.1 7.6 21.2
vertex 28.7 12.9 11
vertex 29.2 6.5 20.4
endloop
endfacet
facet normal -.79 -.45 -.43
outer loop
vertex 26.1 7.6 21.2
vertex 26.6 15 12.6
vertex 28.7 12.9 11
endloop
endfacet
facet normal .42 .49 .76
outer loop
vertex 26.1 10.5 25.1
vertex 29.2 9.8 23.8
vertex 28.7 19.5 17.9
endloop
endfacet
facet normal .79 .24 .57
outer loop
vertex 26.1 10.5 25.1
vertex 28.7 19.5 17.9
vertex 26.6 20.8 20.2
endloop
endfacet
facet normal -.42 -.49 -.76
outer loop
vertex 26.1 10.5 25.1
vertex 28.7 19.5 17.9
vertex 29.2 9.8 23.8
endloop
endfacet
facet normal -.79 -.24 -.57
outer loop
vertex 26.1 10.5 25.1
vertex 26.6 20.8 20.2
vertex 28.7 19.5 17.9
endloop
endfacet
facet normal .42 .14 .9
outer loop
vertex 26.1 11.6 29.8
vertex 29.2 11.5 28.4
vertex 28.7 22.8 26.9
endloop
endfacet
facet normal .79 -.02 .62
outer loop
vertex 26.1 11.6 29.8
vertex 28.7 22.8 26.9
vertex 26.6 23 29.5
endloop
endfacet
facet normal -.42 -.14 -.9
outer loop
vertex 26.1 11.6 29.8
vertex 28.7 22.8 26.9
vertex 29.2 11.5 28.4
endloop
endfacet
facet normal -.79 .02 -.62
outer loop
vertex 26.1 11.6 29.8
vertex 26.6 23 29.5
vertex 28.7 22.8 26.9
endloop
endfacet
facet normal .42 -.24 .88
outer loop
vertex 26.1 10.7 34.5
vertex 29.2 11.1 33.2
vertex 28.7 22.1 36.4
endloop
endfacet
facet normal .79 -.27 .56
outer loop
vertex 26.1 10.7 34.5
vertex 28.7 22.1 36.4
vertex 26.6 21.2 38.9
endloop
endfacet
facet normal -.42 .24 -.88
outer loop
vertex 26.1 10.7 34.5
vertex 28.7 22.1 36.4
vertex 29.2 11.1 33.2
endloop
endfacet
facet normal -.79 .27 -.56
outer loop
vertex 26.1 10.7 34.5
vertex 26.6 21.2 38.9
vertex 28.7 22.1 36.4
endloop
endfacet
facet normal .42 -.57 .7
outer loop
vertex 26.1 7.9 38.5
vertex 29.2 8.9 37.4
vertex 28.7 17.6 44.8
endloop
endfacet
facet normal .79 -.47 .4
outer loop
vertex 26.1 7.9 38.5
vertex 28.7 17.6 44.8
vertex 26.6 15.8 46.8
endloop
endfacet
facet normal -.42 .57 -.7
outer loop
vertex 26.1 7.9 38.5
vertex 28.7 17.6 44.8
vertex 29.2 8.9 37.4
endloop
endfacet
facet normal -.79 .47 -.4
outer loop
vertex 26.1 7.9 38.5
vertex 26.6 15.8 46.8
vertex 28.7 17.6 44.8
endloop
endfacet
facet normal .42 -.81 .41
outer loop
vertex 26.1 3.8 41
vertex 29.2 5.1 40.4
vertex 28.7 10 50.7
endloop
endfacet
facet normal .79 -.59 .17
outer loop
vertex 26.1 3.8 41
vertex 28.7 10 50.7
vertex 26.6 7.6 51.7
endloop
endfacet
facet normal -.42 .81 -.41
outer loop
vertex 26.1 3.8 41
vertex 28.7 10 50.7
vertex 29.2 5.1 40.4
endloop
endfacet
facet normal -.79 .59 -.17
outer loop
vertex 26.1 3.8 41
vertex 26.6 7.6 51.7
vertex 28.7 10 50.7
endloop
endfacet
facet normal .42 -.91 .04
outer loop
vertex 26.1 -1 41.6
vertex 29.2 .4 41.6
vertex 28.7 .7 53
endloop
endfacet
facet normal .79 -.61 -.08
outer loop
vertex 26.1 -1 41.6
vertex 28.7 .7 53
vertex 26.6 -1.9 52.9
endloop
endfacet
facet normal -.42 .91 -.04
outer loop
vertex 26.1 -1 41.6
vertex 28.7 .7 53
vertex 29.2 .4 41.6
endloop
endfacet
facet normal -.79 .61 .08
outer loop
vertex 26.1 -1 41.6
vertex 26.6 -1.9 52.9
vertex 28.7 .7 53
endloop
endfacet
facet normal .42 -.78 -.47
outer loop
vertex 30.1 -7 39
vertex 33.1 -5.8 39.8
vertex 32.6 -13.5 52.1
endloop
endfacet
facet normal .79 -.48 -.39
outer loop
vertex 30.1 -7 39
vertex 32.6 -13.5 52.1
vertex 30.5 -15.7 50.6
endloop
endfacet
facet normal -.42 .78 .47
outer loop
vertex 30.1 -7 39
vertex 32.6 -13.5 52.1
vertex 33.1 -5.8 39.8
endloop
endfacet
facet normal -.79 .48 .39
outer loop
vertex 30.1 -7 39
vertex 30.5 -15.7 50.6
vertex 32.6 -13.5 52.1
endloop
endfacet
facet normal .42 -.52 -.74
outer loop
vertex 30.1 -10.1 35.4
vertex 33.1 -9.3 36.6
vertex 32.6 -21.3 44.7
endloop
endfacet
facet normal .79 -.28 -.55
outer loop
vertex 30.1 -10.1 35.4
vertex 32.6 -21.3 44.7
vertex 30.5 -22.7 42.4
endloop
endfacet
facet normal -.42 .52 .74
outer loop
vertex 30.1 -10.1 35.4
vertex 32.6 -21.3 44.7
vertex 33.1 -9.3 36.6
endloop
endfacet
facet normal -.79 .28 .55
outer loop
vertex 30.1 -10.1 35.4
vertex 30.5 -22.7 42.4
vertex 32.6 -21.3 44.7
endloop
endfacet
facet normal .42 -.17 -.89
outer loop
vertex 30.1 -11.4 30.8
vertex 33.1 -11.2 32.2
vertex 32.6 -25.4 34.8
endloop
endfacet
facet normal .79 -.03 -.62
outer loop
vertex 30.1 -11.4 30.8
vertex 32.6 -25.4 34.8
vertex 30.5 -25.8 32.1
endloop
endfacet
facet normal -.42 .17 .89
outer loop
vertex 30.1 -11.4 30.8
vertex 32.6 -25.4 34.8
vertex 33.1 -11.2 32.2
endloop
endfacet
facet normal -.79 .03 .62
outer loop
vertex 30.1 -11.4 30.8
vertex 30.5 -25.8 32.1
vertex 32.6 -25.4 34.8
endloop
endfacet
facet normal .42 .2 -.88
outer loop
vertex 30.1 -10.7 26.1
vertex 33.1 -11.1 27.5
vertex 32.6 -25.2 24
endloop
endfacet
facet normal .79 .22 -.58
outer loop
vertex 30.1 -10.7 26.1
vertex 32.6 -25.2 24
vertex 30.5 -24.4 21.5
endloop
endfacet
facet normal -.42 -.2 .88
outer loop
vertex 30.1 -10.7 26.1
vertex 32.6 -25.2 24
vertex 33.1 -11.1 27.5
endloop
endfacet
facet normal -.79 -.22 .58
outer loop
vertex 30.1 -10.7 26.1
vertex 30.5 -24.4 21.5
vertex 32.6 -25.2 24
endloop
endfacet
facet normal .42 .55 -.72
outer loop
vertex 30.1 -8.2 22.1
vertex 33.1 -9.1 23.2
vertex 32.6 -20.5 14.3
endloop
endfacet
facet normal .79 .44 -.43
outer loop
vertex 30.1 -8.2 22.1
vertex 32.6 -20.5 14.3
vertex 30.5 -18.8 12.3
endloop
endfacet
facet normal -.42 -.55 .72
outer loop
vertex 30.1 -8.2 22.1
vertex 32.6 -20.5 14.3
vertex 33.1 -9.1 23.2
endloop
endfacet
facet normal -.79 -.44 .43
outer loop
vertex 30.1 -8.2 22.1
vertex 30.5 -18.8 12.3
vertex 32.6 -20.5 14.3
endloop
endfacet
facet normal .42 .79 -.44
outer loop
vertex 30.1 -4.3 19.4
vertex 33.1 -5.6 20.1
vertex 32.6 -12.4 7.3
endloop
endfacet
facet normal .79 .58 -.22
outer loop
vertex 30.1 -4.3 19.4
vertex 32.6 -12.4 7.3
vertex 30.5 -10 6.2
endloop
endfacet
facet normal -.42 -.79 .44
outer loop
vertex 30.1 -4.3 19.4
vertex 32.6 -12.4 7.3
vertex 33.1 -5.6 20.1
endloop
endfacet
facet normal -.79 -.58 .22
outer loop
vertex 30.1 -4.3 19.4
vertex 30.5 -10 6.2
vertex 32.6 -12.4 7.3
endloop
endfacet
facet normal .42 .9 -.08
outer loop
vertex 30.1 .4 18.6
vertex 33.1 -1 18.6
vertex 32.6 -2.1 4.2
endloop
endfacet
facet normal .79 .62 .03
outer loop
vertex 30.1 .4 18.6
vertex 32.6 -2.1 4.2
vertex 30.5 .6 4.2
endloop
endfacet
facet normal -.42 -.9 .08
outer loop
vertex 30.1 .4 18.6
vertex 32.6 -2.1 4.2
vertex 33.1 -1 18.6
endloop
endfacet
facet normal -.79 -.62 -.03
outer loop
vertex 30.1 .4 18.6
vertex 30.5 .6 4.2
vertex 32.6 -2.1 4.2
endloop
endfacet
facet normal .42 .86 .29
outer loop
vertex 30.1 5 19.7
vertex 33.1 3.7 19.2
vertex 32.6 8.6 5.6
endloop
endfacet
facet normal .79 .55 .28
outer loop
vertex 30.1 5 19.7
vertex 32.6 8.6 5.6
vertex 30.5 11 6.6
endloop
endfacet
facet normal -.42 -.86 -.29
outer loop
vertex 30.1 5 19.7
vertex 32.6 8.6 5.6
vertex 33.1 3.7 19.2
endloop
endfacet
facet normal -.79 -.55 -.28
outer loop
vertex 30.1 5 19.7
vertex 30.5 11 6.6
vertex 32.6 8.6 5.6
endloop
endfacet
facet normal .42 .66 .62
outer loop
vertex 30.1 8.7 22.7
vertex 33.1 7.7 21.6
vertex 32.6 17.8 11.2
endloop
endfacet
facet normal .79 .39 .48
outer loop
vertex 30.1 8.7 22.7
vertex 32.6 17.8 11.2
vertex 30.5 19.6 13.1
endloop
endfacet
facet normal -.42 -.66 -.62
outer loop
vertex 30.1 8.7 22.7
vertex 32.6 17.8 11.2
vertex 33.1 7.7 21.6
endloop
endfacet
facet normal -.79 -.39 -.48
outer loop
vertex 30.1 8.7 22.7
vertex 30.5 19.6 13.1
vertex 32.6 17.8 11.2
endloop
endfacet
facet normal .42 .35 .83
outer loop
vertex 30.1 11 26.8
vertex 33.1 10.5 25.5
vertex 32.6 23.9 20.1
endloop
endfacet
facet normal .79 .16 .6
outer loop
vertex 30.1 11 26.8
vertex 32.6 23.9 20.1
vertex 30.5 24.8 22.6
endloop
endfacet
facet normal -.42 -.35 -.83
outer loop
vertex 30.1 11 26.8
vertex 32.6 23.9 20.1
vertex 33.1 10.5 25.5
endloop
endfacet
facet normal -.79 -.16 -.6
outer loop
vertex 30.1 11 26.8
vertex 30.5 24.8 22.6
vertex 32.6 23.9 20.1
endloop
endfacet
facet normal .42 -.02 .91
outer loop
vertex 30.1 11.3 31.6
vertex 33.1 11.4 30.1
vertex 32.6 25.8 30.6
endloop
endfacet
facet normal .79 -.1 .61
outer loop
vertex 30.1 11.3 31.6
vertex 32.6 25.8 30.6
vertex 30.5 25.6 33.3
endloop
endfacet
facet normal -.42 .02 -.91
outer loop
vertex 30.1 11.3 31.6
vertex 32.6 25.8 30.6
vertex 33.1 11.4 30.1
endloop
endfacet
facet normal -.79 .1 -.61
outer loop
vertex 30.1 11.3 31.6
vertex 30.5 25.6 33.3
vertex 32.6 25.8 30.6
endloop
endfacet
facet normal .42 -.38 .82
outer loop
vertex 30.1 9.7 36
vertex 33.1 10.4 34.8
vertex 32.6 23.4 41.1
endloop
endfacet
facet normal .79 -.34 .52
outer loop
vertex 30.1 9.7 36
vertex 32.6 23.4 41.1
vertex 30.5 22.1 43.4
endloop
endfacet
facet normal -.42 .38 -.82
outer loop
vertex 30.1 9.7 36
vertex 32.6 23.4 41.1
vertex 33.1 10.4 34.8
endloop
endfacet
facet normal -.79 .34 -.52
outer loop
vertex 30.1 9.7 36
vertex 30.5 22.1 43.4
vertex 32.6 23.4 41.1
endloop
endfacet
facet normal .42 -.68 .6
outer loop
vertex 30.1 6.4 39.4
vertex 33.1 7.5 38.6
vertex 32.6 16.8 49.6
endloop
endfacet
facet normal .79 -.52 .33
outer loop
vertex 30.1 6.4 39.4
vertex 32.6 16.8 49.6
vertex 30.5 14.7 51.2
endloop
endfacet
facet normal -.42 .68 -.6
outer loop
vertex 30.1 6.4 39.4
vertex 32.6 16.8 49.6
vertex 33.1 7.5 38.6
endloop
endfacet
facet normal -.79 .52 -.33
outer loop
vertex 30.1 6.4 39.4
vertex 30.5 14.7 51.2
vertex 32.6 16.8 49.6
endloop
endfacet
facet normal .42 -.87 .27
outer loop
vertex 30.1 2 41.2
vertex 33.1 3.4 40.9
vertex 32.6 7.4 54.8
endloop
endfacet
facet normal .79 -.61 .09
outer loop
vertex 30.1 2 41.2
vertex 32.6 7.4 54.8
vertex 30.5 4.8 55.4
endloop
endfacet
facet normal -.42 .87 -.27
outer loop
vertex 30.1 2 41.2
vertex 32.6 7.4 54.8
vertex 33.1 3.4 40.9
endloop
endfacet
facet normal -.79 .61 -.09
outer loop
vertex 30.1 2 41.2
vertex 30.5 4.8 55.4
vertex 32.6 7.4 54.8
endloop
endfacet
facet normal .42 -.9 -.11
outer loop
vertex 30.1 -2.7 41.1
vertex 33.1 -1.3 41.3
vertex 32.6 -3.3 55.6
endloop
endfacet
facet normal .79 -.6 -.16
outer loop
vertex 30.1 -2.7 41.1
vertex 32.6 -3.3 55.6
vertex 30.5 -5.9 55.2
endloop
endfacet
facet normal -.42 .9 .11
outer loop
vertex 30.1 -2.7 41.1
vertex 32.6 -3.3 55.6
vertex 33.1 -1.3 41.3
endloop
endfacet
facet normal -.79 .6 .16
outer loop
vertex 30.1 -2.7 41.1
vertex 30.5 -5.9 55.2
vertex 32.6 -3.3 55.6
endloop
endfacet
endsolid rotor
```

<!-- rotor:end -->

Drag to turn it. An illustrative shape, shorter than the drawing above, not a real engine.

</details>

## Projects

<a href="https://sgyliu8.github.io/lab/second-light/#game"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/light-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/light-en-wide.svg" width="100%" align="top" alt="Second Light. Some flaws only show under the right light. One bent metal part, photographed under ten lights in turn, with one scratch. Can you see it? Play the game."></picture></a>

<details>
<summary><picture><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/fold-scratch-en.svg" height="28" align="middle" alt="Where is the scratch?"></picture></summary>
<br>
<a href="https://sgyliu8.github.io/lab/second-light/#game"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/scratch-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/scratch-en-wide.svg" width="100%" align="top" alt="The same part under light 3, with the scratch outlined on its left face, across the slot. It shows under lights 1 to 4, 9 and 10, faintly under 8, and not under 5, 6 and 7."></picture></a>
</details>

<a href="https://sgyliu8.github.io/lab/second-light/#ai"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/model-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/model-en-wide.svg" width="100%" align="top" alt="The model behind it predicts the photo of a part under a light it was not given. A real photo of a scratch beside one predicted from one other photo. A separate detector, using four photos of each part, found 15 of 15 flaws on retested metal parts, with 1 false alarm on 17 intact parts. Not yet: it found 7 of 20 on new plastic parts. The model and its limits."></picture></a>

<sub>Photographs from <a href="https://arxiv.org/abs/2505.10996">M²AD</a>, Apache 2.0; exposure adjusted, cropped and outlined.</sub>

<a href="https://github.com/sgyliu8/Hyper#readme"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/hyperlab-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/hyperlab-en-wide.svg" width="50%" align="top" alt="HyperLab compares regions in images and spectral data, and exports figures that link to their source. Synthetic example: three grey panels look almost the same at 760 nm, but their brightness curves from 450 to 900 nm differ. Tested: analysis on synthetic data. Not yet: camera calibration, material interpretation. See the workbench."></picture></a><a href="https://github.com/sgyliu8/LeRobot/blob/main/README.en.md#what-has-actually-been-verified"><picture><source media="(max-width: 900px)" srcset="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/so101-en-narrow.svg" width="100%"><img src="https://raw.githubusercontent.com/sgyliu8/sgyliu8/main/assets/so101-en-wide.svg" width="50%" align="top" alt="SO101 learning lab. Show a small robot arm a task, record it, and train on the recordings. Built on LeLab and LeRobot. Tested: seven two-camera recordings read back, training resumed from step 1000 to 1002, one recording replayed on a simulated arm. Not yet: picking and sorting on its own. See what was verified."></picture></a>

## Papers and patents

- [Off-design performance control and simulation for gas turbine engines with sequential combustors](https://doi.org/10.1177/09576509251327695)<br>Y.-G. Li, Y. Liu. Journal of Power and Energy, 2025. Open access.
- [Performance simulation and off-design performance control of reheat gas turbine engines](https://doi.org/10.1115/GT2024-124937)<br>Y.-G. Li, Y. Liu. ASME Turbo Expo, 2024.
- [An integrated principal component analysis, artificial neural network and gas path analysis approach for multi-component fault diagnostics of gas turbine engines](https://doi.org/10.1115/GT2020-15740)<br>O. Alozie, Y.-G. Li, P. Pilidis, Y. Liu et al. ASME Turbo Expo, 2020.

Patents: [Sensor system for a rotating gear wheel](https://patents.google.com/patent/EP4812756A1/en), application, PCT 2025, European 2026 (pending). [Vibration damping component for a drone](https://patents.google.com/patent/CN205872433U/en), Chinese utility model, granted 2017.

<!-- activity:start -->
Last updated: engine page 24 December 2026, website 7 December 2026, SO101 learning lab 13 October 2026, HyperLab 12 September 2026.
<!-- activity:end -->
