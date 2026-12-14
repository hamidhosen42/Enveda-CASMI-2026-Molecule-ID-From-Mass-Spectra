# Final-selection rule for the XW submissions

## Revision 3 (2026-12-15 00:10 Asia/Dhaka, written while both XW scores are still pending) - supersedes revision 2
User instruction 00:06: if the score goes up, select the two finals for the private LB myself. Frozen rule:
- "Up" means XFUW public score > XFU's 0.535 (Kaggle shows 3 decimals, so >= 0.536). XFUW is judged only against its own base XFU.
- XFUW up -> finals = XF3 (59821847) + XFUW (59865334): XFU is replaced, XF3 stays as the pick without the group rule (hedge).
- XFUW = 0.535 or lower, still pending, or error -> keep XF3 + XFU, no change.
- XF3W stays an information run (it failed the offline bar after the tie fix) and is not selected whatever it scores.
- Any change is made in the Kaggle UI before 2026-12-15 05:59 Asia/Dhaka and verified with the "Selected" filter (2/2).

### Outcome
- 2026-12-15 01:37 Asia/Dhaka: XFUW public 0.532 (d1 = XFUW - XFU = -0.003). Not up -> finals stay XF3 + XFU, no UI change.
  Offline cohort C said +0.0039 [+0.0003, +0.0087] (11 swaps, 4 up / 1 down); public LB did not confirm it.
- 2026-12-15 02:33 Asia/Dhaka: XF3W public 0.532 (d2 = XF3W - XF3 = -0.003). Both group-rule runs lose 0.003 on public -> the P2/E2
  per-group FIORA rules are rejected on public evidence. Finals stay XF3 + XFU.

## Revision 2 (2026-12-14 ~18:00 Asia/Dhaka, user instruction) - supersedes revision 1 below
- Finals stay XF3 (59821847) + XFU (59840077) as selected at 17:10. **No automatic replacement.** Any change of the final selection
  needs the user's explicit permission, asked after the XW public scores are reported.
- XFUW is judged against its own baseline XFU (offline: work/xfp/analyze_xfuw.py; public: XFUW vs XFU). XF3W is an information run on the
  same rule (it failed the offline bar after the tie fix) and is never proposed as a final.
- The public differences d1 = XFUW - XFU and d2 = XF3W - XF3 are reported as evidence only; they do not trigger any change by themselves.
- No submission without the user's explicit approval after the verification report.

## Revision 1 (frozen 2026-12-14 17:15, before any XW public score) - withdrawn
Public evidence on the group rules = d1 + d2; if both XW runs score and d1 + d2 >= 0: finals = XF3 + XFUW; else keep XF3 + XFU.

## Submissions (UTC 12-14 now 5 / 5)
- XFUW: ref 59865334, 2026-12-14 17:59 local, kernel hosen42/casmi26-xfuw v1, all pre-submit checks True, 400 x 25.
- XF3W: ref 59867314, 2026-12-14 18:46 local, kernel hosen42/casmi26-xf3w v2 (v1 sat in the GPU queue and was cancelled in the UI by
  the user), all pre-submit checks True, 400 x 25.
