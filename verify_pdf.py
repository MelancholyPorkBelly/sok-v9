import pdfplumber,pypdf,collections,hashlib,re,csv,sys
from pathlib import Path
root=Path(__file__).resolve().parent
pdf=Path(sys.argv[1]) if len(sys.argv)>1 else root/'sok_en_v9.pdf'
def readcsv(name):
    with (root/name).open(encoding='utf-8-sig',newline='') as f:return list(csv.DictReader(f))
expected=readcsv('p1_1_security_evidence_subset.csv')
doc=pypdf.PdfReader(pdf)
whole='\n'.join((p.extract_text() or '') for p in doc.pages)
assert not any(x in whole for x in ('GPT-40','�','??','audit the P1-1 counts','p_max'))
assert whole.count('GPT-4o')>=5
assert 'github.com/' not in ''.join(whole.split()).lower().split('supplementarymaterials')[-1].split('appendixa')[0]
fonts=set();noto=set();noembed=set()
for p in doc.pages:
    resources=p['/Resources'].get_object()
    for ref in resources.get('/Font',{}).get_object().values():
        font=ref.get_object(); name=str(font['/BaseFont']); fonts.add(name)
        if '/ToUnicode' not in font:noto.add(name)
        fd=font.get('/DescendantFonts',[font])[0].get_object().get('/FontDescriptor')
        if not fd or not any(x in fd.get_object() for x in ('/FontFile','/FontFile2','/FontFile3')):noembed.add(name)
found=[];margins=[];collisions=[];gaps=[];headers=set();taxonomy_pages=[]
with pdfplumber.open(pdf) as d:
    for page in d.pages:
        pg=page.page_number
        raw=[c for c in page.chars if c['text'].strip()]
        assert raw
        margins.append([min(c['x0'] for c in raw),page.width-max(c['x1'] for c in raw),min(c['top'] for c in raw),page.height-max(c['bottom'] for c in raw)])
        lines=collections.defaultdict(list)
        for c in raw: lines[round(c['bottom'],1)].append(c)
        for y,line in lines.items():
            line.sort(key=lambda c:c['x0'])
            for a,b in zip(line,line[1:]):
                if a['x1']-b['x0']>max(1.25,0.45*min(a['width'],b['width'])):
                    collisions.append((pg,round(y,1),a['text'],b['text'],round(a['x1']-b['x0'],1)))
        text=page.extract_text() or ''
        if 'SECURITYEVIDENCE' in text.replace(' ',''):
            taxonomy_pages.append(pg)
            words=page.extract_words(x_tolerance=1,y_tolerance=1)
            for w in words:
                if w['text']=='Observer': headers.add(round(w['x0'],1))
                assert not re.fullmatch(r'r\d+',w['text'])
                if not re.fullmatch(r'\d{1,3}',w['text']) or not 48<w['x0']<70: continue
                line=[x for x in words if abs(x['top']-w['top'])<.8]; line.sort(key=lambda c:c['x0'])
                texts=[x['text'] for x in line]
                row=expected[len(found)]
                assert texts[0]==row['manuscript_ref'],texts
                obs=' '.join(x['text'] for x in line if 364<x['x0']<412)
                assert obs==row['observer_tier'],(texts,obs)
                assert line[1]['x0']-line[0]['x1']>3
                gaps.append(line[1]['x0']-line[0]['x1']); found.append(texts[0])
        page.close()
print('Pages:',len(doc.pages),'taxonomy pages:',taxonomy_pages)
print('Fonts:',len(fonts),'missing ToUnicode',noto,'unembedded',noembed)
print('Margins (left,right,top,bottom) pt:',[round(min(x),1) for x in zip(*margins)])
print('Overlap candidates:',len(collisions),collisions[:10])
print('Matched IDs and observers:',len(found),'min index-title gap:',round(min(gaps),2) if gaps else None,'observer column x:',headers)
print('GPT-4o:',whole.count('GPT-4o'),'SHA-256',hashlib.sha256(pdf.read_bytes()).hexdigest())
assert not noto and not noembed and len(found)==len(expected)==85 and len(headers)==1 and min(gaps)>4
assert min(min(v) for v in margins)>30 and not collisions
print('PASS: page boundaries, same-baseline check, embedded fonts, bridge IDs and observers.')


# Test the rendered release as well as the source. Page breaks may vary by engine.
compact=''.join(whole.split())
assert 'wecite144insubstantiveproseand65onlyintables,figures,ornotes.' in compact.lower()
assert '2026612027(APPT2026,LNCSvol.16693)1Recordtype' in compact
assert 'Thesole2027entryistheLNCSvolumeforthe2026APPTsymposium[63]' in compact
assert 'poster153664[38]' in compact and 'poster152812[81]' in compact
assert compact.count('throughDecember15,2026')>=2
assert '56.5%−25.0%=31.5percentagepoints' in compact
assert '209archivalrecordsand209numberedreferences' in compact
assert '21.1%(44/209)to97.6%(204/209)' in compact and '21.0%(44/210)' not in compact
assert 'CounterfactualverdictRaw21.10.2020.152' in compact
assert 'Counterfactualverdict1651605' in compact and 'Total26820563' in compact
assert 'verifiedCoder1’slabelsin54cases' in compact or 'verifiedCoder1\'slabelsin54cases' in compact
assert '7/7(100.0%' in compact and '18/19(94.7%' in compact and '125initialadjudications' not in compact
assert 'A1RemoteAPIA2Co-residentA3UntrustedhostA4Passivenetwork' in compact
assert 'CuadronLafuente' in compact and '1085–1104' in compact
assert '10.18653/2026.emnlp-main.585' in compact and '10.1007/978-3-030-25540-4_8' in compact
assert '[210]' not in compact and 'Cachemir[208]' not in compact
assert '[208]Y.Yuan' in compact and '[209]G.Cherubin' in compact
numbered=compact.split('REFERENCES')[-1]
assert [int(v) for v in re.findall(r'\[(\d{1,3})\]',numbered)]==list(range(1,210))
assert 'Cachemir' not in numbered
links=set()
for page in doc.pages:
    for ann in page.get('/Annots',[]):
        action=ann.get_object().get('/A')
        if action:
            links.add(str(action.get_object().get('/URI','')))
horizon=re.findall(r'\\href\{([^}]+)\}',(root/'horizon_signals.tex').read_text(encoding='utf-8'))
assert len(set(horizon))==13 and set(horizon)<=links, set(horizon)-links
assert 'https://anonymous.4open.science/r/sok-v9-3B2A/' in links
assert 'https://doi.org/10.1007/978-3-030-25540-4_8' in links
assert not any('github.com/' in link.lower() for link in links)
assert len(doc.pages)==30
print('PASS: 30 pages, 209 sequential references, 13 horizon links, abstract, tables, cross-references and agreement prose.')

assert '1.40×10−24' in compact and '3.15×10−16' in compact
assert 'HORIZONSENSITIVITY' in compact.upper()
assert 'TABLEXXIV' in compact and 'TABLEXXV' in compact
assert 'Final11117643' in compact and 'Coder21110–116–76–743' in compact
assert 'Intersection10106643' in compact and '27candidates' in compact
assert not re.search(r'\b11 (?:core |core serving )?paths\b',whole,re.I)
assert all(v in compact for v in ['PMLR,vol.202','PMLR,vol.267','LNCS,vol.11561'])
print('PASS: both small ROC probabilities, series volumes and study membership sensitivity.')
