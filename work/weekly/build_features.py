# -*- coding: utf-8 -*-
"""构建统一特征表 -> data/features.json

对每场对阵输出主/客两队特征:
  - 投入: 近三年/近一年毛净投入原始值 + 联赛内百分位(0-100)
  - 状态: ESPN form(近5场W/D/L, 含热身赛) + 上赛季末正式比赛胜负平/进球/失球
  - 市场: moneyline/total/spread 去 vig 隐含概率 + 大小球解出的进球期望 λ_total
"""
import json, os, sys, math
from datetime import datetime
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')

# ESPN displayName -> 中文名 (对齐转会数据)
espn2zh = {
    # 英超
    'Arsenal': '阿森纳', 'Coventry City': '考文垂', 'Hull City': '赫尔城', 'Manchester United': '曼联',
    'Everton': '埃弗顿', 'Crystal Palace': '水晶宫', 'Ipswich Town': '伊普斯维奇', 'Sunderland': '桑德兰',
    'Nottingham Forest': '诺丁汉森林', 'Leeds United': '利兹联', 'Brentford': '布伦特福德',
    'Tottenham Hotspur': '热刺', 'Brighton & Hove Albion': '布莱顿', 'Aston Villa': '阿斯顿维拉',
    'Manchester City': '曼城', 'AFC Bournemouth': '伯恩茅斯', 'Newcastle United': '纽卡斯尔',
    'Liverpool': '利物浦', 'Fulham': '富勒姆', 'Chelsea': '切尔西',
    # 西甲
    'Real Betis': '皇家贝蒂斯', 'Real Sociedad': '皇家社会', 'Athletic Club': '毕尔巴鄂竞技',
    'Sevilla': '塞维利亚', 'Valencia': '瓦伦西亚', 'Celta Vigo': '塞尔塔', 'Espanyol': '西班牙人',
    'Real Madrid': '皇家马德里', 'Atlético Madrid': '马德里竞技', 'Villarreal': '比利亚雷亚尔',
    'Getafe': '赫塔费', 'Racing Santander': '桑坦德竞技', 'Elche': '埃尔切', 'Barcelona': '巴塞罗那',
    'Osasuna': '奥萨苏纳', 'Levante': '莱万特', 'Málaga': '马拉加', 'Deportivo': '拉科鲁尼亚',
    # 德甲
    'Bayern Munich': '拜仁慕尼黑', 'VfB Stuttgart': '斯图加特', '1. FC Union Berlin': '柏林联合',
    'Eintracht Frankfurt': '法兰克福', 'FC Cologne': '科隆', 'TSG Hoffenheim': '霍芬海姆',
    'Mainz': '美因茨', 'SC Paderborn 07': '帕德博恩', 'RB Leipzig': 'RB莱比锡',
    'SV Elversberg': '埃弗斯堡', 'Borussia Dortmund': '多特蒙德', 'SC Freiburg': '弗赖堡',
    'Hamburg SV': '汉堡', 'Bayer Leverkusen': '勒沃库森', 'Schalke 04': '沙尔克04',
    'Werder Bremen': '云达不莱梅', 'Borussia Mönchengladbach': '门兴格拉德巴赫', 'FC Augsburg': '奥格斯堡',
}

def american_to_prob(a):
    a = float(a)
    return 100.0 / (a + 100) if a > 0 else -a / (-a + 100)

def poisson_pmf(k, lam):
    return math.exp(-lam) * lam**k / math.factorial(k)

def poisson_cdf(k, lam):
    s = 0.0
    term = math.exp(-lam)
    for i in range(k + 1):
        s += term
        term *= lam / (i + 1)
    return s

def solve_lambda(line, p_over):
    """二分求 λ 使 P(Poisson(λ) > line) = p_over (line 如 2.5 -> P(X>=3))"""
    k = int(math.floor(line))  # P(X > line) = P(X >= k+1)
    lo, hi = 0.0, 10.0
    for _ in range(60):
        mid = (lo + hi) / 2
        p = 1.0 - poisson_cdf(k, mid)
        if p > p_over:
            hi = mid   # λ 太大, 减小
        else:
            lo = mid   # λ 太小, 增大
    return (lo + hi) / 2

def parse_line(s):
    s = (s or '').replace('o', '').replace('u', '')
    try:
        return float(s)
    except:
        return None

# ---------- 读数据 ----------
matches = json.load(open(os.path.join(DATA, 'matches.json'), encoding='utf-8'))
transfers = json.load(open(os.path.join(DATA, 'transfers.json'), encoding='utf-8'))
forms = json.load(open(os.path.join(DATA, 'form.json'), encoding='utf-8'))

# transfers 索引: (league, club_zh) -> 投入
tf = {}
for t in transfers:
    tf[(t['league'], t['club_zh'])] = t
# form 索引: (league, espn_name) -> 状态
fm = {}
for f in forms:
    fm[(f['league'], f['name'])] = f

# ---------- 投入百分位(联赛内) ----------
def league_pct(items, key):
    vals = sorted(x[key] for x in items if x.get(key) is not None)
    n = len(vals)
    def pct(v):
        if v is None or n == 0:
            return None
        # 百分位: 严格小于的比例 * 100
        return sum(1 for x in vals if x < v) / n * 100
    return pct

pct_map = {}
for lg in ['eng.1', 'ger.1', 'esp.1']:
    teams = [t for t in transfers if t['league'] == lg]
    for key in ['exp_3y', 'net_3y', 'exp_1y', 'net_1y']:
        pct_map[(lg, key)] = league_pct(teams, key)

