# -*- coding: utf-8 -*-
import re, sys, math
sys.stdout.reconfigure(encoding='utf-8')

# ---------- 1) 解析粘贴的 2025/26 赛季“没有入球/没有失球”统计 ----------
# 行格式: 队名 总:赛,没入球[全,上,下],没失球[全,上,下] 主:... 客:...
raw = """阿森纳 38 3 14 13 19 28 23 19 1 5 6 11 15 13 19 2 9 7 8 13 10
阿斯顿维拉 38 10 20 14 9 19 22 19 4 8 6 6 11 11 19 6 12 8 3 8 11
切尔西 38 7 19 17 9 20 19 19 4 8 10 5 13 9 19 3 11 7 4 7 10
利物浦 38 4 21 11 10 25 12 19 2 7 8 5 15 7 19 2 14 3 5 10 5
曼彻斯特城 38 4 11 17 16 29 24 19 1 3 7 9 14 14 19 3 8 10 7 15 10
曼彻斯特联 38 4 16 13 8 24 15 19 2 7 7 4 13 9 19 2 9 6 4 11 6
纽卡斯尔联 38 9 17 20 8 23 13 19 1 7 6 3 12 4 19 8 10 14 5 11 9
富勒姆 38 11 24 19 9 23 16 19 3 9 8 6 15 8 19 8 15 11 3 8 8
埃弗顿 38 10 22 16 11 22 18 19 4 10 8 6 11 9 19 6 12 8 5 11 9
托特纳姆热刺 38 7 22 16 9 16 18 19 3 11 9 3 7 8 19 4 11 7 6 9 10
水晶宫 38 12 21 22 12 20 19 19 7 12 11 7 11 10 19 5 9 11 5 9 9
伯恩利 38 14 25 19 4 10 16 19 9 11 11 4 6 10 19 5 14 8 0 4 6
诺丁汉森林 38 14 25 20 9 18 20 19 9 13 13 4 11 9 19 5 12 7 5 7 11
狼队 38 19 28 27 4 16 15 19 7 12 13 3 9 7 19 12 16 14 1 7 8
利兹联 38 12 23 20 8 25 11 19 5 10 8 6 15 7 19 7 13 12 2 10 4
布莱顿 38 9 23 13 10 18 20 19 4 10 6 5 10 11 19 5 13 7 5 8 9
西汉姆联 38 13 25 22 7 21 12 19 6 10 12 3 11 5 19 7 15 10 4 10 7
桑德兰 38 13 26 17 11 24 20 19 5 12 6 7 15 10 19 8 14 11 4 9 10
伯恩茅斯 38 7 19 15 11 21 18 19 4 11 7 6 13 9 19 3 8 8 5 8 9
布伦特福德 38 12 21 17 10 20 17 19 5 9 7 5 10 9 19 7 12 10 5 10 8"""

stats = {}
for line in raw.splitlines():
    p = line.split()
    name = p[0]
    nums = [int(x) for x in p[1:]]
    # 总(1+6) 主(1+6) 客(1+6) = 21 个数字
    total, home, away = nums[0:7], nums[7:14], nums[14:21]
    stats[name] = {
        'total': {'no_goal': total[1:4], 'no_concede': total[4:7]},
        'home':  {'no_goal': home[1:4],  'no_concede': home[4:7]},
        'away':  {'no_goal': away[1:4],  'no_concede': away[4:7]},
    }
print("解析队数:", len(stats))

# ---------- 2) 解析 Transfermarkt 2025/26 夏窗，算三列百分比 ----------
def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

tm_rows = []
for line in open('work/tm/einn_2025_summer.md', encoding='utf-8'):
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
 'Aston Villa':'阿斯顿维拉',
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

# ---------- 3) 相关性分析 ----------
def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs)/n, sum(ys)/n
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x-mx)**2 for x in xs))
    sy = math.sqrt(sum((y-my)**2 for y in ys))
    return cov/(sx*sy) if sx*sy else 0.0

names = [x for x in stats if x in invest]
print("对齐队数:", len(names), "\n")

# 关键指标：总-全场 没有入球 / 没有失球
def metric(name, scope, kind, period):
    return stats[name][scope][kind][period]  # period: 0=全场 1=上半 2=下半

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

print("\n=== 毛支出% / 卖出收入% / 净支出% 与 总-全场 攻防指标的相关系数 ===")
for inv_key, inv_label in [('exp_pct','毛支出%'),('inc_pct','卖出收入%'),('net_pct','净支出%')]:
    xs = [invest[x][inv_key] for x in names]
    y1 = [metric(x,'total','no_goal',0) for x in names]
    y2 = [metric(x,'total','no_concede',0) for x in names]
    print(f"{inv_label:8s} × 总没有入球(全场): r = {pearson(xs,y1):+.3f}   × 总没有失球(全场): r = {pearson(xs,y2):+.3f}")

print("\n=== 每队明细（净支出% + 总全场 没有入球/没有失球） ===")
rows = sorted(((invest[x]['net_pct'], metric(x,'total','no_goal',0), metric(x,'total','no_concede',0), x) for x in names), reverse=True)
for np_, ng, nc, name in rows:
    print(f"{name:8s} 净支出{np_:+6.0f}%  没有入球{ng:2d}场  没有失球{nc:2d}场")
