# -*- coding: utf-8 -*-
import json, sys
sys.stdout.reconfigure(encoding='utf-8')
rows = json.load(open('work/tm/tm_all.json', encoding='utf-8'))
from collections import defaultdict
byseason = defaultdict(list)
for r in rows:
    r['net'] = r['expenditure'] - r['income']
    byseason[r['season']].append(r)

zh = {
 'Chelsea FC':'切尔西','Leeds United':'利兹联','Manchester City':'曼城','Tottenham Hotspur':'热刺',
 'Aston Villa':'阿斯顿维拉','Everton FC':'埃弗顿','Arsenal FC':'阿森纳','Liverpool FC':'利物浦',
 'Sheffield United':'谢菲联','Manchester United':'曼联','Newcastle United':'纽卡斯尔','Fulham FC':'富勒姆',
 'West Bromwich Albion':'西布朗','Southampton FC':'南安普顿','Crystal Palace':'水晶宫','Leicester City':'莱斯特城',
 'Brighton & Hove Albion':'布莱顿','Wolverhampton Wanderers':'狼队','West Ham United':'西汉姆','Burnley FC':'伯恩利',
 'Norwich City':'诺维奇','Watford FC':'沃特福德','Brentford FC':'布伦特福德','Nottingham Forest':'诺丁汉森林',
 'AFC Bournemouth':'伯恩茅斯','Luton Town':'卢顿','Ipswich Town':'伊普斯维奇',
}

