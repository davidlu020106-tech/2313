# -*- coding: utf-8 -*-
import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')

def parse_money(s):
    s = s.strip().replace('€','').replace(',','')
    if s in ('-',''): return 0.0
    if s.endswith('bn'): return float(s[:-2])*1000
    if s.endswith('m'): return float(s[:-1])
    if s.endswith('k'): return float(s[:-1])/1000
    return float(s)

def parse_file(path, season):
    rows = []
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '): continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 8: continue
        try: rank = int(cells[0])
        except: continue
        club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
        clubname = club.group(1) if club else cells[2]
        exp = parse_money(cells[3]); inc = parse_money(cells[5])
        rows.append({'season': season, 'club': clubname, 'expenditure': exp, 'income': inc,
                     'net': exp-inc})
    return rows

allrows = []
for sid, season in [(2021,'2021/22'),(2022,'2022/23'),(2023,'2023/24'),(2024,'2024/25'),(2025,'2025/26'),(2026,'2026/27')]:
    rows = parse_file(f'work/tm/bl_{sid}_summer.md', season)
    print(f"{season}: {len(rows)} teams")
    allrows.extend(rows)
json.dump(allrows, open('work/tm/bl_all.json','w', encoding='utf-8'), ensure_ascii=False, indent=1)
print("saved", len(allrows))
