for n in B_EndLegs_Shape B_EndLegs_Mirror_Shape B_MidLegs_Shape B_MidLegs_Mirror_Shape F_EndLegs_Shape F_EndLegs_Mirror_Shape F_MidLegs_Shape F_MidLegs_Mirror_Shape G_EndLegs_Shape G_EndLegs_Mirror_Shape G_MidLegs_Shape G_MidLegs_Mirror_Shape; do
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=3G -p CPUWeight=20 freecadcmd -c "NAMES=['$n']; exec(open('/tmp/legfix/refaces3.py').read())" 2>&1 | grep -a -E "^   [A-Z]|^   face|after|rror" | grep -av "%)|removeSplitter"
  systemd-run --user --quiet --pipe --wait --collect -p MemoryMax=3G -p CPUWeight=20 freecadcmd -c "NAME='$n'; DFL=0.03; ANG=0.2; exec(open('/tmp/legfix/mcheck1.py').read())" 2>&1 | grep -a -E "^   |rror" | grep -av "%)"
done
