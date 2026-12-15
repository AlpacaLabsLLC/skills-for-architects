#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/.."
python3 - <<'PY'
import json
from pathlib import Path
load=lambda p:json.loads(Path(p).read_text())
components={c['id']:c for c in load('corpus/components.json')['components']}
sources={s['id']:s for s in load('corpus/sources/catalog.json')['sources']}
historical=sources['source:national-park-service']
assert historical['existing_skills']==['site-history']
assert historical['url']=='https://nps.gov' and historical['locators']==[]
design=sources['source:nps-dsc-design-standards']
assert design['authority']==historical['authority']
assert design['jurisdiction']=='jurisdiction:us'
assert design['document_kind']=='guidance' and design['access']=='public'
assert design['url']=='https://www.nps.gov/dscw/dstandards.htm'
assert design['edition'] is None and design['effective_date'] is None
assert design['checked_at'] is not None
assert design['adapter'] is None and design['identity'] is None
assert design['existing_skills']==['rhino-model']
model=components['skill:rhino-model']
assert 'knowledge:sources' in model['dependencies']
conditional={r['path']:r['when'] for r in model['capability']['conditionalReferences']}
for path in ['corpus/sources/catalog.json','docs/source-integration-contracts.md']:
    assert 'site or parking model' in conditional[path]
projected=next(c for c in load('corpus/capabilities.json')['capabilities'] if c['id']=='skill:rhino-model')
assert projected['conditionalReferences']==model['capability']['conditionalReferences']
contract=load('skills/rhino-model/host-contract.json')
assert any(m['mode']=='research' and 'catalog-only' in m['when'] for m in contract['modes'])
body=Path('skills/rhino-model/SKILL.md').read_text()
route=body.split('**Site and parking design references.**',1)[1].split('**Where values come from**',1)[0]
for required in ['../../corpus/sources/catalog.json','source:nps-dsc-design-standards',
                 'before choosing recommendations or defaults','retrieve the relevant original',
                 'not mandatory project-jurisdiction requirements','swept paths','unresolved',
                 'do not establish validated parking-design capability']:
    assert required in route,required
assert {'parking','design-guidance','site-design','accessibility'} <= set(design['topics'])
assert {l['url'] for l in design['locators']} >= {
    'https://www.nps.gov/dscw/index.htm',
    'https://www.nps.gov/dscw/ds-civil-environmental.htm',
    'https://www.nps.gov/dscw/ds-landscape-architecture.htm',
    'https://www.nps.gov/dscw/ds-accessibility-universal-design.htm',
}
clusters={p.stem:load(p) for p in Path('clusters').glob('*.json')}
for source in load('corpus/sources/catalog.json')['sources']:
    for skill in source['existing_skills']:
        assert 'knowledge:sources' in components['skill:'+skill]['dependencies'],skill
assert components['knowledge:sources']['path']=='corpus/sources/catalog.json'
assert components['tool:source-health']['path']=='tools/integrations/source-health.mjs'
health=next(i for i in load('tools/integrations/catalog.json')['integrations'] if i['id']=='integration:public-source-health')
assert health['runtime']=='node>=18' and health['hosted_binding']=='not-implemented'
assert components['tool:source-health']['execution']=='local-node'
for key in ['site-zoning','programming']:
    c=clusters[key]
    assert 'knowledge:sources' in c['members']
    assert c['coverage']['sources_indexed'] and c['coverage']['jurisdictions']==['jurisdiction:us-ny-nyc']
assert clusters['due-diligence']['coverage']['sources_indexed']
assert 'knowledge:sources' in clusters['due-diligence']['members']
assert 'tool:source-health' in clusters['site-zoning']['members']
assert 'knowledge:sources' in clusters['specifications']['members']
assert len({c['coverage']['limitations'] for c in clusters.values()})==len(clusters)
assert all(not c['coverage']['workflow_validated'] for c in clusters.values())
print('source component dependencies, limited coverage and execution distinctions verified')
PY
