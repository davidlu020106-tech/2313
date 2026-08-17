# -*- coding: utf-8 -*-
import re, sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ---------- 1) 解析粘贴的 2022/23 赛季“没有入球/没有失球”统计 ----------
raw = """阿森纳 38 4 13 12 14 25 18 19 2 6 4 4 12 6 19 2 7 8 10 13 12
阿斯顿维拉 38 8 18 18 12 19 22 19 2 6 8 7 12 10 19 6 12 10 5 7 12
切尔西 38 14 25 21 10 20 20 19 7 14 10 6 13 8 19 7 11 11 4 7 12
利物浦 38 8 17 17 14 20 22 19 1 7 7 9 10 15 19 7 10 10 5 10 7
曼彻斯特城 38 3 11 12 13 28 21 19 0 3 6 7 14 11 19 3 8 6 6 14 10
曼彻斯特联 38 7 16 16 17 28 22 19 2 6 5 11 16 13 19 5 10 11 6 12 9
纽卡斯尔联 38 11 19 18 14 24 23 19 5 11 7 9 14 12 19 6 8 11 5 10 11
富勒姆 38 9 19 15 9 18 18 19 4 9 5 3 9 9 19 5 10 10 6 9 9
南安普敦 38 15 26 24 4 16 13 19 7 14 11 1 10 4 19 8 12 13 3 6 9
埃弗顿 38 14 27 22 9 19 16 19 5 13 10 7 11 9 19 9 14 12 2 8 7
托特纳姆热刺 38 4 18 13 10 21 17 19 2 9 5 6 10 13 19 2 9 8 4 11 4
水晶宫 38 16 26 21 9 19 19 19 7 13 9 5 10 10 19 9 13 12 4 9 9
诺丁汉森林 38 12 21 23 8 20 15 19 2 7 9 6 9 11 19 10 14 14 2 11 4
狼队 38 15 23 26 11 22 14 19 6 10 12 10 15 10 19 9 13 14 1 7 4
利兹联 38 10 20 16 5 14 13 19 4 9 7 4 6 8 19 6 11 9 1 8 5
莱斯特城 38 12 20 20 7 16 19 19 8 9 12 3 8 9 19 4 11 8 4 8 10
布莱顿 38 5 16 12 12 20 18 19 4 10 7 9 12 12 19 1 6 5 3 8 6
西汉姆联 38 13 19 24 9 15 22 19 4 6 12 6 6 13 19 9 13 12 3 9 9
伯恩茅斯 38 18 25 24 8 14 17 19 8 11 12 5 7 12 19 10 14 12 3 7 5
布伦特福德 38 9 20 14 12 21 19 19 2 8 6 7 14 9 19 7 12 8 5 7 10"""

stats = {}
for line in raw.splitlines():
    p = line.split()
    name = p[0]
    nums = [int(x) for x in p[1:]]
    total, home, away = nums[0:7], nums[7:14], nums[14:21]
    stats[name] = {
        'total': {'no_goal': total[1:4], 'no_concede': total[4:7]},
        'home':  {'no_goal': home[1:4],  'no_concede': home[4:7]},
        'away':  {'no_goal': away[1:4],  'no_concede': away[4:7]},
    }
print("解析队数:", len(stats))

# ---------- 2) 解析 Transfermarkt 2022/23 夏窗，算三列百分比 ----------
def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

tm_rows = []
for line in open('work/tm/einn_2022_summer.md', encoding='utf-8'):
    if not line.startswith('| '): continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) < 8: continue
    try: int(cells[0])
    except: continue
    club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
    clubname = club.group(1) if club else cells[2]
    exp = parse_money(cells[3]); inc = parse_money(cells[5])
    tm_rows.append({'club': clubname, 'expenditure': exp, 'income': inc, 'net': exp-inc})

