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

# ---------- 每年投入（英文队名） ----------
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

# ---------- 每年哑火（中文队名）：总/主/客 的全场没有入球 ----------
raw_total = {
'2021/22': "阿森纳 11 阿斯顿维拉 8 切尔西 4 利物浦 1 曼彻斯特城 4 曼彻斯特联 9 纽卡斯尔联 9 南安普敦 9 埃弗顿 12 托特纳姆热刺 10 诺维奇 22 水晶宫 11 伯恩利 16 狼队 16 沃特福德 18 利兹联 13 莱斯特城 6 布莱顿 13 西汉姆联 8 布伦特福德 12",
'2022/23': "阿森纳 4 阿斯顿维拉 8 切尔西 14 利物浦 8 曼彻斯特城 3 曼彻斯特联 7 纽卡斯尔联 11 富勒姆 9 南安普敦 15 埃弗顿 14 托特纳姆热刺 4 水晶宫 16 诺丁汉森林 12 狼队 15 利兹联 10 莱斯特城 12 布莱顿 5 西汉姆联 13 伯恩茅斯 18 布伦特福德 9",
'2023/24': "阿森纳 5 阿斯顿维拉 6 切尔西 6 利物浦 3 曼彻斯特城 3 曼彻斯特联 9 纽卡斯尔联 5 富勒姆 13 埃弗顿 12 托特纳姆热刺 4 水晶宫 7 伯恩利 12 诺丁汉森林 10 谢菲尔德联队 15 狼队 9 布莱顿 10 西汉姆联 8 伯恩茅斯 7 布伦特福德 8 卢顿 5",
'2024/25': "阿森纳 5 阿斯顿维拉 7 切尔西 7 利物浦 1 曼彻斯特城 6 曼彻斯特联 15 纽卡斯尔联 7 富勒姆 7 南安普敦 16 埃弗顿 15 托特纳姆热刺 9 水晶宫 8 诺丁汉森林 8 狼队 7 莱斯特城 17 布莱顿 5 西汉姆联 8 伊普斯维奇 14 伯恩茅斯 8 布伦特福德 8",
'2025/26': "阿森纳 3 阿斯顿维拉 10 切尔西 7 利物浦 4 曼彻斯特城 4 曼彻斯特联 4 纽卡斯尔联 9 富勒姆 11 埃弗顿 10 托特纳姆热刺 7 水晶宫 12 伯恩利 14 诺丁汉森林 14 狼队 19 利兹联 12 布莱顿 9 西汉姆联 13 桑德兰 13 伯恩茅斯 7 布伦特福德 12",
}
def parse_no_goal(txt):
    d = {}
    p = txt.split()
    for i in range(0, len(p), 2):
        d[p[i]] = int(p[i+1])
    return d
no_goal_total = {s: parse_no_goal(t) for s, t in raw_total.items()}

