# Deep Bench daily reel (Back of the Card)

One reel a day for The Barn Tapes. It opens with yesterday's answer, then shows today's Beer League card with the name and teams hidden. Today's answer is never shown, said or written in the caption.

1. `python3 reel.py script N` prints the narration. N = days since 21 Dec 2026 (22 Dec 2026 is day 1), Central time.
   If no reel went out the day before, drop the "Yesterday's card was ..." line by hand and pass `--fresh` to build.
   Days 1 to 15 (through 5 Jan 2027) end by explaining Deep Bench. From day 16 the ending is playful and does not advertise. `python3 reel.py caption N` prints the Facebook text.
2. ElevenLabs: voice VvVVKaa2nHZpbZdtSRSX (Cedric M, Engaging Documentary Narrator), model eleven_multilingual_v2, one take. No other voice or model.
   Save the mp3 to work/N.mp3 and the word timings (creative_get_flow_run_status, media[0].words) to work/Nw.json.
3. `python3 reel.py build N work/N.mp3 work/Nw.json work/out.mp4 music.mp3`
4. `python3 check.py work/out.mp4 x` must end in PASS, and the words heard must match the script. If not, make one new take. Still failing: don't post.
5. Look at frames: yesterday's name right, no name or team on today's card, nothing cut off.
