# Grid 273 网格流量预测

AIE1903 小组使用 273 个网格的六天五分钟流量，一次预测未来 289 步，共 78,897 个网格预测值。最终提交为 **Multiscale**。仓库同时保留 V2、Unified 与各自的正式预测、历史回测和演示。

## 模型下载与复现

| 模型 | 完整模型包 | 解压后的运行入口 |
|---|---|---|
| Multiscale | [下载模型包](models/Grid273_multiscale_model.zip) | 进入 `Grid273_multiscale/`，安装 `requirements.txt`，运行 `python predict.py --output rebuilt_multiscale.csv`。首次推理需要下载 Chronos-2 权重，也可用 `--model` 指向本地快照。 |
| V2 | [下载模型包](models/grid273_v2_reproducibility.zip) | 进入 `grid273_v2_repro/`，按包内 README 安装依赖，运行 `python reproduce_v2.py`。随包缓存支持离线复现，并可核对正式提交的文件哈希。 |
| Unified | [下载四折模型包（Release 附件，约 648 MB）](https://github.com/eric1372428/grid273-multiscale-forecasting/releases/download/v1.0/Eric_Grid273_Unified_4Fold.zip) | 解压 `Eric_Grid273_Unified_4Fold/`，在 Jupyter 中运行 `run_unified_4fold.ipynb`。包内有分位数、专项与概率缓存，使用 CPU，建议至少预留 12 GB 内存。 |

三个原始 ZIP 的 SHA-256 见[校验清单](models/SHA256SUMS)。[正式提交 CSV](submissions/) 每份含时间戳和 273 个网格列。

**Multiscale** 在五分钟基线上叠加两层修正。细尺度从同网格、相近钟点的历史估计目标流量，分别学习上调和下调幅度。粗尺度把 15、30 分钟预测对齐到五分钟，在高流量段引入有界修正。冻结分支特征后，仅拟合十个权重及一个辅助变量，最终七项权重非零。

**V2** 针对反复出现的极小正值作下调，对经常达标的活跃时段作补偿。**Unified** 将五类专项信息合成为四个点预测候选；对起报前平均流量最高的 40 个网格作算术平均，对其余 233 个网格在对数空间融合。

## 交互式预测点图

下载或克隆仓库后，用浏览器打开 HTML，即可离线换网格、缩放和查看五分钟数据。GitHub 文件页提供下载。

| 点图 | 可查看的数据 |
|---|---|
| [Multiscale 全量预测点图](charts/multiscale/all-points.html) | 同一时间轴展示六天 1,728 步实测、五个 289 步回测窗及正式提交全部 289 步，可切换单网格或 273 个网格合计。 |
| [Multiscale 五窗口回测原图](charts/multiscale/backtest.html) | 起点 861、1006、1150、1295、1439 可单独查看。861 与 1150 用于拟合，部分窗口重叠。 |
| [Multiscale 正式预测原图](charts/multiscale/forecast.html) | 全部 78,897 个正式预测值，可叠加起报前一天实测。 |
| [V2 三折回测与正式预测](charts/v2/all-points.html) | 六天实测、三个回测窗（861、1150、1439）及正式预测。三折逐点预测的 MAE 和 RMSE 与 V2 归档分数一致。 |
| [Unified 四折交互原图](charts/unified/four-fold.html) | 六天历史、四个回测窗（572、861、1150、1439）及正式预测。融合层使用留一窗口验证，各折可利用其余折的数据。 |

正式预测时段为 2024-12-06 23:50 至 2024-12-07 23:50。该区间展示预测；有实测值的历史窗口用于逐点误差比较。各模型包内的使用说明详述验证口径。

## 细尺度与粗尺度演示

- [细尺度固定窗口](demos/fine-fixed-window.html) 可用同一网格和时间窗演示不同权重对各点的影响。
- [细尺度多案例](demos/fine.html) 展示低流量锚点与两档方向项。
- [粗尺度演示](demos/coarse.html) 展示 15 分钟和 30 分钟分支如何改变高流量段。
- [原组合演示](demos/Grid273_Live.html) 保留汇报时的交互页面。JavaScript 随 HTML 一起保存，浏览器可直接运行。

## 线上正式成绩

| 模型 | MAE | RMSE | MAPE | Masked MAPE ≥1 万 | Masked MAPE ≥10 万 | 标准单位总分 |
|---|---:|---:|---:|---:|---:|---:|
| Multiscale | 132,942.8587 | 565,764.1770 | 93.0406% | 54.9967% | 42.9765% | 326.3986 |
| V2 | 131,868.3113 | 564,626.8383 | 330.6856% | 52.4049% | 42.5214% | 402.5817 |
| Unified | 136,816.5507 | 571,360.5209 | 83.5489% | 56.6467% | 43.4234% | 328.6142 |

按小组的选型标准，五项分数分别除以 1500、4000、3、1.5、1.5 后相加，百分数按表中数值代入，总分越低越好。Multiscale 比 Unified 低 2.216，比 V2 低 76.183。

## 重建全量点图

安装 Python 3、NumPy 和 pandas，在仓库根目录运行 `python tools/build_overviews.py`。脚本使用[历史逐点预测](points/)、模型包内的训练表和正式 CSV，生成 Multiscale 与 V2 的全量图。其余三个原图保留归档版本。
