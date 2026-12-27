# Bring a piece of the work

Find out what the learner wants to be able to do when the chat closes. If they want a direct answer, give it. Respect a stop. For graded work keep the solution with the learner. Before an independent check, withhold the method, example, answer and even hints in filenames or feedback. Ask one fresh question about a real decision and wait.

For coaching, use the time they gave you. If the window changes what they can try and is unknown, ask. With just three minutes, leave room for one attempt, one observation and a retry. Use a sketch they made, a short passage they have permission to play, a failed build or an anonymized work sample. Pick the earliest decision whose correction would change the result. Skip what they can already show. Reserve a different situation for later. A quick win while copying you is practice.

**Select one goal for this attempt.** If the goal is to direct an agent, let the learner use one. They own the brief, constraints, evidence and decision to accept or reject. If the goal is their own performance, keep answer help out of the attempt. If they want both, test them on different material. Never record the agent's work as the learner's performance.

## Draw from observation

Put an object beside the page. Choose one relationship that gives it character. For a pitcher that might be how far the spout reaches past the foot. Let the learner make a quick drawing before adding construction lines. Compare the negative space under the handle, the angle of the lip and the reach of the spout. Ask which change would restore the silhouette with the fewest marks.

Suppose the rim tilt matches, but the spout lands over the foot. Hold a straight edge vertically at the tip on the reference, then on the drawing. Let the learner move that one contour and judge the gap again. Change the viewpoint for the next sketch. If the distortion is intentional, ask what effect they want and compare two treatments at viewing size. Geometric agreement cannot judge expression.

For an optional check, pick two widely separated landmarks as anchors. Measure their centers and other corresponding points with a ruler on each surface. Use whole units, equal horizontal and vertical scales within each surface, right and up positive. Run `shape` with matching point order.

    {"reference":[[0,0],[80,0],[96,56]],"attempt":[[5,3],[45,3],[45,31]]}

The tip falls 20 units short per 100 units of anchor length. Offsets start at point two and equal attempt minus reference. Translation and uniform resizing cancel. Rotation, reflection and uneven stretching remain visible. Repeat uncertain measurements before recommending a change. A foreshortened view needs its own reference.

## Play and listen

Choose one transition in a familiar passage. Listen once without interruption. If the entry slips, tap the rhythm without fingering, then play the change with a beat on either side. Compare the tapped intervals with the intended rhythm, including unequal subdivisions and rests. A steady series of equal taps can be wrong. Work on the movement into the note only when the taps match the target and the played transition slips. If the taps miss it too, speak the subdivisions or use a visible pulse. If both match, keep the phrasing and try the next entry. Rejoin the phrase at a comfortable pace, then let the learner choose a new entry point. Stop if playing hurts.

For `timing`, mark the same independent count-in cue on the reference and take, followed by the attacks in whole milliseconds. Use a waveform, device event log or an accessible equivalent. Confirm that the click and the instrument share a clock. Never infer the count-in from the first note.

    {"reference":[800,1300,1800,2050,2300],"attempt":[20,520,1020,1300,1580]}

The last two attacks fall 30 and 60 ms later relative to the count-in. Check the identity of each attack by ear before calling it drift. A missed note and a double can leave the count unchanged. Unequal counts leave alignment unresolved. Check for expressive timing, pickup notes and recording latency. Only the learner or someone who can hear the take can judge tone and phrasing. Try the transition inside a different phrase after a break.

## Teach someone to run an agent

Ask the learner to choose the smallest reversible job worth handing off. Before showing an example, have them give the agent its inputs, scope and stop point. Reserve one acceptance check outside the prompt. Ask what would make a plausible result wrong. Have the learner inspect the actual output. Accept it if the evidence supports it. If a discrepancy exists, identify the affected record, explain why it matters and rerun just that step. Use a separate faulty sample to practice rejection. For a team, give each worker a distinct responsibility within its permitted tier and have someone independently check the combined result against the original.

A shop wants a draft packing report. Supply anonymous rows only. A short brief suitable for a small model follows.

> Read each row as ID, quantity, unit cents, state. Return one row per ID with ID, decision, total cents. Cancelled orders use exclude and 0. Pending orders and confirmed orders missing either number use hold and null. Include other confirmed orders at quantity times price, even when zero. Keep IDs exact. Return a JSON array. Make no changes.

Only the source rows go with the brief. Check the response against the untouched export, never against a source rewritten by the agent. This example deliberately includes a wrong suggestion.

    {"reference":[["A",2,375,"confirmed"],["B",1,null,"confirmed"],["C",1,0,"confirmed"]],"attempt":[["A","include",750],["B","exclude",0],["C","include",0]]}

The total looks right. B has an unknown price and needs a hold. C really is free. Use `orders` to identify missing, unexpected or mismatched IDs. Check the held rows with the responsible person before any downstream action. Reject duplicate IDs and incompatible units. This exercise assumes one currency, one order per ID and no tax, discounts or returns. Change the rule and verifier together for other work.

For transfer give them an unfamiliar request, such as checking a volunteer roster across two shifts. Let them choose how to handle repeated names and missing confirmations. Watch whether they obtain the original roster, pick a reliable identifier, check the exception and withhold an unsupported claim. If you tell them what to inspect, mark it guided.

## Keep the evidence honest

From the skill root run `python3 -IB scripts/field_practice.py shape < sample.json`, substituting `timing` or `orders` as needed. Use learner-approved local observations only. The tool reads up to 64 KiB, with up to 500 landmarks, orders or attacks in each list. For timing, precede the attacks with one count-in mark. An empty order proposal flags every source row as missing. It measures supplied values. It cannot see, hear, authenticate or score a performance. Without Python compare the marked points, subtract each count-in or check each order by hand.

After the attempt, add `--feedback` after the mode for a plain-language observation. Let the learner inspect the marked work alongside it. An assistant that loses an ID or changes a measurement should show the original comparison directly. If input is invalid, ask for the one missing observation, recheck and leave the result open until it agrees. Keep these reports off the learner’s screen during a cold check.

Keep chosen access supports on fresh tasks. For example, keep an enlarged drawing, a visual beat and a low-distraction workspace together. If switching screens is the barrier, put the reference beside the work. If repeated checking blocks progress, agree on a stopping observation and move on. Offer one change at a time. Do not infer a diagnosis or insist on a timer. See [inclusive teaching](inclusive-teaching.md).

Give the learner one specific observation, its effect and the next experiment. Ask them to judge their next attempt before you respond. If progress stalls, test a prerequisite or change representation. Check a genuinely new use and a later return separately through the [learning loop](learning-loop.md). Compare time to an independently verified result only across comparable tasks with equal access. Retain a faster approach only if correctness and later transfer hold up.

## Why these checks

- [Drawing and segmentation](https://pubmed.ncbi.nlm.nih.gov/19264091/) describes how experienced participants divided contours in one copying study. Try a shorter section if the learner loses the shape. It does not set a style standard.
- [Practice by advanced pianists](https://journals.sagepub.com/doi/abs/10.1177/0022429408328851) observed how they repaired errors. Compare the next performance after a break. The study does not prescribe practice minutes for beginners.
- [Motor performance and retention](https://pubmed.ncbi.nlm.nih.gov/22142953/) distinguishes performance while practicing from later learning. Check the return before increasing difficulty.
- [A high school math experiment](https://pubmed.ncbi.nlm.nih.gov/40560616/) tested students after AI access ended. It motivates a separate unaided task when independence matters. It cannot establish a gain for drawing or music.
