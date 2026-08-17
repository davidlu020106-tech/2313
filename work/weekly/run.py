# -*- coding: utf-8 -*-
"""一键复现: 采集 -> 特征 -> 打分 -> 报告

用法: python run.py
  抓取 ESPN/Open-Meteo 需联网。如需走代理, 设环境变量 PROXY, 例如:
    PROXY=http://127.0.0.1:7892 python run.py
  不设 PROXY 则直连。
"""
import subprocess, os, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
RAW = os.path.join(ROOT, 'raw')
PROXY = os.environ.get('PROXY', '').strip()
os.makedirs(RAW, exist_ok=True)

def sh(cmd, tries=2):
    print('>>>', cmd)
    for i in range(tries):
        r = subprocess.run(cmd, shell=True, cwd=ROOT)
        if r.returncode == 0:
            return
        print(f'   (第{i+1}次失败)')
    print(f'[失败] {cmd}'); sys.exit(1)

def curl(url, out):
    proxy_arg = f'-x {PROXY} ' if PROXY else ''
    sh(f'curl -s -m 30 {proxy_arg}-o "{out}" "{url}"')

print('=== 1/6 抓取三联赛本周赛程+赔率 ===')
curl('https://site.api.espn.com/apis/site/v2/sports/soccer/eng.1/scoreboard?dates=20260821-20260824', os.path.join(RAW, 'eng_scoreboard.json'))
curl('https://site.api.espn.com/apis/site/v2/sports/soccer/esp.1/scoreboard?dates=20260821-20260824', os.path.join(RAW, 'esp_scoreboard.json'))
curl('https://site.api.espn.com/apis/site/v2/sports/soccer/ger.1/scoreboard?dates=20260828-20260831', os.path.join(RAW, 'ger_scoreboard.json'))

print('=== 2/6 抓取三联赛上赛季末比赛(近五场) ===')
for lg in ['eng.1', 'esp.1', 'ger.1']:
    curl(f'https://site.api.espn.com/apis/site/v2/sports/soccer/{lg}/scoreboard?dates=20260401-20260531', os.path.join(RAW, f'hist_{lg}.json'))

print('=== 3/6 解析赛程+赔率 ===')
sh(f'python "{os.path.join(ROOT, "parse_matches.py")}"')
print('=== 4/6 整合转会数据 ===')
sh(f'python "{os.path.join(ROOT, "build_transfers.py")}"')
print('=== 5/6 近期战绩 + 天气 + 特征 + 评分 ===')
sh(f'python "{os.path.join(ROOT, "fetch_form.py")}"')
sh(f'python "{os.path.join(ROOT, "fetch_weather.py")}"')
sh(f'python "{os.path.join(ROOT, "build_features.py")}"')
sh(f'python "{os.path.join(ROOT, "score.py")}"')
print('=== 6/6 生成报告 + 更新 README ===')
sh(f'python "{os.path.join(ROOT, "report.py")}"')
sh(f'python "{os.path.join(ROOT, "update_readme.py")}"')

print('\n✅ 全流程完成 ->', os.path.join(ROOT, 'report.md'))
