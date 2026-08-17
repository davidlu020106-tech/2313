# -*- coding: utf-8 -*-
"""统一解析三联赛本周赛程+赔率 -> data/matches.json

数据源:
  - 英超: 本地 sb_20260821/22/23/24.json (ESPN scoreboard, 含 DraftKings 赔率)
  - 西甲: work/weekly/raw/esp_scoreboard.json (ESPN scoreboard)
  - 德甲: work/weekly/raw/ger_scoreboard.json (ESPN scoreboard)
"""
import json, sys, os
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(os.path.dirname(ROOT))  # 新赛季/

def to_float(s):
    if s is None:
        return None
    if isinstance(s, (int, float)):
        return float(s)
    s = str(s).strip()
    if s in ('', '-', '--'):
        return None
    return float(s)

def parse_odds(comp):
    """返回 dict 或 None。提取 close 赔率与大小球/让球。"""
    odds_list = comp.get('odds')
    if not odds_list:
        return None
    o = odds_list[0]
    if not o:
        return None
    ml = o.get('moneyline') or {}
    total = o.get('total') or {}
    spread = o.get('pointSpread') or {}
    def close(sub, key):
        d = sub.get(key) or {}
        c = d.get('close') or {}
        return {
            'odds': to_float(c.get('odds')),
            'line': c.get('line'),
        }
    return {
        'overUnder': to_float(o.get('overUnder')),
        'moneyline': {
            'home': close(ml, 'home'),
            'away': close(ml, 'away'),
            'draw': close(ml, 'draw'),
        },
        'total': {
            'over': close(total, 'over'),
            'under': close(total, 'under'),
        },
        'spread': {
            'home': close(spread, 'home'),
            'away': close(spread, 'away'),
        },
    }

def parse_events(path, league_slug, league_name):
    d = json.load(open(path, encoding='utf-8'))
    out = []
    for e in d.get('events', []):
        comp = e.get('competitions', [{}])[0]
        comps = comp.get('competitors', [])
        home = away = None
        for c in comps:
            t = c.get('team', {})
            team = {
                'id': str(t.get('id', '')),
                'name': t.get('displayName') or t.get('name', ''),
                'shortName': t.get('shortDisplayName') or t.get('name', ''),
                'abbr': t.get('abbreviation', ''),
                'form': c.get('form', ''),
                'homeAway': c.get('homeAway'),
            }
            if c.get('homeAway') == 'home':
                home = team
            else:
                away = team
        venue = comp.get('venue') or {}
        out.append({
            'league': league_slug,
            'league_name': league_name,
            'id': str(e.get('id', '')),
            'date': e.get('date', ''),
            'name': e.get('name', ''),
            'status': (e.get('status') or {}).get('type', {}).get('name', ''),
            'venue': {'name': venue.get('fullName', ''), 'city': (venue.get('address') or {}).get('city', '')},
            'home': home,
            'away': away,
            'odds': parse_odds(comp),
        })
    return out

sources = [
    ('sb_20260821.json', 'eng.1', 'English Premier League'),
    ('sb_20260822.json', 'eng.1', 'English Premier League'),
    ('sb_20260823.json', 'eng.1', 'English Premier League'),
    ('sb_20260824.json', 'eng.1', 'English Premier League'),
    ('work/weekly/raw/esp_scoreboard.json', 'esp.1', 'Spanish LALIGA'),
    ('work/weekly/raw/ger_scoreboard.json', 'ger.1', 'German Bundesliga'),
]

all_matches = []
for f, slug, lname in sources:
    path = os.path.join(WORKSPACE, f) if f.endswith('.json') and not f.startswith('work/') else os.path.join(WORKSPACE, f)
    if not os.path.exists(path):
        print(f'[skip] 找不到 {path}', file=sys.stderr)
        continue
    ms = parse_events(path, slug, lname)
    all_matches.extend(ms)
    print(f'{slug} ({lname}): {len(ms)} 场  <- {f}')

n_odds = sum(1 for m in all_matches if m['odds'])
print(f'\n合计 {len(all_matches)} 场，其中含赔率 {n_odds} 场')

out_path = os.path.join(ROOT, 'data', 'matches.json')
os.makedirs(os.path.dirname(out_path), exist_ok=True)
with open(out_path, 'w', encoding='utf-8') as fh:
    json.dump(all_matches, fh, ensure_ascii=False, indent=1)
print(f'已写入 {out_path}')

# 预览
for m in all_matches:
    ml = (m['odds'] or {}).get('moneyline') or {}
    h = (m['home'] or {}).get('shortName', '?')
    a = (m['away'] or {}).get('shortName', '?')
    print(f"  {m['league']:6s} {m['date'][:10]}  {a} @ {h}  " +
          (f"ML h/a/d={ml.get('home',{}).get('odds')}/{ml.get('away',{}).get('odds')}/{ml.get('draw',{}).get('odds')}" if ml else "无赔率"))
