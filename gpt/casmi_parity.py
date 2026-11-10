#!/usr/bin/env python3
"""Kaggle offline: capture deterministic CASMI26 model/dataset fingerprints and outputs.
Run on each notebook (reference and experiment) and diff JSON reports before scoring.
"""
import argparse, hashlib, json, os, pathlib, platform, subprocess

def digest(path):
    p=pathlib.Path(path)
    h=hashlib.sha256()
    with p.open('rb') as f:
        for chunk in iter(lambda:f.read(8<<20),b''):h.update(chunk)
    return dict(path=str(p),size=p.stat().st_size,sha256=h.hexdigest())

def main():
    a=argparse.ArgumentParser();a.add_argument('--input',default='/kaggle/input');a.add_argument('--work',default='/kaggle/working');a.add_argument('--output',default='/kaggle/working/casmi_parity.json');ar=a.parse_args()
    inp=pathlib.Path(ar.input);work=pathlib.Path(ar.work)
    out={'python':platform.python_version(),'env':{k:os.getenv(k) for k in ['KAGGLE_IS_COMPETITION_RERUN','CASMI_VALIDATION_COMP']},'gpu':'unavailable',
         'model_bundles':[],'external_data_files':[], 'run_outputs':{}}
    try:out['gpu']=subprocess.check_output(['nvidia-smi','--query-gpu=name','--format=csv,noheader'],text=True,timeout=20).strip()
    except Exception:pass
    for p in sorted(inp.rglob('final_model.pt'),key=str):
        rec=digest(p)
        for name in ['config.json','config_used.json','features.py','model.py']:
            q=p.parent/name
            if q.is_file():rec[name]=digest(q)
        out['model_bundles'].append(rec)
    for globpat in ['train.parquet','test.parquet','sample_submission.csv','pool_popularity.csv','candidates_lotus.parquet','ext_meta.parquet','ext_mz.npy','ext_in.npy','ext_mass.parquet','spectra.parquet']:
        for p in sorted(inp.rglob(globpat),key=str):
            rec={'path':str(p),'size':p.stat().st_size,'name':p.name}
            if p.stat().st_size < (64<<20):rec['sha256']=digest(p)['sha256']
            else:
                with p.open('rb') as f:
                    head=f.read(4<<20);f.seek(max(0,p.stat().st_size-(4<<20)));tail=f.read(4<<20)
                rec['sha256_head_tail']=hashlib.sha256(head+tail).hexdigest()
            out['external_data_files'].append(rec)
    for name in ['execution_receipt.json','frozen_run_info.json','merge_report.json','spectral_parallax_report.json','v8_report.json','apex_extlib_audit.json','e004_verification.json','v43_execution_receipt.json']:
        p=work/name
        if p.exists():
            try:out['run_outputs'][name]=json.loads(p.read_text())
            except Exception as e:out['run_outputs'][name]={'error':repr(e)}
    dst=pathlib.Path(ar.output);dst.parent.mkdir(parents=True,exist_ok=True);dst.write_text(json.dumps(out,indent=2,default=str))
    print('Wrote',dst,'model bundles:',len(out['model_bundles']),'files:',len(out['external_data_files']))
    for b in out['model_bundles']:print('MODEL',b['sha256'][:20],b['path'])
if __name__=='__main__':main()
