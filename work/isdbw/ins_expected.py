"""Expected insertion fires on cohort C for the CPU parity smoke, with the cell's semantics: lists = XIW3 order (after its rank-1 swap);
X = best library isomer hit (experiment/runs/ISDBR/isdbr_cohort.json, top 15) whose key is neither a standard nor a metric key of a list
member; fire if cos >= 0.4, cos >= in-list best (isdbw_cohort cosines, 4 decimals) + 0.2, >= 3 matched peaks. Molecules whose top 15
hits are all list keys are 'unknown' (the cell may find a hit further down). -> work/isdbw/ins_expected.json
usage: .venv/bin/python work/isdbw/ins_expected.py"""
import json, os
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..'))
os.environ.setdefault('ISDB_COHORT', 'experiment/runs/ISDBW/isdbw_cohort.json')
src = open('work/isdbw/eval_isdbr.py').read().split("print('\\nrule")[0]
ns = {'__file__': os.path.abspath('work/isdbw/eval_isdbr.py')}
exec(compile(src, 'eval_isdbr', 'exec'), ns)
AB, R, X3, isdb_col, adduct = ns['AB'], ns['R'], ns['X3'], ns['isdb_col'], ns['adduct']
T, MG, KMIN = 0.4, 0.2, 3
fires, unknown = {}, []
for m in AB:
    if m not in R or not adduct(R[m]):
        continue
    a = adduct(R[m]); K = set(R[m]['list_std']) | set(AB[m]['keys'][:25])
    c0 = isdb_col(m) or []
    inbest = max([v for v in c0 if v is not None] or [0.0])
    x = next((t for t in a['top'] if t[0] not in K), None)
    if x is None:
        if a['top']:
            unknown.append(m)
        continue
    k, v, nn, s = x
    if v >= T and v >= inbest + MG and nn >= KMIN:
        fires[m] = [k, v, nn, inbest]
json.dump(dict(fires=fires, unknown=unknown, order={m: X3[m] for m in AB}), open('work/isdbw/ins_expected.json', 'w'))
print('expected fires', len(fires), '| unknown', len(unknown), unknown[:10])
