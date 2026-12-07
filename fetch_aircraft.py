#!/usr/bin/env python3
"""Refresh from OpenSky without creating fabricated positions. Requires no pip packages."""
import json, datetime, pathlib, urllib.request, urllib.error, re, time
OUT=pathlib.Path(__file__).parent/'data'/'aircraft.json'
URL='https://opensky-network.org/api/states/all'
FLEET=pathlib.Path(__file__).parent/'fleet.json'
CACHE=pathlib.Path(__file__).parent/'data'/'hex_cache.json'
# HexDB is a public, unauthenticated lookup. Cache positive and negative results.
try:
    known={r['registration'].upper():r for r in json.loads(FLEET.read_text(encoding='utf8'))['aircraft']}
except (OSError, ValueError, KeyError):
    known={}
try:
    cache=json.loads(CACHE.read_text(encoding='utf8'))
except (OSError, ValueError):
    cache={}
now=time.time()
def lookup(hexcode):
    hexcode=hexcode.strip().upper()
    if not re.fullmatch(r'[0-9A-F]{6}',hexcode):
        return None
    entry=cache.get(hexcode)
    if isinstance(entry,dict) and now-entry.get('checked',0)<7*86400:
        return entry.get('registration')
    req=urllib.request.Request('https://hexdb.io/api/v2/aircraft/'+hexcode,headers={'User-Agent':'QFT-GitHubPages/1.0','Accept':'application/json'})
    try:
        with urllib.request.urlopen(req,timeout=7) as response:
            data=json.load(response)
        reg=str(data.get('registration') or '').strip().upper()
        reg=reg if re.fullmatch(r'VH-[A-Z0-9]{3,5}',reg) else None
    except urllib.error.HTTPError as e:
        if e.code!=404:
            return entry.get('registration') if isinstance(entry,dict) else None
        reg=None
    except (OSError, ValueError, TypeError):
        return entry.get('registration') if isinstance(entry,dict) else None
    cache[hexcode]={'registration':reg,'checked':now}
    return reg

req=urllib.request.Request(URL,headers={'User-Agent':'QFT-GitHubPages/0.4','Accept':'application/json'})
try:
    with urllib.request.urlopen(req,timeout=35) as response:
        raw=json.load(response)
    if not isinstance(raw.get('states'),list):
        raise ValueError('OpenSky returned no state list')
    planes=[]
    lookups=0
    matched=0
    candidates=0
    for a in raw['states']:
        if not isinstance(a,list) or len(a)<11 or a[5] is None or a[6] is None:
            continue
        call=str(a[1] or '').strip().upper()
        if not call.startswith('QFA'):
            continue
        candidates+=1
        hexcode=str(a[0] or '').strip().upper()
        if not isinstance(cache.get(hexcode),dict) or now-cache[hexcode].get('checked',0)>=7*86400:
            if lookups>=30:
                reg=None
                meta={}
                # Retain the flight even when lookup budget is exhausted.
                planes.append({'hex':hexcode,'call':call,'registration':None,'type':None,'lat':a[6],'lon':a[5],'ground':bool(a[8]),'altFt':round(a[7]*3.28084) if isinstance(a[7],(int,float)) else None,'speedKt':round(a[9]*1.943844) if isinstance(a[9],(int,float)) else None,'heading':round(a[10]) if isinstance(a[10],(int,float)) else None,'lastSeen':a[4]*1000 if isinstance(a[4],(int,float)) else None})
                continue
            lookups+=1
        reg=lookup(hexcode)
        # Only confirmed fleet registrations are accepted, not callsign guesses.
        meta=known.get(reg,{})
        if meta: matched+=1
        planes.append({'hex':hexcode,'call':call,'registration':reg if reg in known else None,'type':meta.get('type'),
                       'lat':a[6],'lon':a[5],'ground':bool(a[8]),
                       'altFt':round(a[7]*3.28084) if isinstance(a[7],(int,float)) else None,
                       'speedKt':round(a[9]*1.943844) if isinstance(a[9],(int,float)) else None,
                       'heading':round(a[10]) if isinstance(a[10],(int,float)) else None,
                       'lastSeen':a[4]*1000 if isinstance(a[4],(int,float)) else None})
    payload={'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'items':planes,'matching':{'candidates':candidates,'matched':matched,'unmatched':len(planes)-matched},'warning':f'{matched} of {candidates} QFA callsign candidates matched to fleet registrations. Unmatched flights are retained with unknown registration. Public lookup coverage and operator are not guaranteed.'}
    OUT.parent.mkdir(parents=True,exist_ok=True)
    OUT.write_text(json.dumps(payload,separators=(',',':'))+'\n',encoding='utf8')
    CACHE.write_text(json.dumps(cache,separators=(',',':'))+'\n',encoding='utf8')
    print('Updated',len(planes),'candidate positions')
except Exception as e:
    print('Feed failure:',repr(e))
    # Preserve last successful dataset and timestamp, never write a false successful update.
    # Exit nonzero so GitHub Actions visibly reports failure.
    raise SystemExit(1)
