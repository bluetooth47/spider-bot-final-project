import sys, os
sys.dont_write_bytecode = True
sys.path.insert(0, "/home/null/Projects/spider-bot/docs/cad-scripts")
from hat_chk_lib import *
H = load_hat(None, verify=False)
for k in ("Hat_Base", "Hat_Shell", "Ref_Camera"):
    print(k, stl_write(H[k], "/tmp/robotrender/stl/%s.stl" % k, defl=0.015, ang=0.08))
