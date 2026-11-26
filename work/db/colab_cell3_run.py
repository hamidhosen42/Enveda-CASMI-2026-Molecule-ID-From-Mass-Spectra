# Cell 3: run DB1 (log streamed and kept in /content/casmi/db1_out/run.log)
!mkdir -p /content/casmi/db1_out && cd /content && DB1_BASE=/content/casmi python -u /content/db1_colab.py 2>&1 | grep --line-buffered -v "allow-listed" | tee /content/casmi/db1_out/run.log
