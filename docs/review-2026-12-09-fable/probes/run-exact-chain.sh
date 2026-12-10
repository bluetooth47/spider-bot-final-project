#!/bin/bash
# sequential FreeCAD jobs (one at a time): STL mesh checks, exact sections, lap-pair common volumes in chunks
cd /tmp/fable-review
FC_TIME=1200 FC_MEM=6G ./fc2 /tmp/fable-review/p17_stl_mesh.py > out/p17.log 2>&1
FC_TIME=1500 FC_MEM=8G ./fc2 /tmp/fable-review/p16_sections.py > out/p16.txt 2>&1
for k in 0 1 2 3 4 5; do
  FC_TIME=1500 FC_MEM=8G ./fc2 /tmp/fable-review/p20_exact.py "JOBS=__import__('json').load(open('/tmp/fable-review/out/jobs_lap_$k.json'))" "OUT='/tmp/fable-review/out/exact_lap.jsonl'" > out/exact_lap_$k.log 2>&1
done
echo chain-done
