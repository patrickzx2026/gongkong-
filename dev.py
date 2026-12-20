"""Offline build driver. All scratch files live in a new run under .build/."""
import argparse, hashlib, importlib.util, json, os, shutil, subprocess, sys
from pathlib import Path
from datetime import datetime, timezone

ROOT = Path(__file__).resolve().parent
TX = "LPM-10A_TX_V2.0.9_260907.bin"
GOLD = {"tx": "190b29b5c87b1af52b76ecfceccfcb1b04febfeac6fea4c0aff07f81c91d0402",
        "rx": "6bccd77c29c26f6ae4dc47f2805b774959ed22331a34ff291fd63a7987831cec"}

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("target", choices=["core", "tx", "rx", "pair"])
    parser.add_argument("--inputs", type=Path, default=ROOT/"inputs")
    parser.add_argument("--test", action="store_true", help="Run Unicorn tests")
    parser.add_argument("--experimental", action="store_true", help="Permit changed final digest. Never create USB files.")
    parser.add_argument("--export", action="store_true", help="Export exact reference files after tests only")
    opt = parser.parse_args()
    if not __debug__ or os.environ.get("PYTHONOPTIMIZE"):
        parser.error("Use a non-optimized Python interpreter")
    if opt.export and (not opt.test or opt.experimental):
        parser.error("--export requires --test and reference mode")
    if opt.target=="core" and opt.export:parser.error("Core tests cannot export firmware")
    targets = ["tx","rx"] if opt.target=="pair" else [opt.target]
    inputs = opt.inputs.resolve()
    wanted = {"tx":["LPM-10A_Firmware_V2.0.9.zip"],"rx":["LPM-10A_Firmware_V2.0.10.zip","Fnisi+LPM-10RX+by+shtaba09.zip"]}
    wanted["core"]=[]
    for k in targets:
        for name in wanted[k]:
            if not (inputs/name).is_file():
                parser.error(f"Missing {inputs/name}. See docs/DEVELOPMENT.md")
    work=ROOT/".build"/datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S%fZ")
    work.mkdir(parents=True)
    env=os.environ.copy()
    for k in ["TMP","TEMP","TMPDIR","XDG_CACHE_HOME","ZIG_GLOBAL_CACHE_DIR","ZIG_LOCAL_CACHE_DIR"]:
        env[k]=str(work)
    env.update(AAP_INPUTS=str(inputs),PYTHONIOENCODING="utf-8",PYTHONDONTWRITEBYTECODE="1")
    zig=env.get("AAP_ZIG")
    if not zig:
        spec=importlib.util.find_spec("ziglang")
        if not spec:parser.error("Install requirements.txt or set AAP_ZIG")
        zig=Path(spec.origin).parent/("zig.exe" if os.name=="nt" else "zig")
    env['AAP_ZIG']=str(Path(zig).resolve(strict=True))
    if subprocess.check_output([env['AAP_ZIG'],"version"],env=env,cwd=work).strip()!=b"0.13.0":
        parser.error("Expected Zig 0.13.0")
    print("Work directory:",work,flush=True)
    def run(folder,*cmd):
        subprocess.run([sys.executable,"-B",*cmd],env=env,cwd=work/folder,check=True)
    if opt.target=="core":
        for folder in ("tx","rx003"):
            shutil.copytree(ROOT/"src"/folder, work/folder)
        run(".",str(ROOT/"tests/core.py"),str(work))
        return
    images={}
    for k in targets:
        folder="tx" if k=="tx" else "rx003"
        shutil.copytree(ROOT/"src"/folder, work/folder)
        if k=="tx":
            run(folder,"-c","from aap012 import *; b,s,p=build(); (OUT/'candidate.dat').write_bytes(b); (OUT/'candidate.json').write_text(json.dumps((s,p)))")
            images[k]=work/folder/"2.0.9-aap-013/candidate.dat"
        else:
            run(folder,"build.py")
            images[k]=work/folder/"test.dat"
        print(k,sha(images[k]),flush=True)
        if not opt.experimental and sha(images[k])!=GOLD[k]:
            raise RuntimeError(f"Unrecognized reference output for {k}")
    before={k:sha(p) for k,p in images.items()}
    if opt.test:
        if "rx" in targets:
            for name in ["tests","extra"]:run("rx003",name+".py")
        if opt.target=="pair":
            shutil.copytree(ROOT/"src/rx002",work/"rx002")
            run("rx002","build.py")
            for name in ["paired","bench"]:run("rx003",name+".py")
        if "tx" in targets:
            run("tx","suite012.py")
            run("tx","check012.py")
    if before!={k:sha(p) for k,p in images.items()}:
        raise RuntimeError("Inputs changed during tests")
    report={"images":before,"target":opt.target,"tested":opt.test,"experimental":opt.experimental,"device_io":False}
    (work/"report.json").write_text(json.dumps(report,indent=2)+"\n")
    if opt.export:
        for k,path in images.items():
            dest=work/"dist"/k/(TX if k=="tx" else "UPDATE.bin")
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(path,dest)
            if sha(dest)!=GOLD[k]:raise RuntimeError("Export mismatch")
            print("Local output:",dest)
    print("Completed",work/"report.json")

if __name__=="__main__":
    main()
