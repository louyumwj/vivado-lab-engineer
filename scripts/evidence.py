"""Summarise recorded XSim and timing evidence without invoking Vivado."""
import argparse, re, json
from pathlib import Path

def inspect(path):
    row={'file':path.name}
    if path.suffix.lower()=='.vcd':
        with path.open('rb') as f:
            header=f.read(65536)
        m=re.search(rb'\$timescale\s+(\d+)\s*([munpf]?s)\s*\$end',header)
        row['timescale']=b''.join(m.groups()).decode() if m else None
        return row
    text=path.read_text(encoding='utf-8',errors='replace')
    if path.suffix.lower()=='.log':
        bad=re.findall(r'(?im)^\s*(?:#\s*)?(?:error:|fatal:|(?:\w+_)?fail(?:ed)?\b|\$fatal\b)',text)
        marks=re.findall(r'(?im)^\s*(?:#\s*)?(\w+_PASS\b(?:[ \t]+checks=\d+)?|ALL[ \t]+\d+[ \t]+CASES[ \t]+PASSED\b)',text)
        row.update(markers=marks[:12],error_lines=len(bad),status='error' if bad else 'marker_seen' if marks else 'unknown')
        return row
    m=re.search(r'(?m)^[ \t]*WNS\(ns\)[ \t]+TNS\(ns\)[^\n]*\n[ \t\r\n-]*([+-]?\d+\.\d+)\s+([+-]?\d+\.\d+)',text)
    if m:row.update(wns_ns=float(m[1]),tns_ns=float(m[2]))
    patterns={'no_clock':r'register/latch pins with no clock','max_delay_missing':r'pins that are not constrained for maximum delay\.',
              'no_input_delay':r'input ports with no input delay specified','no_output_delay':r'(?:output )?ports with no output delay specified'}
    for key,pattern in patterns.items():
        matches=re.findall(r'There are (\d+) '+pattern,text,re.I)
        row[key]=sum(map(int,matches)) if matches else None
    row['review_coverage']=any(row[k]!=0 for k in patterns) or not m
    return row

if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('root',type=Path,help='vivado directory, results/reports directory or single file')
    root=ap.parse_args().root
    files=[root] if root.is_file() else sorted({p for d in (root,root/'results',root/'reports') for p in d.glob('*') if p.is_file()})
    rows=[inspect(p) for p in files if p.suffix.lower() in ('.log','.vcd') or (p.suffix.lower()=='.rpt' and 'timing' in p.name.lower())]
    print(json.dumps(rows,ensure_ascii=False))
    if not rows:raise SystemExit('No supported evidence found')
