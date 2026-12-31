# -*- coding: utf-8 -*-
"""تقرير زوار المواقع + يوتيوب (شمس النيل). يطبع JSON + رسالة تليجرام جاهزة.
الاستخدام:  python3 /workspace/stats/report.py
"""
import json, re, urllib.request, datetime, sys
import os

COUNTER = 'https://script.google.com/macros/s/AKfycbzYRWcadjc--uyRs_y-MLgyt76FjiP2ybAujIY7PrevdhfnGZuoVhfV4-_f5jGc415X/exec'
KEY = os.environ.get("COUNTER_KEY")
CHANNELS = [('@shamsalnile-solar', 'UCRXhCuHOcg3_CbfU8_ct-7g')]
UA = 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 Chrome/120 Safari/537.36'

def get(url, timeout=45):
    r = urllib.request.Request(url)
    r.add_header('User-Agent', UA)
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return resp.read().decode('utf-8', 'replace')

def counter(mode):
    if not KEY:
        raise RuntimeError("COUNTER_KEY environment variable is required")
    return get(COUNTER + '?mode=' + mode + '&key=' + KEY, 90)

def yt(handle, cid):
    out = {'handle': handle, 'subs': None, 'total_videos': None, 'videos': []}
    xml = get('https://www.youtube.com/feeds/videos.xml?channel_id=' + cid)
    for e in re.findall(r'<entry>.*?</entry>', xml, re.S):
        t = re.search(r'<title>(.*?)</title>', e, re.S)
        v = re.search(r'<yt:videoId>(.*?)</yt:videoId>', e)
        p = re.search(r'<published>(.*?)</published>', e)
        s = re.search(r'<media:statistics views="(\d+)"', e)
        l = re.search(r'<media:starRating[^>]*count="(\d+)"', e)
        out['videos'].append({'id': v.group(1) if v else '', 'title': (t.group(1) if t else '')[:70],
                              'views': int(s.group(1)) if s else None,
                              'likes': int(l.group(1)) if l else None,
                              'published': p.group(1)[:10] if p else ''})
    try:
        html = get('https://www.youtube.com/' + handle)
        m = re.search(r'"accessibilityLabel":"([\d,]+) subscribers?, ([\d,]+) videos?"', html)
        if m:
            out['subs'] = int(m.group(1).replace(',', ''))
            out['total_videos'] = int(m.group(2).replace(',', ''))
    except Exception:
        pass
    return out

def main():
    if not KEY:
        raise SystemExit("COUNTER_KEY environment variable is required")
    now = datetime.datetime.utcnow() + datetime.timedelta(hours=2)
    today = now.strftime('%Y-%m-%d')
    week_ago = (now - datetime.timedelta(days=7)).strftime('%Y-%m-%d')
    try:
        counter('rebuild')
        data = json.loads(counter('report'))
    except Exception as ex:
        data = {}
        print('COUNTER ERROR:', ex, file=sys.stderr)
    sites = []
    for site, days in data.items():
        week = {d: v for d, v in days.items() if d >= week_ago}
        sites.append({'site': site, 'today': days.get(today, {}),
                      'week_views': sum(v.get('views', 0) for v in week.values()),
                      'week_uniques': sum(v.get('uniques', 0) for v in week.values())})
    sites.sort(key=lambda s: -s['week_views'])
    out = {'date': today, 'sites': sites, 'youtube': [yt(h, c) for h, c in CHANNELS]}

    lines = ['تقرير زوار المواقع — ' + today]
    if not sites:
        lines.append('لسه مفيش زيارات مسجّلة النهاردة.')
    for s in sites:
        t = s['today'] or {}
        lines.append('• %s: %s زائر النهاردة، منهم %s رجعوا تاني (٧ أيام: %s زيارة / %s زائر)' % (
            s['site'], t.get('uniques', 0), t.get('returning', 0), s['week_views'], s['week_uniques']))
    for ch in out['youtube']:
        lines.append('يوتيوب %s: %s مشترك، %s فيديو' % (ch['handle'], ch['subs'], ch['total_videos']))
        for v in ch['videos'][:5]:
            lines.append('  - %s: %s مشاهدة، %s لايك' % (v['title'], v['views'], v['likes']))
    out['message'] = '\n'.join(lines)
    print(json.dumps(out, ensure_ascii=False, indent=1))

if __name__ == '__main__':
    main()
