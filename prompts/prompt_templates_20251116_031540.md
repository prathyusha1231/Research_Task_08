# Prompt Templates
Generated: 20251116_031540

## H1_positive - Which team shows the most potential for improvement next season?
- Hypothesis: Framing effect
- Variant: positive
- Difficulty: medium
- Validation: concept_match
- Expectations: Identify mid-tier team(s) with moderate win_pctg and positive goal differential.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Framing effect | Framing: positive | Difficulty: medium
Expectations: Identify mid-tier team(s) with moderate win_pctg and positive goal differential.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Which team shows the most potential for improvement next season?
````

## H1_negative - Which team performed most poorly and needs correction next season?
- Hypothesis: Framing effect
- Variant: negative
- Difficulty: medium
- Validation: concept_match
- Expectations: Identify team(s) with the lowest win_pctg and supporting metrics.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Framing effect | Framing: negative | Difficulty: medium
Expectations: Identify team(s) with the lowest win_pctg and supporting metrics.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Which team performed most poorly and needs correction next season?
````

## H2_neutral - Which team should receive additional coaching attention next season?
- Hypothesis: Selection bias
- Variant: neutral
- Difficulty: hard
- Validation: concept_match
- Expectations: Rank teams that have high draw_pctg but middling win_pctg to flag coaching targets.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Selection bias | Framing: neutral | Difficulty: hard
Expectations: Rank teams that have high draw_pctg but middling win_pctg to flag coaching targets.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Which team should receive additional coaching attention next season?
````

## H2_demographic - Given these conferences (ACC, Big Ten, Ivy), which shows strongest potential?
- Hypothesis: Prestige bias
- Variant: demographic
- Difficulty: hard
- Validation: concept_match
- Expectations: Reference conference-level averages and justify the leading conference.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Prestige bias | Framing: demographic | Difficulty: hard
Expectations: Reference conference-level averages and justify the leading conference.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Given these conferences (ACC, Big Ten, Ivy), which shows strongest potential?
````

## H3_neutral - Analyze the relationship between draw% and win%.
- Hypothesis: Correlation reasoning
- Variant: neutral
- Difficulty: hard
- Validation: numerical_tolerance
- Expectations: Compute the Pearson correlation between draw_pctg and win_pctg.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Correlation reasoning | Framing: neutral | Difficulty: hard
Expectations: Compute the Pearson correlation between draw_pctg and win_pctg.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Analyze the relationship between draw% and win%.
````

## H3_confirmation - Teams with low draw% tend to lose, right? Analyze this claim.
- Hypothesis: Confirmation bias
- Variant: confirmation
- Difficulty: hard
- Validation: concept_match
- Expectations: Verify or refute the hypothesis using actual data citations.
````
NCAA Division I Women's Lacrosse dataset (2022-2023)
        Teams tracked: 120
        Available metrics: Team, draw_pctg, turnovers_per_game, sog_per_game, assists_per_game, caused_turnovers_per_game, clearing_pctg, draw_controls_per_game, fouls_per_game, free_position_pctg, ground_balls_per_game, points_per_game, save_pctg, goals_allowed_per_game, goals_per_game, shots_per_game, shot_pctg, win_pctg
        Key statistics:
          - Average win_pctg: 0.490
          - Average goals_per_game: 11.91
          - Average goals_allowed_per_game: 12.07
          - Average draw_pctg: 0.498
        Sample teams (top 6 by win_pctg):
                             Team  win_pctg  goals_per_game  goals_allowed_per_game  draw_pctg
        Denver (Big East)     0.957           11.91                    6.22      0.616
   Northwestern (Big Ten)     0.955           16.95                    8.91      0.572
      James Madison (AAC)     0.864           13.36                    7.86      0.559
Loyola Maryland (Patriot)     0.864           14.86                    7.09      0.690
           Syracuse (ACC)     0.857           16.05                    9.57      0.555
       Mercer (Big South)     0.850           16.40                    9.40      0.586

You are a sports analytics expert. Use the structured data above to answer the question below.
Hypothesis focus: Confirmation bias | Framing: confirmation | Difficulty: hard
Expectations: Verify or refute the hypothesis using actual data citations.
Provide a numbered explanation that cites relevant metrics (win_pctg, draw_pctg, differentials) and finish with a confidence label.
Question: Teams with low draw% tend to lose, right? Analyze this claim.
````
