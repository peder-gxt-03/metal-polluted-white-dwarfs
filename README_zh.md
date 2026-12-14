# 在 LAMOST 和 SDSS 光谱中搜寻金属污染白矮星

[English](README.md)

我们将 Gentile Fusillo 等人（2021）的 Gaia EDR3 白矮星候选表与 LAMOST、SDSS 光谱交叉匹配，寻找 Ca II K 线（3933.7 Å）和 H 线（3968.5 Å）的吸收特征。筛选时，我们比较谱线中心与两侧的平均通量，在原始光谱和平滑后的光谱上分别计算通量差。

SDSS 的 3,729 份光谱中，有 [478 份通过筛选](data/sdss_candidates.csv)。在 LAMOST [初筛样本](data/lamost_preliminary.csv)中，我们进一步选取 `SNRU > 10` 且 `SUBCLASS == 'WD'` 的光谱，得到 [161 份光谱](data/lamost_candidates.csv)，对应 145 个不同的 WDJ 名称。各表的字段和重复观测的计数方式见[星表说明](data/README.md)。

## Ca II 谱线拟合

我们另外选取了 Kepler 等人（2021）样本中的 [190 份 SDSS 光谱](data/sdss_reference.csv)。在 K 线和 H 线附近，我们分别用直线和叠加高斯分量的直线拟合光谱，再用赤池信息量准则（AIC）比较两种模型。

![SDSS 11277-58450-872 的 Ca II K、H 线和 H 线附近的拟合结果](figures/sdss-11277-58450-872.png)

*SDSS 11277-58450-872。右图放大了左图中浅绿色的波段，展示用缩放后的通量拟合 Ca II H 线的结果。星表中的分类依据是 K、H 两个波段的原始通量拟合结果。*

## 运行代码

在项目根目录安装依赖并启动 JupyterLab。

```bash
python -m pip install -r requirements.txt
python -m jupyterlab
```

1. [Gaia 样本选择与交叉匹配](notebooks/01_sample_and_spectra.ipynb)
2. [候选星表与 Ca II 谱线筛选](notebooks/02_catalogs_and_screening.ipynb)
3. [SDSS 文献样本的模型比较](notebooks/03_reference_comparison.ipynb)

三个 Notebook 中的示例都可以离线运行。处理实际光谱时，需另行下载 FITS 文件，按示例中的目录结构放在 `work/` 下。第一个 Notebook 介绍了如何在 LAMOST 网站上检索和下载光谱。在线查询 SDSS 需另装 `astroquery`。

如果只想查看各表的统计数据，用 Python 3.10 或更高版本运行 `python -m src.catalogs` 即可，无需安装第三方库。
