from pathlib import Path

story_path = Path(__file__).with_name("story.txt")
with story_path.open(encoding="utf-8") as story_file:
    print(type(story_file))
    print(story_file.read())
