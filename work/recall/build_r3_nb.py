"""Build experiment/R3_rank_knobs_cpu.ipynb from the R2 notebook: same probes and truth tier, no EXT background, one K-300 run + offline knob variants"""
import json
nb = json.load(open('experiment/R2_rank_sim_cpu.ipynb'))
src = open('work/recall/r2_rank_sim.py').read()
a = src.find('# EXT background:'); b = src.find('# ---- vt_runner, twice ----')
assert a > 0 and b > a
body = src[:a] + open('work/recall/r3_tail.py').read()
body = body.replace("[r2 {time.time() - T0:6.0f}s]", "[r3 {time.time() - T0:6.0f}s]")
nb['cells'][1]['source'] = body
json.dump(nb, open('experiment/R3_rank_knobs_cpu.ipynb', 'w'))
s = json.load(open('experiment/sources_R2_rank_sim_cpu.json'))
json.dump(s, open('experiment/sources_R3_rank_knobs_cpu.json', 'w'), indent=1)
print('ok', len(body))
