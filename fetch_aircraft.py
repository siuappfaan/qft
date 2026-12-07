#!/usr/bin/env python3
"""Refresh from OpenSky without creating fabricated positions. Requires no pip packages."""
import json, datetime, pathlib, urllib.request, urllib.error
OUT=pathlib.Path(__file__).parent/'data'/'aircraft.json'
URL='https://opensky-network.org/api/states/all'
req=urllib.request.Request(URL,headers={'User-Agent':'QFT-GitHubPages/0.4','Accept':'application/json'})
try:
    with urllib.request.urlopen(req,timeout=35) as response:
        raw=json.load(response)
    if not isinstance(raw.get('states'),list):
        raise ValueError('OpenSky returned no state list')
    planes=[]
    for a in raw['states']:
        if not isinstance(a,list) or len(a)<11 or a[5] is None or a[6] is None:
            continue
        call=str(a[1] or '').strip().upper()
        if not call.startswith('QFA'):
            continue
        planes.append({'hex':str(a[0] or ''),'call':call,'registration':None,'type':None,
                       'lat':a[6],'lon':a[5],'ground':bool(a[8]),
                       'altFt':round(a[7]*3.28084) if isinstance(a[7],(int,float)) else None,
                       'speedKt':round(a[9]*1.943844) if isinstance(a[9],(int,float)) else None,
                       'heading':round(a[10]) if isinstance(a[10],(int,float)) else None,
                       'lastSeen':a[4]*1000 if isinstance(a[4],(int,float)) else None})
    payload={'updatedAt':datetime.datetime.now(datetime.timezone.utc).isoformat(),
             'items':planes,'warning':'QFA callsign candidates only; Qantas mainline fleet membership and type are unverified.'}
    OUT.write_text(json.dumps(payload,separators=(',',':'))+'\n',encoding='utf8')
    print('Updated',len(planes),'candidate positions')
except Exception as e:
    print('Feed failure:',repr(e))
    # Preserve last successful dataset and timestamp, never write a false successful update.
    # Exit nonzero so GitHub Actions visibly reports failure.
    raise SystemExit(1)
