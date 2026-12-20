from aap012 import *
import concurrent.futures
b,s,p=build()
(OUT/'candidate.dat').write_bytes(b)
(OUT/'candidate.json').write_text(json.dumps((s,p)))
run="""import sys,runpy,json
import aap012 as a
s,p=json.loads((a.OUT/'candidate.json').read_text())
a.build=lambda:((a.OUT/'candidate.dat').read_bytes(),s,{int(k):v for k,v in p.items()})
sys.argv=sys.argv[1:]
runpy.run_module(sys.argv[0],run_name='__main__')
"""
def job(cmd):
 out=OUT/(cmd.replace(' ','_')+'.log')
 with out.open("w",encoding='utf8') as f:
  v=subprocess.run([sys.executable,'-B','-c',run,*cmd.split()],cwd=HERE,stdout=f,stderr=subprocess.STDOUT)
 print(cmd,v.returncode, out.read_text('utf8')[-600:] if v.returncode else '',flush=True)
 return v.returncode
cmds=['test_aap012 --part '+str(i) for i in range(5)]+['features012 '+s for s in ('basic','measurements','menus')]+['smart012']
cmds+=['pro012 '+str(i) for i in range(6)]
cmds=sorted(['xt012 '+str(i) for i in [5,6,3,4,0,1,2,7]]+cmds,key=lambda s: s not in ('test_aap012 --part 1','features012 basic','xt012 5'))
cmds.extend(['scope012','sound012','integration015']+['font_test015 '+str(i) for i in range(4)])
if len(sys.argv)>1:cmds=sys.argv[1:]
with concurrent.futures.ThreadPoolExecutor(5) as pool:
 results=list(pool.map(job,cmds))
if any(results):sys.exit(1)
if len(sys.argv)==1:sys.exit(job("test_aap012 --join"))
