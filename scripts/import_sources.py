"""Read-only source extraction. Unknown within-cluster coordinates stay unknown."""
from pathlib import Path
import collections, csv, json, re, sqlite3
import openpyxl

ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'data/processed'
TOKEN=re.compile(r'^(\d+)([A-Z]+)\(([-+\d.]+),([^)]*)\)(?:,([^\[]+))?(?:\[([^]]+)\])?$')

def knot_token(text):
    m=TOKEN.fullmatch(text.strip())
    if not m:return {'raw':text,'eligible':False,'reason':'unparsed_token'}
    n,typ,pos,twist,value,axis=m.groups();n=int(n);pos=float(pos)
    # A long knot has n turns, not n event onsets. Multiple S knots have no internal coordinates.
    eligible=(typ in ('L','E','BL','SP','TF') or (typ=='S' and n==1)) and pos>0
    return dict(raw=text,type=typ,count_or_turns=n,position_cm=pos,twist=twist,
                decoded_value=value,axis=axis,eligible=eligible,
                reason=None if eligible else 'unresolved_multiple_knots_or_unknown_type_or_position')

def number(x):
    try:return float(x)
    except (TypeError,ValueError):return None

def kv(sheet):
    out={}
    for row in sheet.values:
        s=str(row[0] or '')
        if ':' in s:
            a,b=s.split(':',1);out[a]=b
    return out

def runs(tokens,length):
    """Do not bridge an unresolved cluster, nonincreasing coordinate, or invalid cord extent."""
    run=[]
    for t in tokens:
        pos=t.get('position_cm')
        good=t['eligible'] and (length is None or length<=0 or pos<=length)
        if not good or (run and pos<=run[-1]['position_cm']):
            if len(run)>1:yield run
            run=[]
        if good:run.append(t)
    if len(run)>1:yield run

def extract():
    OUT.mkdir(exist_ok=True)
    records=[];sequences=[];audit=[];knots=[]
    for f in sorted((ROOT/'data/raw/fieldguide').glob('KH*.xlsx')):
        try:
            w=openpyxl.load_workbook(f,data_only=True,read_only=True)
            meta=kv(w['Khipu']);primary=kv(w['PrimaryCord']);cords=[]
            table=iter(w['Cords'].values);header=next(table)
            for rownum,row in enumerate(table,2):
                raw=dict(zip(header,row));name=str(raw.get('Cord_Name') or '')
                if not name:continue
                ts=[knot_token(t) for t in str(raw.get('Knots') or '').split(';') if t.strip()]
                cord=dict(id=name,raw=raw,source_row=rownum,knots=ts,
                          parent=re.sub(r's\d+$','',name) if 's' in name else 'primary',
                          length_cm=number(raw.get('Length')),color=raw.get('Color'),
                          thickness_cm=number(raw.get('Thickness')),twist=raw.get('Twist'))
                cords.append(cord)
                for i,t in enumerate(ts):knots.append(dict(khipu=f.stem,alias=meta.get('Aliases'),cord=name,index=i,**t))
                for j,run in enumerate(runs(ts,cord['length_cm'])):
                    sequences.append(dict(id=f'{f.stem}:{name}:r{j}',khipu=f.stem,alias=meta.get('Aliases'),cord=name,
                                          kind='individual_knot',coordinates=[t['position_cm'] for t in run],
                                          event_ids=[f'{name}:token{ts.index(t)}' for t in run],
                                          tokens=[t['raw'] for t in run],source=f.relative_to(ROOT).as_posix(),
                                          row=rownum,color=cord['color'],split='discovery' if f.stem in [f'KH{x:04}' for x in range(323,330)] else 'validation_unopened_rule'))
            groups=[str(r[0]) for r in w['CordGroups'].values if r[0]] if 'CordGroups' in w else []
            # Group starts are explicit source coordinates. No interpolated pendant positions.
            starts=[];labels=[];lines=[]
            for line in groups:
                m=re.match(r'^([\d.]+)cm\s+.*?\(([^)]+)\)',line)
                if m:
                    x=float(m[1]);label=m[2]
                    if starts and x<=starts[-1]:
                        if len(starts)>1:
                            sequences.append(dict(id=f'{f.stem}:groups:{len(sequences)}',khipu=f.stem,alias=meta.get('Aliases'),cord='primary:group-starts',kind='group_boundary_proxy',coordinates=starts,event_ids=labels,tokens=lines,source=f.relative_to(ROOT).as_posix(),row=None,color=None,split='exploratory_proxy'))
                        starts=[];labels=[];lines=[]
                    starts.append(x);labels.append(label);lines.append(line)
            if len(starts)>1:sequences.append(dict(id=f'{f.stem}:groups:last',khipu=f.stem,alias=meta.get('Aliases'),cord='primary:group-starts',kind='group_boundary_proxy',coordinates=starts,event_ids=labels,tokens=lines,source=f.relative_to(ROOT).as_posix(),row=None,color=None,split='exploratory_proxy'))
            records.append(dict(id=f.stem,metadata=meta,primary=primary,cord_groups_raw=groups,cords=cords,
                                source=f.relative_to(ROOT).as_posix()))
            audit.append(dict(khipu=f.stem,alias=meta.get('Aliases'),cords=len(cords),tokens=sum(len(c['knots']) for c in cords),unresolved=sum(not t['eligible'] for c in cords for t in c['knots']),max_individual_run=max([len(s['coordinates']) for s in sequences if s['khipu']==f.stem and s['kind']=='individual_knot'] or [0])))
            w.close()
        except Exception as e:audit.append(dict(khipu=f.stem,error=str(e)))
    for name,data in [('khipus',records),('sequences',sequences),('coverage',audit),('knots',knots)]:
        (OUT/f'{name}.json').write_text(json.dumps(data,ensure_ascii=False,separators=(',',':')),encoding='utf8')
    with (OUT/'coverage.csv').open('w',newline='',encoding='utf8') as f:
        wr=csv.DictWriter(f,fieldnames=['khipu','alias','cords','tokens','unresolved','max_individual_run','error']);wr.writeheader();wr.writerows(audit)
    # Export every SQLite table intact in content, retaining provenance and rare merged-cord fields.
    db=sqlite3.connect(f'file:{(ROOT/"data/raw/open-khipu-repository/data/khipu.db").as_posix()}?mode=ro',uri=True)
    sqlout=OUT/'okr_tables';sqlout.mkdir(exist_ok=True)
    for (name,) in db.execute("select name from sqlite_master where type='table'"):
        cur=db.execute(f'SELECT * FROM "{name}"')
        with (sqlout/f'{name}.csv').open('w',newline='',encoding='utf8') as f:
            wr=csv.writer(f);wr.writerow([c[0] for c in cur.description]);wr.writerows(cur)
    print(json.dumps(dict(khipus=len(records),sequences=len(sequences),knots=len(knots),errors=[x for x in audit if 'error' in x]),indent=2))

if __name__=='__main__':extract()
