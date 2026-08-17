# 五大联赛进球/不败预测排行

基于「市场赔率 + 转会投入 + 近期战绩 + 主客场」的足球预测系统，每周输出两个排行榜：**本周最可能进球的球队** 与 **本周最可能不败的球队**。

## 覆盖范围

英超 / 西甲 / 德甲（2026/27 赛季首轮）。

## 要素

- **市场赔率**（DraftKings 1X2 / 大小球 / 让球）— 去 vig 反推隐含概率 + 双 Poisson 拆分进球期望 λ，最强基准
- **转会投入** — 近三年 / 近一年毛投入与净投入（transfermarkt 口径）
- **近期战绩** — 近五场（含热身赛，用 ESPN form 字段）+ 上赛季末正式比赛比分
- **零封率** — 近五场零封场次（独立防守维度）
- **休息天数** — 距上一场正式比赛天数（疲劳因子）
- **天气** — 比赛日降雨预报（Open-Meteo，雨战进球下调）
- **主客场** — 主场系数
- **对手强度** — 对手防守/进攻交叉项

> 伤停信息不单独接入：已隐含在赔率价格中。完整可参考要素清单见 `work/weekly/factors.md`。

## 网页一键运行（GitHub Actions，不用装任何东西）

直接在 GitHub 网页上点几下就能跑：

1. 打开仓库的 **Actions** 标签页
2. 左侧选 **「生成预测报告」**
3. 点 **Run workflow** → 再点绿色 **Run workflow** 确认
4. 等 1~2 分钟，报告自动更新回 `work/weekly/report.md`（也可在运行详情页下载 `prediction-report` 附件）

> GitHub 的服务器在海外，直连 ESPN / Open-Meteo，无需代理。

## 本地运行

```bash
cd work/weekly
python run.py                                # 直连抓取
PROXY=http://127.0.0.1:7892 python run.py    # 需要走代理时
```

- 抓取 ESPN / Open-Meteo 需联网；代理可选，设环境变量 `PROXY` 即可，不设则直连
- 英超 / 西甲 / 德甲赛程赔率、上赛季末战绩、天气均由脚本联网抓取
- 依赖系统命令 `curl`
- 纯 Python 标准库，无第三方包

## 输出

- `work/weekly/report.md` — 最终报告（两个 TOP10 排行 + 分联赛明细 + 每队入选依据）
- `work/weekly/data/` — 中间数据（matches / transfers / form / features / scores / weather）
- `work/weekly/config.json` — 可调权重

## 目录结构

```
work/weekly/
├── run.py             # 一键复现入口
├── parse_matches.py   # 赛程+赔率解析
├── build_transfers.py # 转会投入整合
├── fetch_form.py      # 近五场战绩
├── fetch_weather.py   # 天气
├── build_features.py  # 特征工程
├── score.py           # 评分模型
├── report.py          # 报告生成
├── config.json        # 权重
├── factors.md         # 可参考要素清单
└── data/              # 中间数据
work/tm/               # 转会原始数据（transfermarkt 口径）
```

> 本排行仅供研究参考，不构成投注建议。
