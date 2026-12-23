# Player vs. player reels

Two jersey backs and a stat table; each number lands as the narrator says it. No footage, photos, team names or marks.

1. Add the match-up to duels.json. Check every number against the player data and one other source. NHL regular season only.
2. `python3 duel.py script ID` prints the narration. ElevenLabs: voice VvVVKaa2nHZpbZdtSRSX, model eleven_multilingual_v2, one take. Save the mp3 and media[0].words.
3. `python3 duel.py build ID voice.mp3 words.json out.mp4`, then `python3 ../deepbench/check.py out.mp4 x`. It should PASS and the words heard must match.
4. Copy to hockey/videos/ and add it to hockey/queue.json with slot "goals" or "legends".
