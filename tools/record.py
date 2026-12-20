"""Collect an anonymized test record for one complete, tested reference pair."""
from pathlib import Path
import sys, json, platform, hashlib, importlib.metadata
root=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(root))
from dev import GOLD
if not __debug__:raise RuntimeError('Assertions required')
work=Path(sys.argv[1]).resolve()
def get(name):
    return json.loads((work/name).read_text('utf8'))
report=get('report.json')
assert report['target']=='pair' and report['tested'] and not report['experimental']
assert report['images']==GOLD
report['host']={'os':platform.system(),'machine':platform.machine(),'python':platform.python_version(),'zig':'0.13.0'}
report['packages']={k:importlib.metadata.version(k) for k in ['capstone','unicorn','keystone-engine','pillow']}
report['tx_groups']={}
tx='tx/2.0.9-aap-015/'
assert hashlib.sha256((work/tx/'candidate.dat').read_bytes()).hexdigest()==GOLD['tx']
assert hashlib.sha256((work/'rx003/test.dat').read_bytes()).hexdigest()==GOLD['rx']
for key in ['tests','checks_basic','checks_measurements','checks_menus']+['pro'+str(i) for i in range(6)]+['xt'+str(i) for i in range(9)]+['font'+str(i) for i in range(4)]:
    group=get(tx+key+'.json')
    assert group['sha256']==GOLD['tx']
    for name in group['cases']:
        assert (work/tx/(name+'.png')).is_file()
    if key=='pro1':
        bars=['cableA','cableB','repeatA','repeatB','wiggleA','wiggle']
        assert set(bars)<=set(group['cases'])
        report['wire_bars']={'screens':bars,'pins':[1,3,5,7],'stripe_px':7,'bars_per_screen':9}
    report['tx_groups'][key]=len(group['cases'])
assert {'quality_summary','quality1','quality301','quality15','quality_phy','quality_log','quality_down','quality_sat','quality100','quality_phy100','quality_ru'}==set(get(tx+'xt6.json')['cases'])
assert 'LED GPIO' in (work/tx/'xt012_6.log').read_text('utf8')
assert 'OK' in (work/tx/'integration015.log').read_text('utf8')
assert '66 Cyrillic OK' in (work/tx/'font_test015_0.log').read_text('utf8')
tiles={}
for i in range(12):
    name=f'tile{i:02}'
    group=get(tx+'xt'+str(i//4)+'.json')
    tiles[name]=group['cases'][name]['hash']
    assert f'open{i:02}' in get(tx+'xt'+str(3+i//4)+'.json')['cases']
report['home_menu']={'corner_px':12,'side_outline_px':2,'rgb_sha256':tiles}
report['audit']=get(tx+'audit15.json')
report['sound']=get(tx+'sound.json')
assert len(report['sound']['events'])==25 and report['sound']['sha256']==GOLD['tx']
assert 'ok' in (work/tx/'smart012.log').read_text('utf8')
report['rx']={k:get('rx003/'+k+'.json') for k in ['results','extra','paired','bench']}
for name in ['results','extra','bench']:
    assert report['rx'][name]['sha256']==GOLD['rx']
assert report['rx']['paired']['tx']==GOLD['tx'] and report['rx']['paired']['rx']==GOLD['rx']
assert report['rx']['paired']['phaseCases']==1600 and report['rx']['paired']['early_false']==0
assert report['rx']['bench']['migration']['old_records']==9
assert report['rx']['extra']['menu']['items']==8
assert report['audit']['wrap_checked'] and report['audit']['random_adc']==125
assert sum(report['tx_groups'].values())==184
(root/'docs/validation.json').write_text(json.dumps(report,indent=2)+'\n','utf8',newline='\n')
print('Verified',sum(report['tx_groups'].values()),'TX cases and captures,',len(report['sound']['events']),'button events and',report['rx']['paired']['phaseCases'],'paired cases.')
