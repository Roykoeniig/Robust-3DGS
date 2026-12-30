# 面向机器人建图的鲁棒 3D 高斯泼溅

**代码库共同作者**　[Rongshun Wang](https://github.com/Roykoeniig) · [Tiancheng Zheng](https://github.com/TCZ1007) · [Yiwei Wang](https://github.com/RyanYiwei)

ETH Zürich · Vision Algorithms for Mobile Robotics · [引用信息](../CITATION.cff)

[English](../README.md) · [正文结果](../results/README.md) · [附录与消融实验](../results/APPENDIX.md) · [复现指南](reproduction.md) · [原始实验说明](https://github.com/Roykoeniig/Robust-3DGS/blob/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e/README.zh.md)

一张渲染图看起来很清晰，图中的物体却可能出现在错误的位置。这个 VAMR 项目研究相机位置、朝向和图像质量的误差会怎样影响 3D Gaussian Splatting（3DGS）建图，以及在训练前先修正相机轨迹能改善多少。

![TUM desk 场景中，相机原图与四种方法的渲染图及局部放大对比](../assets/figures/wp4_examples_final.png)

*观察第二行的红色物体。每张图的十字线都在相同的像素位置，因此可以同时比较物体的位置和清晰度。图中分数只对应验证集的这个视角，使用 L5 旋转抖动和随机种子 6。*

## 快速运行

在克隆后的仓库根目录运行以下命令。建议使用 Python 3.10 或更新版本。这个示例在 CPU 上模拟 60 个相机位姿及带噪声的相对运动测量，无需下载数据集。

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
OPENBLAS_NUM_THREADS=1 python demo.py --output trajectory.csv
```

在这组合成数据上，算法完整保留了无扰动轨迹，将漂移轨迹的相机中心均方根误差从约 10.83 cm 降至 0.11 cm。[源码](../robust3dgs/v4p/)和[测试](../tests/)可直接查看。真实 RGB-D 实验的训练步骤见[数据与训练指南](data.md)。

## 先校正位姿，能改善多少？

**Frozen** 直接使用输入的相机位置和朝向。**Method A** 在训练地图的同时优化相机位姿。**Method B**（`b6`）先用彩色图和深度图估计轨迹修正量，再利用没有参与求解的回环检查修正效果。回环指相机再次看到同一处场景时建立的对应关系。证据不足时，算法保留原始位姿。随后固定相机位姿训练地图。

| 训练输入 | desk 场景 Frozen → B | office 场景 Frozen → B | 配对提升 desk / office |
|---|---:|---:|---:|
| 无扰动 | 22.10 → 22.10 | 23.65 → 23.65 | 0.00 / 0.00 |
| 旋转抖动 L5 | 12.82 → 16.26 | 14.32 → 19.86 | +3.33 / +5.29 |
| 平移抖动 L5 | 15.34 → 18.62 | 15.03 → 19.25 | +3.28 / +4.51 |
| 混合抖动 L5 | 11.79 → 15.97 | 13.38 → 17.50 | +3.97 / +4.43 |
| 航向漂移 L5 | 13.48 → 21.27 | 13.84 → 21.73 | +7.78 / +7.91 |
| 平移漂移 L5 | 12.09 → 17.88 | 12.91 → 18.90 | +5.65 / +5.88 |

表格列出**测试集 PSNR**，单位为 dB，越高越好。评测时直接在给定的相机位姿上渲染，不做额外对齐。两个场景分别来自 TUM RGB-D 的 `fr1/desk` 和 `fr3/long_office_household`。L5 表示较强的扰动。表中各方法取随机种子 4、5、6 的中位数。最后一列先在相同种子内做差，再取中位数，可能与前面两列直接相减的结果不同。

[中位数表](../results/scores_median.csv) · [各随机种子的数据](../results/scores_per_seed.csv) · [耗时](../results/times_s.csv) · [方法流程图](../assets/figures/wp4_pipeline_final.png)

**结论的适用范围。** 上表仅覆盖两个 TUM 场景。遇到单独的尺度漂移，Method B 会保留输入位姿。如果先针对每张评测图优化相机位姿再打分，部分 Method A 变体会反超。详见[附录](../results/APPENDIX.md)、[测试前写定的判定](../experiments/wp4-v4-pilot/MAIN_TEXT_VERDICTS.md)和[测试集对照](../experiments/wp4-v4-pilot/MAIN_TEXT_TEST_SCORES.md)。

## 实验导航

| 阶段 | 研究问题 | 代码和结果 |
|---|---|---|
| 基础复现 | 同一组 truck 视角下，两种实现有何差异？ | [官方 3DGS](../experiments/3dgs-reproduce/README.md) · [Nerfstudio](../experiments/nerfstudio-reproduce/README.md) |
| WP1 基线 | 加入传感器深度对重建有什么影响？ | [实验设置](../experiments/wp1-tum-baseline/README.md) · [TUM 结果](../experiments/wp1-tum-baseline/docs/results.md) |
| WP2 受控扰动 | 从多大的扰动开始，重建质量会明显下降？ | [预实验](../experiments/wp2-pose-jitter/README.md) · [TUM](../experiments/wp2-v2-degradations/README.md) · [Replica](../experiments/wp2-replica/README.md) |
| WP3 失败分析 | 更换场景和评分方式后，哪些现象依然存在？ | [TUM 测量](../experiments/wp2-v2-degradations/docs/results.md) · [局限性](../experiments/wp2-v2-degradations/docs/discussion.md) · [Replica 测量](../experiments/wp2-replica/docs/results.md) |
| WP4 前三轮 | 评分提升中有多少来自对齐和曝光补偿？ | [联合修正](../experiments/wp4-correction/README.md) · [位姿优化](../experiments/wp4-v2-pose/README.md) · [直接渲染](../experiments/wp4-v3-direct/README.md) |
| WP4 第四轮 | 哪些情况下应该保留输入位姿？ | [实验设计](../experiments/wp4-v4-pilot/README.md) · [修正算法](../robust3dgs/v4p/real_errors_v6.py) · [判定规则](../robust3dgs/v4p/heldout_decide.py) |

WP3 复用 WP2 的运行记录。另见[报告插图](../assets/figures/)、[文献综述](reports/)、[研究笔记](research_notes/)和[离线网页](sites/)。引用 WP4 时请使用 **2026 年 12 月 29 日的[正文和附录](../results/)**。早期笔记中漂移修正和 ORB-SLAM3 的数值对应旧版实验。

## 本地核验

在仓库根目录用 Python 3.10 或更新版本运行以下命令。默认检查无需 GPU 或第三方依赖，临时生成的文件不会覆盖原始结果。

```bash
python3 scripts/verify_results.py
```

脚本核对 WP1 和 WP2 的表格、WP4 的八份代码清单，并从已保存的分数重新生成 WP4 正文和附录。安装 NumPy 后，可运行 `python3 scripts/verify_results.py --views` 进一步核验逐帧指标和轨迹。WP4 第四轮验证集的 1,021 次独立运行中，**452 次**有逐帧记录可供复核。具体范围见[复现指南](reproduction.md)。

## 来源

[团队仓库](https://github.com/Roykoeniig/Robust-3DGS/commit/781c14fa8adad1b22e126b6d8358bfc60f257830)的提交 `781c14f` 已包含在 [WP4 仓库](https://github.com/TCZ1007/tcz-scripts-and-results-wp4/commit/1ae9013a2ee1028f3b51aa2e27473990dfc87f4e) 的 `1ae9013` 历史中。本仓库保留了全部 246 次原始提交及作者信息。引用或复用时请查看[数据和软件来源](reproduction.md#data-and-software-credits)。
