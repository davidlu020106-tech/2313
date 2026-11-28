# -*- coding: utf-8 -*-
"""F 方案（周末客胜档）· 复现脚本 v1.0（带指纹 assert）
======================================================
严格定义见《F方案_严格定义_v1.0.md》。

  F1  销售日 = 周六 或 周日
  F2  标的 = 客胜档（idx = 2，每场唯一，无 tie-break）
  F3  威廉客胜赔率 o_wb_a ∈ [2.80, 5.00)  左闭右开
  F4  wK = o_wb_a × pr_a ≥ 0.94
  F5  jrel = o_jc_a × pr_a − mean(o_jc_k × pr_k, k=0..2) ≥ 0.010
  F6  gap = gap_min ≥ 120 分钟
  F7  联赛不限（含法甲）
  pr 一律用 _pr_T_38.json 的 p38（T 时刻 38 家）

运行：python 数据/F方案_复现_v1.py
"""
import json, os, sys, csv, random, statistics

D = os.path.join(os.path.dirname(os.path.abspath(__file__)))
FMT = "%Y-%m-%d %H:%M"
from datetime import datetime, timedelta

rows = [json.loads(l) for l in open(os.path.join(D, "标准数据集_五季.jsonl"), encoding="utf-8")]
pT = json.load(open(os.path.join(D, "_pr_T_38.json"), encoding="utf-8"))

bets = []
for r in rows:
    e = pT.get(str(r["match_id"]))
    if not e:
        continue
    pr = e["p38"]
    ow = [r["o_wb_h"], r["o_wb_d"], r["o_wb_a"]]
    oj = [r["o_jc_h"], r["o_jc_d"], r["o_jc_a"]]
    if any(x is None or x <= 1.0 for x in ow + oj):
        continue
    if any(x is None or x <= 0 for x in pr):
        continue
    kick = datetime.strptime(r["kick"], FMT)
    sd = (kick - timedelta(days=1)).date() if kick.hour < 9 else kick.date()
    if sd.weekday() not in (5, 6):          # F1 周六/周日
        continue
    i = 2                                    # F2 客胜档
    if not (2.80 <= ow[i] < 5.00):          # F3
        continue
    mj = sum(oj[k] * pr[k] for k in range(3)) / 3
    wK = ow[i] * pr[i]
    jrel = oj[i] * pr[i] - mj
    if wK < 0.94:                            # F4
        continue
    if jrel < 0.010:                         # F5
        continue
    if (r["gap_min"] or 0) < 120:            # F6
        continue
    bets.append(dict(mid=r["match_id"], se=r["season"], lg=r["league"],
                     sd=str(sd), wd=sd.weekday(), kick=r["kick"],
                     home=r["home"], away=r["away"], score=r["score"],
                     o_wb=ow[i], o_jc=oj[i], pr=pr[i], wK=wK, jrel=jrel,
                     gap=r["gap_min"], win=(r["y"] == i)))

n = len(bets)
wins = [b for b in bets if b["win"]]
hit = len(wins)
roi_w = sum(b["o_wb"] for b in wins) / n
roi_j = sum(b["o_jc"] for b in wins) / n
avg_w = sum(b["o_wb"] for b in bets) / n
avg_j = sum(b["o_jc"] for b in bets) / n

print(f"F 方案：{n} 注 / {hit} 中（{hit/n*100:.2f}%）")
print(f"  均价 威廉 {avg_w:.4f} / 竞彩 {avg_j:.4f}")
print(f"  ROI 威廉 {roi_w:.4f} / 竞彩 {roi_j:.4f}")

print("\n--- 分季 ---")
for s in ("22/23", "23/24", "24/25", "25/26", "26/27"):
    v = [b for b in bets if b["se"] == s]
    if v:
        h = sum(1 for b in v if b["win"])
        print(f"  {s}：{len(v):>3} 注｜命中 {h/len(v)*100:>5.1f}%｜ROI "
              f"{sum(b['o_wb'] for b in v if b['win'])/len(v):.4f}")
    else:
        print(f"  {s}：0 注")

