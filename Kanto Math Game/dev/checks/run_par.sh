#!/usr/bin/env bash
# Like run.sh, but the suites run side by side, each with its own scratch folder (11-16: a region check).
#   bash dev/checks/run_par.sh kanto_maps frlg sevii_maps dungeon walk:kanto
#   bash dev/checks/run_par.sh region:unova      the same words as run.sh (region:<lane>, quick, tag:<t>, all)
#   JOBS=6 bash dev/checks/run_par.sh all        at most JOBS at once (default 8)
# Prints "== <name>: N fails (S s)" and the FAIL / Traceback lines once all are done; the whole output stays in
# dev/checks/out/par_<name>.log. Suites are separate processes that save nothing (the harness turns saving off).
# Each run builds and logs in its own folder (out/run_<pid>/), so two runs at once in one checkout can't cut each other's
# logs short (11-25: slots "stopped early" in the hub's quick run); the logs are copied to out/par_<name>.log at the end.
# A suite's scratch folder stays out/par_<name> (the playthroughs keep their saves there between runs).
cd "$(dirname "$0")/../.." || exit 1
. dev/checks/suites_lib.sh
mkdir -p "$O"
JOBS=${JOBS:-8}
RUN=$O/run_$$
mkdir -p "$RUN"
trap 'rm -rf "$RUN"' EXIT
names=()
for w in "$@"; do
  while read -r t; do [ -n "$t" ] && [[ " ${names[*]} " != *" $t "* ]] && names+=("$t"); done < <(expand "$w")   # (once each)
done
one() {   # one <name>: run it into its log, its time and exit code on the last two lines
  local t=$1 n=$(fname "$1") s=$SECONDS lim=2400
  mkdir -p "$O/par_$n"   # (its scratch folder stays out/par_<name>: the playthroughs keep their saves there)
  build "$t" "$RUN/check_$n.py"
  timeout $lim python "$RUN/check_$n.py" "$O/par_$n" > "$RUN/$n.log" 2>&1
  echo "exit $?" >> "$RUN/$n.log"; echo "secs $((SECONDS - s))" >> "$RUN/$n.log"
}
after_of() { _rows | awk -v n="$1" '$1 == n { k = split($3, a, ","); for (i = 1; i <= k; i++) if (a[i] ~ /^after=/) print substr(a[i], 7) }'; }
# (tag after=<suite>: a suite that starts from a save the other one writes (galar_story_2 from galar_story, Checks 12-06).
#  Named together they run as one job in order, a chain as long as it goes (galar_story -> _2 -> _3); named alone a
#  suite runs alone and makes the save it needs itself.)
ran=()
for t in "${names[@]}"; do
  why=$(_gone "$t") && { echo "== $t: taken out ($why)"; continue; }
  exists "$t" || { echo "== $t: no such suite"; continue; }
  skip=0; for u in "${names[@]}"; do [ "$(after_of "$u")" = "$t" ] && skip=1; done
  [ $skip = 1 ] && continue   # (runs in the chain of the suite that starts from it, below)
  chain=("$t"); a=$(after_of "$t")
  while [ -n "$a" ] && [[ " ${names[*]} " == *" $a "* ]] && exists "$a"; do chain=("$a" "${chain[@]}"); a=$(after_of "$a"); done
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
  { for c in "${chain[@]}"; do one "$c"; done; } &
  ran+=("${chain[@]}")
done
wait
total=0
for t in "${ran[@]}"; do
  n=$(fname "$t"); log=$RUN/$n.log
  ex=$(grep '^exit ' "$log" | tail -1 | cut -d' ' -f2); secs=$(grep '^secs ' "$log" | tail -1 | cut -d' ' -f2)
  c=$(count "$t" "$log" "$ex" 2> "$RUN/note_$n.txt")   # (its notes printed under its own line)
  total=$((total + c))
  k=$(checks "$log")
  note_time "$t" "$secs" "$c" "$k"
  echo "== $n: $c fails ($secs s, $k checks)"
  cat "$RUN/note_$n.txt" 2>/dev/null; base_warn "$t" "$k"
  grep -E 'FAIL |Traceback|(Syntax|Indentation)Error' -B2 -A6 "$log" | grep -vE '^--$|##### 0 fail|^Sync: |^(exit|secs) ' | head -40
  cp "$log" "$O/par_$n.log"
done
echo "##### $total fails in all"
[ $total = 0 ]
