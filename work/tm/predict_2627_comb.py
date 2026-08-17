# -*- coding: utf-8 -*-
import re, json, sys
sys.stdout.reconfigure(encoding='utf-8')

def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

def parse_file(path):
    rows = {}
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '): continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 8: continue
        try: int(cells[0])
        except: continue
        club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
        cn = club.group(1) if club else cells[2]
        rows[cn] = {'exp': parse_money(cells[3]), 'inc': parse_money(cells[5])}
    return rows

s25 = parse_file('work/tm/einn_2025_summer.md')
s26 = parse_file('work/tm/einn_2026_summer.md')

zh = {
 'Liverpool FC':'利物浦','Chelsea FC':'切尔西','Manchester City':'曼城','Arsenal FC':'阿森纳',
 'Newcastle United':'纽卡斯尔','Tottenham Hotspur':'热刺','Manchester United':'曼联',
 'Nottingham Forest':'诺丁汉森林','Sunderland AFC':'桑德兰','West Ham United':'西汉姆',
 'Wolverhampton Wanderers':'狼队','AFC Bournemouth':'伯恩茅斯','Burnley FC':'伯恩利',
 'Everton FC':'埃弗顿','Leeds United':'利兹联','Brentford FC':'布伦特福德',
 'Brighton & Hove Albion':'布莱顿','Crystal Palace':'水晶宫','Fulham FC':'富勒姆',
 'Aston Villa':'阿斯顿维拉','Ipswich Town':'伊普斯维奇','Coventry City':'考文垂','Hull City':'赫尔城',
}

# 全部 2026/27 英超队（含新升班马，仅有今年一年数据）
all_teams = {}
for c, v in s26.items():
    z = zh.get(c, c)
    exp2 = v['exp'] + s25.get(c, {}).get('exp', 0)
    inc2 = v['inc'] + s25.get(c, {}).get('inc', 0)
    all_teams[z] = {'exp2': exp2, 'inc2': inc2, 'net2': exp2-inc2,
                    'exp26': v['exp'], 'inc26': v['inc'], 'new': c not in s25}

n = len(all_teams)
avg_exp = sum(t['exp2'] for t in all_teams.values())/n
avg_net = sum(t['net2'] for t in all_teams.values())/n
for t in all_teams.values():
    t['exp_pct'] = t['exp2']/avg_exp*100
    t['net_pct'] = t['net2']/avg_net*100

med_exp = sorted(t['exp_pct'] for t in all_teams.values())[n//2]
med_net = sorted(t['net_pct'] for t in all_teams.values())[n//2]

print(f"样本 {n} 队；中位数 毛支出%={med_exp:.0f} 净支出%={med_net:.0f}\n")
print("=== 2026/27 全部球队：按组合评分降序（毛高=门槛，净低=加分） ===")
rows = []
for z, t in all_teams.items():
    hi_exp = t['exp_pct'] >= med_exp
    lo_net = t['net_pct'] < med_net
    if hi_exp and lo_net: grp = '毛高+净低 ★'
    elif hi_exp and not lo_net: grp = '毛高+净高'
    elif not hi_exp and lo_net: grp = '低毛+净低'
    else: grp = '低毛+净高'
    t['grp'] = grp
    rows.append((z, t))

# 排序：先按组别（毛高+净低 > 毛高+净高 > 低毛+净低 > 低毛+净高），组内按毛支出%
grp_order = {'毛高+净低 ★': 0, '毛高+净高': 1, '低毛+净低': 2, '低毛+净高': 3}
rows.sort(key=lambda x: (grp_order[x[1]['grp']], -x[1]['exp_pct']))
for i, (z, t) in enumerate(rows, 1):
    newflag = '（新升班马）' if t['new'] else ''
    print(f"{i:2d} {z:6s}{newflag:8s} 两年毛€{t['exp2']:6.0f}m({t['exp_pct']:+5.0f}%) 两年净{t['net2']:+6.0f}m({t['net_pct']:+5.0f}%)  {t['grp']}")

print("\n=== 组合逻辑预测：主场哑火最少前五 ===")
top5 = [r for r in rows if r[1]['grp'] == '毛高+净低 ★'][:5]
if len(top5) < 5:
    top5 += [r for r in rows if r[1]['grp'] == '毛高+净高' and r not in top5][:5-len(top5)]
for i, (z, t) in enumerate(top5, 1):
    print(f"{i}. {z}（{t['grp']}，两年毛支出{t['exp_pct']:+.0f}%）")
