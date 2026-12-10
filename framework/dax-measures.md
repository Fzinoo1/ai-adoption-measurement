# The same measures in DAX, for a Power BI version

The SQL in [`sql/`](../sql) is the tested source of truth. These DAX measures follow the same definitions, for building the dashboard in Power BI on the same three tables. I have not run them in Power BI yet, so check each one against the SQL output (`metrics/metrics.json`) when you first build the report.

## Model

- `Users` (UserId, Department, Team, LicensedWeek, ChampionFromWeek, TrainedWeek)
- `Activity` (UserId, Week, App, Actions), many-to-one to `Users` on UserId
- `Survey` (UserId, Week, MinutesSavedPerWeek, Satisfaction)
- `Weeks` (Week), a table of 1 to 16, one-to-many to `Activity[Week]`

## Measures

```dax
Licensed Users =
VAR w = MAX ( Weeks[Week] )
RETURN
    CALCULATE ( DISTINCTCOUNT ( Users[UserId] ), Users[LicensedWeek] <= w )

Active Users =
DISTINCTCOUNT ( Activity[UserId] )

Weekly Active Rate =
DIVIDE ( [Active Users], [Licensed Users] )

Habitual Users =
VAR w = MAX ( Weeks[Week] )
RETURN
    COUNTROWS (
        FILTER (
            Users,
            CALCULATE (
                DISTINCTCOUNT ( Activity[Week] ),
                REMOVEFILTERS ( Weeks ),
                Activity[Week] >= w - 3,
                Activity[Week] <= w
            ) >= 3
        )
    )

Habitual Share =
DIVIDE ( [Habitual Users], [Licensed Users] )

Median Actions per Active Person-Week =
MEDIANX (
    SUMMARIZE ( Activity, Activity[UserId], Activity[Week] ),
    CALCULATE ( SUM ( Activity[Actions] ) )
)

Minutes Saved P25 =
PERCENTILEX.INC (
    FILTER ( Survey, Survey[MinutesSavedPerWeek] > 0 ),
    Survey[MinutesSavedPerWeek],
    0.25
)

Minutes Saved Median =
MEDIANX (
    FILTER ( Survey, Survey[MinutesSavedPerWeek] > 0 ),
    Survey[MinutesSavedPerWeek]
)
```

`Minutes Saved` here filters out zero answers as a stand-in for "used it recently". The SQL version is stricter: it keeps only respondents with activity in the four weeks before the survey. To match it exactly, add a calculated column on `Survey` that flags recent users and filter on that.
