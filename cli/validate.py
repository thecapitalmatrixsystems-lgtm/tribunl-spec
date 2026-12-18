#!/usr/bin/env python3
"""Validate tribunl-spec. Standard library only."""
import json,re,sys
from pathlib import Path
root=Path(__file__).resolve().parent.parent
errors=[]
def load(p):
 try:return json.loads(p.read_text())
 except Exception as e:errors.append(f"{p}: {e}");return None
man=load(root/'schemas/manifest.json')
meta=load(root/'spec/rubric.schema.json')
if not man or not meta: print('FAIL',errors);sys.exit(1)
for m in man['checklists']:
 p=root/m['file']; d=load(p)
 if not d:continue
 for k in meta['required']:
  if k not in d:errors.append(f"{p}: missing {k}")
 if d.get('id')!=m['id']:errors.append(f"{p}: id mismatch")
 if d.get('version')!=m['version']:errors.append(f"{p}: version mismatch")
 if d.get('contentHash')!=m['contentHash']:errors.append(f"{p}: contentHash mismatch manifest")
 if not re.fullmatch(r'0x[0-9a-f]{64}',d.get('contentHash','')):errors.append(f"{p}: bad contentHash")
 ids=[c.get('id') for c in d.get('checks',[])]
 if len(ids)!=m['checks'] or len(set(ids))!=len(ids):errors.append(f"{p}: check count or duplicate ids {ids}")
 for c in d.get('checks',[]):
  for k in ['id','description','evidence','rule']:
   if not c.get(k):errors.append(f"{p}: check missing {k}")
 for kind,verdict in [('pass','complete'),('reject','reject')]:
  ep=root/'schemas/examples'/f"{d['author']}--{d['slug']}--{kind}.json"; e=load(ep)
  if not e:continue
  if e.get('rubricId')!=d['id'] or e.get('rubricVersion')!=d['version'] or e.get('contentHash')!=d['contentHash']:errors.append(f"{ep}: identity mismatch")
  if e.get('verdict')!=verdict:errors.append(f"{ep}: verdict mismatch")
  if [c.get('id') for c in e.get('checks',[])]!=ids:errors.append(f"{ep}: check ids mismatch")
  results=[c.get('result') for c in e.get('checks',[])]
  if verdict=='complete' and any(r!='pass' for r in results):errors.append(f"{ep}: complete with fail")
  if verdict=='reject' and all(r=='pass' for r in results):errors.append(f"{ep}: reject with no fail")
 print(f"PASS {m['id']} checks={len(ids)} hash={m['contentHash']}")
bundle=load(root/'spec/verdict-bundle.json')
if bundle:print('PASS spec/verdict-bundle.json')
if errors:
 print('FAIL');[print(' ',e) for e in errors];sys.exit(1)
print(f"OK: {len(man['checklists'])} checklists, {len(man['checklists'])*2} fixtures valid")
