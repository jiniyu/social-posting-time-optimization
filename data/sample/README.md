# 练习数据 · 查看 / 下载

这里的文件可直接在 GitHub 页面上查看（CSV 会渲染成表格）；进入文件详情页后用 `Raw` 或 `Download` 下载，或 `git clone` 整个仓库一次性取回。

| 文件 | 格式 | 规模 | 大小 | 性质 |
|---|---|---|---|---|
| [`cleaned_demo.csv`](cleaned_demo.csv) | CSV | 400 行 × 12 列 | 60 KB | 脚本内置合成演示数据 |
| [`posts_demo.csv`](posts_demo.csv) | CSV | 400 行 × 6 列 | 33 KB | 脚本内置合成演示数据 |

## 放到脚本能读的位置

```bash
python src/experiment_ch7.py --data data/sample/posts_demo.csv --out results
```

## 合规说明

- 所有文件已脱敏 / 合成 / 来自公开数据集，不含姓名、学号、手机号、身份证、邮箱、密钥、账号或本机路径。
- 仅供学习与练习，不得用于商业用途或作为真实业务结论。
- 完整字段含义、数据来源与许可见 [`../../docs/DATA.md`](../../docs/DATA.md)。
