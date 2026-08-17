# -*- coding: utf-8 -*-
import re, json, sys, math
sys.stdout.reconfigure(encoding='utf-8')

def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

invest = {s: {} for s in ['2021/22','2022/23','2023/24','2024/25','2025/26']}
for r in json.load(open('work/tm/tm_all.json', encoding='utf-8')):
    s = r['season']
    if s in invest:
        invest[s][r['club']] = {'exp': r['expenditure'], 'inc': r['income']}
for line in open('work/tm/einn_2025_summer.md', encoding='utf-8'):
    if not line.startswith('| '): continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) < 8: continue
    try: int(cells[0])
    except: continue
    club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
    cn = club.group(1) if club else cells[2]
    invest['2025/26'][cn] = {'exp': parse_money(cells[3]), 'inc': parse_money(cells[5])}

raw_total = {
'2021/22': "阿森纳 11 阿斯顿维拉 8 切尔西 4 利物浦 1 曼彻斯特城 4 曼彻斯特联 9 纽卡斯尔联 9 南安普敦 9 埃弗顿 12 托特纳姆热刺 10 诺维奇 22 水晶宫 11 伯恩利 16 狼队 16 沃特福德 18 利兹联 13 莱斯特城 6 布莱顿 13 西汉姆联 8 布伦特福德 12",
'2022/23': "阿森纳 4 阿斯顿维拉 8 切尔西 14 利物浦 8 曼彻斯特城 3 曼彻斯特联 7 纽卡斯尔联 11 富勒姆 9 南安普敦 15 埃弗顿 14 托特纳姆热刺 4 水晶宫 16 诺丁汉森林 12 狼队 15 利兹联 10 莱斯特城 12 布莱顿 5 西汉姆联 13 伯恩茅斯 18 布伦特福德 9",
'2023/24': "阿森纳 5 阿斯顿维拉 6 切尔西 6 利物浦 3 曼彻斯特城 3 曼彻斯特联 9 纽卡斯尔联 5 富勒姆 13 埃弗顿 12 托特纳姆热刺 4 水晶宫 7 伯恩利 12 诺丁汉森林 10 谢菲尔德联队 15 狼队 9 布莱顿 10 西汉姆联 8 伯恩茅斯 7 布伦特福德 8 卢顿 5",
'2024/25': "阿森纳 5 阿斯顿维拉 7 切尔西 7 利物浦 1 曼彻斯特城 6 曼彻斯特联 15 纽卡斯尔联 7 富勒姆 7 南安普敦 16 埃弗顿 15 托特纳姆热刺 9 水晶宫 8 诺丁汉森林 8 狼队 7 莱斯特城 17 布莱顿 5 西汉姆联 8 伊普斯维奇 14 伯恩茅斯 8 布伦特福德 8",
'2025/26': "阿森纳 3 阿斯顿维拉 10 切尔西 7 利物浦 4 曼彻斯特城 4 曼彻斯特联 4 纽卡斯尔联 9 富勒姆 11 埃弗顿 10 托特纳姆热刺 7 水晶宫 12 伯恩利 14 诺丁汉森林 14 狼队 19 利兹联 12 布莱顿 9 西汉姆联 13 桑德兰 13 伯恩茅斯 7 布伦特福德 12",
}
raw_home = {
'2021/22': "阿森纳 3 阿斯顿维拉 3 切尔西 1 利物浦 0 曼彻斯特城 2 曼彻斯特联 5 纽卡斯尔联 3 南安普敦 3 埃弗顿 5 托特纳姆热刺 4 诺维奇 10 水晶宫 4 伯恩利 8 狼队 9 沃特福德 8 利兹联 6 莱斯特城 4 布莱顿 9 西汉姆联 0 布伦特福德 6",
'2022/23': "阿森纳 2 阿斯顿维拉 2 切尔西 7 利物浦 1 曼彻斯特城 0 曼彻斯特联 2 纽卡斯尔联 5 富勒姆 4 南安普敦 7 埃弗顿 5 托特纳姆热刺 2 水晶宫 7 诺丁汉森林 2 狼队 6 利兹联 4 莱斯特城 8 布莱顿 4 西汉姆联 4 伯恩茅斯 8 布伦特福德 2",
'2023/24': "阿森纳 2 阿斯顿维拉 1 切尔西 3 利物浦 2 曼彻斯特城 1 曼彻斯特联 4 纽卡斯尔联 0 富勒姆 7 埃弗顿 5 托特纳姆热刺 1 水晶宫 4 伯恩利 7 诺丁汉森林 4 谢菲尔德联队 7 狼队 3 布莱顿 4 西汉姆联 4 伯恩茅斯 5 布伦特福德 3 卢顿 1",
'2024/25': "阿森纳 2 阿斯顿维拉 2 切尔西 1 利物浦 1 曼彻斯特城 2 曼彻斯特联 8 纽卡斯尔联 3 富勒姆 4 南安普敦 8 埃弗顿 7 托特纳姆热刺 3 水晶宫 5 诺丁汉森林 5 狼队 3 莱斯特城 9 布莱顿 4 西汉姆联 6 伊普斯维奇 8 伯恩茅斯 5 布伦特福德 5",
'2025/26': "阿森纳 1 阿斯顿维拉 4 切尔西 4 利物浦 2 曼彻斯特城 1 曼彻斯特联 2 纽卡斯尔联 1 富勒姆 3 埃弗顿 4 托特纳姆热刺 3 水晶宫 7 伯恩利 9 诺丁汉森林 9 狼队 7 利兹联 5 布莱顿 4 西汉姆联 6 桑德兰 5 伯恩茅斯 4 布伦特福德 5",
}
def parse_no_goal(txt):
    d = {}; p = txt.split()
    for i in range(0, len(p), 2): d[p[i]] = int(p[i+1])
    return d
