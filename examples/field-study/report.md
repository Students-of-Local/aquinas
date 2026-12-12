# Does naming the bookmark help?

Fictional field report for the Lantern Workshop board

## Decision

Keep the current control for now. With the words “Save page” on the button, 7 of 12 visitors saved the page in time. With the icon alone, 4 of 12 did. Everyone saw the label on a second attempt. We need to see what happens when a new visitor gets the label first. [A]

## Method

For each row in the trial log, compare the two attempts by the same visitor. Count a save only if it took at most 20 seconds and required no hint. All 12 pairs are complete. Group the rows by the two outcomes so that a gain for one visitor cannot hide a loss for another. [A]

## Results

Table 1. Visitors by outcome on the same page, from records.csv [A]

| Icon first | Label second | Visitors |
| --- | --- | ---: |
| Miss | Save | 4 |
| Save | Miss | 1 |
| Save | Save | 3 |
| Miss | Miss | 4 |

Four visitors succeeded only on the second try. One went the other way. That leaves a difference of three saves in 12 pairs, or 25 percentage points. The difference would shrink to two saves if just one of the four gains disappeared. [A]

## Limits

Visitor 05 saved the page with the icon and missed it with the label. The observer recorded no explanation. [B] A longer label might have distracted this visitor, or the miss might have been incidental. Neither explanation follows from a single pair.

Exposure and wording changed together. The log cannot separate their effects. These invented pairs illustrate a decision under uncertainty. They give no estimate of the effect in the workshop's actual audience.

## Sources

[A] Protocol A in brief.txt and records.csv, rows 01 through 12. The two trial columns record success as 1 and a miss as 0.

[B] Observation B in brief.txt and row 05 of records.csv.
