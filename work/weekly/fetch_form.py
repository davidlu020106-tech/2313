# -*- coding: utf-8 -*-
"""构建各队近期战绩 -> data/form.json

组合两个来源:
  1. ESPN form 字段(matches.json 已含): 每队最近5场 W/D/L, 新赛季前含季前热身赛的综合状态
  2. ESPN scoreboard 历史(上赛季末): 每队最近几场正式比赛的比分/对手/主客/结果

热身赛明细比分 ESPN 不可得, 由 form 字段近似覆盖(报告会注明)。
"""
import json, os, sys, urllib.request
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')
RAW = os.path.join(ROOT, 'raw')
PROXY = 'http://127.0.0.1:7892'

def fetch(lg):
    # 读本地 curl 抓取的历史 scoreboard (raw/hist_{lg}.json)
    return json.load(open(os.path.join(RAW, f'hist_{lg}.json'), encoding='utf-8'))

LEAGUES = {
    'eng.1': 'English Premier League',
    'esp.1': 'Spanish LALIGA',
    'ger.1': 'German Bundesliga',
}

# 1) 读取 matches.json, 收集球队(league + espn id + name + form)
matches = json.load(open(os.path.join(DATA, 'matches.json'), encoding='utf-8'))
teams = {}  # (league, espn_id) -> {'name', 'form'}
for m in matches:
    for side in ('home', 'away'):
        t = m.get(side)
        if not t:
            continue
        key = (m['league'], t['id'])
        if key not in teams:
            teams[key] = {'name': t['name'], 'shortName': t.get('shortName'), 'form': t.get('form', '')}
        # 取非空 form
        if t.get('form') and not teams[key]['form']:
            teams[key]['form'] = t['form']

print(f'本周涉及球队: {len(teams)} 支')

# 2) 抓取三联赛上赛季末比赛 (2026-04-01 .. 2026-05-31)
history = []  # 每场: {league, date, home, away, home_score, away_score, status}
for lg in LEAGUES:
    d = fetch(lg)
    for e in d.get('events', []):
        comp = e.get('competitions', [{}])[0]
        st = comp.get('status', {}).get('type', {})
        if st.get('name') not in ('STATUS_FULL_TIME', 'STATUS_FINAL'):
            continue
        comps = comp.get('competitors', [])
        h = a = None
        for c in comps:
            info = {'id': str(c.get('team', {}).get('id', '')),
                    'name': c.get('team', {}).get('displayName', ''),
                    'abbr': c.get('team', {}).get('abbreviation', ''),
                    'score': c.get('score', '')}
            if c.get('homeAway') == 'home':
                h = info
            else:
                a = info
        history.append({
            'league': lg, 'date': e.get('date', ''), 'home': h, 'away': a,
            'status': st.get('name'),
        })
print(f'抓取上赛季末正式比赛: {len(history)} 场')

# 3) 按球队聚合最近比赛(按日期倒序)
from collections import defaultdict
team_matches = defaultdict(list)
for g in history:
    for side in ('home', 'away'):
        t = g[side]
        if not t or not t.get('id'):
            continue
        key = (g['league'], t['id'])
        opp = g['away'] if side == 'home' else g['home']
        is_home = (side == 'home')
        try:
            gf = int(t['score']); ga = int(opp['score'])
        except (ValueError, TypeError):
            continue
        if gf > ga: res = 'W'
        elif gf < ga: res = 'L'
        else: res = 'D'
        team_matches[key].append({
            'date': g['date'][:10], 'opponent': opp.get('abbr') or opp.get('name'),
            'is_home': is_home, 'gf': gf, 'ga': ga, 'res': res,
        })

# 4) 输出 form.json
out = []
for (lg, tid), t in teams.items():
    ms = sorted(team_matches.get((lg, tid), []), key=lambda x: x['date'], reverse=True)[:5]
    # 近5场统计(正式比赛)
    wins = sum(1 for x in ms if x['res'] == 'W')
    draws = sum(1 for x in ms if x['res'] == 'D')
    losses = sum(1 for x in ms if x['res'] == 'L')
    gf = sum(x['gf'] for x in ms)
    ga = sum(x['ga'] for x in ms)
    clean_sheets = sum(1 for x in ms if x['ga'] == 0)          # 近5场零封场次
    last_match_date = ms[0]['date'] if ms else None              # 最近一场正式比赛日期
    out.append({
        'league': lg,
        'espn_id': tid,
        'name': t['name'],
        'form': t.get('form', ''),          # ESPN 近5场 W/D/L (含热身赛状态)
        'recent_official': ms,               # 最近正式比赛明细(比分)
        'stat': {
            'w': wins, 'd': draws, 'l': losses, 'n': len(ms),
            'gf': gf, 'ga': ga,
            'gf_avg': round(gf / len(ms), 2) if ms else None,
            'ga_avg': round(ga / len(ms), 2) if ms else None,
            'unbeaten': wins + draws,
            'clean_sheets': clean_sheets,
            'clean_sheet_rate': round(clean_sheets / len(ms), 3) if ms else None,
            'last_match_date': last_match_date,
        },
    })

out.sort(key=lambda x: (x['league'], x['name']))
with open(os.path.join(DATA, 'form.json'), 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

n_form = sum(1 for x in out if x['form'])
n_off = sum(1 for x in out if x['recent_official'])
print(f'已写入 form.json: {len(out)} 队, 含 form 字段 {n_form} 队, 含正式比赛明细 {n_off} 队')

# 预览
for x in out[:6]:
    print(f"  {x['league']:6s} {x['name']:20s} form={x['form'] or '-':5s} 近{x['stat']['n']}场正式 {x['stat']['w']}W{x['stat']['d']}D{x['stat']['l']}L 进{x['stat']['gf']}失{x['stat']['ga']}")
