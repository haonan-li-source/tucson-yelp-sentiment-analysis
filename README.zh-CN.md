# Tucson Yelp 评论情感与客户画像分析

[English README](README.md)

本课程咨询项目分析 Tucson 餐厅评论中的语言、评分和互动信号。公开版只展示已经实现的两项工作：评论级情感分析，以及经过匿名化处理的客户级聚类。

## 项目内容

- 使用 VADER 和 TextBlob 对本地评论文本进行情感评分。
- 按星级和月份汇总情感变化。
- 仅在内存中聚合重复评论者，并根据评分、情感和互动特征进行聚类。
- 使用五折交叉验证，对比“仅互动特征”和“互动特征 + VADER 情感”的简洁评分模型。
- 只输出汇总表、模型指标和不含个人标识的图表。

公开版主动删除了词云和“热门评论原文”等展示，因为这些内容可能泄露单条评论中的原始措辞。

## 已核验结果

仓库中的结果由课程项目使用的 2,000 行 Tucson 子集生成：

| 检查项 | 结果 |
|---|---:|
| 评论数量 | 2,000 |
| 纳入聚类的重复评论者（至少 2 条评论） | 134 |
| 客户簇数量 | 4 |
| 轮廓系数 | 0.387 |
| 仅互动特征模型的平均交叉验证 R² | 0.092 |
| 加入 VADER 后的平均交叉验证 R² | 0.370 |
| 平均交叉验证 R² 差值 | 0.278 |

这里的 R² 对比只表示该子集上的描述性预测结果；本项目没有对两个模型的差异进行假设检验，也不能证明情感变化导致评分变化。

![不同星级的情感分布](results/figures/sentiment_by_rating.png)

![匿名客户聚类](results/figures/customer_clusters.png)

## 本地运行

```bash
python -m venv .venv
```

激活虚拟环境后安装依赖：

```bash
python -m pip install -r requirements.txt
python -m nltk.downloader vader_lexicon
```

按照 Yelp 当前使用条款自行获取数据，并将本地子集放在 `data/tucson_restaurants_yelp.csv`，然后运行：

```bash
python analysis.py --input data/tucson_restaurants_yelp.csv --output results
```

字段要求和隐私说明见 [data/README.md](data/README.md)。

## 可复现边界

仓库不提供原始 CSV，因为其中包含评论文本和用户标识，并受到 Yelp 使用条款约束。使用完全相同的 2,000 行课程子集可以复现仓库中的汇总结果；如果重新构造 Tucson 子集，样本量、聚类结果和模型指标可能不同。

脚本只在内存中读取 `user_id` 和评论文本，用于聚合和情感评分，不会将二者写入结果目录。

## 团队贡献

本项目由 **Haonan Li（李昊男）** 与 **Zhiyuan Lin** 两人合作完成。原始提交材料中的分工说明为：

- 代码：Haonan Li 约 40%，Zhiyuan Lin 约 60%。
- 海报写作与版式：Haonan Li 约 60%，Zhiyuan Lin 约 40%。

数据整理、分析、解释与展示由两位成员协同完成；上述比例是课程提交所要求的主要责任划分，并不表示某一部分由单人独占完成。仓库只包含汇总且已去标识化的结果。

## 局限性

- 项目属于探索性、描述性分析，不提供因果结论。
- 聚类结果会受到特征、标准化方式、样本和簇数量影响。
- 情感工具可能无法准确识别讽刺、混合情绪、文化语境和餐饮领域特有表达。
- 评分与互动数是 Yelp 平台中的行为信号，不能直接推广到其他平台。
- 本仓库不包含餐厅排序或建议模块。

## 数据来源

Yelp，*Yelp Open Dataset*。请通过[官方数据集页面](https://business.yelp.com/data/resources/open-dataset/)查看数据及最新使用条款。

除非两位贡献者共同同意，本仓库中的团队课程成果暂不授予再利用许可。
