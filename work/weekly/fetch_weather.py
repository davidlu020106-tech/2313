# -*- coding: utf-8 -*-
"""抓取比赛日天气 -> data/weather.json

用 Open-Meteo 免费 API(无 key)，按场地城市查比赛日预报(降雨/温度/风速)。
坐标用手动映射(ESPN venue city 有个别错误，已修正)。
"""
import json, os, sys, urllib.parse, subprocess
sys.stdout.reconfigure(encoding='utf-8')

ROOT = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(ROOT, 'data')
PROXY = os.environ.get('PROXY', '').strip()

# 城市 -> (lat, lon)
CITY_COORDS = {
    'London': (51.51, -0.13), 'Hull': (53.74, -0.33), 'Liverpool': (53.41, -2.99),
    'Ipswich': (52.06, 1.16), 'Nottingham': (52.95, -1.13), 'Brentford': (51.49, -0.30),
    'Falmer': (50.86, -0.08), 'Manchester': (53.48, -2.24), 'Newcastle-upon-Tyne': (54.98, -1.62),
    'Sevilla': (37.39, -5.98), 'Bilbao': (43.26, -2.92), 'Manises': (39.47, -0.36),
    'Barcelona': (41.38, 2.16), 'Madrid': (40.42, -3.70), 'Getafe': (40.31, -3.73),
    'Elche': (38.26, -0.70), 'Pamplona': (42.81, -1.64), 'Malaga': (36.72, -4.42),
    'München': (48.14, 11.58), 'Berlin': (52.52, 13.40), 'Cologne': (50.94, 6.96),
    'Mainz': (50.00, 8.27), 'Leipzig': (51.34, 12.37), 'Spiesen-Elversberg': (49.32, 7.13),
    'Aue': (51.49, 7.45),  # ESPN 误标，实为多特蒙德 Signal Iduna Park
    'Freiburg im Breisgau': (47.99, 7.85), 'Augsburg': (48.37, 10.89),
}

def get(url, tries=3):
    args = ['curl', '-s', '-m', '30']
    if PROXY:
        args += ['-x', PROXY]
    args.append(url)
    for i in range(tries):
        r = subprocess.run(args, capture_output=True)
        try:
            return json.loads(r.stdout.decode('utf-8'))
        except json.JSONDecodeError:
            if i == tries - 1:
                raise
    return {}

matches = json.load(open(os.path.join(DATA, 'matches.json'), encoding='utf-8'))

# 按城市拉一次 14 天预报，缓存 (city -> {date: {precip, temp, wind}})
cache = {}
def weather_for(city, date):
    if city not in cache:
        lat, lon = CITY_COORDS.get(city, (51.5, -0.1))
        q = urllib.parse.urlencode({
            'latitude': lat, 'longitude': lon,
            'daily': 'precipitation_sum,temperature_2m_max,wind_speed_10m_max',
            'forecast_days': 14, 'timezone': 'auto',
        })
        d = get(f'https://api.open-meteo.com/v1/forecast?{q}')
        daily = d.get('daily', {})
        cache[city] = {}
        for i, t in enumerate(daily.get('time', [])):
            cache[city][t] = {
                'precip': daily.get('precipitation_sum', [None]*len(daily.get('time',[])))[i],
                'temp_max': daily.get('temperature_2m_max', [None]*len(daily.get('time',[])))[i],
                'wind_max': daily.get('wind_speed_10m_max', [None]*len(daily.get('time',[])))[i],
            }
    return cache[city].get(date)

out = {}
for m in matches:
    city = (m.get('venue') or {}).get('city', '')
    date = m['date'][:10]
    w = weather_for(city, date) if city else None
    out[m['id']] = {
        'league': m['league'], 'date': date, 'match': m['name'], 'city': city,
        'weather': w,
    }
    if w:
        print(f"  {date} {city:20s} {m['name'][:40]:40s} 降雨{w['precip']}mm 温{w['temp_max']}°C 风{w['wind_max']}km/h")

with open(os.path.join(DATA, 'weather.json'), 'w', encoding='utf-8') as fh:
    json.dump(out, fh, ensure_ascii=False, indent=1)

n_ok = sum(1 for v in out.values() if v['weather'])
print(f'weather.json: {len(out)} 场, 拿到天气 {n_ok} 场')
