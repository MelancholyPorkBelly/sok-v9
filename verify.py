"""Rebuild derived tables in a temporary copy and detect stale distributed files."""
import json, re, math, os, shutil, subprocess, sys, tempfile
from pathlib import Path

root=Path(__file__).resolve().parent
if sys.version_info<(3,10):
    raise SystemExit('Use Python 3.10 or later')
if not __debug__:
    raise SystemExit('Run without Python optimization flags')
def consistent(x,y):
    if type(x) is not type(y):
        return False
    if isinstance(x,dict):
        return x.keys()==y.keys() and all(consistent(x[k],y[k]) for k in x)
    if isinstance(x,list):
        return len(x)==len(y) and all(consistent(a,b) for a,b in zip(x,y))
    if isinstance(x,float):
        return math.isclose(x,y,rel_tol=1e-12,abs_tol=1e-40)
    return x==y

def run():
    for doc in ('README.md', 'README_SOURCE.md', 'modification_comparison.md', 'final_consistency_check.md'):
        for link in re.findall(r'\]\(([^)]+)\)', (root/doc).read_text(encoding='utf-8')):
            if not link.startswith(('http:', 'https:', '#')):
                assert (root/link).is_file(), (doc, link)
    with tempfile.TemporaryDirectory(prefix='sok-verify-') as folder:
        temp=Path(folder)
        for src in root.iterdir():
            if src.is_file() and (src.suffix in {'.py','.csv','.json','.bib','.tex','.md'} or src.name.startswith('fig')):
                shutil.copyfile(src,temp/src.name)
        env=dict(os.environ,PYTHONIOENCODING='utf-8',PYTHONOPTIMIZE='')
        for task in ['generate_appendices','interrater_agreement','secondary_calibration',
                     'sensitivity','recall_verification','check_records','citation_audit','reviewer_issue_audit']:
            subprocess.run([sys.executable,task+'.py'],cwd=temp,check=True,env=env)
        for file in temp.iterdir():
            saved=root/file.name
            if file.suffix in ('.csv','.tex','.json'):
                if not saved.exists():
                    raise SystemExit('Missing output: '+file.name)
                # Ignore platform-specific newline and BOM conversions.
                a,b=[p.read_text(encoding='utf-8-sig') for p in (file,saved)]
                if file.suffix=='.json':
                    a,b=json.loads(a),json.loads(b)
                if not consistent(a,b):
                    raise SystemExit('Stale output: '+file.name)
    print('PASS: data, references, ratings and numerical tables reproduced.')
if __name__=='__main__':
    run()
