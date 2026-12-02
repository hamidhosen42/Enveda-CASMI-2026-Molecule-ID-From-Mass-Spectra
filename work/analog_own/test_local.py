"""Local smoke test with synthetic spectra (fragment-mass simulation). Not a benchmark."""
import numpy as np, pandas as pd, analogkit as ak
ak.MIN_MATCHED=2  # synthetic spectra are sparse
rng=np.random.RandomState(0)
S={'quercetin':'O=c1c(O)c(-c2ccc(O)c(O)c2)oc2cc(O)cc(O)c12','isorhamnetin':'COc1cc(-c2oc3cc(O)cc(O)c3c(=O)c2O)ccc1O',
   'kaempferol':'O=c1c(O)c(-c2ccc(O)cc2)oc2cc(O)cc(O)c12','q3glc':'OCC1OC(Oc2c(-c3ccc(O)c(O)c3)oc3cc(O)cc(O)c3c2=O)C(O)C(O)C1O',
   'caffeic':'OC(=O)C=Cc1ccc(O)c(O)c1','ferulic':'COc1cc(C=CC(=O)O)ccc1O'}
def spec(smi,add='[M+H]+'):
    fm=ak.fragment_masses(smi); M=ak.neutral_mass(smi); p=M+ak.ADDUCT_SHIFT[add]
    mz=fm[(fm>40)&(fm<M-1)]+ak.PROTON; mz=np.unique(np.round(mz,4))
    it=rng.rand(len(mz))+0.2
    return dict(smiles=smi,adduct=add,precursor_mz=p,ms2_mzs=mz,ms2_normalized_intensities=it/it.max())
df=pd.DataFrame([spec(s) for s in S.values() for _ in range(2)])
lib=ak.build_library(df)
print('structs',len(lib.structs),'spectra',len(lib.prec))
print('metric key tautomer test:', ak.metric_key('CC(=O)C')==ak.metric_key('CC(O)=C'))
print('edit deltas sample', {k:ak.EDIT_DELTA[k] for k in ['OMe','Glc_O','OH_arom','-OMe','-Hex_O']})
qs=lib.structs.key.tolist().index(ak.metric_key(S['quercetin']))
r=np.where(lib.sid==qs)[0]; q=[(lib.adduct[i],float(lib.prec[i]),*lib.peaks(i)) for i in r]
nb=ak.neighbours(lib,q,exclude={qs}); print('neighbours',[(lib.structs.smiles[s][:25],round(c,2),n,round(d,3)) for s,c,n,d in nb])
c=ak.candidates(lib,nb,{}); f=ak.features(c,q,{})
truth=lib.structs.key[qs]; f['label']=(f.cand_key==truth).astype(int)
print('cands',len(f),'truth found',f.label.sum(), f.sort_values('nb_cos_max',ascending=False)[['cand_key','edit_path','nb_cos_max','frag_mean','label']].head(6).to_string())
assert f.label.sum()==1 and f.cand_key.is_unique and truth not in set(lib.structs.key[[s for s,*_ in nb]])
print('PASS')
