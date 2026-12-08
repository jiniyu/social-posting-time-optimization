# 社交媒体内容发布时间优化（时序建模）

按时间有序划分训练 XGBoost 预测加权互动热度，配套滚动回测、Prophet 趋势参考与未来一周 Top10 发布时段推荐，并自动生成实验报告。

## 目录结构

```
├── src/experiment_ch7.py    # 主脚本（含演示数据生成器）
├── docs/
│   ├── DATA.md
│   ├── METHODOLOGY.md
│   └── EXPERIMENT_REPORT.md  # 示例实验报告
├── results/                 # 预生成的小结果表示例
└── requirements.txt
```

## 数据说明

**无需外部数据即可运行**：未提供 `--data` 时脚本会生成 400 行演示数据（固定 seed=42）。接入真实数据时用 `--data` 指定 CSV / XLSX。

> **本仓库不附带任何原始数据、密钥或个人身份信息。** 数据来源、字段口径、获取方式与处理说明见 [`docs/DATA.md`](docs/DATA.md)。

## 运行 / 使用

### 环境准备

```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 运行步骤

```bash
# 直接用内置演示数据跑通全流程
python src/experiment_ch7.py --out results

# 接入自有数据
python src/experiment_ch7.py --data data/posts.csv --out results
```

## 结果摘要

输出 `metrics.csv`、`rolling_backtest.csv`、`prophet_forecast.csv`、`future_top10.csv`、`future_best_per_day.csv` 与 `report.md`。示例报告见 `docs/EXPERIMENT_REPORT.md`：XGBoost 单次划分 MAE 0.918，4 折滚动回测平均 MAE 0.8809，同期基线 0.7674 —— 说明时段效应不足以直接外推。

## 复现与注意事项

- **必须按时间划分**（脚本已实现），禁止随机打乱，否则会产生时间泄漏。
- 结论是相关性预测，需 A/B 测试验证因果效果；单一账号数据存在固定效应。
- Prophet 为可选依赖，未安装时脚本跳过该段。

## 许可

代码与文档采用 [MIT](LICENSE) 许可。原始数据权利归原提供方所有；第三方库与数据集请遵守各自许可与引用要求。
