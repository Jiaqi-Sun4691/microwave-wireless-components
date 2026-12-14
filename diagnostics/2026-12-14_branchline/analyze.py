import csv, json, math, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
repo = ROOT.parents[1]
runroot = ROOT
baseline = repo / 'simulation/03_Branchline_1p45GHz'

def summarize(folder):
    file = folder / 'Branchline1450_final.csv'
    conv = folder / 'Branchline1450_final.conv'
    if not file.exists() or not conv.exists():
        return {'state': 'not_complete'}
    convergence = conv.read_text(errors='replace')
    rows = list(csv.reader(file.open(encoding='utf-8-sig')))
    cols = rows[0]
    data = [[float(x) for x in row] for row in rows[1:] if row]
    def col(s): return next(i for i, h in enumerate(cols) if s in h)
    fi = col('Freq'); s11 = col('dB(S(1,1))'); s21 = col('dB(S(2,1))')
    s31 = col('dB(S(3,1))'); s41 = col('dB(S(4,1))')
    p21 = col('ang_deg(S(2,1))'); p31 = col('ang_deg(S(3,1))')
    def metrics(r):
        phase = (r[p21] - r[p31] + 180) % 360 - 180
        v = {'f_GHz': r[fi], 'S11_dB': r[s11], 'S21_dB': r[s21],
             'S31_dB': r[s31], 'S41_dB': r[s41],
             'imbalance_dB': abs(r[s21] - r[s31]), 'phase_deg': phase}
        m = min(-15-r[s11], r[s21]+4, r[s31]+4, -20-r[s41],
                1-v['imbalance_dB'], 3-abs(abs(phase)-90))
        return v, m
    nominal = min(data, key=lambda r: abs(r[fi]-1.45))
    adaptive=list(csv.reader((folder/'Branchline1450_final_adaptive.csv').open(encoding='utf-8-sig')))
    direct={h:float(value) for h,value in zip(adaptive[0],adaptive[1])}
    direct_differences=[]
    for j,h in enumerate(cols):
        if h in direct: direct_differences.append(abs(nominal[j]-direct[h]))
    assert direct_differences and max(direct_differences)<.01, 'Adaptive/sweep disagreement'
    network=(folder/'Branchline1450_final.s4p').read_text()
    assert '# GHZ S RI R 50.000000' in network
    tokens=[]
    for line in network.splitlines():
        line=line.split('!')[0].strip()
        if line and not line.startswith('#'):tokens.extend(float(x) for x in line.split())
    assert len(tokens)==33*len(data)
    for k,r in enumerate(data):
        n=tokens[k*33:(k+1)*33]
        assert abs(n[0]-r[fi])<1e-8
        for port,ci in enumerate([s11,s21,s31,s41]):
            z=complex(n[1+8*port],n[2+8*port])
            assert abs(20*math.log10(abs(z))-r[ci])<1e-6, 'Touchstone/CSV disagreement'
    v, margin = metrics(nominal)
    bands = []; first = None
    evaluated = [metrics(r) for r in data]
    for i, (vals, m) in enumerate(evaluated):
        if m > 0 and first is None: first = i
        if first is not None and (m <= 0 or i == len(data)-1):
            last = i-1 if m <= 0 else i
            low = data[first][fi]; high = data[last][fi]
            if first > 0:
                f0 = data[first-1][fi]; m0 = evaluated[first-1][1]; m1 = evaluated[first][1]
                low = f0+(low-f0)*(-m0)/(m1-m0)
            if last+1 < len(data):
                f1 = data[last+1][fi]; m0 = evaluated[last][1]; m1 = evaluated[last+1][1]
                high += (f1-high)*m0/(m0-m1)
            bands.append({'low_GHz': low, 'high_GHz': high, 'BW_MHz': (high-low)*1000})
            first = None
    return {'state': 'exported', 'converged': 'Converged : Yes' in convergence,
            'last_deltaS': float(re.search(r'Current\s*:\s*(\S+)', convergence).group(1)),
            'adaptive_sweep_max_abs_difference':max(direct_differences),
            'touchstone_csv_magnitudes_agree':True,
            'nominal': v, 'passes_at_nominal': margin > 0,
            'S11_min_GHz': min(data, key=lambda r:r[s11])[fi],
            'S41_min_GHz': min(data, key=lambda r:r[s41])[fi], 'pass_bands': bands}

def termination_examples():
    # Touchstone 1 four-port RI file; parse all continuation lines.
    numbers = []
    for line in (baseline/'Branchline1450_final.s4p').read_text().splitlines():
        line = line.split('!')[0].strip()
        if not line or line.startswith('#'): continue
        numbers += [float(x) for x in line.split()]
    assert len(numbers) % 33 == 0
    rows = [numbers[i:i+33] for i in range(0,len(numbers),33)]
    row = min(rows,key=lambda r:abs(r[0]-1.45))
    # For N>=3 Touchstone data are row-major. Reciprocal data also symmetric.
    S = [[complex(row[1+2*(4*i+j)],row[2+2*(4*i+j)]) for j in range(4)] for i in range(4)]
    out = {}
    for gamma, name in [(0., 'matched_50ohm'), (1., 'ideal_open_at_reference_plane')]:
        # VNA connected to P1/P2; loads on P3/P4.
        M = [[(1 if i==j else 0)-S[i+2][j+2]*gamma for j in range(2)] for i in range(2)]
        det = M[0][0]*M[1][1]-M[0][1]*M[1][0]
        inv = [[M[1][1]/det,-M[0][1]/det],[-M[1][0]/det,M[0][0]/det]]
        b = [sum(inv[i][j]*S[j+2][0] for j in range(2)) for i in range(2)]
        loaded = [S[i][0]+sum(S[i][j+2]*gamma*b[j] for j in range(2)) for i in range(2)]
        out[name] = {'S11_dB':20*math.log10(abs(loaded[0])), 'S21_dB':20*math.log10(abs(loaded[1]))}
    out['limitation'] = 'Calculation from baseline simulated S matrix, not measurement. Actual open SMA phase and launches are not represented.'
    return out

out = {'baseline': summarize(baseline)}
for case in json.loads((runroot/'manifest.json').read_text())['cases']:
    out[case['name']] = {**case, **summarize(runroot/case['name'])}
out['termination_example'] = termination_examples()
(ROOT/'results.json').write_text(json.dumps(out,indent=2)+'\n',encoding='utf-8')
print(json.dumps(out, indent=2))