def team_features(league, espn_name):
    zh = espn2zh.get(espn_name, espn_name)
    t = tf.get((league, zh), {})
    f = fm.get((league, espn_name), {})
    st = f.get('stat', {})
    # 连续进球/连续不败场次(基于日期倒序的正式比赛明细)
    recent = f.get('recent_official', [])
    consec_goals = 0
    for x in recent:
        if x.get('gf', 0) > 0:
            consec_goals += 1
        else:
            break
    consec_unbeaten = 0
    for x in recent:
        if x.get('res') in ('W', 'D'):
            consec_unbeaten += 1
        else:
            break
    # 休息天数(距上一场正式比赛的天数)
    rest_days = None
    last = st.get('last_match_date')
    if last:
        try:
            rest_days = (datetime.now() - datetime.strptime(last, '%Y-%m-%d')).days
        except (ValueError, TypeError):
            rest_days = None
    feat = {
        'name_zh': zh, 'espn_name': espn_name,
        'exp_3y': t.get('exp_3y'), 'net_3y': t.get('net_3y'),
        'exp_1y': t.get('exp_1y'), 'net_1y': t.get('net_1y'),
        'exp_3y_pct': pct_map.get((league, 'exp_3y'))(t.get('exp_3y')) if t else None,
        'net_3y_pct': pct_map.get((league, 'net_3y'))(t.get('net_3y')) if t else None,
        'exp_1y_pct': pct_map.get((league, 'exp_1y'))(t.get('exp_1y')) if t else None,
        'net_1y_pct': pct_map.get((league, 'net_1y'))(t.get('net_1y')) if t else None,
        'form': f.get('form', ''),
        'recent_w': st.get('w'), 'recent_d': st.get('d'), 'recent_l': st.get('l'),
        'recent_gf_avg': st.get('gf_avg'), 'recent_ga_avg': st.get('ga_avg'),
        'recent_unbeaten': st.get('unbeaten'), 'recent_n': st.get('n'),
        'consec_goals': consec_goals, 'consec_unbeaten': consec_unbeaten,
        'clean_sheets': st.get('clean_sheets'), 'clean_sheet_rate': st.get('clean_sheet_rate'),
        'rest_days': rest_days,
    }
    return feat

def market_features(odds):
    """去 vig 隐含概率 + 进球期望"""
    if not odds:
        return None
    ml = odds.get('moneyline') or {}
    tot = odds.get('total') or {}
    def o(sub, key):
        d = (sub or {}).get(key) or {}
        return d.get('odds')
    h, a, dr = o(ml, 'home'), o(ml, 'away'), o(ml, 'draw')
    mkt = {}
    if h is not None and a is not None and dr is not None:
        ph, pa, pd = american_to_prob(h), american_to_prob(a), american_to_prob(dr)
        s = ph + pa + pd
        ph, pa, pd = ph / s, pa / s, pd / s  # 去 vig
        mkt['p_home'] = round(ph, 4); mkt['p_draw'] = round(pd, 4); mkt['p_away'] = round(pa, 4)
        mkt['p_home_unbeaten'] = round(ph + pd, 4)   # 主队不败
        mkt['p_away_unbeaten'] = round(pa + pd, 4)   # 客队不败
    ov, un = o(tot, 'over'), o(tot, 'under')
    line = parse_line((tot.get('over') or {}).get('line')) or parse_line((tot.get('under') or {}).get('line'))
    if ov is not None and un is not None and line is not None:
        p_ov = american_to_prob(ov); p_un = american_to_prob(un)
        p_ov = p_ov / (p_ov + p_un)
        lam = solve_lambda(line, p_ov)
        mkt['total_line'] = line
        mkt['lambda_total'] = round(lam, 3)  # 整场进球期望
    return mkt

# ---------- 输出 ----------
weather_map = {}
if os.path.exists(os.path.join(DATA, 'weather.json')):
    weather_map = json.load(open(os.path.join(DATA, 'weather.json'), encoding='utf-8'))

feats = []
for m in matches:
    w = weather_map.get(m['id'], {}).get('weather')
    f = {
        'league': m['league'], 'league_name': m['league_name'], 'date': m['date'], 'name': m['name'],
        'venue': m.get('venue'),
        'weather': w,
        'home': team_features(m['league'], (m['home'] or {}).get('name', '')),
        'away': team_features(m['league'], (m['away'] or {}).get('name', '')),
        'market': market_features(m.get('odds')),
    }
    feats.append(f)

with open(os.path.join(DATA, 'features.json'), 'w', encoding='utf-8') as fh:
    json.dump(feats, fh, ensure_ascii=False, indent=1)

n_zh = sum(1 for f in feats if f['home']['name_zh'] != f['home']['espn_name'] and f['away']['name_zh'] != f['away']['espn_name'])
n_mkt = sum(1 for f in feats if f['market'])
n_tf = sum(1 for f in feats if f['home']['exp_3y'] is not None and f['away']['exp_3y'] is not None)
print(f'features.json: {len(feats)} 场, 含市场特征 {n_mkt} 场, 两队均有转会数据 {n_tf} 场')

# 预览
for f in feats[:8]:
    h, a = f['home'], f['away']
    mkt = f['market'] or {}
    print(f"  {f['league']:6s} {a['name_zh']}@{h['name_zh']}  主不败={mkt.get('p_home_unbeaten','-')} 客不败={mkt.get('p_away_unbeaten','-')} λ={mkt.get('lambda_total','-')}")

# 校验队名对齐缺失
missing = set()
for f in feats:
    for side in ('home', 'away'):
        t = f[side]
        if t['name_zh'] == t['espn_name']:
            missing.add((f['league'], t['espn_name']))
if missing:
    print('\n[警告] 未映射到中文名的队:', missing)
