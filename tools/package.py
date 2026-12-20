"""Build deterministic source and print archives, never copying the work tree."""
from pathlib import Path
import hashlib,zipfile
from check import ROOT,check
files=check()
out=ROOT/"dist"
out.mkdir(exist_ok=True)
name="LPM-10A-AAP-TX013-RX003"
lines=[]
for kind in ["source","print"]:
    path=out/(name+"-"+kind+".zip")
    with zipfile.ZipFile(path,"w") as z:
        for p in files:
            rel=p.relative_to(ROOT).as_posix()
            if kind=="print" and rel not in ("LICENSE","NOTICE","docs/PRINT.md") and not rel.startswith("docs/pdf/"):continue
            item=zipfile.ZipInfo(name+"/"+rel,(2026,1,1,0,0,0))
            item.create_system=3
            item.external_attr=0o100644<<16
            z.writestr(item,p.read_bytes(),compress_type=zipfile.ZIP_DEFLATED,compresslevel=9)
    with zipfile.ZipFile(path) as z:
        if z.testzip() is not None:raise ValueError("ZIP integrity failure")
        print(path.name,len(z.namelist()),path.stat().st_size)
    lines.append(hashlib.sha256(path.read_bytes()).hexdigest()+"  "+path.name)
(out/"SHA256SUMS").write_text("\n".join(lines)+"\n","ascii",newline="\n")
