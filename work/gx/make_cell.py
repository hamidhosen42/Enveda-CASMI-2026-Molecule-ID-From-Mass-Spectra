"""make_cell(scope, ra, rb, b): the GX cell with raw R4 thresholds mapped to the notebook's calibrated score."""
import json, numpy as np
c = json.load(open('work/xr4/r4_calib_xr4.json')); f = lambda x: float(np.interp(min(x, c['r_q'][-1]), c['r_q'], c['a_q']) + max(0, x - c['r_q'][-1]))
def make_cell(scope='nonweak', ra=1.5, rb=2.0, b=False, a=True):
    s = open('work/gx/gx_cell.py').read()
    for x, y in (('__PA__', f'{f(ra):.4f}'), ('__PB__', f'{f(rb):.4f}'), ('__RA__', str(ra)), ('__RB__', str(rb)),
                 ("GX_A_SCOPE = 'nonweak'", f"GX_A_SCOPE = {scope!r}"), ('GX_A, GX_B = True, False', f'GX_A, GX_B = {a}, {b}')):
        assert s.count(x) == 1, x; s = s.replace(x, y)
    return s
if __name__ == '__main__':
    for r in (0, 1, 1.5, 2, 2.5, 3): print('raw', r, '-> pred %.3f' % f(r))
