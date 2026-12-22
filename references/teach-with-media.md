# Teach a skill with a few well-chosen resources

Use this when a learner asks what to watch, read or try to get up to speed. If they want links only, give the checked links with the requested detail and stop. For a direct question, explain it. For a supplied source, start there. Keep an enrolled learner's syllabus, notation and assessment rules in view.

## Choose the next thing the learner should be able to do

Infer the goal and prerequisites from what they said. Turn a topic into an observable result. Someone who wants to evaluate a model should be able to challenge a misleading score. Someone learning guitar could play the chord change in time. Give a short starting problem now. If level is unclear, offer a way to skip the basics based on their answer. Ask only for missing information that changes the lesson.

## Find a teacher, then check the lesson

1. Search for the specific difficulty and a worked example. Compare a visual explanation, a source close to the subject such as a course or original documentation, and an opportunity to practice when available. Check official channels and creator sites. Search beyond familiar names if the first results assume too much.
2. Inspect the passage or demonstration that actually teaches the move. Favor a clear explanation of why, visible intermediate steps, a likely mistake and a chance to try. Reject an impressive overview that names the idea without demonstrating it. Check consequential claims against a primary source. Separate a general mechanism from evidence that it caused a particular result.
3. For a long lecture, try `python3 scripts/yt.py scan "classification precision recall worked example" --terms "precision,recall" --clip-minutes 6`. The query finds videos. `--terms` scores complete caption matches inside one interval. A search score only locates candidates. Read the surrounding explanation and adjust to natural boundaries. See [video vetting](video-finder.md). If a drawing or gesture matters, inspect it before describing it.
4. Give a direct link, an exact checked section or start and stop, the prerequisite and the reason to use it. Say whether you checked captions, visuals, a written companion or only metadata. Never invent a timestamp. If playback is unavailable, teach from an accessible source with a specific section. Leave title-only leads out of the core lesson.
5. Make one choice per learning gap. Put optional depth after the core. Add viewing at normal speed, estimated reading, pauses, exercises and breaks. If the total exceeds the budget, cut an objective or select a shorter passage. Keep the learner's turn.

## Teach in the answer

Show one small example. Have the learner predict a result before revealing the key step. Explain the mechanism and the tempting wrong turn. Remove one hint and change the setting. Check both the result and the reason. After an error, isolate the first wrong step, give a smaller contrasting example, then retry the original goal. In a live exchange wait for the attempt. In a handout separate the answer key. Leave a short delayed check for the next day. A watched video establishes exposure. Record independent success only after an unaided attempt.

## Worked example for a beginner with 30 minutes

Goal: decide whether a classifier is useful when the important event is rare. No calculus or coding needed.

- 3 min | Predict. Of 100 messages, two are spam. A filter lets everything through. Should its 98% accuracy impress you? Count how many unwanted messages still arrive.
- 7 min | Read [Accuracy and Recall in Google's classification lesson](https://developers.google.com/machine-learning/crash-course/classification/accuracy-precision-recall). Start at Accuracy and stop before False positive rate. The worked fractions make the different denominators visible. This is a reading estimate.
- 6 min | Work it out. The filter is right about 98 ordinary messages. It catches zero of two spam messages. Accuracy counts all messages. Recall asks which of the actual spam messages it caught. If you divided by 100 twice, circle the two spam messages first.
- 6 min | Try a new case unaided. A sensor finds eight of ten faulty parts in a batch of 200. It also flags four good parts. Find the misses, false alarms, recall and fraction of alerts that are correct. Which measure matters if each inspection is expensive?
- 5 min | Change just the number of false alarms to eight. Predict which fraction changes, calculate it, then check both answers against the key below.
- 3 min | Close the source. Explain why any accuracy claim needs context. Tomorrow, design a different example in which a useless detector is over 99% accurate.

### Answer key

Two faults slip through. Four false alarms bring the alert count to twelve. Recall is 8/10. Precision is 8/12. Expensive inspections make the fraction of useful alerts relevant. The cost of a missed fault also matters. With eight false alarms, precision falls to 8/16 while recall stays 8/10. If those denominators are reversed, draw two overlapping circles for actual faults and alerts, put eight in their overlap, then try again.
