"""Offline copy of the EB2 final layer (mass prior cell + Variant M cell), parameterised, for replay runs.

rebuild(run_dir, **params) -> {molecule_id: [smiles...]} from the run's own files:
  variants/submission_V2.csv, variants/submission_CUSTOM.csv, neural_candidate_features.parquet (the 0.5/0.5 ensemble),
  outsider_neural_features.parquet, submission.csv (its rank 1 = the fragment-check leader p[0], see below), the panel
  test.parquet (mass prior) and pool_popularity.csv (documentation prior).
Rank 1 of the Variant M output is always p[0] (p[0] != v[0] -> p[0]; else c[0] == v[0] == p[0], same w_top), and the
dedup keeps the first entry, so the final file's rank 1 gives p[0] back.
Default params reproduce EB2; check with `python remerge.py <run_dir>`.
"""
import os, sys
from functools import lru_cache
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.abspath(os.path.join(HERE, "..", ".."))
POP_CSV = os.path.join(PROJ, "external/datasets/dmitriigluzdov__casmi26-pubchem-popularity-prior/pool_popularity.csv")
DEFAULT = dict(POP_W=0.10, SPEC_W=0.05, NP_W=0.02, LIB_HIT_GATE=0.87, W_BASE=1.0, W_NEUR=0.75, OFFSET=3.0, PIN_OLD_LEADER=True,
               MASS_ON=True, MASS_CENTER=-0.4, MASS_FREE=3.0, MASS_FULL=8.0, MASS_W=0.15, LEADER="physical")
_ADD = {'[M+H]+': (1.007276, 1), '[M-H]-': (-1.007276, 1), '[M+Na]+': (22.989218, 1), '[M+NH4]+': (18.033823, 1),
        '[M+K]+': (38.963158, 1), '[M+CH2O2-H]-': (44.998201, 1), '[M+Cl]-': (34.969402, 1),
        '[M-H2O+H]+': (1.007276 - 18.010565, 1), '[M-2H2O+H]+': (1.007276 - 2 * 18.010565, 1),
        '[2M+H]+': (1.007276, 2), '[2M+Na]+': (22.989218, 2), '[2M-H]-': (-1.007276, 2)}
_POP = None


def pop_tables():
    global _POP
    if _POP is None:
        p = pd.read_csv(POP_CSV, usecols=['inchikey14', 'pop', 'src_spectral_library', 'np_coconut', 'np_lotus', 'src_natural_product'])
        _POP = (dict(zip(p.inchikey14, p['pop'])), dict(zip(p.inchikey14, p.src_spectral_library)),
                dict(zip(p.inchikey14, (p.np_coconut | p.np_lotus | p.src_natural_product).astype(int))))
    return _POP


@lru_cache(maxsize=None)
def _k14_rdkit(s):
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    try:
        m = Chem.MolFromSmiles(str(s))
        if m is None:
            return ''
        Chem.RemoveStereochemistry(m)
        return Chem.MolToInchiKey(rdMolStandardize.TautomerEnumerator().Canonicalize(m))[:14]
    except Exception:
        return ''


@lru_cache(maxsize=None)
def _exact(s):
    from rdkit import Chem
    from rdkit.Chem import Descriptors
    m = Chem.MolFromSmiles(s)
    return float(Descriptors.ExactMolWt(m)) if m is not None else None


