# Galar's walked story in parts (Checks 12-06): the shared code is story_parts_lib.py (how the parts and saves work).
#   galar_story    part 1: the start to batch 3 (Postwick to Milo)
#   galar_story_2  part 2: batches 4-6 (Route 5 to Ballonlea and Opal's ride), from part 1's save
#   galar_story_3  part 3: batch 7 (Route 7 to Spikemuth), from part 2's save
#   galar_story_4  part 4: batch 8 on (Raihan to Leon), from part 3's save
#   galar_version  the Sword / Shield pick, from part 2's save
# A new part: its body, its name below, its suites.txt line with after=.
SP_PARTS = ["galar_story", "galar_story_2", "galar_story_3", "galar_story_4"]
SP_LIB = "dev/checks/galar_story_lib.py"
SP_CODE = ["src/world/galar_story.py"]
SP_RIVAL = ("Hop", "hop")
SP_SHOT = "galar"
exec(open("dev/checks/story_parts_lib.py", encoding="utf-8").read())
