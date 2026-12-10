# Measuring AI assistant adoption

A framework for answering "is the rollout working?" with numbers a leadership team can trust, and for finding where it is not working early enough to do something about it.

Each definition below is implemented in [`sql/`](../sql) and tested against a dataset small enough to check by hand ([`tests/test_metrics.py`](../tests/test_metrics.py)).

## 1. Licences are not adoption

The number most rollouts report is licences assigned. It says what was bought, not what is used. Every rate here uses **licensed people** as the denominator, so an unused licence counts against the result instead of disappearing from it.

## 2. The funnel

| Stage | Definition | What a drop here usually means |
|---|---|---|
| Licensed | Has a licence | |
| Activated | Used it at least once in their first two licensed weeks | Nobody showed them where it is or what to use it for. Fix with onboarding, not more training. |
| Weekly active | Used it in the reporting week | Tried it, did not find a reason to come back. |
| Habitual | Used it in at least 3 of the last 4 weeks | This is adoption. Everything above it is trial. |

Report all four. A high activation rate with a low habitual rate is a novelty spike, and it looks like success for about a month.

## 3. Core measures

| Measure | Definition | Why it matters |
|---|---|---|
| Weekly active rate | Weekly active people / licensed people | The headline. Trend it, never report one week alone. |
| Habitual share | Habitual people / licensed people | The honest version of the headline. |
| Depth | Median uses per active person per week, and number of different apps used | Rising depth is a habit forming. Flat depth with rising reach is still trial. |
| Retention | Of the people habitual at week 8, the share still habitual at the latest week | A steady weekly rate can hide churn: new triers replacing people who drifted off. |
| Champion reach | Share of colleagues (champions excluded) who attended a session a champion led | Shows whether the champions network is doing anything beyond existing. |
| Department breakdown | Every measure above, by department | The organisation average hides the department that is going backwards. |
| Intervention effect | Change in the group that got the intervention, minus change in a comparison group over the same weeks | The only way to say training worked rather than that time passed. |
| Time saved (range) | See section 5 | What leadership actually wants to know. Handle with care. |
| Satisfaction | Pulse survey, 1 to 5 | Early warning: falling satisfaction comes before falling use. |

## 4. Take a baseline before the rollout

Measurement that starts at go-live cannot show change. Before licences are switched on:

- Time two or three common tasks per team on real work: drafting a standard document, answering a routine query, preparing a recurring report. Ten to fifteen timed examples per task is enough to see a real difference.
- Run the pulse survey once, so satisfaction and perceived workload have a starting point.
- Agree the reporting week, the departments and the minimum group size (section 9) with whoever owns the data.

## 5. Time saved: how to estimate it without overclaiming

This is the number most likely to be challenged, so it is built to survive the challenge.

1. **Ask, but report quartiles, not the mean.** Self-reported minutes saved are skewed: a few people report hours, and a mean follows them. Use the 25th percentile as the low estimate and the median as the central one.
2. **Only count people who actually used it recently.** A survey answer from someone inactive for a month is not about current use.
3. **Multiply by people, not licences.** Hours a week = minutes saved per person × average weekly active people ÷ 60.
4. **Give a range and say where it comes from.** "Between X and Y hours a week, self-reported, from N responses" is defensible. A single number with a pound sign is not.
5. **Corroborate with timed samples.** The baseline timings from section 4, repeated on the same tasks after rollout, are the strongest evidence. Where timed samples and survey answers disagree, believe the timings.

Survey answers overstate savings in most rollouts, partly from enthusiasm and partly because people who answer surveys are the keener users. Say so in the report rather than waiting to be asked.

## 6. Segment before you average

In the worked example, the organisation's weekly active rate rises steadily. Underneath it:

- One department adopts fast and stays high.
- One climbs slowly.
- **One starts strong and fades** as the novelty wears off. The average hides this completely.
- **One holds a steady rate while churning.** Its weekly rate stays around 60%, but only about half of its week-8 habitual users are still habitual at week 16. Retention shows what the rate cannot.
- One holds back, then jumps after a targeted intervention.

Every headline number should have a department breakdown one click away.

## 7. Proving an intervention worked

"Use went up after the training" is not evidence on its own: use might have gone up anyway. The design used here:

- **Two groups in the same department:** people who were trained and people who were not.
- **Two windows:** four weeks before the intervention and four weeks after it had time to settle, skipping the ramp-up weeks in between.
- **The effect is the difference between the changes.** If trained people went from 22% to 73% weekly use and untrained people from 15% to 45%, training is associated with about 21 points of the rise. The other 30 points came from something both groups shared, such as champions in every team.

Be honest about the limits. People were not randomly assigned to training, the comparison group is often small, and keen people sign up for training first. Report it as evidence, with the group sizes, not as proof.

## 8. What to ask in the pulse survey

Keep it under two minutes, or the response rate falls and only enthusiasts answer.

1. In a typical week, roughly how many minutes does the assistant save you? (number)
2. How satisfied are you with it? (1 to 5)
3. What is the one task you now use it for most? (free text)
4. What stops you using it more? (pick list: accuracy, don't know how, not allowed for my data, too slow, other)

Question 4 is where the next intervention comes from. In regulated teams, "accuracy" and "not allowed for my data" usually top the list, and the fix is guidance and review steps, not more feature training.

## 9. Privacy and trust

Usage data is about people, so treat it that way.

- **Report at team level and above, never individuals.** Set a minimum group size (five is common) and suppress any group smaller than that.
- **Never use adoption data for performance management.** Say so at launch. Once people suspect their usage is being watched, they either stop using the tool or game the numbers.
- Agree with the data protection officer what is collected, why, and for how long. Usage logs are personal data under UK GDPR.

## 10. Reporting

| Audience | Cadence | What they see |
|---|---|---|
| Rollout team | Weekly | Funnel, department breakdown, depth, survey themes |
| Department leads | Fortnightly | Their department against the organisation, with one suggested action |
| Leadership | Monthly | Weekly active and habitual rates, time-saved range with its caveats, the one or two things that need a decision |

## What this repository does not cover

- Data extraction. The example reads three CSV files. In a Microsoft 365 tenant the equivalent data comes from the Copilot usage reports in the admin centre or the Microsoft Graph reports API, at user level only where privacy settings allow.
- Quality of output. These measures say whether people use the assistant, not whether its answers are right. That needs a separate review process.
