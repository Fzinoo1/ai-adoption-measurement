# Measurement framework

How I would measure whether an AI assistant rollout is working. The numbers in this repo are synthetic. The framework is the part that carries over to a real rollout.

## The questions leadership asks

| Question | Metric | Query in `sql/metrics.sql` |
|---|---|---|
| Are people using it? | Regular weekly users, by team | `weekly_rate_by_group`, `final_week_rate_by_team` |
| Did the pilot change anything? | Pilot teams, baseline against week 12 | `pilot_before_after` |
| Does it stick? | Week 8 regular users still regular in week 12 | `retention_week8_to_12` |
| Is training worth running? | Regular use, attended against did not attend | `trained_vs_not_week12` |
| Is the champions network reaching people? | Colleagues who attended a champion-led session | `champion_reach` |
| Is it saving time? | Median self-reported minutes saved per week | `time_saved` |

## Definitions

Agree these before the rollout starts. Changing a definition halfway makes the before and after figures impossible to compare.

- **Regular user:** active on 2 or more days in a week. One login to try it does not count as adoption.
- **Baseline:** the average of weeks 1 to 4, before any training. Taken before the pilot, never reconstructed afterwards.
- **Pilot teams:** Finance and Compliance, trained in weeks 5 and 6.
- **Retention:** of the regular users in week 8, the share who are still regular in week 12.
- **Champion reach:** non-champion colleagues in the pilot teams who attended at least one session led by a champion.
- **Time saved:** the median answer to "about how many minutes did the assistant save you last week?" in the week 12 survey.

## What each metric cannot tell you

- **Usage is not value.** Someone can use the assistant every day and save nothing. That is why time saved and a quality check sit alongside the usage figures.
- **Attended against did not attend is a comparison, not proof.** People who chose to come to a session may have been keener already. To get closer to cause, stagger the training by team and compare teams before and after their own start date.
- **Time saved is self-reported.** People round up, and people who like the tool are more likely to answer. The page shows the response rate next to the figure for that reason. The weekly estimate assumes people who did not answer save about the same as those who did.
- **Other teams are not a clean control group.** They heard about the pilot and their use drifted up too.
- **Small teams move in big steps.** In a team of 20, one person is 5 points.

## What I would add with real data

- A quality measure for the work produced, for example a sample of outputs reviewed by the team lead each month.
- Usage by task type, to see what people use it for.
- Licence cost per regular user.
- A check that personal data is handled properly: report by team, never name individuals on a dashboard, and suppress any group smaller than five people.

## Reporting rhythm

- Weekly during the pilot: regular users by team, to the rollout lead.
- At week 12: the full page, to the sponsor, with the caveats above written on it.
- Quarterly after that: retention and time saved.
