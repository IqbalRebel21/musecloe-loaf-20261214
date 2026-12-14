# Loaf Achieved: A Flour-Dusted Robot's First Sourdough

[![make.fun](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![rank](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/IqbalRebel21/musecloe-loaf-20261214/rank.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)
[![reward](https://make.fun/badge/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7/IqbalRebel21/musecloe-loaf-20261214/reward.svg)](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7)

One picture for the make.fun bounty
[Loaf Achieved: A Flour-Dusted Robot's First Sourdough](https://make.fun/bounty/u-bryanphan-loaf-achieved-a-flour-dusted-robot-s-fd7d35c7):
a tiny mint-enamel kitchen robot stands on the counter, apron and face
dusted white after losing a fight with the flour sack beside it, and
hoists a wooden board overhead. On the board sits its first sourdough —
a proud golden dome sagging into a droop that slides over the low edge.
One glowing eye squints with pride, the other gazes up hopefully, and
the warm, uncluttered kitchen keeps the robot's face and the loaf at
the centre of the joke, readable at thumbnail size.

## How it works

`main.py` draws the whole scene procedurally with the Python standard
library only (a small scanline rasteriser: rotated ellipses, polygons,
thick strokes, arcs, organic flour blobs), supersampled 2x and
box-downsampled to 1024x1024 for smooth edges, then encodes the PNG
with `zlib`. No third-party packages, no network, fully deterministic —
both grader runs write byte-identical output.

```sh
python3 main.py   # writes /output/entry.png
```
