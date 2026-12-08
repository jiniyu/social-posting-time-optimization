# 数据总览 · 6 个练习项目

> 每个仓库的 `data/sample/` 都附带可直接使用的练习数据。在 GitHub 上点开 CSV 可在线查看表格，进入文件详情页用 `Raw` / `Download` 下载，或 `git clone` 整个仓库一次性取回。

**合规前提**：全部数据已脱敏、合成或来自公开数据集，不含姓名、学号、手机号、身份证、邮箱、密钥、账号或本机路径；仅供学习与练习，不得商用。

| 项目 | 数据性质 | 数据文件 | 规模 | 大小 | 查看 / 下载 |
|---|---|---|---|---|---|
| [城市轨道交通客流分析与预测](https://github.com/jiniyu/metro-passenger-flow-forecast) | 竞赛附件 · 城市级聚合统计 | `附件1.xlsx` | 67532 行 × 10 列 | 4722 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B61.xlsx) |
|  |  | `附件1_preview.csv` | 200 行 × 10 列 | 13 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B61_preview.csv) |
|  |  | `附件2.xlsx` | 3600 行 × 8 列 | 212 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B62.xlsx) |
|  |  | `附件2_preview.csv` | 200 行 × 8 列 | 10 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B62_preview.csv) |
|  |  | `附件3.xlsx` | 55 行 × 3 列 | 13 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B63.xlsx) |
|  |  | `附件4.xlsx` | 55 行 × 8 列 | 13 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B64.xlsx) |
|  |  | `附件5/result1.xlsx` | 24 行 × 31 列 | 12 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B65/result1.xlsx) |
|  |  | `附件5/result2.xlsx` | 54 行 × 7 列 | 11 KB | [打开文件](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/data/sample/%E9%99%84%E4%BB%B65/result2.xlsx) |
| [电信客户流失预测](https://github.com/jiniyu/telco-churn-prediction) | IBM Telco 公开数据集 · 数值化版 | `train.csv` | 7032 行 × 19 列 | 326 KB | [打开文件](https://github.com/jiniyu/telco-churn-prediction/blob/main/data/sample/train.csv) |
|  |  | `train_preview_200.csv` | 200 行 × 19 列 | 9 KB | [打开文件](https://github.com/jiniyu/telco-churn-prediction/blob/main/data/sample/train_preview_200.csv) |
| [网络评论有用性预测建模](https://github.com/jiniyu/review-helpfulness-modeling) | 合成样本 · 非真实评论 | `review_preview_200.csv` | 200 行 × 11 列 | 54 KB | [打开文件](https://github.com/jiniyu/review-helpfulness-modeling/blob/main/data/sample/review_preview_200.csv) |
|  |  | `网络评论原始数据(1).xlsx` | 600 行 × 11 列 | 49 KB | [打开文件](https://github.com/jiniyu/review-helpfulness-modeling/blob/main/data/sample/%E7%BD%91%E7%BB%9C%E8%AF%84%E8%AE%BA%E5%8E%9F%E5%A7%8B%E6%95%B0%E6%8D%AE%281%29.xlsx) |
| [酒店评论挖掘](https://github.com/jiniyu/hotel-review-mining) | 脱敏抽样 · userid 已匿名 | `hotel_preview_200.csv` | 200 行 × 12 列 | 15 KB | [打开文件](https://github.com/jiniyu/hotel-review-mining/blob/main/data/sample/hotel_preview_200.csv) |
|  |  | `hotel_review_data_mini.csv` | 5000 行 × 12 列 | 368 KB | [打开文件](https://github.com/jiniyu/hotel-review-mining/blob/main/data/sample/hotel_review_data_mini.csv) |
| [自行车销售数据大屏](https://github.com/jiniyu/bike-sales-dashboard) | Kaggle 公开数据集 · 全量 | `Sales.csv` | 113036 行 × 18 列 | 14883 KB | [打开文件](https://github.com/jiniyu/bike-sales-dashboard/blob/main/data/sample/Sales.csv) |
|  |  | `Sales_preview_200.csv` | 200 行 × 18 列 | 27 KB | [打开文件](https://github.com/jiniyu/bike-sales-dashboard/blob/main/data/sample/Sales_preview_200.csv) |
| [社交媒体发布时间优化](https://github.com/jiniyu/social-posting-time-optimization) | 脚本内置合成演示数据 | `cleaned_demo.csv` | 400 行 × 12 列 | 60 KB | [打开文件](https://github.com/jiniyu/social-posting-time-optimization/blob/main/data/sample/cleaned_demo.csv) |
|  |  | `posts_demo.csv` | 400 行 × 6 列 | 33 KB | [打开文件](https://github.com/jiniyu/social-posting-time-optimization/blob/main/data/sample/posts_demo.csv) |

## 各项目字段与来源

每个仓库的 [`docs/DATA.md`](docs/DATA.md) 提供完整字段字典（逐列含义与取值）、数据来源与许可、文件格式与编码、使用注意事项；`data/sample/README.md` 提供把数据放到脚本能读的位置的命令。

| 项目 | 字段字典 | 数据来源 |
|---|---|---|
| [城市轨道交通客流分析与预测](https://github.com/jiniyu/metro-passenger-flow-forecast) | [`docs/DATA.md`](https://github.com/jiniyu/metro-passenger-flow-forecast/blob/main/docs/DATA.md) | 数学建模竞赛 B 题随题附件（城市级日度/月度聚合统计） |
| [电信客户流失预测](https://github.com/jiniyu/telco-churn-prediction) | [`docs/DATA.md`](https://github.com/jiniyu/telco-churn-prediction/blob/main/docs/DATA.md) | IBM Telco Customer Churn（Kaggle 公开数据集，数值化版） |
| [网络评论有用性预测建模](https://github.com/jiniyu/review-helpfulness-modeling) | [`docs/DATA.md`](https://github.com/jiniyu/review-helpfulness-modeling/blob/main/docs/DATA.md) | 程序生成的合成样本（字段结构参照课程评论数据，内容非真实） |
| [酒店评论挖掘](https://github.com/jiniyu/hotel-review-mining) | [`docs/DATA.md`](https://github.com/jiniyu/hotel-review-mining/blob/main/docs/DATA.md) | 课程酒店评论数据的随机抽样，userid 已替换为匿名编号 |
| [自行车销售数据大屏](https://github.com/jiniyu/bike-sales-dashboard) | [`docs/DATA.md`](https://github.com/jiniyu/bike-sales-dashboard/blob/main/docs/DATA.md) | Kaggle 公开数据集 Bike Sales in Europe（113,036 条订单） |
| [社交媒体发布时间优化](https://github.com/jiniyu/social-posting-time-optimization) | [`docs/DATA.md`](https://github.com/jiniyu/social-posting-time-optimization/blob/main/docs/DATA.md) | 脚本内置合成的演示数据（400 行，虚构链接） |

## 统一使用注意事项

- 竞赛附件与课程衍生数据版权归原提供方，仅限教学练习，请勿二次分发或商用。
- 合成数据（评论、发帖演示）不能用于得出真实业务结论。
- 公开数据集（Telco、Bike Sales）请遵守各自平台的许可与引用要求。
- 抽样 / 预览文件的统计结果与全量数据不同；需要完整数据请下载对应全量文件。
- 使用自备数据前请先完成脱敏，并核对字段结构是否与 `docs/DATA.md` 一致。
