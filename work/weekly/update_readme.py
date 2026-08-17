# -*- coding: utf-8 -*-
"""把 report.md 内容合并进仓库根 README.md 的报告区块

README 中用 <!-- REPORT_START --> 和 <!-- REPORT_END --> 标记报告位置,
本脚本把 work/weekly/report.md 的内容塞进这两个标记之间, 使报告直接显示在仓库首页。
"""
import re, os, sys
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))   # work/weekly
REPO = os.path.dirname(os.path.dirname(ROOT))        # 仓库根

report_path = os.path.join(ROOT, 'report.md')
readme_path = os.path.join(REPO, 'README.md')

report = open(report_path, encoding='utf-8').read()
readme = open(readme_path, encoding='utf-8').read()

# 去掉 report 里重复的一级标题(README 已有自己的标题)
report = re.sub(r'^# .*\n', '', report, count=1)

new = re.sub(
    r'<!-- REPORT_START -->.*?<!-- REPORT_END -->',
    '<!-- REPORT_START -->\n\n' + report.strip() + '\n\n<!-- REPORT_END -->',
    readme, flags=re.DOTALL,
)

if new == readme:
    print('[警告] 未找到 REPORT_START/REPORT_END 标记, README 未更新')
else:
    open(readme_path, 'w', encoding='utf-8').write(new)
    print(f'README.md 已更新 (报告 {len(report)} 字符)')
