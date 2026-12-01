# Third-Party Notices

Verified against public upstream pages on December 1, 2026.

## WorldLens paper and reconstruction figures

**Original creators:** Ao Liang, Lingdong Kong, Tianyi Yan, Hongsi Liu,
Wesley Yang, Ziqi Huang, Wei Yin, Jialong Zuo, Yixuan Hu, Dekai Zhu,
Dongyue Lu, Youquan Liu, Guangfeng Jiang, Linfeng Li, Xiangtai Li,
Long Zhuo, Lai Xing Ng, Benoit R. Cottereau, Changxin Gao, Liang Pan,
Wei Tsang Ooi, and Ziwei Liu.

**Work:** *WorldLens: Full-Spectrum Evaluations of Driving World Models in Real World*.

- Paper version: https://arxiv.org/abs/2512.10958v1
- Figure: https://arxiv.org/html/2512.10958v1#S5.F5
- Original image: https://arxiv.org/html/2512.10958v1/vis_recon.png
- License: Creative Commons Attribution-ShareAlike 4.0 International,
  https://creativecommons.org/licenses/by-sa/4.0/
- Legal terms: https://creativecommons.org/licenses/by-sa/4.0/legalcode

The paper's v1 HTML explicitly identifies CC BY-SA 4.0. Files in
`assets/reconstruction/worldlens_figure5/` reproduce Figure 5 and lossless
rectangular crops of it. Cropping and separation into model-specific columns
and generated-frame, novel-view, and depth panels are the modifications.
Source dimensions, crop coordinates, and SHA-256 hashes are recorded in
`metadata.json`. The original figure and adapted figure assets are distributed
under CC BY-SA 4.0. No additional restrictions are imposed on those assets.

The assets are qualitative evidence published by WorldLens, not outputs
computed by DriveLens. No endorsement is implied. The figure license does
not purport to license DriveLens application source code.

## Selected benchmark values

`data/worldlens_metrics.csv` contains six selected metrics for six models,
carried forward from the original DriveLens benchmark table, which attributes
them to WorldLens. Credit for benchmark design and published results belongs
to the WorldLens authors. Any copyrightable selection or adaptation from the
paper is distributed under CC BY-SA 4.0; numerical facts are not claimed as
original DriveLens research. This release preserves the CSV values without
claiming to have independently reproduced the benchmark. See the release
report for verification limits.

## Dependencies

Python packages are installed separately, not vendored. Their upstream
licenses and notices remain applicable: Streamlit (Apache-2.0), pandas
(BSD-3-Clause), Plotly.py (MIT), and Pillow (MIT-CMU, per installed metadata).
The dependency inventory records installed distribution license metadata.

## Excluded assets

Legacy GIFs, their focus crops and metadata, the original hero illustration,
the separate portfolio, model weights, upstream datasets, deployment bundles,
and the original Git database are not included. The original hero image's
provenance has not been established. No redistribution permission for excluded
material is asserted by this release.
