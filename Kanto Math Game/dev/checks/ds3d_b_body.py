# ds3d's second half (12-14, Checks: ds3d ran 181 s, twice the ~90 s limit): every Unova place live in 3D, and Unova's seasons.
#   bash dev/checks/run.sh ds3d_b
_DS3D_PART = "b"
exec(open("dev/checks/ds3d_body.py", encoding="utf-8").read())
