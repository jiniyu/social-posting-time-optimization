#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
第七章实验：AI驱动的社交媒体内容发布时间优化
================================================
可运行版本（自包含：无需爬虫、无需联网即可跑通全流程）

用法
----
    python experiment_ch7.py
    python experiment_ch7.py --data xhs_data.csv --out outputs
    python experiment_ch7.py --n 600 --seed 7

依赖
----
    必需: pandas numpy matplotlib scikit-learn
    可选: xgboost（没有则自动回退到 HistGradientBoostingRegressor）
          prophet（没有则跳过时间序列部分）
"""

from __future__ import annotations

import argparse
import json
import logging
import random
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from sklearn.metrics import mean_absolute_error, mean_squared_error
from sklearn.ensemble import HistGradientBoostingRegressor

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s")
logger = logging.getLogger("ch7")


def _try_import_xgb():
    try:
        from xgboost import XGBRegressor
        return XGBRegressor
    except Exception:
        return None


def _try_import_prophet():
    try:
        from prophet import Prophet
        return Prophet
    except Exception:
        return None


XGBRegressor = _try_import_xgb()
Prophet = _try_import_prophet()

TARGET = "heat"
FEATURES = ["hour", "weekday", "is_weekend", "days_since_last_post", "rolling_7_heat"]


def setup_cn_font():
    """选择系统里真正可用的中文字体，避免 macOS 上误选 Microsoft YaHei 导致中文丢字。"""
    import matplotlib.font_manager as fm

    candidates = [
        "PingFang SC", "Arial Unicode MS", "Heiti SC",
        "Hiragino Sans GB", "STHeiti",
        "Microsoft YaHei", "SimHei",
        "Noto Sans CJK SC", "WenQuanYi Micro Hei",
        "DejaVu Sans",
    ]
    available = {f.name for f in fm.fontManager.ttflist}
    for name in candidates:
        if name in available:
            plt.rcParams["font.sans-serif"] = [name, "DejaVu Sans"]
            plt.rcParams["axes.unicode_minus"] = False
            logger.info("已选择中文字体：%s", name)
            return
    # 一个都没找到时至少保证负号正常显示
    plt.rcParams["axes.unicode_minus"] = False
    logger.warning("未找到可用的中文字体，图中中文可能无法显示。")


def parse_args():
    p = argparse.ArgumentParser(description="第七章实验：社交媒体内容发布时间优化")
    p.add_argument("--data", type=str, default=None,
                   help="CSV/Excel 数据路径；缺省使用内置演示数据")
    p.add_argument("--out", type=str, default="outputs", help="输出目录")
    p.add_argument("--n", type=int, default=400, help="演示数据行数")
    p.add_argument("--seed", type=int, default=42)
    return p.parse_args()


TOPICS = ["活动宣传", "新品发布", "节日福利", "产品测评", "幕后花絮",
          "用户返图", "教程攻略", "联名周边", "直播预告", "抽奖互动"]


def make_demo_data(n=400, seed=42, days_span=90, now=None):
    rng = np.random.default_rng(seed)
    random.seed(seed)
    now = now or datetime.now().replace(minute=0, second=0, microsecond=0)

    is_evening = rng.random(n) < 0.60
    hours = np.where(is_evening, rng.integers(17, 23, n), rng.integers(8, 17, n))
    day_offsets = rng.integers(0, days_span, n)
    minutes = rng.choice([0, 5, 10, 15, 20, 25, 30, 35, 40, 45, 50, 55], n)

    rows = []
    for i in range(n):
        dt = (now - timedelta(days=int(day_offsets[i]))).replace(
            hour=int(hours[i]), minute=int(minutes[i]), second=0, microsecond=0
        )
        h = dt.hour
        base = 180.0 * (
                0.40
                + 0.60 * np.exp(-((h - 20) ** 2) / 18.0)
                + 0.35 * np.exp(-((h - 12.5) ** 2) / 4.0)
        )
        weekday_factor = 1.25 if dt.weekday() >= 5 else 1.0
        quality = float(np.exp(rng.normal(0, 0.7)))
        likes = int(max(1, base * weekday_factor * quality * rng.uniform(0.5, 2.0)))
        collects = int(max(0, likes * rng.uniform(0.10, 0.40)))
        comments = int(max(0, likes * rng.uniform(0.02, 0.12)))

        age_days = (now - dt).total_seconds() / 86400.0
        r = rng.random()
        if age_days < 1:
            if r < 0.5:
                hours_ago = int(max(1, (now - dt).total_seconds() // 3600))
                tstr = f"{hours_ago}小时前"
            else:
                tstr = dt.strftime("%Y-%m-%d %H:%M:%S")
        elif age_days < 2:
            tstr = (f"昨天 {dt.hour:02d}:{dt.minute:02d}"
                    if r < 0.5 else dt.strftime("%Y-%m-%d %H:%M:%S"))
        else:
            tstr = (f"{dt.month}月{dt.day}日 {dt.hour:02d}:{dt.minute:02d}"
                    if r < 0.6 else dt.strftime("%Y-%m-%d %H:%M:%S"))

        rows.append({
            "标题": f"{random.choice(TOPICS)}｜第{int(rng.integers(1, 99))}期",
            "点赞数": likes,
            "评论数": comments,
            "收藏数": collects,
            "发布时间": tstr,
            "链接": f"https://demo.example.com/note/{i}",
        })
    return pd.DataFrame(rows)


def parse_publish_time(val, now=None):
    now = now or datetime.now()
    if val is None:
        return pd.NaT
    if isinstance(val, float) and np.isnan(val):
        return pd.NaT
    if isinstance(val, (pd.Timestamp, datetime)):
        return pd.Timestamp(val)

    s = str(val).strip()
    if not s or s.lower() in ("nan", "none", "未知", "nat"):
        return pd.NaT
    s = s.replace("编辑于", "").strip()

    if s in ("刚刚", "刚才"):
        return pd.Timestamp(now).floor("h")

    m = re.search(r"(\d+)\s*分钟前", s)
    if m:
        return pd.Timestamp(now - timedelta(minutes=int(m.group(1)))).floor("h")

    m = re.search(r"(\d+)\s*小时前", s)
    if m:
        return pd.Timestamp(now - timedelta(hours=int(m.group(1)))).floor("h")

    if "昨天" in s:
        m = re.search(r"昨天\s*(\d{1,2}):(\d{2})", s)
        base = now - timedelta(days=1)
        if m:
            return pd.Timestamp(base.replace(hour=int(m.group(1)),
                                             minute=int(m.group(2)),
                                             second=0, microsecond=0))
        return pd.Timestamp(base).floor("h")

    m = re.search(r"(\d+)\s*天前", s)
    if m:
        return pd.Timestamp(now - timedelta(days=int(m.group(1)))).floor("h")

    m = re.search(r"(\d{4})[-/年](\d{1,2})[-/月](\d{1,2})", s)
    if m:
        hh, mm = 0, 0
        m2 = re.search(r"(\d{1,2}):(\d{2})", s)
        if m2:
            hh, mm = int(m2.group(1)), int(m2.group(2))
        return pd.Timestamp(int(m.group(1)), int(m.group(2)), int(m.group(3)), hh, mm)

    m = re.search(r"(\d{1,2})月(\d{1,2})日", s)
    if m:
        mon, day = int(m.group(1)), int(m.group(2))
        hh, mm = 0, 0
        m2 = re.search(r"(\d{1,2}):(\d{2})", s)
        if m2:
            hh, mm = int(m2.group(1)), int(m2.group(2))
        year = now.year
        ts = pd.Timestamp(year, mon, day, hh, mm)
        if ts > pd.Timestamp(now):
            ts = pd.Timestamp(year - 1, mon, day, hh, mm)
        return ts

    try:
        return pd.to_datetime(s)
    except Exception:
        return pd.NaT


def audit_and_clean(raw: pd.DataFrame, now=None):
    audit = {}
    audit["原始行数"] = int(len(raw))
    audit["缺失值"] = int(raw.isna().sum().sum())
    audit["完全重复行"] = int(raw.duplicated().sum())

    df = raw.copy()
    for c in ["标题", "点赞数", "评论数", "收藏数", "发布时间"]:
        if c not in df.columns:
            raise ValueError(f"数据缺少必要字段：{c}")

    if "链接" in df.columns:
        df = df.drop_duplicates(subset=["链接"]).copy()
    else:
        df = df.drop_duplicates().copy()

    df["发布时间"] = df["发布时间"].apply(lambda x: parse_publish_time(x, now))
    audit["时间解析失败行"] = int(df["发布时间"].isna().sum())
    df = df.dropna(subset=["发布时间"]).copy()

    for c in ["点赞数", "评论数", "收藏数"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0).clip(lower=0)

    df = df.sort_values("发布时间").reset_index(drop=True)
    audit["清洗后行数"] = int(len(df))
    return df, audit


def zscore(s: pd.Series) -> pd.Series:
    std = s.std(ddof=0)
    return (s - s.mean()) / (std if std > 1e-9 else 1.0)


def build_heat(df, w_like=0.5, w_collect=0.3, w_comment=0.2):
    df = df.copy()
    df["heat"] = (
            w_like * zscore(np.log1p(df["点赞数"]))
            + w_collect * zscore(np.log1p(df["收藏数"]))
            + w_comment * zscore(np.log1p(df["评论数"]))
    )
    return df


def make_features(df, target=TARGET):
    df = df.sort_values("发布时间").reset_index(drop=True).copy()
    df["hour"] = df["发布时间"].dt.hour
    df["weekday"] = df["发布时间"].dt.weekday
    df["is_weekend"] = (df["weekday"] >= 5).astype(int)
    dt_s = df["发布时间"].diff().dt.total_seconds().div(86400)
    fill = dt_s.median() if dt_s.notna().any() else 3.0
    df["days_since_last_post"] = dt_s.fillna(fill).clip(lower=0)
    df["rolling_7_heat"] = df[target].shift(1).rolling(7, min_periods=1).mean().bfill()
    return df


def make_model():
    if XGBRegressor is not None:
        return XGBRegressor(
            n_estimators=300, max_depth=4, learning_rate=0.05,
            subsample=0.9, colsample_bytree=0.9, random_state=42,
            n_jobs=2, verbosity=0,
        ), "XGBoost"
    return HistGradientBoostingRegressor(
        max_iter=300, max_depth=4, learning_rate=0.05, random_state=42
    ), "HistGradientBoosting(替代XGBoost)"


def time_split(df, test_ratio=0.2):
    k = max(1, int(len(df) * (1 - test_ratio)))
    return df.iloc[:k].copy(), df.iloc[k:].copy()


def baseline_predict(train, test, target=TARGET):
    hour_mean = train.groupby("hour")[target].mean()
    gmean = train[target].mean()
    return test["hour"].map(hour_mean).fillna(gmean).to_numpy()


def eval_metrics(y_true, y_pred, name):
    y_true = np.asarray(y_true, dtype=float)
    y_pred = np.asarray(y_pred, dtype=float)
    mae = mean_absolute_error(y_true, y_pred)
    rmse = float(np.sqrt(mean_squared_error(y_true, y_pred)))
    mask = y_true > 1e-6
    mape = np.nan
    if mask.any():
        mape = float(np.mean(np.abs((y_true[mask] - y_pred[mask]) / y_true[mask])) * 100)
    return {
        "模型": name,
        "MAE": round(mae, 4),
        "RMSE": round(rmse, 4),
        "MAPE(%)": round(mape, 2) if np.isfinite(mape) else "NA",
    }


def rolling_backtest(df, n_folds=4, min_train_ratio=0.5):
    df = df.sort_values("发布时间").reset_index(drop=True)
    n = len(df)
    start = int(n * min_train_ratio)
    remaining = n - start
    fold = max(5, remaining // n_folds)
    rows = []
    for f in range(n_folds):
        tr_end = start + f * fold
        te_end = min(tr_end + fold, n)
        if tr_end >= n or te_end - tr_end < 5:
            break
        tr, te = df.iloc[:tr_end], df.iloc[tr_end:te_end]
        model, _ = make_model()
        model.fit(tr[FEATURES], tr[TARGET])
        pred = model.predict(te[FEATURES])
        base = baseline_predict(tr, te, TARGET)
        rows.append({
            "折": f + 1,
            "训练区间": f"{tr['发布时间'].min():%Y-%m-%d}~{tr['发布时间'].max():%Y-%m-%d}",
            "测试区间": f"{te['发布时间'].min():%Y-%m-%d}~{te['发布时间'].max():%Y-%m-%d}",
            "模型MAE": round(mean_absolute_error(te[TARGET], pred), 4),
            "基线MAE": round(mean_absolute_error(te[TARGET], base), 4),
        })
    return pd.DataFrame(rows)


def build_future_candidates(last_dt, last_rolling, median_gap,
                            days=7, hours=range(9, 23)):
    rows = []
    base_date = (last_dt + timedelta(days=1)).normalize()
    for d in range(days):
        date = base_date + timedelta(days=d)
        for h in hours:
            ts = date.replace(hour=h)
            rows.append({
                "日期": date.strftime("%Y-%m-%d"),
                "星期": "一二三四五六日"[ts.weekday()],
                "时段": f"{h:02d}:00-{h + 1:02d}:00",
                "hour": h,
                "weekday": ts.weekday(),
                "is_weekend": int(ts.weekday() >= 5),
                "days_since_last_post": median_gap,
                "rolling_7_heat": last_rolling,
            })
    return pd.DataFrame(rows)


def save_hist(df, out):
    fig, axes = plt.subplots(1, 3, figsize=(14, 4))
    for ax, col in zip(axes, ["点赞数", "收藏数", "评论数"]):
        ax.hist(df[col], bins=40, edgecolor="black", alpha=0.7)
        ax.set_title(col)
        ax.set_xlabel("数值")
        ax.set_ylabel("频数")
    fig.suptitle("图1 互动指标分布（长尾特征）")
    plt.tight_layout()
    p = out / "fig1_interaction_hist.png"
    plt.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)
    logger.info("已保存：%s", p)


def save_hour_plot(df, out):
    g = df.groupby("hour")["heat"].mean()
    fig, ax = plt.subplots(figsize=(9, 4))
    ax.plot(g.index, g.values, "o-")
    ax.set_xlabel("小时")
    ax.set_ylabel("平均互动热度")
    ax.set_title("图2 不同发布小时的平均互动热度")
    ax.grid(alpha=0.3)
    plt.tight_layout()
    p = out / "fig2_hour_heat.png"
    plt.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_weekday_plot(df, out):
    g = df.groupby("weekday")["heat"].mean()
    labels = ["周一", "周二", "周三", "周四", "周五", "周六", "周日"]
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.bar([labels[i] for i in g.index], g.values)
    ax.set_xlabel("星期")
    ax.set_ylabel("平均互动热度")
    ax.set_title("图3 不同星期的平均互动热度")
    plt.tight_layout()
    p = out / "fig3_weekday_heat.png"
    plt.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_pred_plot(test, pred, out):
    fig, ax = plt.subplots(figsize=(11, 4))
    ax.plot(test["发布时间"].values, test[TARGET].values, "o-",
            label="实际热度", markersize=3)
    ax.plot(test["发布时间"].values, pred, "x--",
            label="模型预测", markersize=4)
    ax.set_xlabel("发布时间")
    ax.set_ylabel("互动热度")
    ax.set_title("图4 测试集实际值与预测值对比（按时间顺序）")
    ax.legend()
    plt.xticks(rotation=30)
    plt.tight_layout()
    p = out / "fig4_test_pred.png"
    plt.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)


def save_future_heatmap(cand, out):
    piv = cand.pivot_table(index="hour", columns="日期",
                           values="预测热度", aggfunc="mean")
    fig, ax = plt.subplots(figsize=(10, 6))
    im = ax.imshow(piv.values, aspect="auto", cmap="YlOrRd")
    ax.set_yticks(range(len(piv.index)))
    ax.set_yticklabels(piv.index)
    ax.set_xticks(range(len(piv.columns)))
    ax.set_xticklabels([str(c)[5:] for c in piv.columns], rotation=45)
    ax.set_xlabel("日期")
    ax.set_ylabel("小时")
    ax.set_title("图5 未来一周候选时段预测热度热力图")
    fig.colorbar(im, ax=ax, label="预测热度")
    plt.tight_layout()
    p = out / "fig5_future_heatmap.png"
    plt.savefig(p, dpi=150, bbox_inches="tight")
    plt.close(fig)


def df_to_md(df: pd.DataFrame) -> str:
    cols = list(df.columns)
    out = ["| " + " | ".join(map(str, cols)) + " |",
           "|" + "|".join(["---"] * len(cols)) + "|"]
    for _, row in df.iterrows():
        cells = []
        for c in cols:
            v = row[c]
            if isinstance(v, float):
                cells.append(f"{v:.3f}" if np.isfinite(v) else "NA")
            else:
                cells.append(str(v))
        out.append("| " + " | ".join(cells) + " |")
    return "\n".join(out)


def build_report(audit, metrics_df, rb_df, top_df, per_day_df,
                 model_name, prophet_note, out_path: Path):
    lines = []
    A = lines.append
    A("# 第七章实验报告：AI驱动的社交媒体内容发布时间优化\n")
    A("> 本报告由 `experiment_ch7.py` 自动生成，可作为实验报告骨架，建议结合个人分析补充。\n")

    A("## 一、数据审计与清洗\n")
    A("| 审计项 | 值 |")
    A("|---|---|")
    for k, v in audit.items():
        A(f"| {k} | {v} |")
    A("")

    A("## 二、模型与评价口径\n")
    A("- 预测目标：加权互动热度 `heat`（点赞 0.5 / 收藏 0.3 / 评论 0.2，先 log1p 再 z-score）")
    A("- 特征：hour、weekday、is_weekend、days_since_last_post、rolling_7_heat")
    A(f"- 主模型：{model_name}")
    A("- 划分方式：按时间排序，前 80% 训练、后 20% 测试（禁止随机划分）")
    A("- 评价指标：MAE、RMSE；MAPE 仅对热度为正的样本计算（热度可为负）\n")

    A("## 三、单次时序划分评价\n")
    A(df_to_md(metrics_df))
    A("")

    A("## 四、滚动回测\n")
    if rb_df is not None and len(rb_df) > 0:
        A(df_to_md(rb_df))
        A(f"\n平均模型 MAE：{rb_df['模型MAE'].mean():.4f}；平均基线 MAE：{rb_df['基线MAE'].mean():.4f}")
    else:
        A("样本量不足，未执行滚动回测。")
    A("")

    A("## 五、未来一周候选发布时间（Top 10）\n")
    A(df_to_md(top_df))
    A("")

    A("## 六、每天推荐时段\n")
    A(df_to_md(per_day_df))
    A("")

    if prophet_note:
        A("## 七、Prophet 趋势参考\n")
        A(prophet_note + "\n")

    A("## 八、策略建议（示例）\n")
    A("1. **高热度时段**：优先安排重点内容，提前备好素材与话题标签。")
    A("2. **中等热度时段**：发布轻量内容或做二次分发，成本低、试错空间大。")
    A("3. **低热度时段**：用于 A/B 测试或避开，不宜投放核心内容。")
    A("4. **节奏建议**：若历史显示固定节奏更有效，建议保持 2—4 周稳定槽位，而非频繁调时。")
    A("5. **验证建议**：模型输出是相关性预测，应通过 A/B 测试确认换时段是否真正提升互动。\n")

    A("## 九、局限与改进方向\n")
    A("- 数据仅来自单一账号/单一平台，存在账号固定效应，结论不宜直接外推。")
    A("- 未纳入内容主题、文本情感等特征，发布时间效应可能与内容质量混杂。")
    A("- 热度权重为主观设定，建议做权重敏感性分析。")
    A("- 预测为相关性，不等同因果；需实验设计或因果推断方法进一步验证。")
    A("- 建议多账号、跨平台采集，并按月或季度重新训练模型。\n")

    out_path.write_text("\n".join(lines), encoding="utf-8")


def load_csv_or_excel(path: Path) -> pd.DataFrame:
    if path.suffix.lower() in (".xlsx", ".xls"):
        return pd.read_excel(path)
    for enc in ("utf-8-sig", "utf-8", "gbk"):
        try:
            return pd.read_csv(path, encoding=enc)
        except Exception:
            continue
    return pd.read_csv(path)


def main():
    args = parse_args()
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    setup_cn_font()
    now = datetime.now().replace(minute=0, second=0, microsecond=0)

    if args.data:
        data_path = Path(args.data)
        if not data_path.exists():
            logger.error("数据文件不存在：%s", data_path)
            sys.exit(1)
        raw = load_csv_or_excel(data_path)
        logger.info("已加载外部数据：%s（%d 行）", data_path, len(raw))
    else:
        raw = make_demo_data(n=args.n, seed=args.seed, now=now)
        raw.to_csv(out / "xhs_demo_raw.csv", index=False, encoding="utf-8-sig")
        logger.info("未提供 --data，已生成演示数据 %d 行 → xhs_demo_raw.csv", len(raw))

    df, audit = audit_and_clean(raw, now=now)
    if len(df) < 30:
        logger.error("清洗后仅 %d 行，样本不足，无法建模。", len(df))
        sys.exit(1)
    logger.info("清洗完成：原始 %d 行 → 有效 %d 行", audit["原始行数"], len(df))

    df = build_heat(df)
    df = make_features(df, target=TARGET)
    df.to_csv(out / "cleaned_data_with_features.csv", index=False, encoding="utf-8-sig")

    train, test = time_split(df, test_ratio=0.2)
    logger.info("训练集 %d 行，测试集 %d 行", len(train), len(test))

    base_pred = baseline_predict(train, test, TARGET)

    model, model_name = make_model()
    model.fit(train[FEATURES], train[TARGET])
    pred = model.predict(test[FEATURES])

    metrics = [
        eval_metrics(test[TARGET].to_numpy(), base_pred, "同时段历史均值基线"),
        eval_metrics(test[TARGET].to_numpy(), pred, f"{model_name}（单次时序划分）"),
    ]
    metrics_df = pd.DataFrame(metrics)
    metrics_df.to_csv(out / "metrics.csv", index=False, encoding="utf-8-sig")
    print("\n=== 模型评价（单次时序划分）===")
    print(metrics_df.to_string(index=False))

    rb_df = rolling_backtest(df)
    if len(rb_df):
        rb_df.to_csv(out / "rolling_backtest.csv", index=False, encoding="utf-8-sig")
        print("\n=== 滚动回测 ===")
        print(rb_df.to_string(index=False))

    prophet_note = ""
    if Prophet is not None:
        try:
            ts = df.groupby(df["发布时间"].dt.date)["heat"].mean().reset_index()
            ts.columns = ["ds", "y"]
            ts["ds"] = pd.to_datetime(ts["ds"])
            ts = ts.sort_values("ds")
            if len(ts) >= 14:
                m = Prophet(weekly_seasonality=True, yearly_seasonality=False,
                            daily_seasonality=False)
                m.fit(ts)
                future = m.make_future_dataframe(periods=7)
                fc = m.predict(future)
                tail = fc.tail(7)[["ds", "yhat", "yhat_lower", "yhat_upper"]].copy()
                tail["ds"] = tail["ds"].dt.strftime("%Y-%m-%d")
                tail = tail.round(4)
                tail.to_csv(out / "prophet_forecast.csv", index=False, encoding="utf-8-sig")
                prophet_note = "Prophet 未来 7 天日粒度热度预测（趋势 + 周周期）：\n\n" + df_to_md(tail)
                fig = m.plot(fc)
                plt.title("图6 Prophet 日粒度热度预测")
                plt.tight_layout()
                plt.savefig(out / "fig6_prophet.png", dpi=150, bbox_inches="tight")
                plt.close("all")
                print("\n=== Prophet 未来 7 天 ===")
                print(tail.to_string(index=False))
        except Exception as e:
            logger.warning("Prophet 运行失败，已跳过：%s", e)
            prophet_note = f"Prophet 运行失败：{e}"
    else:
        logger.info("未检测到 prophet，跳过时间序列部分（可 pip install prophet 后重跑）")
        prophet_note = "未安装 prophet，本报告未包含时间序列分解结果。"

    last_dt = df["发布时间"].max()
    last_rolling = float(df["heat"].tail(7).mean())
    median_gap = float(df["days_since_last_post"].median())
    cand = build_future_candidates(last_dt, last_rolling, median_gap,
                                   days=7, hours=range(9, 23))
    cand["预测热度"] = model.predict(cand[FEATURES])

    top = cand.sort_values("预测热度", ascending=False).head(10).copy()
    thr = top["预测热度"].quantile(0.7)
    top["建议"] = np.where(top["预测热度"] >= thr, "重点内容", "轻量内容/测试")
    top = top[["日期", "星期", "时段", "预测热度", "建议"]].round({"预测热度": 3})
    top.to_csv(out / "future_top10.csv", index=False, encoding="utf-8-sig")

    per_day = (
        cand.sort_values("预测热度", ascending=False)
        .groupby("日期", sort=True).head(1)
        .sort_values("日期")
    )
    per_day = per_day[["日期", "星期", "时段", "预测热度"]].round({"预测热度": 3})
    per_day.to_csv(out / "future_best_per_day.csv", index=False, encoding="utf-8-sig")

    print("\n=== 未来一周 Top10 候选时段 ===")
    print(top.to_string(index=False))

    save_hist(df, out)
    save_hour_plot(df, out)
    save_weekday_plot(df, out)
    save_pred_plot(test, pred, out)
    save_future_heatmap(cand, out)

    build_report(audit, metrics_df, rb_df, top, per_day, model_name,
                 prophet_note, out / "report.md")

    with open(out / "audit.json", "w", encoding="utf-8") as f:
        json.dump({k: (int(v) if isinstance(v, np.integer) else v)
                   for k, v in audit.items()}, f, ensure_ascii=False, indent=2)

    logger.info("全部完成，结果已写入：%s", out.resolve())


if __name__ == "__main__":
    main()