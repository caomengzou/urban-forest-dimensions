# Read the Web of Science export files and merge keyword synonyms
import re
import json
import sys
import collections

def parse(paths):
    recs = []
    for p in paths:
        cur, tag = ({}, None)
        with open(p, encoding='utf-8-sig') as f:
            for line in f:
                line = line.rstrip('\n')
                if line.startswith('ER'):
                    recs.append(cur)
                    cur, tag = ({}, None)
                    continue
                if line[:2].strip():
                    tag = line[:2]
                    val = line[3:]
                    cur[tag] = cur.get(tag, '') + (' ' if tag in cur else '') + val
                elif line.startswith('   '):
                    cur[tag] += ' ' + line.strip()
    return recs
SYN = {
    'urban heat island': ['urban heat island', 'urban heat islands', 'uhi', 'urban heat island effect', 'heat island', 'urban heat-island', 'heat-island', 'urban heat island (uhi)', 'surface urban heat island'],
    'green infrastructure': ['green infrastructure', 'green infrastructures', 'gi', 'green infrastructure (gi)'],
    'urban green infrastructure': ['urban green infrastructure', 'ugi'],
    'blue-green infrastructure': ['blue-green infrastructure', 'blue green infrastructure', 'blue-green infrastructures', 'bgi', 'blue–green infrastructure', 'green-blue infrastructure', 'urban blue-green infrastructure'],
    'nature-based solutions': ['nature-based solutions', 'nature based solutions', 'nature-based solution', 'nbs', 'nature based solution', 'nature-based solutions (nbs)', 'nature–based solutions'],
    'ecosystem services': ['ecosystem services', 'ecosystem service', 'ecosystem-services', 'es', 'urban ecosystem services'],
    'urban green space': ['urban green space', 'urban green spaces', 'green space', 'green spaces', 'urban greenspace', 'greenspace', 'ugs', 'urban green-space', 'green-space', 'urban greenspaces'],
    'urban forest': ['urban forest', 'urban forests', 'urban forestry'],
    'climate change': ['climate change', 'climate-change'],
    'climate change adaptation': ['climate change adaptation', 'climate adaptation', 'adaptation', 'climate-change adaptation'],
    'urban resilience': ['urban resilience', 'city resilience', 'resilient city', 'resilient cities'],
    'climate resilience': ['climate resilience'],
    'land surface temperature': ['land surface temperature', 'lst', 'land-surface temperature', 'surface temperature'],
    'cooling effect': ['cooling effect', 'cooling', 'cooling effects', 'park cooling island', 'cooling island'],
    'thermal comfort': ['thermal comfort', 'outdoor thermal comfort'],
    'stormwater management': ['stormwater management', 'stormwater', 'storm water management', 'storm water', 'urban stormwater management'],
    'flood': ['flood', 'flooding', 'floods', 'urban flooding', 'urban flood', 'flood risk', 'flood resilience'],
    'green roof': ['green roof', 'green roofs'],
    'health': ['health', 'human health', 'public health', 'mental health'],
    'well-being': ['well-being', 'wellbeing', 'human well-being', 'human wellbeing'],
    'environmental justice': ['environmental justice', 'green justice', 'spatial justice'],
    'equity': ['equity', 'social equity', 'environmental equity', 'inequality', 'inequity'],
    'accessibility': ['accessibility', 'access'],
    'governance': ['governance', 'urban governance'],
    'urban planning': ['urban planning', 'planning'],
    'policy': ['policy', 'policies'],
    'sustainable development goals': ['sustainable development goals', 'sdgs', 'sdg', 'sdg 11'],
    'biodiversity': ['biodiversity'],
    'carbon sequestration': ['carbon sequestration', 'carbon storage', 'carbon sink', 'carbon stock'],
    'air pollution': ['air pollution', 'air quality', 'pm2.5', 'particulate matter'],
    'remote sensing': ['remote sensing'],
    'sustainability': ['sustainability', 'urban sustainability'],
    'resilience': ['resilience'],
    'vulnerability': ['vulnerability', 'social vulnerability'],
    'participation': ['participation', 'public participation', 'community participation', 'stakeholder participation'],
    'mainstreaming': ['mainstreaming'],
}
MAP = {}
for k, vs in SYN.items():
    for v in vs:
        MAP[v] = k
EXTRA = {
 'nature -based solutions':'nature-based solutions','nature-based solutions (nbss)':'nature-based solutions','nature-based solutions (nbs)':'nature-based solutions',
 'land surface temperature (lst)':'land surface temperature','air-pollution':'air pollution','air-quality':'air pollution',
 'mental-health':'health','urban health':'health','geographic information systems (gis)':'gis','urban floods':'flood','pluvial flooding':'flood',
 'urban park':'urban parks','parks':'urban parks','forest':'forests','tree':'trees','urban trees':'trees','justice':'environmental justice',
 'risk-management':'risk management','perception':'perceptions','temperatures':'temperature','air-temperature':'temperature','model':'models',
 'impacts':'impact','city':'cities','spaces':'space','area':'areas','pattern':'patterns','ecosystems':'ecosystem','system':'systems','strategy':'strategies','community':'communities',
}
MAP.update(EXTRA)

def norm(k):
    k = k.strip().lower()
    k = re.sub('\\s+', ' ', k).strip(' .;')
    return MAP.get(k, k)

def kws(rec):
    out = set()
    for t in ('DE', 'ID'):
        for k in re.split(';', rec.get(t, '')):
            k = norm(k)
            if k:
                out.add(k)
    return out
recs = parse(sys.argv[1:-1])
out = sys.argv[-1]
data = []
for r in recs:
    data.append({'UT': r['UT'], 'PY': r['PY'], 'TI': r['TI'], 'DE': r.get('DE', ''), 'ID': r.get('ID', ''), 'kw': sorted(kws(r))})
json.dump(data, open(out, 'w'), ensure_ascii=False)
print(len(data), 'records; years:', collections.Counter((d['PY'] for d in data)).most_common())
c = collections.Counter((k for d in data for k in d['kw']))
print('unique kw', len(c), '>=5:', sum((1 for v in c.values() if v >= 5)), '>=10:', sum((1 for v in c.values() if v >= 10)))