class Run:
    def __init__(self, run_dir, test_parquet=None):
        self.d = run_dir
        rd = lambda f: pd.read_csv(os.path.join(run_dir, f), dtype=str, keep_default_na=False)
        self.v2, self.cu, self.final = rd("variants/submission_V2.csv"), rd("variants/submission_CUSTOM.csv"), rd("submission.csv")
        self.ids = self.cu.molecule_id.tolist()
        self.nf = pd.read_parquet(os.path.join(run_dir, "neural_candidate_features.parquet"))
        op = os.path.join(run_dir, "outsider_neural_features.parquet")
        self.of = pd.read_parquet(op) if os.path.exists(op) else None
        self.idmap = {}
        for f in (self.nf, self.of):
            if f is not None:
                self.idmap.update({s: k for s, k in zip(f.smiles, f.metric_key) if isinstance(k, str)})
        self.lib = {str(m): float(v) for m, v in self.nf.groupby('molecule_id', sort=False).library_max.max().items()}
        self.out_by = {}
        if self.of is not None and len(self.of):
            sc = pd.to_numeric(self.of.neural_score, errors='coerce')
            o = self.of[self.of.neural_ok.astype(bool) & np.isfinite(sc)].assign(_s=sc)
            for m, g in o.groupby('molecule_id', sort=False):
                self.out_by[str(m)] = g.sort_values('_s', ascending=False, kind='stable').smiles.astype(str).tolist()
        self.ev = {}
        for mid, g in self.nf.groupby('molecule_id', sort=False):
            order = np.argsort(-g['neural_score'].to_numpy(), kind='stable')
            nr = np.empty(len(g), dtype=int); nr[order] = np.arange(1, len(g) + 1)
            self.ev[str(mid)] = {s: (int(br), int(r), mk if (isinstance(mk, str) and len(mk) == 14) else self.k14(s))
                                 for s, br, r, mk in zip(g.smiles, g.baseline_rank, nr, g.metric_key)}
        tp = test_parquet or os.path.join(HERE, "panel", "replay_test.parquet")
        eq = pd.read_parquet(tp, columns=['molecule_id', 'precursor_mz', 'adduct'])
        ad = eq.adduct.astype(str).map(lambda a: _ADD.get(a, (np.nan, 1)))
        eq['nm'] = (pd.to_numeric(eq.precursor_mz, errors='coerce') - ad.map(lambda t: t[0])) / ad.map(lambda t: t[1])
        eq = eq[np.isfinite(eq.nm) & (eq.nm > 50)]
        self.nm = {str(k): float(v) for k, v in eq.groupby('molecule_id').nm.median().items()}
        self.lists = {}
        for f in (self.cu, self.v2, self.final):
            for m, s in f.itertuples(index=False):
                self.lists.setdefault(str(m), set()).update(x for x in s.split(';') if x)

    def k14(self, s):
        k = self.idmap.get(s)
        return k if isinstance(k, str) and k else _k14_rdkit(s)

    def mass_pen(self, P):
        pen = {}
        if not P['MASS_ON']:
            return pen
        for mid, smis in self.lists.items():
            nm = self.nm.get(mid)
            if not nm:
                continue
            d = {}
            for s in smis:
                m = _exact(s)
                if m is None:
                    continue
                x = abs((m - nm) / nm * 1e6 - P['MASS_CENTER'])
                if x > P['MASS_FREE']:
                    d[s] = -P['MASS_W'] * min(1.0, (x - P['MASS_FREE']) / (P['MASS_FULL'] - P['MASS_FREE']))
            if d:
                pen[mid] = d
        return pen

    def rebuild(self, **kw):
        P = dict(DEFAULT, **kw)
        pop_map, spec_map, np_map = pop_tables()
        mp_all = self.mass_pen(P)
        out = {}
        for mid, fs, vs, cs in zip(self.ids, self.final.smiles, self.v2.smiles, self.cu.smiles):
            f, v, c = fs.split(';'), vs.split(';'), cs.split(';')
            p0 = f[0] if P['LEADER'] == 'physical' else c[0]
            if p0 != v[0]:
                leader, rest = p0, [s for s in c if s != p0]
            else:
                leader, rest = c[0], c[1:]
            ci = self.ev.get(mid, {})
            lib_hit = self.lib.get(mid, 0.0) >= P['LIB_HIT_GATE']
            if rest and ci:
                mp = mp_all.get(mid, {})
                def sc(s):
                    if s in ci:
                        br, nr, k = ci[s]
                        return (P['W_BASE'] / (P['OFFSET'] + br) + P['W_NEUR'] / (P['OFFSET'] + nr)
                                + P['POP_W'] * float(pop_map.get(k, 0.0)) / 20.0
                                + (P['SPEC_W'] if lib_hit else 0.0) * float(spec_map.get(k, 0.0)) + P['NP_W'] * float(np_map.get(k, 0.0)))
                    idx = c.index(s) if s in c else 25
                    return 1.0 / (3.0 + idx + 1)
                rest.sort(key=lambda s: sc(s) + mp.get(s, 0.0), reverse=True)
            if P['PIN_OLD_LEADER'] and p0 != v[0] and v[0] in rest and rest[0] != v[0]:
                rest = [v[0]] + [x for x in rest if x != v[0]]
            prim = [leader] + rest
            seen, res = set(), []
            for s in prim:
                if not s:
                    continue
                k = self.k14(s)
                if not k or k not in seen:
                    if k:
                        seen.add(k)
                    res.append(s)
                    if len(res) >= 25:
                        break
            if len(res) < 25:
                for extra in (cs, vs):
                    for s in extra.split(';'):
                        if not s or s in res:
                            continue
                        k = self.k14(s)
                        if not k or k not in seen:
                            if k:
                                seen.add(k)
                            res.append(s)
                            if len(res) >= 25:
                                break
                    if len(res) >= 25:
                        break
            if len(res) < 25:
                for s in self.out_by.get(mid, []):
                    if s in res:
                        continue
                    k = self.k14(s)
                    if not k or k in seen:
                        continue
                    seen.add(k); res.append(s)
                    if len(res) >= 25:
                        break
            if len(res) < 25:
                for extra in (prim, c, v):
                    for s in extra:
                        if s and s not in res:
                            res.append(s)
                            if len(res) >= 25:
                                break
                    if len(res) >= 25:
                        break
            out[mid] = res[:25]
        return out


if __name__ == "__main__":
    R = Run(sys.argv[1], sys.argv[2] if len(sys.argv) > 2 else None)
    got = R.rebuild()
    ref = dict(zip(R.final.molecule_id, R.final.smiles.str.split(';')))
    same = sum(got[m] == ref[m] for m in R.ids)
    print(f"default params reproduce {same}/{len(R.ids)} final lists")
