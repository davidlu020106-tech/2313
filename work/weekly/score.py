# -*- coding: utf-8 -*-
"""评分模型 -> data/scores.json

对每场对阵计算主/客两队的:
  goal_score      最可能进球得分(0-100)
  unbeaten_score  最可能不败得分(0-100)

模型:
  - 市场赔率作为基准(去 vig 隐含概率 + 双 Poisson 拆分 λ)
  - 用近五场状态/对手强度/主客场/净投入做乘性修正
  - 权重可配置(config.json)
"""
import json, os, sys, math
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')

cfg = json.load(open(os.path.join(ROOT, 'config.json'), encoding='utf-8'))
G = cfg['goal']
U = cfg['unbeaten']
R = cfg.get('rest', {})

def clamp(x, lo, hi):
    return max(lo, min(hi, x))

def pois(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def split_lambda(ph, pd, pa, lam_total):
    """双 Poisson 网格搜索拆分 λ_total -> (λ_home, λ_away), 使比分概率匹配市场 1X2"""
    best = None
    N = 200
    for i in range(1, N):
        lh = lam_total * i / N
        la = lam_total - lh
        ph2 = pd2 = pa2 = 0.0
        for x in range(9):
            for y in range(9):
                p = pois(x, lh) * pois(y, la)
                if x > y:
                    ph2 += p
                elif x == y:
                    pd2 += p
                else:
                    pa2 += p
        err = (ph2 - ph)**2 + (pd2 - pd)**2 + (pa2 - pa)**2
        if best is None or err < best[0]:
            best = (err, lh, la)
    return best[1], best[2]

def g(x, default):
    return x if x is not None else default

feats = json.load(open(os.path.join(DATA, 'features.json'), encoding='utf-8'))

rows = []
for f in feats:
    mkt = f['market'] or {}
    home, away = f['home'], f['away']
    lam_total = mkt.get('lambda_total')

    # ---- λ 拆分(市场隐含单队进球期望) ----
    if mkt.get('p_home') is not None and lam_total:
        lam_h, lam_a = split_lambda(mkt['p_home'], mkt['p_draw'], mkt['p_away'], lam_total)
    else:
        lam_h = lam_a = cfg['neutral_lambda_team']

    # ---- 天气因子(雨天进球下调, match 级) ----
    w = f.get('weather') or {}
    precip = w.get('precip') or 0.0
    rain_factor = 1.0
    thr = G.get('rain_threshold_mm', 5.0)
    if precip >= thr:
        rain_factor = 1 - G.get('rain_factor_strength', 0.06) * min(precip / thr, 3)

    for side, lam_team, opp, is_home in (
        ('home', lam_h, away, True),
        ('away', lam_a, home, False),
    ):
        t = home if side == 'home' else away
        # 自身进攻状态、对手防守弱度
        gf_avg = g(t['recent_gf_avg'], cfg['neutral_gf_avg'])
        opp_ga = g(opp['recent_ga_avg'], cfg['neutral_ga_avg'])
        # 净投入补强(近1年净投入, 单位百万)
        net1 = g(t['net_1y'], 0.0)
        # 休息天数疲劳因子
        rest_days = t.get('rest_days')
        rest_factor = R.get('fatigue_factor', 0.95) if (rest_days is not None and rest_days < R.get('fatigue_threshold_days', 4)) else 1.0

        attack_factor = clamp(gf_avg / cfg['neutral_gf_avg'], 1 - G['attack_factor_strength'], 1 + G['attack_factor_strength'])
        opp_defense_factor = clamp(opp_ga / cfg['neutral_ga_avg'], 1 - G['opp_defense_factor_strength'], 1 + G['opp_defense_factor_strength'])
        invest_factor = 1 + G['invest_factor_strength'] * clamp(net1 / G['invest_scale_m'], -1, 1)
        home_factor = (1 + G['home_bonus']) if is_home else (1 - G['away_penalty'])

        lam_adj = lam_team * attack_factor * opp_defense_factor * invest_factor * home_factor * rest_factor * rain_factor
        goal_score = round(clamp(lam_adj / G['lambda_max'] * 100, 0, 100), 1)

        # ---- 不败得分 ----
        p_unb = mkt.get('p_home_unbeaten') if is_home else mkt.get('p_away_unbeaten')
        if p_unb is None:
            p_unb = cfg['neutral_p_unbeaten']
        ga_avg = g(t['recent_ga_avg'], cfg['neutral_ga_avg'])
        opp_gf = g(opp['recent_gf_avg'], cfg['neutral_gf_avg'])
        defense_factor = clamp(cfg['neutral_ga_avg'] / ga_avg, 1 - U['defense_factor_strength'], 1 + U['defense_factor_strength'])
        opp_attack_factor = clamp(cfg['neutral_gf_avg'] / opp_gf, 1 - U['opp_attack_factor_strength'], 1 + U['opp_attack_factor_strength'])
        home_factor_u = (1 + U['home_bonus']) if is_home else (1 - U['away_penalty'])
        # 零封率因子(独立防守维度)
        csr = t.get('clean_sheet_rate')
        clean_sheet_factor = 1.0
        if csr is not None:
            clean_sheet_factor = 1 + U.get('clean_sheet_factor_strength', 0.12) * (csr - U.get('clean_sheet_baseline', 0.30))

        p_adj = clamp(p_unb * defense_factor * opp_attack_factor * home_factor_u * clean_sheet_factor * rest_factor, 0, 1)
        unbeaten_score = round(p_adj * 100, 1)

        rows.append({
            'league': f['league'], 'league_name': f['league_name'], 'date': f['date'],
            'match': f['name'], 'team': t['name_zh'], 'is_home': is_home,
            'opponent': opp['name_zh'],
            'goal_score': goal_score,
            'unbeaten_score': unbeaten_score,
            'lambda_team': round(lam_adj, 3),
            'p_unbeaten_raw': round(p_unb, 4) if mkt else None,
            'p_unbeaten_adj': round(p_adj, 4),
        })

with open(os.path.join(DATA, 'scores.json'), 'w', encoding='utf-8') as fh:
    json.dump(rows, fh, ensure_ascii=False, indent=1)

print(f'scores.json: {len(rows)} 条球队评分(28场×2队)')

# 预览两个排行
by_goal = sorted(rows, key=lambda r: -r['goal_score'])
by_unb = sorted(rows, key=lambda r: -r['unbeaten_score'])
print('\n最可能进球 TOP10:')
for r in by_goal[:10]:
    print(f"  {r['team']:8s}({r['league']:5s} {'主' if r['is_home'] else '客'}) {r['goal_score']:5.1f}  λ={r['lambda_team']:.2f}")
print('\n最可能不败 TOP10:')
for r in by_unb[:10]:
    print(f"  {r['team']:8s}({r['league']:5s} {'主' if r['is_home'] else '客'}) {r['unbeaten_score']:5.1f}  p={r['p_unbeaten_adj']:.3f}")
