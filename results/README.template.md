# WP4 最终结果（正文的数据）

[Project](../README.md) · [Median scores](scores_median.csv) · [Per-seed scores](scores_per_seed.csv) · [Run times](times_s.csv) · [Appendix](APPENDIX.md)

正文的数值和耗时由 [`make_final_results.py`](make_final_results.py) 从实验记录生成。

**状态（2026-12-29）**：正文和附录的训练、验证集和测试集打分都已完成，没有失败，Method B 已定稿。附录的数（消融、Method A 的变体和步长、尺度漂移等）在 [`APPENDIX.md`](APPENDIX.md)。

## 文件

| 文件 | 内容 |
|---|---|
| [`scores_median.csv`](scores_median.csv) | 每个条件、方法、场景的中位数（PSNR、SSIM、LPIPS、训练位姿误差、比 Frozen 高多少），验证集和测试集 |
| [`scores_per_seed.csv`](scores_per_seed.csv) | 同上，每个种子一行 |
| [`APPENDIX.md`](APPENDIX.md)、`appendix_scores_*.csv` | 附录的表和逐个 run 的分数 |
| [`times_s.csv`](times_s.csv) | 空闲机器上的耗时（秒） |
| [`wp4_results_compact.pdf`](wp4_results_compact.pdf)、[`wp4_examples_column.pdf`](wp4_examples_column.pdf) | 正文的两张图（另有 png；图里是验证集的数） |
| [`MAIN_TEXT_VERDICTS.md`](../experiments/wp4-v4-pilot/MAIN_TEXT_VERDICTS.md) | 判定，写于测试集打分之前，以验证集为准 |
| [`MAIN_TEXT_TEST_SCORES.md`](../experiments/wp4-v4-pilot/MAIN_TEXT_TEST_SCORES.md) | 测试集和写定的判定逐条对照 |

## 怎么读

- 表里都是 **desk / office**（TUM fr1/desk、fr3/long_office_household），三个种子（4、5、6）的中位数。差是先按同一种子相减，再取中位数，所以和两个中位数直接相减会差一点。
- 渲染时直接用给定的评测位姿，不做任何对齐。
- **Frozen**：直接用给定的训练位姿训练。**Method A**：训练时一起优化位姿（记录里叫 H、`nf`）。**Method B**：训练前先用图像的几何测量修正位姿，再按 Frozen 训练（`b6`）。**ORB-SLAM3**：外部对照，它自己从图像算轨迹，再按加权的办法摆进给定的坐标系（规则 23.41）。
- 四种方法都带每帧的曝光增益。
- L3、L4、L5 是退化从弱到强。L3 上 Method B 原样返回输入，和 Frozen 相同，所以下面只列 Clean、L4、L5；全部条件在 CSV 里。
- "–" 表示没有做这个组合。ORB-SLAM3 有几行验证集的 SSIM 和 LPIPS 没有记录，CSV 里留空。

## 1. PSNR，测试集（dB，越高越好）

{{PSNR}}

## 2. Method B 比别的方法高多少（PSNR，dB）

{{GAIN}}

## 3. 曝光增益的作用：带增益的 Frozen 减不带增益的（PSNR，dB）

{{EXPO}}

## 4. 训练位姿的误差

相机中心（cm）、旋转（°），都是对参考位姿的均方根误差，不对齐。ORB-SLAM3 在组合条件上没有算均方根误差。

{{POSE}}

## 5. LPIPS，测试集（越低越好）

{{LPIPS}}

## 6. 耗时

空闲机器，种子 4，每步只量了一次。Method B 修正完位姿以后，训练和 Frozen 一样，所以多花的时间是匹配加修正。

{{COST}}

## 重新生成

在仓库根目录运行 `python results/make_final_results.py`，不需要 GPU。文字改在 `README.template.md` 里，`README.md` 会被覆盖。
原始记录在 [`outputs/final_v23/`](../experiments/wp4-v4-pilot/outputs/final_v23/README.md) 和 `outputs/diagnostics/orb_*.json`。
