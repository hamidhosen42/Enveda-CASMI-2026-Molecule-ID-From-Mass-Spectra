"""Train metadata EDA (no peak arrays) — schema, sources, instruments, adducts, structures."""
import duckdb, pyarrow.parquet as pq, pandas as pd, json, sys
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 50); pd.set_option('display.max_colwidth', 90)
P = 'data/train.parquet'
pf = pq.ParquetFile(P)
print(pf.schema_arrow)
print('rows', pf.metadata.num_rows, 'row_groups', pf.metadata.num_row_groups)

con = duckdb.connect()
con.execute("PRAGMA threads=10")
cols = [f.name for f in pf.schema_arrow]
meta_cols = [c for c in cols if c not in ('ms2_mzs', 'ms2_normalized_intensities')]
con.execute(f"CREATE TABLE tr AS SELECT {', '.join(meta_cols)}, len(ms2_mzs) AS npk FROM read_parquet('{P}')")
q = lambda s: con.execute(s).df()

print(q("SELECT * FROM tr LIMIT 3").T)
for c in meta_cols:
    n = q(f"SELECT count(DISTINCT {c}) n, sum(CASE WHEN {c} IS NULL THEN 1 ELSE 0 END) n_null FROM tr")
    print(f"{c:32s} distinct={n.n[0]:>9} nulls={n.n_null[0]}")

key = 'inchikey' if 'inchikey' in cols else None
k14 = "substr(inchikey,1,14)"
src = next((c for c in ('ingest_lib', 'source', 'library') if c in cols), None)
print('source col:', src)
if src:
    print(q(f"""SELECT {src}, count(*) spectra, count(DISTINCT {k14}) ik14,
              round(avg(npk),1) mean_pk, round(median(precursor_mz),1) med_prec,
              string_agg(DISTINCT instrument_type, '|') instruments
              FROM tr GROUP BY 1 ORDER BY 2 DESC"""))
for c in ('instrument_type', 'adduct', 'ionization_mode', 'collision_energy_orig_units'):
    if c in cols:
        print(q(f"SELECT {c}, count(*) n, count(DISTINCT {k14}) ik14 FROM tr GROUP BY 1 ORDER BY 2 DESC LIMIT 25"))
if src:
    print(q(f"SELECT {src}, adduct, count(*) n FROM tr WHERE instrument_type='timsTOF' GROUP BY 1,2 ORDER BY 3 DESC LIMIT 25"))
    print(q(f"SELECT {src}, instrument_type, count(*) n FROM tr GROUP BY 1,2 ORDER BY 1,3 DESC"))
print(q("SELECT collision_energy_orig, count(*) n FROM tr GROUP BY 1 ORDER BY 2 DESC LIMIT 20"))
print('total distinct ik14:', q(f"SELECT count(DISTINCT {k14}) n FROM tr").n[0])
print('spectra per ik14:', q(f"SELECT n, count(*) c FROM (SELECT {k14}, count(*) n FROM tr GROUP BY 1) GROUP BY 1 ORDER BY 1 LIMIT 15").to_dict('list'))
print(q(f"SELECT quantile_cont(n,[.1,.25,.5,.75,.9,.99]) q FROM (SELECT {k14}, count(*) n FROM tr GROUP BY 1)"))
print('precursor_mz quantiles:', q("SELECT quantile_cont(precursor_mz,[.01,.05,.25,.5,.75,.95,.99]) q FROM tr").q[0])
print('npk quantiles:', q("SELECT quantile_cont(npk,[.05,.25,.5,.75,.95]) q FROM tr").q[0])
if src:
    print(q(f"""SELECT {src}, round(100.0*avg(CASE WHEN precursor_mz BETWEEN 244 AND 461 THEN 1 ELSE 0 END),1) pct_in_test_range FROM tr GROUP BY 1 ORDER BY 2 DESC"""))
# structure overlap across sources
if src:
    print(q(f"""WITH s AS (SELECT DISTINCT {src} s, {k14} k FROM tr)
              SELECT a.s, b.s s2, count(*) shared FROM s a JOIN s b ON a.k=b.k AND a.s<b.s GROUP BY 1,2 ORDER BY 3 DESC LIMIT 20"""))
con.execute("COPY tr TO 'eda/out/train_meta.parquet' (FORMAT parquet)")
