#!/usr/bin/env python3
"""Builds data/learning-apps.json from the store-links map (command-center registry/store-links-map.json).
Only apps whose Apple listing is live (apple_url present) are included; Play link only where play == 'published'.
Run: python3 tools/learning-apps-from-map.py [path-to-store-links-map.json]; then: node tools/build-learning-list.mjs"""
import json, glob, os, re, sys
MAP = sys.argv[1] if len(sys.argv) > 1 else '/Users/bhimupadhyaya/coding_common/pvt/command-center/registry/store-links-map.json'
root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
apps = json.load(open(MAP))['apps']
files = [os.path.basename(p) for p in glob.glob(os.path.join(root, 'app-support-*.html'))]
files += [os.path.basename(p) for p in glob.glob(os.path.join(root, 'app-support-*.htm'))]
slugs = {re.sub(r'\.html?$', '', f[len('app-support-'):]): f for f in files}
# family-8 apps that are learning, exam-prep, course or professional training apps (curated by brand)
EXTRA = {
 'Steerwell':'Professional & licensing','Diffwren':'Professional & licensing','Riskledge':'Professional & licensing','Clearpilot':'Professional & licensing',
 'Cogwick':'K-12','Policyridge':'University courses','Applywick':'Exam prep','Netwren':'Exam prep','Draftmere':'Exam prep','Colvane':'Exam prep','Summit':'Exam prep',
 'Pixelwright':'University courses','Rackmere':'Professional & licensing','Datawren':'University courses','Enamelume':'Medical','Dosewick':'Medical',
 'Ebbmark':'Exam prep','Heurix':'University courses','Tokenloom':'University courses','Datamo':'K-12','Lossmere':'University courses','Tokora':'University courses',
 'Gradvale':'University courses','Axonlume':'Medical','Bindwell':'Medical','Handoffly':'Professional & licensing','Pyrolo':'University courses','Arrayo':'University courses',
 'Rewardwell':'University courses','Lexiesta':'Exam prep','Loopmoor':'University courses','Gearwick':'K-12','Flagstep':'Exam prep','Timesprint':'K-12',
 'Lexiridge':'Exam prep','Vignetta':'Medical','Actvane':'Exam prep','Satwick':'Exam prep','Mbavane':'Exam prep','Syllogra':'Exam prep','Ivormere':'Professional & licensing','Ketnex':'Professional & licensing',
 'Qubane':'University courses','Kinevo':'University courses','Exvia':'University courses','Ridero':'K-12',
}
MED = re.compile(r'anatom|medic|nurs|pharm|dent|neuro', re.I)
def brand(n): return n.split(':')[-1].strip() if ':' in n else n
def head(n): return n.split(':')[0].strip() if ':' in n else n
def category(r):
    f, n, b = r['family'][0], head(r['name']), brand(r['name'])
    repo = r['repo'].split('/')[-1]
    if f == '4': return 'K-12'
    if f == '5': return 'Professional & licensing'
    if f == '7': return 'University courses'
    if f == '6':
        if re.search(r'\bIB\b', n): return 'IB & AP'
        if re.search(r'\bAP\b', n): return 'IB & AP'
        return 'GCSE & A Level'
    if f == '8':
        if repo.startswith('app-course-eng'): return 'Engineering'
        if repo.startswith('app-course-'): return 'University courses'
        if repo.startswith('app-exam-'): return 'Medical' if b == 'Vignetta' else 'Exam prep'
        if repo.startswith('app-alevel-'): return 'GCSE & A Level'
        return EXTRA.get(b)
    return None
def support(r):
    b = re.sub(r'[^a-z0-9]', '', brand(r['name']).lower())
    m = [s for s in slugs if s == b or s.endswith('-' + b)]
    if not m: m = [s for s in slugs if b and b in s.split('-')]
    if m: return slugs[sorted(m, key=len)[0]]
    if os.path.exists(os.path.join(root, b, 'support.html')): return b + '/support.html'
    if os.path.exists(os.path.join(root, 'support-' + b + '.html')): return 'support-' + b + '.html'
    repo = r['repo'].split('/')[-1].replace(' (config)', '')
    cands = [repo[4:] if repo.startswith('app-') else repo]
    for pre in ('exam-', 'course-eng-', 'course-math-', 'course-phys-', 'course-weld-', 'course-'):
        if cands[0].startswith(pre): cands.append(cands[0][len(pre):])
    for c in cands:
        if c in slugs: return slugs[c]
    return ''
out, seen = [], set()
for r in apps:
    if not r.get('apple_url'): continue
    c = category(r)
    if not c or r['name'] in seen: continue
    if r['family'][0] == '8' and r['repo'].startswith('(unmapped)'): continue
    seen.add(r['name'])
    out.append({'name': head(r['name']), 'brand': brand(r['name']) if ':' in r['name'] else '', 'category': c,
                'appStore': r['apple_url'], 'googlePlay': r['play_url'] if r.get('play') == 'published' and r.get('play_url') else '',
                'support': support(r)})
order = ['K-12','GCSE & A Level','IB & AP','Exam prep','University courses','Engineering','Medical','Professional & licensing']
out.sort(key=lambda a: (order.index(a['category']), a['name'], a['brand']))
json.dump(out, open(os.path.join(root, 'data', 'learning-apps.json'), 'w'), indent=1, ensure_ascii=False); open(os.path.join(root,'data','learning-apps.json'),'a').write('\n')
from collections import Counter
print(len(out), Counter(a['category'] for a in out), 'play', sum(1 for a in out if a['googlePlay']), 'nosupport', [a['name'] for a in out if not a['support']])
