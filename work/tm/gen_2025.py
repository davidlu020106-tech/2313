# -*- coding: utf-8 -*-
import re, sys
sys.stdout.reconfigure(encoding='utf-8')

def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

rows = []
for line in open('work/tm/einn_2025_summer.md', encoding='utf-8'):
    if not line.startswith('| '): continue
    cells = [c.strip() for c in line.strip().strip('|').split('|')]
    if len(cells) < 8: continue
    try: rank = int(cells[0])
    except: continue
    club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
    clubname = club.group(1) if club else cells[2]
    exp = parse_money(cells[3]); inc = parse_money(cells[5]); bal = parse_money(cells[7])
    rows.append({'rank': rank, 'club': clubname, 'expenditure': exp, 'income': inc, 'balance': bal})

zh = {
 'Liverpool FC':'利物浦','Chelsea FC':'切尔西','Manchester City':'曼城','Arsenal FC':'阿森纳',
 'Newcastle United':'纽卡斯尔','Tottenham Hotspur':'热刺','Manchester United':'曼联',
 'Nottingham Forest':'诺丁汉森林','Sunderland AFC':'桑德兰','West Ham United':'西汉姆',
 'Wolverhampton Wanderers':'狼队','AFC Bournemouth':'伯恩茅斯','Burnley FC':'伯恩利',
 'Everton FC':'埃弗顿','Leeds United':'利兹联','Brentford FC':'布伦特福德',
 'Brighton & Hove Albion':'布莱顿','Crystal Palace':'水晶宫','Fulham FC':'富勒姆',
 'Aston Villa':'阿斯顿维拉',
}

notes = {
 'Arsenal FC':'净支出最高','Liverpool FC':'伊萨克、维尔茨等豪购',
 'Sunderland AFC':'升班马','Leeds United':'升班马','Burnley FC':'升班马',
 'Aston Villa':'卖人回血','Brentford FC':'卖人回血','Brighton & Hove Albion':'卖人回血',
 'AFC Bournemouth':'卖人回血','Wolverhampton Wanderers':'买卖平衡','Chelsea FC':'买卖平衡',
}

rows.sort(key=lambda r: -(r['expenditure'] - r['income']))
for i, r in enumerate(rows, 1):
    club = zh.get(r['club'], r['club'])
    net = r['expenditure'] - r['income']
    exp = f"€{round(r['expenditure'])}m"; inc = f"€{round(r['income'])}m"
    netstr = f"+€{round(net)}m" if net >= 0 else f"-€{round(-net)}m"
    note = notes.get(r['club'], '-')
    print(f"{i}{club}{exp}{inc}{netstr}{note}")
