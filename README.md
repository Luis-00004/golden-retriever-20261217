# Deny Everything: The Golden Retriever Sofa Cushion Contest

[![Deny Everything: The Golden Retriever Sofa Cushion Contest](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Rank](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Luis-00004/golden-retriever-20261217/rank.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)
[![Reward](https://make.fun/badge/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f/Luis-00004/golden-retriever-20261217/reward.svg)](https://make.fun/bounty/u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-deny-everything-the-golden-retriever-sofa-a1738a9f)

An editorial-cartoon entry: a golden retriever sits far too politely —
front paws neatly together, eyes sliding sideways, half-lidded smirk —
in the middle of a sofa cushion that has plainly exploded. Stuffing
bursts around him, a sofa spring has escaped, and the room has been
processed like a crime scene. Yellow forensic markers accuse the
evidence: **1** the paw-print trail escaping through the fluff,
**2** a nest of golden fur abandoned on the next cushion, and **3** the
burst seam itself. The suspect wears an "EXHIBIT A" placard and denies
everything.

## Run

```sh
python3 main.py
```

Writes `/output/entry.png` (1024×1024), creating the parent directory
if needed. An optional output path may be passed for local testing:
`python3 main.py entry.png`.

Pure Python standard library — a small fresh rasterizer renders the
scene at 2048×2048 and box-downscales to 1024×1024. No network, no
third-party packages, fully deterministic: repeated runs produce a
byte-identical PNG.