print("\n--- 分联赛 ---")
for lg in ("英超", "西甲", "德甲", "意甲", "法甲"):
    v = [b for b in bets if b["lg"] == lg]
    if v:
        print(f"  {lg}：{len(v):>3} 注｜ROI {sum(b['o_wb'] for b in v if b['win'])/len(v):.4f}")

print("\n--- 分周六/周日 ---")
for w, nm in ((5, "周六"), (6, "周日")):
    v = [b for b in bets if b["wd"] == w]
    if v:
        print(f"  {nm}：{len(v):>3} 注｜ROI {sum(b['o_wb'] for b in v if b['win'])/len(v):.4f}")

# 最大连亏
ml = c = 0
for b in sorted(bets, key=lambda z: z["kick"]):
    if b["win"]:
        c = 0
    else:
        c += 1
        ml = max(ml, c)
print(f"\n最大连亏：{ml}")

# 去暴击
for k in (1, 3, 5, 8):
    v = sorted(bets, key=lambda z: -(z["o_wb"] if z["win"] else 0))[k:]
    print(f"去暴击剔最好 {k} 注：{len(v)} 注｜ROI "
          f"{sum(b['o_wb'] for b in v if b['win'])/len(v):.4f}")

# 置换检验
random.seed(2026)
obs = roi_w
pool_ow = [b["o_wb"] for b in bets]
null = []
allrows = []
for r in rows:
    e = pT.get(str(r["match_id"]))
    if not e:
        continue
    ow = [r["o_wb_h"], r["o_wb_d"], r["o_wb_a"]]
    if any(x is None or x <= 1.0 for x in ow):
        continue
    kick = datetime.strptime(r["kick"], FMT)
    sd = (kick - timedelta(days=1)).date() if kick.hour < 9 else kick.date()
    if sd.weekday() in (5, 6) and 2.80 <= ow[2] < 5.00:
        allrows.append((ow[2], 1 if r["y"] == 2 else 0))
for _ in range(5000):
    s = random.sample(allrows, n)
    null.append(sum(o for o, h in s if h) / len(s))
null.sort()
p = sum(1 for x in null if x >= obs) / len(null)
print(f"\n置换检验（池 {len(allrows)} 档内随机抽 {n}）：观测 {obs:.4f}"
      f"｜零均值 {statistics.mean(null):.4f}｜置换 p = {p:.4f}")

# 成熟季（剔 22/23、23/24）
v = [b for b in bets if b["se"] in ("24/25", "25/26")]
if v:
    print(f"\n成熟季口径（24/25+25/26）：{len(v)} 注｜ROI "
          f"{sum(b['o_wb'] for b in v if b['win'])/len(v):.4f}")

# ---------- 指纹 ----------
FP = (126, 48, 1.3639, 1.3287)
bad = []
if n != FP[0]:
    bad.append(f"n={n}!={FP[0]}")
if hit != FP[1]:
    bad.append(f"hit={hit}!={FP[1]}")
if abs(roi_w - FP[2]) > 6e-4:
    bad.append(f"roi_w={roi_w:.4f}!={FP[2]}")
if abs(roi_j - FP[3]) > 6e-4:
    bad.append(f"roi_j={roi_j:.4f}!={FP[3]}")
if bad:
    print("\n指纹失败：" + "；".join(bad))
    sys.exit(1)
print("\n指纹通过（n / hit / ROI 威 / ROI 竞 四项）")

out = os.path.join(D, "F方案_权威清单.csv")
with open(out, "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["序号", "match_id", "赛季", "联赛", "销售日", "开奖", "开赛", "主队", "客队",
                "买档", "威廉赔率", "竞彩赔率", "pr", "wK", "jrel", "gap", "比分", "命中"])
    for i, b in enumerate(sorted(bets, key=lambda z: z["kick"]), 1):
        w.writerow([i, b["mid"], b["se"], b["lg"], b["sd"],
                    ["周六", "周日"][b["wd"] - 5], b["kick"], b["home"], b["away"],
                    "客胜", b["o_wb"], b["o_jc"], round(b["pr"], 5), round(b["wK"], 5),
                    round(b["jrel"], 5), b["gap"], b["score"], "中" if b["win"] else "×"])
print(f"清单：{out}")
