"""Check source distribution, local Markdown targets and print dimensions offline."""
from pathlib import Path
import ast, json, re
from urllib.parse import unquote
from pypdf import PdfReader

ROOT=Path(__file__).resolve().parents[1]
TOP=set("LICENSE NOTICE README.md README.ru.md CHANGELOG.md CONTRIBUTING.md CONTRIBUTING.ru.md SECURITY.md dev.py requirements.txt requirements-docs.txt .gitignore .gitattributes".split())
TREE={".github":{".md",".yml"},"src":{".c",".h",".py"},"tests":{".py"},"tools":{".py"},"docs":{".md",".json",".png",".pdf"}}

def files():
    for name in sorted(TOP):
        p=ROOT/name
        assert p.is_file() and not p.is_symlink(),name
        yield p
    for folder,extensions in TREE.items():
        directory=ROOT/folder
        assert directory.is_dir() and not directory.is_symlink()
        for p in sorted(directory.rglob("*")):
            assert not p.is_symlink() and p.resolve().is_relative_to(ROOT),p
            if p.is_dir() or "__pycache__" in p.parts:continue
            assert p.suffix in extensions and not p.name.startswith("."),p
            if p.suffix==".png":assert p.parent==ROOT/"docs/screens" or p==ROOT/"docs/artwork/LPM-10A-kit.png"
            if p.suffix==".pdf":assert p.parent in (ROOT/"docs/pdf/en",ROOT/"docs/pdf/ru")
            yield p

def check():
    if not __debug__:raise RuntimeError("Enable assertions")
    bundle=set(files())
    assert len({p.relative_to(ROOT).as_posix().lower() for p in bundle})==len(bundle)
    assert "Apache License" in (ROOT/"LICENSE").read_text()
    assert len([p for p in bundle if p.suffix==".pdf"])==8
    for p in bundle:
        if p.suffix in (".pdf",".png"):continue
        s=p.read_text("utf8")
        assert not re.search(r'(?i)C:[\\/](?:Users|Azm)[\\/]|-----BEGIN [A-Z ]*PRIVATE KEY-----|github_pat_[A-Za-z0-9_]{20,}',s),p
        if p.suffix==".py":ast.parse(s,filename=str(p))
        if p.suffix==".md":
            for value in re.findall(r'\]\(([^)]+)\)',s):
                if value.startswith(("https://","http://","#")):continue
                q=(p.parent/unquote(value.split("#")[0])).resolve()
                assert q in bundle,(p,q)
    for lang in ['en','ru']:
        pdfs=sorted((ROOT/'docs/pdf'/lang).glob("*.pdf"))
        assert len(pdfs)==4
        for i,(p,(w,h,n)) in enumerate(zip(pdfs,[(210,297,20),(90,160,2),(47,118,1),(120,20,1)])):
            doc=PdfReader(p)
            assert len(doc.pages)==n and not doc.is_encrypted
            if i==0:
                assert len(doc.outline)==n
                assert 'SMART SCAN / '+lang.upper() in ' '.join(doc.pages[0].extract_text().split())
                for index,targets in [(1,[3,4,6,8,10,12,16,18,20]),(19,[5,5,6,7,9,11,15,17,18,19])]:
                    assert [doc.get_page_number(a.get_object()['/Dest'][0].get_object())+1
                            for a in doc.pages[index].get('/Annots',[])]==targets
            for page in doc.pages:
                assert page.rotation==0 and len(page.extract_text())>80
                for box in (page.mediabox,page.cropbox):
                    assert abs(float(box.width)*25.4/72-w)<0.002
                    assert abs(float(box.height)*25.4/72-h)<0.002
            text="\n".join(pg.extract_text() for pg in doc.pages)
            if lang=="en":assert not re.search('[а-яА-ЯёЁ]',text)
            assert all(x not in text for x in ('Smart ID','AAP Tools','TX 008','RX 002'))
            if i in (1,2):
                for title in ['Scan','Cable Test','QC Test','Flash','Length','Cable Diag','PoE','PoE Scope','Speed','Link Monitor','Link Quality','System Info','Settings','AAP Settings']:
                    assert title in text,(p,title)
            if i in (1,3):assert all(x in text for x in ['RX 003','Direct','WideScan','Isolate'])
    data=json.loads((ROOT/'docs/validation.json').read_text('utf8'))
    assert data["tested"] and not data["device_io"]
    assert data["images"]["tx"]==data["rx"]["paired"]["tx"]==data["audit"]["sha256"]
    assert data["images"]["rx"]==data["rx"]["paired"]["rx"]==data["rx"]["results"]["sha256"]
    assert data["rx"]["paired"]["phaseCases"]==1600
    assert len(data["sound"]["events"])==25 and data["sound"]["sha256"]==data["images"]["tx"]
    assert len(data["wire_bars"]["screens"])==6 and data["wire_bars"]["stripe_px"]==7
    assert sum(data["tx_groups"].values())==184
    from PIL import Image
    import hashlib
    tiles=data['home_menu']['rgb_sha256']
    assert set(tiles)=={f'tile{i:02}' for i in range(12)}
    for shot in (ROOT/'docs/screens').glob('tile*.png'):
        with Image.open(shot) as im:
            assert im.size==(240,320) and hashlib.sha256(im.convert('RGB').tobytes()).hexdigest()==tiles[shot.stem],shot
    print("PASS:",len(bundle),"public files, eight PDFs, links, source syntax, validation record.")
    return sorted(bundle)
if __name__=="__main__":check()