no_goal_total = {s: parse_no_goal(t) for s, t in raw_total.items()}
no_goal_home = {s: parse_no_goal(t) for s, t in raw_home.items()}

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
zh2en = {v: k for k, v in en2zh.items()}

def pearson(xs, ys):
    n = len(xs); mx, my = sum(xs)/n, sum(ys)/n
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x-mx)**2 for x in xs)); sy = math.sqrt(sum((y-my)**2 for y in ys))
    return cov/(sx*sy) if sx*sy else 0.0

# 汇总所有队次（单年，20队×5年=100）
records = []
for s in ['2021/22','2022/23','2023/24','2024/25','2025/26']:
    for zh_name, ng in no_goal_total[s].items():
        en = zh2en[zh_name]
        rec = invest[s].get(en)
        if rec is None: continue
        records.append({'season': s, 'name': zh_name, 'exp': rec['exp'], 'inc': rec['inc'],
                        'net': rec['exp']-rec['inc'], 'total_ng': ng, 'home_ng': no_goal_home[s][zh_name]})

n = len(records)
avg_exp = sum(r['exp'] for r in records)/n
avg_net = sum(r['net'] for r in records)/n
for r in records:
    r['exp_pct'] = r['exp']/avg_exp*100
    r['net_pct'] = r['net']/avg_net*100
    r['comb'] = (r['exp_pct'] + r['net_pct'])/2  # 简单组合

print(f"样本：{n} 队次（5 季 × 20 队）\n")
print("=== 单一 vs 组合：与 总哑火/主场哑火 的相关性 ===")
for key, label in [('exp_pct','毛支出%'), ('net_pct','净支出%'), ('comb','组合(毛+净)/2')]:
    x = [r[key] for r in records]
    print(f"{label:16s} × 总哑火   r={pearson(x,[r['total_ng'] for r in records]):+.3f}")
    print(f"{'':16s} × 主场哑火 r={pearson(x,[r['home_ng'] for r in records]):+.3f}")

print("\n=== 分桶对比（按毛/净高低分 4 组） ===")
med_exp = sorted(r['exp_pct'] for r in records)[n//2]
med_net = sorted(r['net_pct'] for r in records)[n//2]
buckets = {'高毛+高净': [], '高毛+低净': [], '低毛+高净': [], '低毛+低净': []}
for r in records:
    h_exp = r['exp_pct'] >= med_exp
    h_net = r['net_pct'] >= med_net
    key = ('高毛' if h_exp else '低毛') + '+' + ('高净' if h_net else '低净')
    buckets[key].append(r)
for k, rs in buckets.items():
    ah = sum(r['home_ng'] for r in rs)/len(rs)
    at = sum(r['total_ng'] for r in rs)/len(rs)
    print(f"{k:10s} n={len(rs):2d}  主场哑火均 {ah:.1f} 场  总哑火均 {at:.1f} 场")

print("\n=== 关键对照组：毛支出高，净支出分高低 ===")
hi_exp = [r for r in records if r['exp_pct'] >= med_exp]
hi_net_hi = [r for r in hi_exp if r['net_pct'] >= med_net]
hi_net_lo = [r for r in hi_exp if r['net_pct'] < med_net]
print(f"毛高+净高 (n={len(hi_net_hi)}): 主场哑火均 {sum(r['home_ng'] for r in hi_net_hi)/len(hi_net_hi):.1f}")
print(f"毛高+净低 (n={len(hi_net_lo)}): 主场哑火均 {sum(r['home_ng'] for r in hi_net_lo)/len(hi_net_lo):.1f}")
print(f"毛低      (n={n-len(hi_exp)}): 主场哑火均 {sum(r['home_ng'] for r in records if r['exp_pct'] < med_exp)/(n-len(hi_exp)):.1f}")
