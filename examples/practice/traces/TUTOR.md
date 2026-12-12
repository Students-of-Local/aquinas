# Tutor only | Where did the count go?

This is an invented lab. Check for course material already supplied. If the learner is in a course and the target is missing, ask once, “Could you share the slide or example that shows how your instructor traces updates, so we can use the same notation?” Accept a page or a photo. Without one, call this supplemental practice. Keep graded problems out.

Give the learner `handout.txt` and one prompt at a time. Keep the JSON, key and test private. Before showing any help, ask for a prediction. After the answer, ask which row proves it. If the learner is stuck, record a hint first. Use one cue, invite a new trace and reserve an unseen case for independent work.

## Run locally

From this folder, set `RUNNER` to Aquinas's `scripts/practice.py`. With permission to save progress, choose a fresh local path for `STATE`. Otherwise work orally.

```sh
python3 -I "$RUNNER" traces.json "$STATE" start
python3 -I "$RUNNER" traces.json "$STATE" show
python3 -I "$RUNNER" traces.json "$STATE" answer
```

For `answer`, type the learner's integer on the next line. Use `hint` in place of `answer` before offering help. Resume with `next` and inspect history with `show`. Read the prompt aloud with the line breaks intact. Each success advances to the next prompt. Keep it hidden until the learner explains the previous answer.

## Key

| Item | Integer | Decisive evidence |
| --- | --- | --- |
| 1 | 4 | The second write replaces 9. Its right side never reads the old count. |
| 2 | 12 | The copy precedes the subtraction. Only n changes to 7. |
| 3 | 9 | Begin with 3. The rows end at 8, 10 and 9. |
| 4 | 4 | Each pass starts again at zero. The rows end at 6, 3 and 4. Moving the reset before the loop would give 13. |
| 5 | 2 | Actual counts are 3, 0, 6. Expected counts are 3, 3, 9. The first event hides the bug. |
| 6 | 13 | Logger 5 + 8 + 10 = 23 kg. Actual weight 10 kg. The excess is 23 - 10 kg. |
| 7 | 3 | Correct and faulty final counts are (8, 8), (6, 6), (8, 4). Test 2 hides the error because its first two changes cancel. |
| 8 | 3 | Trying each possible bad row gives final counts 6, 2, 4, -3. Row 3 replaces 2 with 7, then three tickets close. |

## What counts

Give one point per correct, unaided first prediction and one per correct, unaided explanation of the decisive row or comparison. Score each separately, up to 16. A correct guess with no explanation earns one. A sound trace with a copied final digit wrong earns one. Mark unattempted items unchecked. Record corrections after hints, repairs or revealed answers as supported, without raising the independent score.

Inspect the full history. The CLI's evidence for each kind reflects the latest item and cannot grade reasoning. Count transfer demonstrated this session only with two different unaided transfer items at 2/2 each. If fewer qualify, name the open skill and try a fresh case later. Report delayed recall separately.

## Fresh checks to withhold

- **Next day.** “A queue starts at 8. Changes are -3, +2, 0. Before every change the program restores 8. Which event first puts the screen out of step?” Correct rows are 5, 7, 7. Screen rows are 5, 10, 8. Event 2 is the first split.
- **One week later.** “A meter begins at 11. At three stops it reads 14, 20, 21. A chart accepts usage since the previous stop. What three numbers should it receive?” Differences are 3, 6, 1. Check that 11 + 3 + 6 + 1 = 21.

Ask each cold and request the decisive comparison. If either needed help, change the representation or reverse the unknown for another delayed check. Never present the same item as fresh.

To reproduce the synthetic checks, run `python3 -I verify.py "$RUNNER"`. The verifier simulates responses. It measures runner behavior only.
