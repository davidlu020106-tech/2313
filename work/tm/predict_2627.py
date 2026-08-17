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

# 两年都参赛（2025/26 与 2026/27 英超共同队）
common = [c for c in s25 if c in s26]
print("2025/26 与 2026/27 共同参赛队:", len(common))

zh = {
 'Liverpool FC':'利物浦','Chelsea FC':'切尔西','Manchester City':'曼城','Arsenal FC':'阿森纳',
 'Newcastle United':'纽卡斯尔','Tottenham Hotspur':'热刺','Manchester United':'曼联',
 'Nottingham Forest':'诺丁汉森林','Sunderland AFC':'桑德兰','West Ham United':'西汉姆',
 'Wolverhampton Wanderers':'狼队','AFC Bournemouth':'伯恩茅斯','Burnley FC':'伯恩利',
 'Everton FC':'埃弗顿','Leeds United':'利兹联','Brentford FC':'布伦特福德',
 'Brighton & Hove Albion':'布莱顿','Crystal Palace':'水晶宫','Fulham FC':'富勒姆',
 'Aston Villa':'阿斯顿维拉','Ipswich Town':'伊普斯维奇','Coventry City':'考文垂','Hull City':'赫尔城',
}

# 两年毛支出合计 + 百分比（相对周期平均）
rows = []
for c in common:
    exp2 = s25[c]['exp'] + s26[c]['exp']
    inc2 = s25[c]['inc'] + s26[c]['inc']
    rows.append({'en': c, 'zh': zh.get(c, c), 'exp': exp2, 'inc': inc2, 'net': exp2-inc2})
n = len(rows)
avg_exp = sum(r['exp'] for r in rows)/n
avg_net = sum(r['net'] for r in rows)/n
for r in rows:
    r['exp_pct'] = r['exp']/avg_exp*100
    r['net_pct'] = r['net']/avg_net*100

print(f"\n两年(25/26+26/27)夏窗毛支出合计基准: €{avg_exp:.0f}m/队")
print("\n=== 按两年毛支出% 降序（预测主场哑火从少到多） ===")
for i, r in enumerate(sorted(rows, key=lambda x: -x['exp_pct']), 1):
    e25 = s25[r['en']]['exp']; e26 = s26[r['en']]['exp']
    print(f"{i:2d} {r['zh']:6s} 25/26毛€{e25:6.0f}m + 26/27毛€{e26:6.0f}m = €{r['exp']:6.0f}m (毛支出{r['exp_pct']:+.0f}%)  净支出{r['net_pct']:+.0f}%")

# 预测 TOP5：两年毛支出% 最高的 5 队
print("\n=== 预测：2026/27 主场哑火最少的 5 队（基于两年毛支出% TOP5） ===")
top5 = sorted(rows, key=lambda x: -x['exp_pct'])[:5]
for i, r in enumerate(top5, 1):
    print(f"{i}. {r['zh']}（两年毛支出 €{r['exp']:.0f}m，{r['exp_pct']:+.0f}%）")
