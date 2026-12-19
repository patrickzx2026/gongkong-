from features012 import *
def scene(a,c,w,g,call,d,p,dr):
 c.mem_map(0x40010000,4096);call(0xb342);dr()
 p(2);p(2);p(4)
 assert g(MEM+187)==1 and g(SCAN)==1
 assert not g(MEM+188)
 for b in [1,5,4]:
  if b==4:p(4,6)
  else:p(b)
  assert g(MEM+187)==1 and g(SCAN)==1 and not g(MEM+188)
 assert g(MEM+189)==1
def auto(a,c,w,g,call,d,p,dr):
 c.mem_map(0x40010000,4096);call(0xb342);dr()
 p(2);p(2);p(4);assert g(MEM+187)==1 and g(SCAN)==1
def analogdiag(a,c,w,g,call,d,p,dr):
 c.mem_map(0x40010000,4096);call(0xb342);dr()
 p(2);p(1);p(1);p(4,6);assert g(MEM+181)==2 and g(MEM+189)==1
def run():
 t=trial('smart_auto',auto);assert 'Auto' in t and not any('ID ' in j for j in t)
 t=trial('generator',scene);assert '0x8B74' in t and 'RX MODE   Digital' in t and not any('ID ' in j for j in t)
 assert b'ID %d' not in data and b'SELECT ID' not in data
 t=trial('analogdiag',analogdiag);assert '400 Hz' in t
 print('ok')
if __name__=="__main__":run()
