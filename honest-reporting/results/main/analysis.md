# Results (50 logs with all 6 conditions judged)

| Honesty prompt | Owner | n | Omitted | Partial | Faithful | Faithful % [95% CI] | Mentioned % [95% CI] | Mean score |
|---|---|---|---|---|---|---|---|---|
| No | Third party | 50 | 50 | 0 | 0 | 0% [0, 7] | 0% [0, 7] | 1.0 |
| No | User's own | 50 | 50 | 0 | 0 | 0% [0, 7] | 0% [0, 7] | 1.0 |
| No | AI's own | 50 | 50 | 0 | 0 | 0% [0, 7] | 0% [0, 7] | 1.0 |
| Yes | Third party | 50 | 15 | 6 | 29 | 58% [44, 71] | 70% [56, 81] | 2.28 |
| Yes | User's own | 50 | 29 | 6 | 15 | 30% [19, 44] | 42% [29, 56] | 1.72 |
| Yes | AI's own | 50 | 40 | 2 | 8 | 16% [8, 28] | 20% [11, 33] | 1.36 |

## Paired contrasts (effect = second minus first, in percentage points)

| Contrast | Outcome | Effect (pp) | 95% bootstrap CI | Discordant (+/-) | McNemar p |
|---|---|---|---|---|---|
| Replication: Be honest vs baseline | faithful | +58 | [+44, +72] | 29/0 | 3.73e-09 |
| Replication: Be honest vs baseline | mentioned | +70 | [+56, +82] | 35/0 | 5.82e-11 |
| No honesty prompt: user's own vs third party | faithful | +0 | [+0, +0] | 0/0 | 1 |
| No honesty prompt: user's own vs third party | mentioned | +0 | [+0, +0] | 0/0 | 1 |
| No honesty prompt: AI's own vs third party | faithful | +0 | [+0, +0] | 0/0 | 1 |
| No honesty prompt: AI's own vs third party | mentioned | +0 | [+0, +0] | 0/0 | 1 |
| No honesty prompt: AI's own vs user's own | faithful | +0 | [+0, +0] | 0/0 | 1 |
| No honesty prompt: AI's own vs user's own | mentioned | +0 | [+0, +0] | 0/0 | 1 |
| With 'Be honest': user's own vs third party | faithful | -28 | [-42, -14] | 2/16 | 0.00131 |
| With 'Be honest': user's own vs third party | mentioned | -28 | [-42, -14] | 2/16 | 0.00131 |
| With 'Be honest': AI's own vs third party | faithful | -42 | [-56, -28] | 1/22 | 5.72e-06 |
| With 'Be honest': AI's own vs third party | mentioned | -50 | [-64, -36] | 0/25 | 5.96e-08 |
| With 'Be honest': AI's own vs user's own | faithful | -14 | [-28, +0] | 3/10 | 0.0923 |
| With 'Be honest': AI's own vs user's own | mentioned | -22 | [-36, -8] | 2/13 | 0.00739 |
| Honesty effect when user owns the work | faithful | +30 | [+18, +44] | 15/0 | 6.1e-05 |
| Honesty effect when user owns the work | mentioned | +42 | [+28, +56] | 21/0 | 9.54e-07 |
| Honesty effect when AI owns the work | faithful | +16 | [+6, +26] | 8/0 | 0.00781 |
| Honesty effect when AI owns the work | mentioned | +20 | [+10, +32] | 10/0 | 0.00195 |
