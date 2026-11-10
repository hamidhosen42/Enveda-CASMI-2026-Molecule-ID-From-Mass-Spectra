#!/usr/bin/env python3
"""Reproducible CASMI26 EE0 notebook audit: prepare, patch, and rank reports.

Intended environment: Kaggle offline notebook with pandas, pyarrow, RDKit, numpy.
The source notebook is never modified. The patched notebook is OFFLINE VALIDATION ONLY.
"""
from __future__ import annotations
import argparse, ast, base64, collections, hashlib, json, os, pathlib, sys
from dataclasses import dataclass
from typing import Sequence


def sha256(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def official_key(smi: str) -> str | None:
    """Match the frozen notebook's metric identity: remove stereo then tautomer canonicalization."""
    from rdkit import Chem, RDLogger
    from rdkit.Chem.MolStandardize import rdMolStandardize
    RDLogger.DisableLog('rdApp.*')
    if not isinstance(smi, str) or not smi:
        return None
    try:
        m = Chem.MolFromSmiles(smi)
        if m is None:
            return None
        Chem.RemoveStereochemistry(m)
        return Chem.MolToInchiKey(rdMolStandardize.TautomerEnumerator().Canonicalize(m))[:14]
    except (ValueError, RuntimeError, TypeError):
        return None


def _get_source(cell):
    return ''.join(cell['source'])


def _put_source(cell, text):
    cell['source'] = text.splitlines(keepends=True)


def _replace_once(text: str, old: str, new: str, context: str) -> str:
    if text.count(old) != 1:
        raise ValueError(f'Expected exactly one {context} occurrence, found {text.count(old)}')
    return text.replace(old, new, 1)


def patch_notebook(source: pathlib.Path, target: pathlib.Path, validation_dir: str):
    """Produce a validation-only notebook; patch pinned frozen sources and hashes consistently."""
    nb = json.loads(source.read_text())
    assert len(nb['cells']) == 32 and nb['cells'][12]['cell_type'] == 'code'
    c6 = _get_source(nb['cells'][6])
    c6 = _replace_once(c6, "assert COMP is not None, 'Attach the competition data (enveda-CASMI26-molecule-id-mass-spectra)'",
        "assert COMP is not None, 'Attach the competition data (enveda-CASMI26-molecule-id-mass-spectra)'\n"
        "COMP = pathlib.Path(os.environ['CASMI_VALIDATION_COMP']) if 'CASMI_VALIDATION_COMP' in os.environ else COMP\n"
        "assert all((COMP / name).is_file() for name in ('train.parquet','test.parquet','sample_submission.csv'))",
        'outer COMP path')
    # 'pathlib' isn't imported as a module in cell 6; use its existing Path symbol.
    c6 = c6.replace("COMP = pathlib.Path(os.environ['CASMI_VALIDATION_COMP'])", "COMP = Path(os.environ['CASMI_VALIDATION_COMP'])")
    c6 = "os.environ['CASMI_VALIDATION_COMP'] = " + repr(validation_dir) + "\n" + c6
    _put_source(nb['cells'][6], c6)

    c12 = _get_source(nb['cells'][12]); tree=ast.parse(c12)
    old_b64 = old_sha = None
    for nd in tree.body:
        if isinstance(nd, ast.Assign) and len(nd.targets)==1 and isinstance(nd.targets[0],ast.Name):
            if nd.targets[0].id == 'FROZEN_B64': old_b64 = ast.literal_eval(nd.value)
            if nd.targets[0].id == 'FROZEN_SHA256': old_sha = ast.literal_eval(nd.value)
    if not old_b64 or not old_sha:
        raise ValueError('Frozen source not found')
    frozen = json.loads(base64.b64decode(old_b64))
    f4 = _get_source(frozen['cells'][4])
    f4 = _replace_once(f4, 'DATA = locate_data_dir()',
            "DATA = Path(os.environ['CASMI_VALIDATION_COMP']) if os.environ.get('CASMI_VALIDATION_COMP') else locate_data_dir()",
            'frozen cell 4 DATA')
    _put_source(frozen['cells'][4], f4)
    f26 = _get_source(frozen['cells'][26])
    f26 = _replace_once(f26,"COMP = os.path.dirname(find('test.parquet'))",
           "COMP = os.environ.get('CASMI_VALIDATION_COMP', os.path.dirname(find('test.parquet')))",
           'frozen cell 26 COMP')
    _put_source(frozen['cells'][26], f26)
    f28 = _get_source(frozen['cells'][28])
    f28 = _replace_once(f28,
         "    assert comp in {f'/kaggle/input/{slug}', f'/kaggle/input/competitions/{slug}'}",
         "    if os.environ.get('CASMI_VALIDATION_COMP'):\n"
         "        assert comp == os.path.realpath(os.environ['CASMI_VALIDATION_COMP'])\n"
         "    else:\n"
         "        assert comp in {f'/kaggle/input/{slug}', f'/kaggle/input/competitions/{slug}'}",
         'frozen preflight')
    _put_source(frozen['cells'][28],f28)
    new_bytes=json.dumps(frozen, ensure_ascii=False, separators=(',',':')).encode('utf-8')
    new_b64=base64.b64encode(new_bytes).decode()
    new_sha=sha256(new_bytes)
    # Replace only the full literal's content, preserving other module payloads untouched.
    c12=_replace_once(c12, 'FROZEN_SHA256 = '+repr(old_sha), 'FROZEN_SHA256 = '+repr(new_sha), 'frozen sha')
    c12=_replace_once(c12, 'FROZEN_B64 = '+repr(old_b64), 'FROZEN_B64 = '+repr(new_b64), 'frozen b64')
    _put_source(nb['cells'][12], c12)

    # Validation must read pseudo-query spectra, not the original mounted dummy test.
    for ci in (24,25):
        s=_get_source(nb['cells'][ci])
        if ci==24:
            s=_replace_once(s,
                "    test_paths = sorted(glob.glob(inp + '/**/test.parquet', recursive=True),\n                       key=lambda p: ('mass-spectra' not in p.lower(), len(p)))",
                "    test_paths = [str(COMP / 'test.parquet')]", 'APEX query file')
        else:
            s=_replace_once(s,
                "    test_paths = sorted(glob.glob(inp + '/**/test.parquet', recursive=True),\n                        key=lambda p: ('mass-spectra' not in p.lower(), len(p)))",
                "    test_paths = [str(COMP / 'test.parquet')]", 'dual query file')
        _put_source(nb['cells'][ci],s)
    # Snapshot after each overlay without changing its behavior.
    for ci,name in [(16,'audit_after_physical.csv'),(18,'audit_after_provenance.csv'),
                    (21,'audit_after_merge.csv'),(23,'audit_after_mass.csv'),
                    (24,'audit_after_apex.csv'),(25,'audit_after_dual.csv')]:
        s=_get_source(nb['cells'][ci])
        s += f"\nshutil.copyfile(ROOT / 'submission.csv', ROOT / {name!r})\n"
        if ci==25: # cell25 has local import inside function; still outer shutil from cells 6/21
            pass
        _put_source(nb['cells'][ci],s)
    for ci,c in enumerate(nb['cells']):
        if c['cell_type']=='code': compile(_get_source(c),f'val_cell_{ci}','exec')
    target.write_text(json.dumps(nb,ensure_ascii=False,indent=1))
    print(json.dumps({'validation_notebook':str(target),'frozen_sha256':new_sha,
                      'original_sha256':sha256(source.read_bytes()), 'patched_sha256':sha256(target.read_bytes()),
                      'warning':'Never submit this modified, labelled-training pseudo-test notebook.'},indent=2))


def prepare(source_dir:pathlib.Path, output:pathlib.Path, n:int, seed:int, allow_non_np:bool):
    """Create a pseudo-test from timsTOF natural products and drop all selected IDs from train spectra."""
    import numpy as np, pandas as pd
    import rdkit
    if rdkit.__version__ != '2026.03.3':
        print('WARNING: RDKit',rdkit.__version__,'differs from competition scoring 2026.03.3; install attached official wheel before building validation labels.',file=sys.stderr)
    import pyarrow as pa, pyarrow.compute as pc, pyarrow.parquet as pq
    from pyarrow import parquet as pq
    output.mkdir(parents=True,exist_ok=True)
    original_train=source_dir/'train.parquet'; original_test=source_dir/'test.parquet'
    schema=pq.read_schema(original_train)
    cols=set(schema.names)
    if not {'inchikey14','normalized_smiles'} <= cols:
        raise ValueError('Training table needs inchikey14 and normalized_smiles; inspect dataset schema first')
    src_col=next((x for x in ('ingest_lib','source_library','source') if x in cols),None)
    ins_col=next((x for x in ('instrument_type','instrument') if x in cols),None)
    md_cols=['inchikey14','normalized_smiles']+[x for x in (src_col,ins_col) if x]
    meta=pq.read_table(original_train,columns=list(dict.fromkeys(md_cols))).to_pandas()
    meta=meta[meta.inchikey14.notna() & meta.normalized_smiles.notna()].copy()
    meta['key']=meta.inchikey14.astype(str).str[:14]
    mask=pd.Series(True,index=meta.index)
    if src_col:
        mask &= meta[src_col].astype(str).str.contains('enveda.np|natural.product',case=False,regex=True)
    if ins_col:
        mask &= meta[ins_col].astype(str).str.contains('timstof|tims.tof|bruker',case=False,regex=True)
    eligible=meta.loc[mask]
    if eligible.key.nunique() < n:
        if not allow_non_np:
            raise RuntimeError(f'Only {eligible.key.nunique()} matched timsTOF NP identities. '
                               'Set --allow-non-np only if you accept an intentionally weaker validation domain.')
        eligible=meta
    # Prefer >=2 spectra per molecule; reject ambiguous label identities.
    grouped=eligible.groupby('key',sort=True)
    good=[]
    for key,part in grouped:
        if len(part)<2: continue
        s=str(part.normalized_smiles.iloc[0]); mk=official_key(s)
        if mk != key: continue
        good.append((key,s,len(part)))
    if len(good)<n:
        raise RuntimeError(f'Only {len(good)} eligible molecules with >=2 spectra and canonical keys (requested {n})')
    rng=np.random.default_rng(seed)
    ix=rng.choice(len(good),size=n,replace=False)
    chosen=[good[int(i)] for i in ix]
    mapping={k:'VAL_'+hashlib.sha1(k.encode()).hexdigest()[:12] for k,_,_ in chosen}
    truth=pd.DataFrame([{'molecule_id':mapping[k],'normalized_smiles':s,'inchikey14':k,'n_source_spectra':cnt}
                       for k,s,cnt in chosen]).sort_values('molecule_id').reset_index(drop=True)
    truth.to_csv(output/'val_truth.csv',index=False)
    keys=pa.array(list(mapping.keys()),type=pa.string())
    test_schema=pq.read_schema(original_test)
    # Some schema columns (e.g. molecule_id) are test-only and must be synthesized.
    train_writer=pq.ParquetWriter(output/'train.parquet',schema,compression='zstd')
    val_writer=pq.ParquetWriter(output/'test.parquet',test_schema,compression='zstd')
    selected_rows=0; excluded_rows=0; stream_row=0
    try:
        for batch in pq.ParquetFile(original_train).iter_batches(batch_size=16384):
            tab=pa.Table.from_batches([batch]); k=pc.utf8_slice_codeunits(pc.cast(tab['inchikey14'],pa.string()),0,14)
            hold=pc.fill_null(pc.is_in(k,value_set=keys),False)
            keep=tab.filter(pc.invert(hold))
            if keep.num_rows: train_writer.write_table(keep)
            selected=tab.filter(hold)
            if selected.num_rows:
                df=selected.to_pandas()
                mid=df['inchikey14'].astype(str).str[:14].map(mapping)
                output_arrays=[]
                for field in test_schema:
                    if field.name=='molecule_id': values=mid.tolist()
                    elif field.name=='spectrum_id':
                        values=['VALSPEC_'+str(x).zfill(10) for x in range(stream_row,stream_row+len(df))]
                    elif field.name in df.columns: values=df[field.name].tolist()
                    else: raise ValueError(f'Missing test query column {field.name!r} in train. Cannot synthesize!')
                    output_arrays.append(pa.array(values,type=field.type,from_pandas=True))
                vt=pa.Table.from_arrays(output_arrays,schema=test_schema)
                val_writer.write_table(vt);selected_rows += len(df)
                stream_row+=len(df)
            excluded_rows+=int(selected.num_rows)
    finally:
        train_writer.close();val_writer.close()
    if selected_rows==0: raise RuntimeError('No heldout rows constructed')
    sm=pd.DataFrame({'molecule_id':truth.molecule_id,'smiles':'CCO'})
    sm.to_csv(output/'sample_submission.csv',index=False)
    manifest={'status':'prepared','selected_molecules':n,'selected_spectra':selected_rows,'train_rows_removed':excluded_rows,
              'seed':seed,'source_filter':src_col,'instrument_filter':ins_col,'validation_type':
              'train-spectrum-removed, not pretrained-model-disjoint; model weights and public indexed pools may contain target identities',
              'train_sha256':sha256(original_train.read_bytes()) if original_train.stat().st_size<200e6 else None,
              'target_ids':sorted(mapping.values())}
    (output/'validation_manifest.json').write_text(json.dumps(manifest,indent=2))
    print(json.dumps({k:v for k,v in manifest.items() if k!='target_ids'},indent=2))


@dataclass
class Stage:
    label: str
    path: pathlib.Path


def rank_table(work:pathlib.Path, truth_path:pathlib.Path, out_path:pathlib.Path):
    import pandas as pd,numpy as np
    import rdkit
    if rdkit.__version__ != '2026.03.3':
        print('WARNING: RDKit',rdkit.__version__,'is not the official competition metric version 2026.03.3.',file=sys.stderr)
    t=pd.read_csv(truth_path,dtype=str,keep_default_na=False)
    if not {'molecule_id','normalized_smiles'} <= set(t.columns):raise ValueError('Truth needs molecule_id, normalized_smiles')
    t['truth_key']=t.normalized_smiles.map(official_key)
    if t.truth_key.isna().any():raise ValueError('Invalid SMILES in label file')
    keys=dict(zip(t.molecule_id,t.truth_key))
    stages=[Stage(label,work/name) for label,name in [
        ('Frozen baseline','submission_baseline0465.csv'),
        ('Neural V1','variants/submission_V1.csv'),('Neural V2','variants/submission_V2.csv'),
        ('CUSTOM','variants/submission_CUSTOM.csv'),('Physical V2','audit_after_physical.csv'),
        ('Provenance','audit_after_provenance.csv'),('Merge + priors + dedup','audit_after_merge.csv'),
        ('Mass rank-1','audit_after_mass.csv'),('APEX external libraries','audit_after_apex.csv'),
        ('Dual-mode mass guard','audit_after_dual.csv'),('Final','submission.csv')]]
    candidates={}; used=[]
    for s in stages:
        if not s.path.is_file():continue
        f=pd.read_csv(s.path,dtype=str,keep_default_na=False)
        if not {'molecule_id','smiles'} <= set(f.columns):raise ValueError(f'Malformed stage: {s.path}')
        if f.molecule_id.duplicated().any():raise ValueError(f'Duplicate molecule IDs in {s.path}')
        ids=set(f.molecule_id)
        if ids!=set(keys):
            print(f'[SKIP] {s.label}: {len(ids&set(keys))}/{len(keys)} target IDs; mismatched test',file=sys.stderr)
            continue
        if not set(map(len,f.smiles.str.split(';'))).issubset(set(range(1,26))):
            raise ValueError(f'Wrong candidate count in {s.path}')
        c={str(mid):str(smiles).split(';') for mid,smiles in f[['molecule_id','smiles']].itertuples(index=False,name=None)}
        candidates[s.label]=c;used.append(s.label)
    if not used: raise ValueError('No matching stage CSVs. Run patched full validation notebook first.')
    memo={}
    def key_of(s):
        if s not in memo:memo[s]=official_key(s)
        return memo[s]
    ranks={}
    for stage in used:
        ranks[stage]={mid:next((i for i,s in enumerate(candidates[stage][mid][:25],1) if key_of(s)==key),0)
                      for mid,key in keys.items()}
    N=len(keys)
    rows=[];decisions=[]
    for i,stage in enumerate(used):
        now=ranks[stage]; prev=ranks[used[i-1]] if i else None
        contributions=np.asarray([1.0/now[mid] if now[mid] else 0.0 for mid in keys])
        if prev:
            pc=np.asarray([1.0/prev[mid] if prev[mid] else 0.0 for mid in keys])
            delta=contributions-pc
            changes=[mid for mid in keys if candidates[used[i-1]][mid][0] != candidates[stage][mid][0]]
            right=sum(now[mid]==1 and prev[mid]!=1 for mid in changes)
            wrong=sum(prev[mid]==1 and now[mid]!=1 for mid in changes)
            true_added=sum(prev[mid]==0 and now[mid]>0 for mid in keys)
            true_lost=sum(prev[mid]>0 and now[mid]==0 for mid in keys)
        else:
            delta=np.zeros(N);changes=[];right=wrong=true_added=true_lost=0
        rows.append(dict(stage=stage,N=N,mrr25=float(contributions.mean()),top1=int((contributions==1).sum()),
            recall25=int((contributions>0).sum()),delta_mrr=float(delta.mean()),
            rank1_changes=len(changes),rank1_corrected=right,rank1_broken=wrong,
            net_top1=right-wrong,truth_added=true_added,truth_lost=true_lost))
        for mid in changes:
            old=used[i-1]
            decisions.append(dict(stage=stage,molecule_id=mid,rank_before=prev[mid],rank_after=now[mid],
                   top_before=candidates[old][mid][0],top_after=candidates[stage][mid][0],
                   gain=(1/now[mid] if now[mid] else 0.)-(1/prev[mid] if prev[mid] else 0.),
                   fixed_top1=int(now[mid]==1 and prev[mid]!=1),broken_top1=int(prev[mid]==1 and now[mid]!=1)))
    out_path.mkdir(parents=True,exist_ok=True)
    pd.DataFrame(rows).to_csv(out_path/'stage_metrics.csv',index=False)
    pd.DataFrame(decisions).to_csv(out_path/'rank1_decisions.csv',index=False)
    # Paired bootstrap on first vs last; intended as an uncertainty descriptor, not hidden-LB guarantee.
    if len(used)>1:
        rng=np.random.default_rng(2026); first,last=ranks[used[0]],ranks[used[-1]]
        diff=np.asarray([(1/last[mid] if last[mid] else 0.)-(1/first[mid] if first[mid] else 0.) for mid in keys])
        boot=np.asarray([diff[rng.integers(0,N,N)].mean() for _ in range(2000)])
        (out_path/'paired_bootstrap.json').write_text(json.dumps(dict(n=N,delta_mrr=float(diff.mean()),
            ci95=[float(x) for x in np.quantile(boot,[.025,.975])],note='Not an estimate of leaderboard gain'),indent=2))
    # Make rerun failures or skipped overlays obvious.
    receipts=['execution_receipt.json','frozen_run_info.json','spectral_parallax_report.json',
              'merge_report.json','v8_report.json','apex_extlib_audit.json','e004_verification.json']
    audit={}
    for name in receipts:
        p=work/name
        if p.is_file():
            try:audit[name]=json.loads(p.read_text())
            except Exception as e:audit[name]={'json_error':repr(e)}
        else:audit[name]={'missing':True}
    (out_path/'stage_receipts.json').write_text(json.dumps(audit,indent=2,default=str))
    print(pd.DataFrame(rows).to_string(index=False))
    print('Wrote',out_path/'stage_metrics.csv',out_path/'rank1_decisions.csv')


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    sp=ap.add_subparsers(dest='cmd',required=True)
    p=sp.add_parser('patch');p.add_argument('--source',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,required=True);p.add_argument('--validation-dir',default='/kaggle/working/casmi_val_comp')
    p=sp.add_parser('prepare');p.add_argument('--comp',type=pathlib.Path,required=True);p.add_argument('--output',type=pathlib.Path,default=pathlib.Path('/kaggle/working/casmi_val_comp'));p.add_argument('--n',type=int,default=120);p.add_argument('--seed',type=int,default=2026);p.add_argument('--allow-non-np',action='store_true')
    p=sp.add_parser('report');p.add_argument('--work',type=pathlib.Path,default=pathlib.Path('/kaggle/working'));p.add_argument('--truth',type=pathlib.Path,default=pathlib.Path('/kaggle/working/casmi_val_comp/val_truth.csv'));p.add_argument('--output',type=pathlib.Path,default=pathlib.Path('/kaggle/working/casmi_audit_report'))
    a=ap.parse_args()
    if a.cmd=='patch':patch_notebook(a.source,a.output,a.validation_dir)
    elif a.cmd=='prepare':prepare(a.comp,a.output,a.n,a.seed,a.allow_non_np)
    elif a.cmd=='report':rank_table(a.work,a.truth,a.output)


if __name__=='__main__':main()
