#!/usr/bin/env bash
# Like run.sh, but the suites run side by side, each with its own scratch folder (11-16: a region check).
#   bash dev/checks/run_par.sh kanto_maps frlg sevii_maps dungeon walk:kanto
#   bash dev/checks/run_par.sh region:unova      the same words as run.sh (region:<lane>, quick, tag:<t>, all)
#   JOBS=6 bash dev/checks/run_par.sh all        at most JOBS at once (default 8), story chains included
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
# Slots (12-13, Jordan): a suite runs only once it holds one of JOBS slots (a folder out/run_<pid>/slot_<k>, made only
# by the one that gets it), so the "after=" trees below - whose children start side by side - never run more than
# JOBS suites at once either: JOBS=1 is one suite at a time, story chains included.
take_slot() {   # take_slot: wait for a free slot; prints its folder
  local k
  while :; do
    for ((k = 1; k <= JOBS; k++)); do mkdir "$RUN/slot_$k" 2>/dev/null && { echo "$RUN/slot_$k"; return; }; done
    sleep 1
  done
}
one() {   # one <name>: run it into its log, its time and exit code on the last two lines
  local t=$1 n=$(fname "$1") s lim=$(limit "$1" 2400) slot
  mkdir -p "$O/par_$n"   # (its scratch folder stays out/par_<name>: the playthroughs keep their saves there)
  build "$t" "$RUN/check_$n.py"
  slot=$(take_slot)
  s=$SECONDS
  timeout $lim python "$RUN/check_$n.py" "$O/par_$n" > "$RUN/$n.log" 2>&1
  echo "exit $?" >> "$RUN/$n.log"; echo "secs $((SECONDS - s))" >> "$RUN/$n.log"
  rmdir "$slot"
}
after_of() { _rows | awk -v n="$1" '$1 == n { k = split($3, a, ","); for (i = 1; i <= k; i++) if (a[i] ~ /^after=/) print substr(a[i], 7) }'; }
# (tag after=<suite>: a suite that starts from a save the other one writes (galar_story_2 from galar_story, Checks 12-06).
#  Named together, a suite runs right after the one it starts from; two that start from the same one (galar_story_3 and
#  galar_version, both after galar_story_2) then run side by side - a tree, each suite once. Named alone, a suite runs
#  alone and makes the save it needs itself.)
tree() {   # tree <name>: run it, then (side by side) every named suite that starts from it, and theirs
  local t=$1 u
  one "$t"
  for u in "${names[@]}"; do [ "$(after_of "$u")" = "$t" ] && exists "$u" && { tree "$u" & }; done
  wait
}
ran=()
for t in "${names[@]}"; do
  why=$(_gone "$t") && { echo "== $t: taken out ($why)"; continue; }
  exists "$t" || { echo "== $t: no such suite"; continue; }
  ran+=("$t")
  a=$(after_of "$t")
  [ -n "$a" ] && [[ " ${names[*]} " == *" $a "* ]] && exists "$a" && continue   # (runs in its parent's tree)
  while [ "$(jobs -rp | wc -l)" -ge "$JOBS" ]; do wait -n; done
  tree "$t" &
done
wait
total=0
for t in "${ran[@]}"; do
  n=$(fname "$t"); log=$RUN/$n.log
  ex=$(grep '^exit ' "$log" | tail -1 | cut -d' ' -f2); secs=$(grep '^secs ' "$log" | tail -1 | cut -d' ' -f2)
  c=$(count "$t" "$log" "$ex" 2> "$RUN/note_$n.txt")   # (its notes printed under its own line)
  total=$((total + c))
  k=$(checks "$log")
  note_time "$t" "$secs" "$c" "$k" "$(peak "$log")"
  echo "== $n: $c fails ($secs s, $k checks$(mb "$log"))"
  cat "$RUN/note_$n.txt" 2>/dev/null; base_warn "$t" "$k"
  grep -E 'FAIL |Traceback|(Syntax|Indentation)Error' -B2 -A6 "$log" | grep -vE '^--$|##### 0 fail|^Sync: |^(exit|secs) ' | head -40
  cp "$log" "$O/par_$n.log"
done
echo "##### $total fails in all"
[ $total = 0 ]
