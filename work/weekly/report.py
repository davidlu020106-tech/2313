# -*- coding: utf-8 -*-
"""生成排行榜 + Markdown 报告 -> report.md"""
import json, os, sys
from datetime import datetime, timezone
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')

scores = json.load(open(os.path.join(DATA, 'scores.json'), encoding='utf-8'))
feats = json.load(open(os.path.join(DATA, 'features.json'), encoding='utf-8'))
factors_md = open(os.path.join(ROOT, 'factors.md'), encoding='utf-8').read()

# team 详情索引: (league, team) -> feature
tf = {}
for f in feats:
    for side in ('home', 'away'):
        t = f[side]
        tf[(f['league'], t['name_zh'])] = (f, side)

LEAGUE_CN = {'eng.1': '英超', 'esp.1': '西甲', 'ger.1': '德甲'}

def fmt_money(v):
    if v is None:
        return '-'
    return f"€{v:.0f}m"

def team_basis(league, team):
    """返回某队入选依据的要素明细"""
    item = tf.get((league, team))
    if not item:
        return {}
    f, side = item
    t = f[side]
    return {
        'form': t.get('form', '-'),
        'recent': f"{t.get('recent_w') or 0}W{t.get('recent_d') or 0}D{t.get('recent_l') or 0}L",
        'gf_avg': t.get('recent_gf_avg'),
        'ga_avg': t.get('recent_ga_avg'),
        'consec_goals': t.get('consec_goals'),
        'clean_sheet_rate': t.get('clean_sheet_rate'),
        'rest_days': t.get('rest_days'),
        'exp_3y': t.get('exp_3y'), 'net_3y': t.get('net_3y'),
        'exp_1y': t.get('exp_1y'), 'net_1y': t.get('net_1y'),
    }

by_goal = sorted(scores, key=lambda r: -r['goal_score'])
by_unb = sorted(scores, key=lambda r: -r['unbeaten_score'])

def render_table(rows, topn=10, kind='goal'):
    lines = []
    if kind == 'goal':
        lines.append('| # | 球队 | 联赛 | 主客 | 对阵 | 得分 | 进球期望λ | 近5场 | 场均进/失 | 近1年净投入 |')
        lines.append('|---|------|------|------|------|------|-----------|-------|-----------|-------------|')
    else:
        lines.append('| # | 球队 | 联赛 | 主客 | 对阵 | 得分 | 不败概率 | 近5场 | 场均进/失 | 零封率 | 近1年净投入 |')
        lines.append('|---|------|------|------|------|------|----------|-------|-----------|--------|-------------|')
    for i, r in enumerate(rows[:topn], 1):
        b = team_basis(r['league'], r['team'])
        lg = LEAGUE_CN.get(r['league'], r['league'])
        ha = '主' if r['is_home'] else '客'
        matchup = f"{r['team']} {ha} vs {r['opponent']}"
        gfga = f"{b.get('gf_avg') or '-':.1f}/{b.get('ga_avg') or '-'}" if b.get('gf_avg') is not None else '-'
        score = r['goal_score'] if kind == 'goal' else r['unbeaten_score']
        if kind == 'goal':
            extra = f"{r['lambda_team']:.2f}"
            lines.append(f"| {i} | **{r['team']}** | {lg} | {ha} | {matchup} | {score:.1f} | {extra} | {b.get('form','-')} | {gfga} | {fmt_money(b.get('net_1y'))} |")
        else:
            extra = f"{r['p_unbeaten_adj']:.1%}"
            csr = b.get('clean_sheet_rate')
            csr_s = f"{csr:.0%}" if csr is not None else '-'
            lines.append(f"| {i} | **{r['team']}** | {lg} | {ha} | {matchup} | {score:.1f} | {extra} | {b.get('form','-')} | {gfga} | {csr_s} | {fmt_money(b.get('net_1y'))} |")
    return '\n'.join(lines)

def league_section(kind, topn=3):
    lines = []
    for lg in ['eng.1', 'esp.1', 'ger.1']:
        rows = [r for r in scores if r['league'] == lg]
        key = 'goal_score' if kind == 'goal' else 'unbeaten_score'
        rows = sorted(rows, key=lambda r: -r[key])[:topn]
        title = '最可能进球' if kind == 'goal' else '最可能不败'
        lines.append(f"**{LEAGUE_CN[lg]} {title} TOP{topn}：**")
        for i, r in enumerate(rows, 1):
            ha = '主' if r['is_home'] else '客'
            sc = r['goal_score'] if kind == 'goal' else r['unbeaten_score']
            lines.append(f"{i}. {r['team']}（{ha} vs {r['opponent']}）{sc:.1f} 分")
    return '\n'.join(lines)

now = datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC')

report = f"""# 本周五大联赛预测排行（英超 / 西甲 / 德甲）

> 生成时间：{now}　|　覆盖：2026/27 赛季首轮　|　数据源：ESPN scoreboard（含 DraftKings 赔率）+ transfermarkt 转会数据

## 一、本周最可能进球排行 TOP 10

{render_table(by_goal, 10, 'goal')}

## 二、本周最可能不败排行 TOP 10

{render_table(by_unb, 10, 'unbeaten')}

## 三、分联赛明细

### 进球
{league_section('goal')}

### 不败
{league_section('unbeaten')}

## 四、评分模型说明

- **最可能进球得分** = 市场进球期望 λ（双 Poisson 从大小球+1X2 拆分）× 进攻状态（近5场场均进球）× 对手防守弱度（对手场均失球）× 主客场系数 × 近1年净投入补强 × 休息天数疲劳因子 × 天气降雨因子。
- **最可能不败得分** = 市场不败概率（1 − 输球隐含概率）× 防守强度（场均失球）× 零封率 × 对手进攻强度 × 主客场系数 × 休息天数疲劳因子。
- 权重可在 `config.json` 调整。

## 五、可参考数据要素清单

{factors_md}

## 六、数据说明与局限

- 转会投入为 transfermarkt 口径，近三年=2024/25+2025/26+2026/27 夏窗，近一年=2026/27 夏窗。
- 赛季初「近五场」以季前热身赛为主；ESPN 正式比赛比分仅覆盖上赛季末，热身赛明细比分 ESPN 不可得，以 ESPN `form` 字段（近5场 W/D/L，含热身赛）近似。
- 西甲 2 场（Levante@Osasuna、Deportivo@Málaga）无 DraftKings 赔率，以状态+投入为中性基准打分。
- 本排行仅供研究参考，不构成投注建议。
"""

out_path = os.path.join(ROOT, 'report.md')
with open(out_path, 'w', encoding='utf-8') as fh:
    fh.write(report)
print(f'已生成 {out_path} ({len(report)} 字符)')
