# The Decolore Islands, D7 (12-21): the Exploud island: ground under every tile, everyone, every ball and sign within reach, and the den from the
# hillside to the cove.
#   bash dev/checks/run.sh decolore_exploud
AREAS = ("EXPLOUD_ISLAND",)
CHAIN = ["EXPLOUD_ISLAND"]
DOCK = (40, 84)
exec(open("dev/checks/decolore_maps_lib.py", encoding="utf-8").read())
print("through the den:")
D_ = seamless._tm(g, "EXPLOUD_DEN")
seen, todo = {(48, 57)}, [(48, 57)]
while todo:
    x, y = todo.pop()
    for q in ((x + 1, y), (x - 1, y), (x, y + 1), (x, y - 1)):
        if q not in seen and D_["art"][q[1]][q[0]] in '."so':
            seen.add(q)
            todo.append(q)
check((45, 13) in seen, "a way on foot from the hillside mouth to the cove's")
far = [(x, y, c) for y, r in enumerate(D_["art"]) for x, c in enumerate(r) if c in "NX!" and not any((x + i, y + j) in seen for i, j in ((0, 1), (0, -1), (1, 0), (-1, 0)))]
check(not far, "everyone and everything in the den within reach %s" % far)
print("##### %d failures" % len(fails))
