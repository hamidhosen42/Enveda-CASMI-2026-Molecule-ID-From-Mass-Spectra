"""Build experiment/R2_rank_sim_cpu.ipynb: cell 1 = VT channel files (from the K1V notebook) + EXT table (from R1); cell 2 = r2_rank_sim.py"""
import json, re
k1v = json.load(open('experiment/K1V_u509_kmax1_v80.ipynb'))
src = next(''.join(c['source']) for c in k1v['cells'] if '_VT_FILES = ' in ''.join(c['source']))
i = src.find('_VT_FILES = '); j = src.find('\n', i); vt_line = 'VT_FILES = ' + src[i + len('_VT_FILES = '):j]
r1 = open('work/recall/r1_recall_audit.py').read()
a = r1.find("_SUG = "); b = r1.find("\n}\n", r1.find("EXT = {", a)) + 3
tables = r1[a:b]
cell1 = vt_line + "\nopen('/kaggle/working/r1_tables.py', 'w').write(" + repr(tables) + ")\nprint('vt files', list(VT_FILES), 'EXT table written')\n"
cell2 = open('work/recall/r2_rank_sim.py').read()
nb = {"cells": [{"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [], "source": c} for c in (cell1, cell2)],
      "metadata": {"kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"}, "language_info": {"name": "python"}},
      "nbformat": 4, "nbformat_minor": 5}
json.dump(nb, open('experiment/R2_rank_sim_cpu.ipynb', 'w'))
json.dump({"datasetDataSources": ["dmitriigluzdov/casmi26-attributed-v4g-reproduction-assets", "dmitriigluzdov/casmi26-fold-safe-fpnet",
                                  "ishankarnick/casmi26-vt0", "ishankarnick/casmi26-vtlp", "bgunshui/casmi26-scorer-v2-model", "ishankarnick/casmi-scorer-x1full",
                                  "aryanawasthiteykik/casmi26-e180-not-in-train", "metric/rdkit-2026-3-3-wheel"],
           "kernelDataSources": ["popwenman/casmi26-scorer-train-v80", "hosen42/casmi26-r1-recall-audit"],
           "competitionDataSources": ["enveda-CASMI26-molecule-id-mass-spectra"], "enableInternet": False},
          open('experiment/sources_R2_rank_sim_cpu.json', 'w'), indent=1)
print('cell1', len(cell1), 'tables', tables[:60], '...', tables[-40:])
