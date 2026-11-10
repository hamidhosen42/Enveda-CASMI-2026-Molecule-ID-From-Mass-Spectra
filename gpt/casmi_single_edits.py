#!/usr/bin/env python3
"""Generate SINGLE-EDIT CASMI26 experiments. Each begins from original EE0_base.ipynb.
No two edits are combined. Use only after model/dataset version parity is verified.
"""
import argparse, json, pathlib, textwrap, hashlib

def txt(cell): return ''.join(cell['source'])
def put(cell,s):cell['source']=s.splitlines(keepends=True)
def repl(s,a,b):
    if s.count(a)!=1: raise AssertionError(f'Expected one match, found {s.count(a)} for {a[:50]!r}')
    return s.replace(a,b,1)

def edit(nb,variant):
    cells=nb['cells']
    if variant=='provenance_off_import':
        s=txt(cells[18]); start='import traceback\n'; anchor='final=pd.read_csv'
        assert s.startswith(start) and s.count(anchor)==1
        pos=s.index(anchor)
        core=s[len(start):pos]
        s=start+'if PROVENANCE:\n'+textwrap.indent(core,'    ')+"else:\n    PROVENANCE_REPORT={'status':'disabled_no_import'}\n\n"+s[pos:]
        put(cells[18],s)
    elif variant=='metric_dedup_fallback':
        s=txt(cells[21]);s=repl(s,
            "                    if s and s not in res:\n                        res.append(s)\n                        if len(res) >= 25: break",
            "                    if s and s not in res:\n                        _key = _to_k14(s)\n                        if not _key or _key in seen_k:\n                            continue\n                        seen_k.add(_key)\n                        res.append(s)\n                        if len(res) >= 25: break")
        put(cells[21],s)
    elif variant=='apex_exact_mass_gate':
        s=txt(cells[24]);s=repl(s,
            "queries.setdefault(mid, []).append(dict(mz=m, it=it, prec=prec, mode=mode, nm=nm))",
            "queries.setdefault(mid, []).append(dict(mz=m, it=it, prec=prec, mode=mode, nm=nm, adduct=adduct))")
        s=repl(s,"refs.append((mode, prec, mz_p[o], it_p[o], key, smi, nm))",
            "refs.append((mode, prec, mz_p[o], it_p[o], key, smi, nm, bool(pd.notna(row.get('exact_mass', None)))))")
        s=repl(s,"refs.append((mode, prec, mz_p[o], it_p[o], '', smi, nm))",
            "refs.append((mode, prec, mz_p[o], it_p[o], '', smi, nm, True))")
        s=repl(s,
            "                    cos, n_matched = calc_cosine(q_mz, q_it, ref[2], ref[3])",
            "                    # Gate only where both masses are scientifically grounded.\n"
            "                    # No penalty for records lacking verified exact-mass metadata.\n"
            "                    _ad_mass = {'[M+H]+': 1.007276, '[M-H]-': -1.007276,\n"
            "                                '[M+Na]+': 22.989218, '[M+NH4]+': 18.033823,\n"
            "                                '[M+K]+': 38.963158, '[M+Cl]-': 34.969402,\n"
            "                                '[M+CH2O2-H]-': 44.998201, '[M+HCOO]-': 44.998201}\n"
            "                    if ref[7] and q['adduct'] in _ad_mass and ref[6] > 0:\n"
            "                        _qm = q_prec - _ad_mass[q['adduct']]\n"
            "                        if abs(_qm-ref[6])/ref[6]*1e6 > 5.0:\n"
            "                            continue\n"
            "                    cos, n_matched = calc_cosine(q_mz, q_it, ref[2], ref[3])")
        put(cells[24],s)
    elif variant=='apex_two_spectra':
        s=txt(cells[24]);s=repl(s,"    import os, sys, glob, time, json, shutil, math",
                                "    import os, sys, glob, time, json, shutil, math, collections")
        s=repl(s,"            best_match = (0.0, 0, None)  # (cosine, n_peaks, smi)\n            for q in q_list:",
              "            best_match = (0.0, 0, None)  # (cosine, n_peaks, smi)\n"
              "            _replicates = collections.defaultdict(set)\n            for _qi, q in enumerate(q_list):")
        s=repl(s,"                    if n_matched >= K_PEAKS and cos > best_match[0]:",
              "                    if n_matched >= K_PEAKS and cos >= max(0.75, TAU-0.10):\n"
              "                        _replicates[ref[5]].add(_qi)\n"
              "                    if n_matched >= K_PEAKS and cos > best_match[0]:")
        s=repl(s,"            if match_smi is not None and best_cos >= TAU:",
                 "            if (match_smi is not None and best_cos >= TAU\n"
                 "                    and len(_replicates.get(match_smi, set())) >= 2):")
        put(cells[24],s)
    elif variant=='np_high_precision_gate':
        s=txt(cells[21]);s=repl(s,
           'if nr_r < nr_l and np_r == 1 and np_l == 0 and (sc_r > sc_l + _np_margin):',
           'if (nr_r < nr_l and np_r == 1 and np_l == 0 and (sc_r > sc_l + _np_margin)\n'
           '                        and br_r <= 3 and m_lib < 0.65):')
        put(cells[21],s)
    elif variant=='dual_known_adducts_only':
        s=txt(cells[25]);s=repl(s,
          "        pos = g[g['ionization_mode'] == 'positive']\n        neg = g[g['ionization_mode'] == 'negative']",
          "        pos = g[(g['ionization_mode'] == 'positive') & g['adduct'].isin(adduct_masses)]\n"
          "        neg = g[(g['ionization_mode'] == 'negative') & g['adduct'].isin(adduct_masses)]")
        put(cells[25],s)
    elif variant=='apex_metric_identity_replace':
        s=txt(cells[24]);s=repl(s,
          "                if match_smi in smis:\n                    new_smis = [match_smi] + [s for s in smis if s != match_smi]\n                    promoted_count += int(smis[0] != match_smi)\n                else:\n                    new_smis = ([match_smi] + smis)[:25]\n                    promoted_count += 1",
          "                from rdkit import Chem\n"
          "                from rdkit.Chem.MolStandardize import rdMolStandardize\n"
          "                _taut = rdMolStandardize.TautomerEnumerator()\n"
          "                def _key(s):\n"
          "                    m = Chem.MolFromSmiles(s)\n"
          "                    if m is None: return None\n"
          "                    Chem.RemoveStereochemistry(m)\n"
          "                    return Chem.MolToInchiKey(_taut.Canonicalize(m))[:14]\n"
          "                _k = _key(match_smi)\n"
          "                if _k:\n"
          "                    new_smis = [match_smi]\n"
          "                    _seen = {_k}\n"
          "                    for _candidate in smis:\n"
          "                        _c = _key(_candidate)\n"
          "                        if _c and _c not in _seen:\n"
          "                            new_smis.append(_candidate)\n"
          "                            _seen.add(_c)\n"
          "                    new_smis = new_smis[:25]\n"
          "                    promoted_count += int(smis[0] != match_smi)")
        put(cells[24],s)
    else:raise KeyError(variant)
    for i,c in enumerate(cells):
        if c['cell_type']=='code':compile(txt(c),f'cell_{i}','exec')


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--source',required=True,type=pathlib.Path)
    p.add_argument('--outdir',required=True,type=pathlib.Path)
    a=p.parse_args();a.outdir.mkdir(parents=True,exist_ok=True)
    variants=['provenance_off_import','metric_dedup_fallback','apex_exact_mass_gate',
              'apex_two_spectra','np_high_precision_gate','apex_metric_identity_replace',
              'dual_known_adducts_only']
    for variant in variants:
        nb=json.loads(a.source.read_text());edit(nb,variant)
        name=a.outdir / (variant+'.ipynb');name.write_text(json.dumps(nb,ensure_ascii=False,indent=1))
        print(name.name,hashlib.sha256(name.read_bytes()).hexdigest()[:16])
if __name__=='__main__':main()
