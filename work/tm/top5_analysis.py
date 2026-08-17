# -*- coding: utf-8 -*-
import re, json, sys
sys.stdout.reconfigure(encoding='utf-8')

# ---------- 1) 各赛季投入数据 ----------
# tm_all.json 含 2020/21–2024/25；2025/26 从 einn_2025_summer.md 解析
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
        invest[s][r['club']] = {'exp': r['expenditure'], 'inc': r['income'], 'net': r['expenditure']-r['income']}

for line in open('work/tm/einn_2025_summer.md', encoding='utf-8'):
    if not line.startswith('| '): continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) < 8: continue
    try: int(cells[0])
    except: continue
    club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
    cn = club.group(1) if club else cells[2]
    exp = parse_money(cells[3]); inc = parse_money(cells[5])
    invest['2025/26'][cn] = {'exp': exp, 'inc': inc, 'net': exp-inc}

en2zh = {
 'Liverpool FC':'利物浦','Chelsea FC':'切尔西','Manchester City':'曼彻斯特城','Arsenal FC':'阿森纳',
 'Newcastle United':'纽卡斯尔联','Tottenham Hotspur':'托特纳姆热刺','Manchester United':'曼彻斯特联',
 'Nottingham Forest':'诺丁汉森林','Sunderland AFC':'桑德兰','West Ham United':'西汉姆联',
 'Wolverhampton Wanderers':'狼队','AFC Bournemouth':'伯恩茅斯','Burnley FC':'伯恩利',
 'Everton FC':'埃弗顿','Leeds United':'利兹联','Brentford FC':'布伦特福德',
 'Brighton & Hove Albion':'布莱顿','Crystal Palace':'水晶宫','Fulham FC':'富勒姆',
 'Aston Villa':'阿斯顿维拉','Southampton FC':'南安普敦','Leicester City':'莱斯特城',
 'Ipswich Town':'伊普斯维奇','Sheffield United':'谢菲尔德联队','Luton Town':'卢顿',
 'Norwich City':'诺维奇','Watford FC':'沃特福德','Wolverhampton Wanderers':'狼队',
}

# ---------- 2) 各赛季哑火统计（总·没有入球·全场） ----------
raw_data = {
'2021/22': """阿森纳 11 阿斯顿维拉 8 切尔西 4 利物浦 1 曼彻斯特城 4 曼彻斯特联 9 纽卡斯尔联 9 南安普敦 9 埃弗顿 12 托特纳姆热刺 10 诺维奇 22 水晶宫 11 伯恩利 16 狼队 16 沃特福德 18 利兹联 13 莱斯特城 6 布莱顿 13 西汉姆联 8 布伦特福德 12""",
'2022/23': """阿森纳 4 阿斯顿维拉 8 切尔西 14 利物浦 8 曼彻斯特城 3 曼彻斯特联 7 纽卡斯尔联 11 富勒姆 9 南安普敦 15 埃弗顿 14 托特纳姆热刺 4 水晶宫 16 诺丁汉森林 12 狼队 15 利兹联 10 莱斯特城 12 布莱顿 5 西汉姆联 13 伯恩茅斯 18 布伦特福德 9""",
'2023/24': """阿森纳 5 阿斯顿维拉 6 切尔西 6 利物浦 3 曼彻斯特城 3 曼彻斯特联 9 纽卡斯尔联 5 富勒姆 13 埃弗顿 12 托特纳姆热刺 4 水晶宫 7 伯恩利 12 诺丁汉森林 10 谢菲尔德联队 15 狼队 9 布莱顿 10 西汉姆联 8 伯恩茅斯 7 布伦特福德 8 卢顿 5""",
'2024/25': """阿森纳 5 阿斯顿维拉 7 切尔西 7 利物浦 1 曼彻斯特城 6 曼彻斯特联 15 纽卡斯尔联 7 富勒姆 7 南安普敦 16 埃弗顿 15 托特纳姆热刺 9 水晶宫 8 诺丁汉森林 8 狼队 7 莱斯特城 17 布莱顿 5 西汉姆联 8 伊普斯维奇 14 伯恩茅斯 8 布伦特福德 8""",
'2025/26': """阿森纳 3 阿斯顿维拉 10 切尔西 7 利物浦 4 曼彻斯特城 4 曼彻斯特联 4 纽卡斯尔联 9 富勒姆 11 埃弗顿 10 托特纳姆热刺 7 水晶宫 12 伯恩利 14 诺丁汉森林 14 狼队 19 利兹联 12 布莱顿 9 西汉姆联 13 桑德兰 13 伯恩茅斯 7 布伦特福德 12""",
}
no_goal = {}
for s, txt in raw_data.items():
    no_goal[s] = {}
    parts = txt.split()
    for i in range(0, len(parts), 2):
        no_goal[s][parts[i]] = int(parts[i+1])

# ---------- 3) 输出：每年 毛支出 TOP5 / 净支出 TOP5 及哑火 ----------
for s in ['2021/22','2022/23','2023/24','2024/25','2025/26']:
    rows = [(en2zh.get(c,c), v['exp'], v['inc'], v['net'], no_goal[s].get(en2zh.get(c,c), None))
            for c, v in invest[s].items() if en2zh.get(c,c) in no_goal[s]]
    avg_ng = sum(x[4] for x in rows)/len(rows)
    print(f"########## {s} ########## 全联赛平均哑火 {avg_ng:.1f} 场")
    print(f"-- 毛支出 TOP5 --")
    for name, exp, inc, net, ng in sorted(rows, key=lambda x: -x[1])[:5]:
        print(f"  {name:8s} 毛支出€{exp:6.0f}m 净€{net:+6.0f}m  哑火{ng}场 ({'低于平均' if ng<avg_ng else '高于平均'})")
    print(f"-- 净支出 TOP5 --")
    for name, exp, inc, net, ng in sorted(rows, key=lambda x: -x[3])[:5]:
        print(f"  {name:8s} 毛支出€{exp:6.0f}m 净€{net:+6.0f}m  哑火{ng}场 ({'低于平均' if ng<avg_ng else '高于平均'})")
    print()