# 主/客 全场哑火
raw_home = {
'2021/22': "阿森纳 3 阿斯顿维拉 3 切尔西 1 利物浦 0 曼彻斯特城 2 曼彻斯特联 5 纽卡斯尔联 3 南安普敦 3 埃弗顿 5 托特纳姆热刺 4 诺维奇 10 水晶宫 4 伯恩利 8 狼队 9 沃特福德 8 利兹联 6 莱斯特城 4 布莱顿 9 西汉姆联 0 布伦特福德 6",
'2022/23': "阿森纳 2 阿斯顿维拉 2 切尔西 7 利物浦 1 曼彻斯特城 0 曼彻斯特联 2 纽卡斯尔联 5 富勒姆 4 南安普敦 7 埃弗顿 5 托特纳姆热刺 2 水晶宫 7 诺丁汉森林 2 狼队 6 利兹联 4 莱斯特城 8 布莱顿 4 西汉姆联 4 伯恩茅斯 8 布伦特福德 2",
'2023/24': "阿森纳 2 阿斯顿维拉 1 切尔西 3 利物浦 2 曼彻斯特城 1 曼彻斯特联 4 纽卡斯尔联 0 富勒姆 7 埃弗顿 5 托特纳姆热刺 1 水晶宫 4 伯恩利 7 诺丁汉森林 4 谢菲尔德联队 7 狼队 3 布莱顿 4 西汉姆联 4 伯恩茅斯 5 布伦特福德 3 卢顿 1",
'2024/25': "阿森纳 2 阿斯顿维拉 2 切尔西 1 利物浦 1 曼彻斯特城 2 曼彻斯特联 8 纽卡斯尔联 3 富勒姆 4 南安普敦 8 埃弗顿 7 托特纳姆热刺 3 水晶宫 5 诺丁汉森林 5 狼队 3 莱斯特城 9 布莱顿 4 西汉姆联 6 伊普斯维奇 8 伯恩茅斯 5 布伦特福德 5",
'2025/26': "阿森纳 1 阿斯顿维拉 4 切尔西 4 利物浦 2 曼彻斯特城 1 曼彻斯特联 2 纽卡斯尔联 1 富勒姆 3 埃弗顿 4 托特纳姆热刺 3 水晶宫 7 伯恩利 9 诺丁汉森林 9 狼队 7 利兹联 5 布莱顿 4 西汉姆联 6 桑德兰 5 伯恩茅斯 4 布伦特福德 5",
}
raw_away = {
'2021/22': "阿森纳 8 阿斯顿维拉 5 切尔西 3 利物浦 1 曼彻斯特城 2 曼彻斯特联 4 纽卡斯尔联 6 南安普敦 6 埃弗顿 7 托特纳姆热刺 6 诺维奇 12 水晶宫 7 伯恩利 8 狼队 7 沃特福德 10 利兹联 7 莱斯特城 2 布莱顿 4 西汉姆联 8 布伦特福德 6",
'2022/23': "阿森纳 2 阿斯顿维拉 6 切尔西 7 利物浦 7 曼彻斯特城 3 曼彻斯特联 5 纽卡斯尔联 6 富勒姆 5 南安普敦 8 埃弗顿 9 托特纳姆热刺 2 水晶宫 9 诺丁汉森林 10 狼队 9 利兹联 6 莱斯特城 4 布莱顿 1 西汉姆联 9 伯恩茅斯 10 布伦特福德 7",
'2023/24': "阿森纳 3 阿斯顿维拉 5 切尔西 3 利物浦 1 曼彻斯特城 2 曼彻斯特联 5 纽卡斯尔联 5 富勒姆 6 埃弗顿 7 托特纳姆热刺 3 水晶宫 3 伯恩利 5 诺丁汉森林 6 谢菲尔德联队 8 狼队 6 布莱顿 6 西汉姆联 4 伯恩茅斯 2 布伦特福德 5 卢顿 4",
'2024/25': "阿森纳 3 阿斯顿维拉 5 切尔西 6 利物浦 0 曼彻斯特城 4 曼彻斯特联 7 纽卡斯尔联 4 富勒姆 3 南安普敦 8 埃弗顿 8 托特纳姆热刺 6 水晶宫 3 诺丁汉森林 3 狼队 4 莱斯特城 8 布莱顿 1 西汉姆联 2 伊普斯维奇 6 伯恩茅斯 3 布伦特福德 3",
'2025/26': "阿森纳 2 阿斯顿维拉 6 切尔西 3 利物浦 2 曼彻斯特城 3 曼彻斯特联 2 纽卡斯尔联 8 富勒姆 8 埃弗顿 6 托特纳姆热刺 4 水晶宫 5 伯恩利 5 诺丁汉森林 5 狼队 12 利兹联 7 布莱顿 5 西汉姆联 7 桑德兰 8 伯恩茅斯 3 布伦特福德 7",
}
no_goal_home = {s: parse_no_goal(t) for s, t in raw_home.items()}
no_goal_away = {s: parse_no_goal(t) for s, t in raw_away.items()}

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

