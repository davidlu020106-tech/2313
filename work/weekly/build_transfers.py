# -*- coding: utf-8 -*-
"""整合三联赛转会数据 -> data/transfers.json

近三年 = 2024/25 + 2025/26 + 2026/27 夏窗；近一年 = 2026/27 夏窗。
数据源(全部本地):
  - 英超: work/tm/tm_all.json (2020/21-2024/25) + einn_2025_summer.md(2025/26) + einn_2026_summer.md(2026/27)
  - 德甲: work/tm/bl_all.json (含 2024/25,2025/26,2026/27)
  - 西甲: work/tm/la_all.json (含 2024/25,2025/26,2026/27)
"""
import re, json, os, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
WORKSPACE = os.path.dirname(os.path.dirname(ROOT))  # 新赛季/
TM = os.path.join(WORKSPACE, 'work', 'tm')

def parse_money(s):
    s = (s or '').strip().replace('€', '').replace(',', '')
    if s in ('-', '', '--'):
        return 0.0
    if s.endswith('bn'):
        return float(s[:-2]) * 1000
    if s.endswith('m'):
        return float(s[:-1])
    if s.endswith('k'):
        return float(s[:-1]) / 1000
    return float(s)

def clean_club(s):
    m = re.match(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/', s or '')
    return m.group(1) if m else s

def parse_md(path, season):
    """解析 transfermarkt 收支表 md -> {club_en: {'exp':..,'inc':..,'net':..}}"""
    rows = {}
    for line in open(path, encoding='utf-8'):
        if not line.startswith('| '):
            continue
        cells = [c.strip() for c in line.strip().strip('|').split('|')]
        if len(cells) < 8:
            continue
        try:
            int(cells[0])
        except:
            continue
        club = re.search(r'\[([^\]]+)\]\(https://www\.transfermarkt\.com/[a-z-]+/transfers', cells[2])
        cn = club.group(1) if club else cells[2]
        exp = parse_money(cells[3]); inc = parse_money(cells[5])
        rows[cn] = {'exp': exp, 'inc': inc, 'net': exp - inc}
    return rows

# 中文名映射（en -> zh）
zh_en = {
    # 英超
    'Liverpool FC': '利物浦', 'Chelsea FC': '切尔西', 'Manchester City': '曼城', 'Arsenal FC': '阿森纳',
    'Newcastle United': '纽卡斯尔', 'Tottenham Hotspur': '热刺', 'Manchester United': '曼联',
    'Nottingham Forest': '诺丁汉森林', 'Sunderland AFC': '桑德兰', 'West Ham United': '西汉姆联',
    'Wolverhampton Wanderers': '狼队', 'AFC Bournemouth': '伯恩茅斯', 'Burnley FC': '伯恩利',
    'Everton FC': '埃弗顿', 'Leeds United': '利兹联', 'Brentford FC': '布伦特福德',
    'Brighton & Hove Albion': '布莱顿', 'Crystal Palace': '水晶宫', 'Fulham FC': '富勒姆',
    'Aston Villa': '阿斯顿维拉', 'Southampton FC': '南安普顿', 'Leicester City': '莱斯特城',
    'Ipswich Town': '伊普斯维奇', 'Sheffield United': '谢菲联', 'Luton Town': '卢顿',
    'Norwich City': '诺维奇', 'Watford FC': '沃特福德', 'Coventry City': '考文垂', 'Hull City': '赫尔城',
    # 德甲
    'Bayern Munich': '拜仁慕尼黑', 'Borussia Dortmund': '多特蒙德', 'Borussia Mönchengladbach': '门兴格拉德巴赫',
    'SV Werder Bremen': '云达不莱梅', 'VfL Wolfsburg': '沃尔夫斯堡', 'VfB Stuttgart': '斯图加特',
    'Hamburger SV': '汉堡', '1.FSV Mainz 05': '美因茨', 'Bayer 04 Leverkusen': '勒沃库森',
    'SC Freiburg': '弗赖堡', 'Eintracht Frankfurt': '法兰克福', '1.FC Köln': '科隆',
    'TSG 1899 Hoffenheim': '霍芬海姆', 'FC St. Pauli': '圣保利', '1.FC Union Berlin': '柏林联合',
    'FC Augsburg': '奥格斯堡', '1.FC Heidenheim 1846': '海登海姆', 'RB Leipzig': 'RB莱比锡',
    'VfL Bochum': '波鸿', 'Holstein Kiel': '荷尔斯泰因', 'SV Darmstadt 98': '达姆施塔特',
    'Hertha BSC': '柏林赫塔', 'FC Schalke 04': '沙尔克04', 'Arminia Bielefeld': '比勒菲尔德',
    'SpVgg Greuther Fürth': '菲尔特', 'SV 07 Elversberg': '埃弗斯堡', 'SC Paderborn 07': '帕德博恩',
    # 西甲
    'Atlético de Madrid': '马德里竞技', 'Villarreal CF': '比利亚雷亚尔', 'Sevilla FC': '塞维利亚',
    'Real Madrid': '皇家马德里', 'Getafe CF': '赫塔费', 'FC Barcelona': '巴塞罗那',
    'Valencia CF': '瓦伦西亚', 'Celta de Vigo': '塞尔塔', 'RCD Mallorca': '马略卡',
    'CA Osasuna': '奥萨苏纳', 'Elche CF': '埃尔切', 'Granada CF': '格拉纳达', 'Cádiz CF': '加的斯',
    'RCD Espanyol Barcelona': '西班牙人', 'Rayo Vallecano': '巴列卡诺', 'Real Betis Balompié': '皇家贝蒂斯',
    'Real Sociedad': '皇家社会', 'Deportivo Alavés': '阿拉维斯', 'Levante UD': '莱万特',
    'Athletic Bilbao': '毕尔巴鄂竞技', 'UD Almería': '阿尔梅里亚', 'Girona FC': '赫罗纳',
    'Real Valladolid CF': '巴拉多利德', 'UD Las Palmas': '拉斯帕尔马斯', 'CD Leganés': '莱加内斯',
    'Real Oviedo': '皇家奥维耶多', 'Deportivo A Coruña': '拉科鲁尼亚', 'Racing Santander': '桑坦德竞技',
    'Málaga CF': '马拉加',
}

YEARS = ['2024/25', '2025/26', '2026/27']

# 收集各联赛各年数据: {league: {season: {club_en: {'exp','inc','net'}}}}
data = {
    'eng.1': {},
    'ger.1': {},
    'esp.1': {},
}

# 英超
eng = {}
for r in json.load(open(os.path.join(TM, 'tm_all.json'), encoding='utf-8')):
    s = r['season']
    if s in YEARS:
        eng.setdefault(s, {})[r['club']] = {'exp': r['expenditure'], 'inc': r['income'], 'net': r['expenditure'] - r['income']}
eng['2025/26'] = parse_md(os.path.join(TM, 'einn_2025_summer.md'), '2025/26')
eng['2026/27'] = parse_md(os.path.join(TM, 'einn_2026_summer.md'), '2026/27')
data['eng.1'] = eng

# 德甲
ger = {}
for r in json.load(open(os.path.join(TM, 'bl_all.json'), encoding='utf-8')):
    s = r['season']
    if s in YEARS:
        ger.setdefault(s, {})[clean_club(r['club'])] = {'exp': r['expenditure'], 'inc': r['income'], 'net': r['expenditure'] - r['income']}
data['ger.1'] = ger

# 西甲
esp = {}
for r in json.load(open(os.path.join(TM, 'la_all.json'), encoding='utf-8')):
    s = r['season']
    if s in YEARS:
        esp.setdefault(s, {})[clean_club(r['club'])] = {'exp': r['expenditure'], 'inc': r['income'], 'net': r['expenditure'] - r['income']}
data['esp.1'] = esp

# 汇总为 teams 列表
teams = []
for lg in ['eng.1', 'ger.1', 'esp.1']:
    # 该联赛所有出现过的俱乐部并集
    clubs = set()
    for s in YEARS:
        clubs |= set(data[lg].get(s, {}).keys())
    for c in sorted(clubs):
        years = {}
        for s in YEARS:
            v = data[lg].get(s, {}).get(c)
            if v:
                years[s] = {'exp': round(v['exp'], 2), 'net': round(v['net'], 2)}
        exp_3y = sum(v['exp'] for v in years.values())
        net_3y = sum(v['net'] for v in years.values())
        y1 = years.get('2026/27', {'exp': 0.0, 'net': 0.0})
        teams.append({
            'league': lg,
            'club': c,
            'club_zh': zh_en.get(c, c),
            'exp_3y': round(exp_3y, 2),
            'net_3y': round(net_3y, 2),
            'exp_1y': round(y1['exp'], 2),
            'net_1y': round(y1['net'], 2),
            'years': years,
        })

# 统计
for lg in ['eng.1', 'ger.1', 'esp.1']:
    n = sum(1 for t in teams if t['league'] == lg)
    print(f"{lg}: {n} 队")

out_path = os.path.join(ROOT, 'data', 'transfers.json')
with open(out_path, 'w', encoding='utf-8') as fh:
    json.dump(teams, fh, ensure_ascii=False, indent=1)
print(f'共 {len(teams)} 队，已写入 {out_path}')

# 预览：每联赛净投入 TOP3
for lg, name in [('eng.1', '英超'), ('ger.1', '德甲'), ('esp.1', '西甲')]:
    top = sorted([t for t in teams if t['league'] == lg], key=lambda t: -t['net_3y'])[:3]
    print(f"\n{name} 近三年净投入 TOP3:")
    for t in top:
        print(f"  {t['club_zh']:8s} 三年毛€{t['exp_3y']:.0f}m 净€{t['net_3y']:+.0f}m  一年毛€{t['exp_1y']:.0f}m 净€{t['net_1y']:+.0f}m")
