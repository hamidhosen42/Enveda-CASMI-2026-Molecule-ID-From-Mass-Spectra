"""Is the shipped test.parquet a verbatim slice of train? Exact peak-array join in DuckDB."""
import duckdb, pandas as pd
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 30)
con = duckdb.connect(); con.execute("PRAGMA threads=10")
con.execute("CREATE TABLE te AS SELECT * FROM read_parquet('data/test.parquet')")
con.execute("""CREATE TABLE m AS
  SELECT te.molecule_id, te.spectrum_id, tr.ingest_lib, tr.inchikey14, tr.normalized_smiles
  FROM te JOIN read_parquet('data/train.parquet') tr
    ON tr.precursor_mz = te.precursor_mz AND tr.adduct = te.adduct
   AND tr.num_peaks = len(te.ms2_mzs) AND tr.ms2_mzs = te.ms2_mzs
   AND tr.ms2_normalized_intensities = te.ms2_normalized_intensities""")
q = lambda s: con.execute(s).df()
print(q("SELECT count(DISTINCT spectrum_id) spectra_matched, count(DISTINCT molecule_id) molecules_matched FROM m"))
print(q("SELECT ingest_lib, count(*) n FROM m GROUP BY 1"))
print(q("SELECT n_struct, count(*) molecules FROM (SELECT molecule_id, count(DISTINCT inchikey14) n_struct FROM m GROUP BY 1) GROUP BY 1"))
