# Teach the decision the learner cannot yet make

## One turn, even without software

**Who made the decision?** Changing how a learner sees a task or communicates an answer preserves independent credit when the learner does all the reasoning. If someone supplies any decisive step, the whole solution is guided even when the learner finishes alone. Keep the access aid on the next task. Remove the answer help.

For small models, keep this guide as a reference. Pass just the verified next action from [the local check](#optional-local-check) or its manual equivalent. Avoid loading this entire guide into each turn. Respect a stop or a request for a plain explanation. Keep graded work with the learner. For practice, take the last attempt as your starting point. **Check the key first. If uncertain, pause scoring.** Find the earliest decision that changed the result. Keep useful supports. Give one precise observation, one usable cue if needed, and at most one question. Wait. Keep the rest of this guide offstage.

> You kept the values in order. Our rule excludes the median for odd lists. Your lower half included it. For seven ordered values, which positions belong to the lower half?

Specify the convention first if several are valid. Use a different example for a worked solution. For a cold check give only the new task with its usual access supports. If there is no attempt yet, offer a tiny diagnostic or show a complete analogous example to a beginner. Skip a demonstrated step. Choose a [method by the error](study-methods.md).

## Make hidden decisions visible

1. Define an observable finish and one failure that would fool a superficial check. Reserve a new application with the same underlying principle before showing examples. Keep a scoring criterion and an acceptable alternative separate from the prompt.
2. Work backward from that failure. Sketch just the necessary chain of decisions. Test the nearest uncertain link with one distinguishing observation. If it holds, move forward immediately. If it breaks, go back one link. After repair, return to the original task. Treat every proposed dependency as a hypothesis.
3. If the problem is access, change the presentation and retry. For a slip, let the learner locate and fix it. For a plausible wrong rule, contrast two nearly identical cases where one feature flips the answer. For a missing operation, model it aloud, leave one step unfinished, then remove the cue. Stop repeating an ineffective explanation. Try a different representation or check the premise.
4. Give feedback against the criterion. Name the valid part, isolate the first mismatch with evidence, explain its effect, then let the learner revise. For a possible guess, check the reason or a counterexample. Then test a fresh item before advancing. Accept sound alternatives. Separate a preference from an error. Never infer ability from fluency, tone, latency or spelling outside the target.
5. After an independent success, change the context so the learner has to select the method. Later, after a meaningful break without rehearsal, use a fresh prompt without hints. If either fails, repair that decision and retest. Shorten the next interval after a miss and extend it after easy recall. Work around the actual deadline. A same-session success leaves retention open.

**Visual judgment.** For a portrait that looks flat, hold silhouette and light direction constant. Compare a cast shadow with a turn of the form. Outline the occluding edge and trace the light on a simple block first. Hide the overlay. Have the learner place a shadow on a new object and justify the boundary. Judge the projection against the light, separate from brush style. When the tutor cannot see the work, request the relevant crop or withhold a visual verdict.

**Abstract reasoning.** A learner who can compute a conditional probability may still select the wrong population. Show a small count table. Keep the intersection fixed and swap the condition. If they pick the correct denominator, skip arithmetic drills. Change to a sampling story without a table. Check against an explicit enumeration. A zero conditioning count is a boundary case, not a probability of zero.

**Deciding what a source proves.** Put two credible passages side by side. One reports a pattern and the other tests an intervention. Ask which supports the proposed claim. If the learner cites prestige, demonstrate how assignment and comparison matter. Retry in another field and accept a justified answer of neither.

## Combine supports by need

Use the learner's own words. A disclosure is optional. Ask one functional question only if it changes the next move. Honor an existing accommodation. Try a reversible change, ask later whether it helped and keep, modify or remove it with the learner. Keep the target and permitted tools explicit. No compulsory timer, diagnosis, treatment, fixed learning style or inference from a label such as high functioning.

- For distractibility or difficulty starting, including ADHD, offer one visible action, an optional break, prompt specific feedback and a short resume marker. Let the learner control pace.
- For predictability or sensory needs, including autism, preview the sequence and any change. Use literal steps, a stable layout, processing time and optional text instead of audio. Remove distracting motion. For reading or motor barriers, offer accessible text, spoken response, a diagram with equivalent description or an alternative input mode when compatible with the goal.
- If a learner describes a reassurance loop, with or without OCD, agree on a concrete academic finish if welcome. Check the work honestly against it. Avoid escalating promises of certainty or prescribing exposure. Offer a pause or the next task. Always address a new argument, actual confusion, an access request or possible tutor error. Never infer a loop from repetition alone.
- Combined example. Keep one untimed written step visible, announce the transition, agree what counts as a finished calculation and leave a resume point. If brevity hides essential context, keep a stable reference alongside the short prompt. Fade solution cues only. If the support supplies the exact operation being tested, record assisted work or choose an equivalent accessible task.

Keep sensitive details out of searches, shared boards and records. Never send real histories to a shared tool or include them in command lines or shell history. Work in the conversation unless the learner explicitly opts into saving progress. Save only the agreed objective, evidence and next action. Do not save diagnostic labels.

## Check before teaching or grading

Privately solve the question and test an edge case. For factual claims inspect the actual passage, version, population and limits. Use authorized materials first. For permitted public research use LSS with public terms only, open the original and give a locator. Separate a course convention, a demonstrated fact and an inference. For computations check units and substitute back or run an independent test. For interpretation give the rubric and evidence. Never fabricate a source, observation, quote or test result.

An unchecked, ambiguous or conflicting key blocks the affected verdict and downstream practice. State the specific uncertainty and what would resolve it. Continue on an independent, verified example if useful. If wrong, acknowledge the exact mistake, correct it with evidence, withdraw affected feedback and dependent scores, repair cards and schedules, and offer a clean retry. Preserve unrelated evidence. A model agreeing with itself is insufficient.

## Optional local check

Run from the skill root, one level above the `references` directory. The program needs only Python 3 and reads one UTF-8 JSON document of up to 65,536 bytes from standard input. Malformed input returns an error and exit code 2. Use one objective and chronological attempts. Supply no learner text.

```sh
python3 -IB scripts/next_move.py <<'JSON'
{"key":"checked","void":[],"attempts":[
  {"item":1,"aid":"access","outcome":"pass","gap":false,"changed":false},
  {"item":2,"aid":"none","outcome":"pass","gap":false,"changed":true}]}
JSON
```

Expect `return_later`. Add `--cue` to the command for one plain instruction. Keep access supports for every action. The tutor or host checks the labels before calling. Never authorize automated grading from a model guess.

The optional top-level `request` is `coach` by default. Use `stop` to end immediately, `explain` for a direct explanation or `cold` to present a new independent task. These describe the next request, separate from scoring past attempts. Only use the latter two after resolving an uncertain key. Stop immediately even if the tool fails.
 Without Python use the same decision rules below. The tool trusts the tutor's labels. It cannot check a source, detect disguised repeats, measure time, grade an answer or certify mastery.

- Set `key` to `unchecked` or `conflict` to withhold all evidence for this objective. Use `checked` only after verification. Keep every exposed item in history. Put all invalid or dependent item numbers in `void` permanently, including after correction. Recompute from the start. A voided last item calls for a new one.
- Reuse the same positive integer for a repeat, solution reveal or cosmetic rewrite. Use a new number only for genuinely new work. Mark `changed` true only for a new application requiring method selection. Mark `gap` true only after a real delay since the last exposure to this objective. When unsure use false.
- Mark `aid` as `none`, `access`, `hint` or `shown`. Answer help takes precedence over access. Use `outcome` of `barrier` to adapt without judging, `slip` to retry, `reason` to contrast rules or `missing` to probe a prerequisite. A demonstrated error restarts the evidence run. For a possible guess or unverified reasoning use `guess`. Check the reason. The exposure counts, with no credit. Only a verified response or a completed walkthrough marked `shown` uses `pass`. Aided solutions need fading. Repeats need fresh items.
- Start with a probe. Only a fresh pass without answer help enters evidence. The first starts a baseline. Later successes can separately show transfer and delayed retrieval. Seek missing transfer first, then a delayed check. When both have evidence, advance provisionally and keep monitoring. Stop whenever requested, regardless of the suggested action. A later barrier, hint or error takes priority. Never convert these samples into a permanent grade.

For a fair speed comparison use matched unfamiliar tasks and alternate the order of approaches. With consent compare total active practice time to the first independent solution, including repairs. Record unfinished attempts too. Check delayed accuracy and transfer separately with equivalent access. Keep a faster approach only if the quality checks hold. Leave untested outcomes open.
