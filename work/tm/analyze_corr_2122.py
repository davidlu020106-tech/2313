# -*- coding: utf-8 -*-
import re, sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ---------- 1) 解析粘贴的 2021/22 赛季“没有入球/没有失球”统计 ----------
raw = """阿森纳 38 11 18 19 13 23 20 19 3 10 6 7 14 11 19 8 8 13 6 9 9
阿斯顿维拉 38 8 21 15 11 19 19 19 3 10 8 5 8 10 19 5 11 7 6 11 9
切尔西 38 4 16 14 16 30 21 19 1 8 6 6 15 8 19 3 8 8 10 15 13
利物浦 38 1 8 7 21 26 29 19 0 5 3 12 15 15 19 1 3 4 9 11 14
曼彻斯特城 38 4 15 9 21 28 27 19 2 6 3 11 13 13 19 2 9 6 10 15 14
曼彻斯特联 38 9 21 15 8 21 15 19 5 10 8 5 13 7 19 4 11 7 3 8 8
纽卡斯尔联 38 9 18 22 8 20 16 19 3 8 10 5 11 10 19 6 10 12 3 9 6
南安普敦 38 9 17 24 8 17 15 19 3 5 14 6 11 9 19 6 12 10 2 6 6
埃弗顿 38 12 26 19 8 16 18 19 5 13 8 6 10 11 19 7 13 11 2 6 7
托特纳姆热刺 38 10 15 15 16 25 22 19 4 6 6 8 12 12 19 6 9 9 8 13 10
诺维奇 38 22 29 28 6 16 8 19 10 13 14 3 7 4 19 12 16 14 3 9 4
水晶宫 38 11 25 19 12 22 20 19 4 11 9 9 14 12 19 7 14 10 3 8 8
伯恩利 38 16 27 23 9 18 21 19 8 14 11 6 11 12 19 8 13 12 3 7 9
狼队 38 16 25 25 11 27 19 19 9 11 13 4 10 11 19 7 14 12 7 17 8
沃特福德 38 18 24 26 4 14 12 19 8 11 13 1 7 3 19 10 13 13 3 7 9
利兹联 38 13 24 19 5 17 12 19 6 11 10 2 8 5 19 7 13 9 3 9 7
莱斯特城 38 6 17 17 7 16 15 19 4 9 8 6 11 9 19 2 8 9 1 5 6
布莱顿 38 13 26 18 11 21 21 19 9 13 13 6 9 9 19 4 13 5 5 12 12
西汉姆联 38 8 18 16 8 21 16 19 0 7 5 4 10 7 19 8 11 11 4 11 9
布伦特福德 38 12 25 16 9 18 20 19 6 14 7 7 11 13 19 6 11 9 2 7 7"""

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

# ---------- 2) 解析 Transfermarkt 2021/22 夏窗，算三列百分比 ----------
def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

tm_rows = []
for line in open('work/tm/einn_2021_summer.md', encoding='utf-8'):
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
 'Norwich City':'诺维奇','Watford FC':'沃特福德',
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
