"""Read-only audit against the two captured public responses. Print results."""
import csv, gzip, hashlib, math, re
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path
import xml.etree.ElementTree as ET

here = Path(__file__).resolve().parent
data = here.parents[1] / 'data'
raw = data/'raw/OpenAQ'
live = ET.parse(here/'remote.xml')
assert live.findtext('{*}IsTruncated') == 'false'
files = {Path(o.findtext('{*}Key')).name:o.findtext('{*}ETag').strip('"')
         for o in live.findall('{*}Contents')}
assert set(files) == {p.name for p in raw.glob('*.csv.gz')}
for r in csv.DictReader((data/'metadata/sources.csv').open()):
    if r['file'].startswith('OpenAQ/'):
        assert hashlib.sha256((data/'raw'/r['file']).read_bytes()).hexdigest()==r['sha256']
series = defaultdict(dict)
meta, site, dup, bad = set(), set(), Counter(), Counter()
for name, tag in sorted(files.items()):
    path = raw/name
    assert hashlib.md5(path.read_bytes()).hexdigest()==tag
    with gzip.open(path,'rt',encoding='utf8') as stream:
        for row in csv.DictReader(stream):
            k = row['parameter']
            site.add(tuple(row[x] for x in ('location_id','location','lat','lon')))
            meta.add((k,row['sensors_id'],row['units']))
            t = datetime.fromisoformat(row['datetime'])
            assert t.utcoffset()==timedelta(minutes=345)
            assert t.minute==45 and t.second==t.microsecond==0
            if t in series[k]:
                dup[k]+=1
            v=float(row['value'])
            if not math.isfinite(v) or v==-999 or (k.startswith('pm') and v<0):
                bad[k]+=1
            series[k][t]=v
print(len(files),site,sorted(meta),dup,bad)
for k,v in series.items():
    print(k,len(v),min(v),max(v),min(v.values()),max(v.values()))
fine, coarse = series['pm25'],series['pm10']
assert coarse.keys() <= fine.keys()
print('reversals',[str(t) for t in coarse if coarse[t]<fine[t]])
print('all reporting hours',len(set().union(*series.values())))
for channel in (fine,coarse):
    times=sorted(channel)
    print('largest gap',max((int((b-a).total_seconds()/3600)-1,a.isoformat(),b.isoformat()) for a,b in zip(times,times[1:])))
monthly=defaultdict(Counter)
with (data/'processed/hourly_station_weather.csv').open() as f:
    for i,r in enumerate(csv.DictReader(f)):
        t=datetime.fromisoformat(r['local_time'])
        assert t==min_time+timedelta(hours=i) if i else t==min(fine)
        if not i: min_time=t
        assert t==datetime.fromisoformat(r['utc'])
        m=monthly[t.strftime('%Y-%m')]
        m['hours']+=1
        for k in ('pm25','pm10'):
            v=series[k].get(t)
            assert (r[k]=='' if v is None else math.isclose(float(r[k]),v,abs_tol=1e-10))
            m[k]+=int(v is not None)
assert t==max(fine)
print('month,expected,pm25,pm10')
for month,m in monthly.items():
    print(month,m['hours'],m['pm25'],m['pm10'],sep=',')