en2zh = {
 'Liverpool FC':'利物浦','Chelsea FC':'切尔西','Manchester City':'曼彻斯特城','Arsenal FC':'阿森纳',
 'Newcastle United':'纽卡斯尔联','Tottenham Hotspur':'托特纳姆热刺','Manchester United':'曼彻斯特联',
 'Nottingham Forest':'诺丁汉森林','Sunderland AFC':'桑德兰','West Ham United':'西汉姆联',
 'Wolverhampton Wanderers':'狼队','AFC Bournemouth':'伯恩茅斯','Burnley FC':'伯恩利',
 'Everton FC':'埃弗顿','Leeds United':'利兹联','Brentford FC':'布伦特福德',
 'Brighton & Hove Albion':'布莱顿','Crystal Palace':'水晶宫','Fulham FC':'富勒姆',
 'Aston Villa':'阿斯顿维拉','Southampton FC':'南安普敦','Leicester City':'莱斯特城',
 'Ipswich Town':'伊普斯维奇','Sheffield United':'谢菲尔德联队','Luton Town':'卢顿',
}

n = len(tm_rows)
avg_exp = sum(r['expenditure'] for r in tm_rows)/n
avg_inc = sum(r['income'] for r in tm_rows)/n
avg_net = sum(r['net'] for r in tm_rows)/n

invest = {}
for r in tm_rows:
    zh_name = en2zh[r['club']]
    invest[zh_name] = {
        'exp_pct': r['expenditure']/avg_exp*100,
        'inc_pct': r['income']/avg_inc*100,
        'net_pct': r['net']/avg_net*100,
    }

print(f"基准（20 队平均）：毛支出 €{avg_exp:.1f}m | 卖出收入 €{avg_inc:.1f}m | 净支出 €{avg_net:.1f}m")
names = [x for x in stats if x in invest]
print("对齐队数:", len(names), "\n")

def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs)/n, sum(ys)/n
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x-mx)**2 for x in xs))
    sy = math.sqrt(sum((y-my)**2 for y in ys))
    return cov/(sx*sy) if sx*sy else 0.0

def metric(name, scope, kind, period):
    return stats[name][scope][kind][period]

print("=== 投入百分比 与 总-没有入球场次 的相关系数 ===")
for scope in ['total','home','away']:
    for period, plabel in [(0,'全场'),(1,'上半场'),(2,'下半场')]:
        xs = [invest[x]['net_pct'] for x in names]
        ys = [metric(x, scope, 'no_goal', period) for x in names]
        print(f"净支出% × {scope:5s}-没有入球({plabel}): r = {pearson(xs,ys):+.3f}")

print("\n=== 投入百分比 与 总-没有失球场次 的相关系数 ===")
for scope in ['total','home','away']:
    for period, plabel in [(0,'全场'),(1,'上半场'),(2,'下半场')]:
        xs = [invest[x]['net_pct'] for x in names]
        ys = [metric(x, scope, 'no_concede', period) for x in names]
        print(f"净支出% × {scope:5s}-没有失球({plabel}): r = {pearson(xs,ys):+.3f}")

print("\n=== 毛支出% / 卖出收入% / 净支出% 与 总-全场 攻防指标 ===")
for inv_key, inv_label in [('exp_pct','毛支出%'),('inc_pct','卖出收入%'),('net_pct','净支出%')]:
    xs = [invest[x][inv_key] for x in names]
    y1 = [metric(x,'total','no_goal',0) for x in names]
    y2 = [metric(x,'total','no_concede',0) for x in names]
    print(f"{inv_label:8s} × 总没有入球(全场): r = {pearson(xs,y1):+.3f}   × 总没有失球(全场): r = {pearson(xs,y2):+.3f}")

print("\n=== 每队明细（净支出% + 总全场 没有入球/没有失球） ===")
rows = sorted(((invest[x]['net_pct'], metric(x,'total','no_goal',0), metric(x,'total','no_concede',0), x) for x in names), reverse=True)
for np_, ng, nc, name in rows:
    print(f"{name:8s} 净支出{np_:+6.0f}%  没有入球{ng:2d}场  没有失球{nc:2d}场")
