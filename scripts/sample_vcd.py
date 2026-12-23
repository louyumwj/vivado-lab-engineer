"""Sample scalar/binary signals at specified nanoseconds, after the last change at each tick."""
import argparse, re, json
from decimal import Decimal
from pathlib import Path

def sample(path,signals,times):
    taps={}
    scope=[]
    states={}
    wanted=sorted(set(map(Decimal,times)))
    if not all(t.is_finite() and t>=0 for t in wanted):raise ValueError('invalid time')
    samples=[]
    def emit():
        t=wanted.pop(0)
        samples.append(dict(ns=str(t),values={s:states.get(s) for s in signals}))
    tick=None
    unit=None
    header=''
    with path.open(encoding='ascii',errors='replace') as f:
        for line in f:
            header+=line
            if len(header)>16000000:raise ValueError('header size')
            if '$enddefinitions' in line:break
        else:raise ValueError('missing header')
        for tag,body in re.findall(r'\$(\w+)\s+(.*?)\$end(?=\s|$)',header,re.S):
            parts=body.split()
            if tag=='timescale':
                m=re.fullmatch(r'(\d+)([munpf]?s)',''.join(parts))
                if m:unit=Decimal(m[1])*Decimal(10)**dict(s=9,ms=6,us=3,ns=0,ps=-3,fs=-6)[m[2]]
            elif tag=='scope':scope.append(parts[1])
            elif tag=='upscope':scope.pop()
            elif tag=='var':
                name='.'.join(scope+[parts[3]])
                if name in signals:
                    if parts[0] in ('real','realtime','string'):raise ValueError('unsupported signal type')
                    taps.setdefault(parts[2],[]).append(name)
        if not unit or set(signals)!={v for names in taps.values() for v in names}:raise ValueError('check timescale and full signal names')
        for line in f:
            line=line.strip()
            if not line:continue
            if line.startswith('#'):
                new=Decimal(int(line[1:]))*unit
                if tick is not None and new<tick:raise ValueError('out of order')
                while wanted and wanted[0]<new:emit()
                if not wanted:break
                tick=new
            elif line[0] in 'bB01xXzZ':
                if line[0] in 'bB':bits,code=line[1:].split()
                else:bits,code=line[0],line[1:]
                for signal in taps.get(code,[]):
                    states[signal]='0x'+format(int(bits,2),'X') if set(bits)<=set('01') else 'b'+bits
        if tick is not None:
            while wanted and wanted[0]<=tick:emit()
    return dict(tick_ns=str(unit),samples=samples,beyond_last_tick=[str(x) for x in wanted])

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('vcd',type=Path)
    ap.add_argument('--signal',nargs='+',required=True)
    ap.add_argument('--ns',nargs='+',required=True)
    args=ap.parse_args()
    try:result=sample(args.vcd,args.signal,args.ns)
    except Exception as e:raise SystemExit('Check VCD header, selected signals, times or value format: '+type(e).__name__)
    print(json.dumps(result))
    if result['beyond_last_tick'] or any(None in x['values'].values() for x in result['samples']):raise SystemExit(1)