def pearson(xs, ys):
    n = len(xs)
    mx, my = sum(xs)/n, sum(ys)/n
    cov = sum((x-mx)*(y-my) for x, y in zip(xs, ys))
    sx = math.sqrt(sum((x-mx)**2 for x in xs))
    sy = math.sqrt(sum((y-my)**2 for y in ys))
    return cov/(sx*sy) if sx*sy else 0.0

# 两年周期
periods = [('2021/22','2022/23'), ('2022/23','2023/24'), ('2023/24','2024/25'), ('2024/25','2025/26')]

print("两年为一个周期：投入=两夏窗合计（欧元），百分比=相对周期内样本队平均（100%）；哑火=两年合计场次（总/主/客·全场）\n")
for s1, s2 in periods:
    # 共同参赛队（两年都在英超，按中文名取并集里两年都有哑火记录的）
    common = [n for n in no_goal_total[s1] if n in no_goal_total[s2]]
    # 每个英文名 -> 中文
    en_zh = {v: k for k, v in en2zh.items()}
    rows = []
    for n in common:
        en = en_zh[n]
        exp = invest[s1].get(en, {}).get('exp', 0) + invest[s2].get(en, {}).get('exp', 0)
        inc = invest[s1].get(en, {}).get('inc', 0) + invest[s2].get(en, {}).get('inc', 0)
        rows.append({'name': n, 'exp': exp, 'inc': inc, 'net': exp-inc,
                     'total_ng': no_goal_total[s1][n] + no_goal_total[s2][n],
                     'home_ng': no_goal_home[s1][n] + no_goal_home[s2][n],
                     'away_ng': no_goal_away[s1][n] + no_goal_away[s2][n]})
    nrow = len(rows)
    avg_exp = sum(r['exp'] for r in rows)/nrow
    avg_inc = sum(r['inc'] for r in rows)/nrow
    avg_net = sum(r['net'] for r in rows)/nrow
    for r in rows:
        r['exp_pct'] = r['exp']/avg_exp*100
        r['inc_pct'] = r['inc']/avg_inc*100
        r['net_pct'] = r['net']/avg_net*100

    print(f"##### 周期 {s1}+{s2}（共同参赛 {nrow} 队）#####")
    print(f"  基准: 毛支出合计€{avg_exp:.0f}m | 卖出€{avg_inc:.0f}m | 净€{avg_net:.0f}m（两年合计）")
    for scope, key in [('总','total_ng'), ('主场','home_ng'), ('客场','away_ng')]:
        ys = [r[key] for r in rows]
        re_ = pearson([r['exp_pct'] for r in rows], ys)
        ri = pearson([r['inc_pct'] for r in rows], ys)
        rn = pearson([r['net_pct'] for r in rows], ys)
        print(f"  {scope}哑火(两年合计,均{sum(ys)/nrow:.1f}场): 毛支出% r={re_:+.3f}  卖出收入% r={ri:+.3f}  净支出% r={rn:+.3f}")
    print()

# 汇总：各周期 毛支出% 与 总哑火 的 r
print("=== 汇总：周期 毛支出% × 两年总哑火 ===")
for s1, s2 in periods:
    common = [n for n in no_goal_total[s1] if n in no_goal_total[s2]]
    en_zh = {v: k for k, v in en2zh.items()}
    rows = []
    for n in common:
        en = en_zh[n]
        exp = invest[s1].get(en, {}).get('exp', 0) + invest[s2].get(en, {}).get('exp', 0)
        rows.append((n, exp, no_goal_total[s1][n] + no_goal_total[s2][n]))
    avg = sum(x[1] for x in rows)/len(rows)
    xs = [x[1]/avg*100 for x in rows]; ys = [x[2] for x in rows]
    print(f"{s1}+{s2}: r={pearson(xs,ys):+.3f}（n={len(rows)}）")