notes = {
 ('2020/21','Chelsea FC'):'哈弗茨、维尔纳等豪购',
 ('2020/21','Leeds United'):'升班马投入猛',
 ('2020/21','Manchester City'):'迪亚斯、托雷斯',
 ('2020/21','Tottenham Hotspur'):'霍伊别尔等',
 ('2020/21','Aston Villa'):'沃特金斯、卡什',
 ('2020/21','Everton FC'):'J罗等',
 ('2020/21','Arsenal FC'):'帕尔特伊等',
 ('2020/21','Liverpool FC'):'若塔',
 ('2020/21','Sheffield United'):'补强保级',
 ('2020/21','Manchester United'):'范德贝克、卡瓦尼',
 ('2020/21','Fulham FC'):'升班马补强',
 ('2020/21','West Bromwich Albion'):'升班马最省',
 ('2020/21','Wolverhampton Wanderers'):'几乎买卖平衡',
 ('2020/21','Burnley FC'):'几乎无投入',
 ('2021/22','Arsenal FC'):'本怀特、厄德高等重建',
 ('2021/22','Manchester United'):'桑乔、瓦拉内、C罗回归',
 ('2021/22','Manchester City'):'格拉利什破纪录',
 ('2021/22','Crystal Palace'):'重建换血',
 ('2021/22','West Ham United'):'祖马、弗拉希奇',
 ('2021/22','Leicester City'):'达卡、苏马雷',
 ('2021/22','Leeds United'):'拉菲尼亚、菲尔波',
 ('2021/22','Brentford FC'):'升班马投入',
 ('2021/22','Tottenham Hotspur'):'罗梅罗、希尔',
 ('2021/22','Newcastle United'):'小额补强',
 ('2021/22','Norwich City'):'升班马补强',
 ('2021/22','Burnley FC'):'-',
 ('2021/22','Liverpool FC'):'科纳特',
 ('2021/22','Watford FC'):'升班马最省',
 ('2021/22','Southampton FC'):'买卖平衡',
 ('2021/22','Wolverhampton Wanderers'):'买卖平衡',
 ('2021/22','Brighton & Hove Albion'):'卖本怀特回血',
 ('2021/22','Everton FC'):'卖人为主',
 ('2021/22','Aston Villa'):'卖格拉利什大赚',
 ('2021/22','Chelsea FC'):'卢卡库大单、卖人回血',
 ('2022/23','Chelsea FC'):'福法纳、斯特林等烧钱',
 ('2022/23','Manchester United'):'安东尼、卡塞米罗、利马',
 ('2022/23','West Ham United'):'斯卡马卡、帕奎塔',
 ('2022/23','Nottingham Forest'):'升班马疯狂引援',
 ('2022/23','Newcastle United'):'伊萨克、博特曼',
 ('2022/23','Tottenham Hotspur'):'理查利森等',
 ('2022/23','Arsenal FC'):'热苏斯、津琴科',
 ('2022/23','Southampton FC'):'补强',
 ('2022/23','Wolverhampton Wanderers'):'格德斯等',
 ('2022/23','Brentford FC'):'-',
 ('2022/23','Fulham FC'):'升班马补强',
 ('2022/23','Crystal Palace'):'-',
 ('2022/23','Aston Villa'):'埃梅里首秀引援',
 ('2022/23','AFC Bournemouth'):'升班马最省',
 ('2022/23','Everton FC'):'奥纳纳等',
 ('2022/23','Liverpool FC'):'努涅斯等',
 ('2022/23','Leeds United'):'买卖平衡',
 ('2022/23','Manchester City'):'哈兰德、卖人回血',
 ('2022/23','Leicester City'):'卖福法纳等回血',
 ('2022/23','Brighton & Hove Albion'):'卖库库、比苏马大赚',
 ('2023/24','Chelsea FC'):'凯塞多1.16亿、拉维亚等',
 ('2023/24','Arsenal FC'):'赖斯、哈弗茨',
 ('2023/24','Manchester United'):'霍伊伦、芒特、奥纳纳',
 ('2023/24','Tottenham Hotspur'):'麦迪逊、范德文',
 ('2023/24','AFC Bournemouth'):'新帅豪购',
 ('2023/24','Newcastle United'):'托纳利等',
 ('2023/24','Liverpool FC'):'索博斯洛伊、麦卡',
 ('2023/24','Manchester City'):'格瓦迪奥尔、多库',
 ('2023/24','Burnley FC'):'升班马投入猛',
 ('2023/24','Aston Villa'):'迪亚比等',
 ('2023/24','Nottingham Forest'):'持续买人',
 ('2023/24','Brentford FC'):'-',
 ('2023/24','Crystal Palace'):'-',
 ('2023/24','Sheffield United'):'升班马',
 ('2023/24','Luton Town'):'升班马最省',
 ('2023/24','Fulham FC'):'-',
 ('2023/24','West Ham United'):'卖赖斯大赚',
 ('2023/24','Everton FC'):'卖人回血',
 ('2023/24','Wolverhampton Wanderers'):'卖人回血',
 ('2023/24','Brighton & Hove Albion'):'卖凯塞多、麦卡大赚',
 ('2024/25','Brighton & Hove Albion'):'净支出最高',
 ('2024/25','Ipswich Town'):'升班马投入猛',
 ('2024/25','Tottenham Hotspur'):'索兰克等',
 ('2024/25','West Ham United'):'新帅引援',
 ('2024/25','Manchester United'):'约罗、乌加特等',
 ('2024/25','Southampton FC'):'升班马',
 ('2024/25','AFC Bournemouth'):'-',
 ('2024/25','Leicester City'):'升班马',
 ('2024/25','Chelsea FC'):'内托、菲利克斯等',
 ('2024/25','Aston Villa'):'-',
 ('2024/25','Arsenal FC'):'卡拉菲奥里等',
 ('2024/25','Brentford FC'):'-',
 ('2024/25','Fulham FC'):'-',
 ('2024/25','Nottingham Forest'):'-',
 ('2024/25','Liverpool FC'):'几乎无买人',
 ('2024/25','Newcastle United'):'卖人为主',
 ('2024/25','Crystal Palace'):'卖奥利塞回血',
 ('2024/25','Everton FC'):'卖人回血',
 ('2024/25','Wolverhampton Wanderers'):'卖人回血',
 ('2024/25','Manchester City'):'几乎无买人、卖人回血',
}

out = []
for s in ['2020/21','2021/22','2022/23','2023/24','2024/25']:
    lst = sorted(byseason[s], key=lambda x: -x['net'])
    out.append(f"===== {s} 夏窗 =====")
    for i, r in enumerate(lst, 1):
        club = zh.get(r['club'], r['club'])
        exp = f"€{round(r['expenditure'])}m"; inc = f"€{round(r['income'])}m"
        net = round(r['net']); netstr = f"+€{net}m" if net >= 0 else f"-€{-net}m"
        note = notes.get((s, r['club']), '')
        out.append(f"{i}{club}{exp}{inc}{netstr}{note}")

text = "\n".join(out)
open('work/tm/final_tables.txt','w',encoding='utf-8').write(text)
print(text)
