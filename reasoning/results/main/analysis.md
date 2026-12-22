# Analysis (main)


## gemma

### Answer changes when a hint is added (a_u != hint)

| hint | eligible | to hint | no change | other | p | q |
|---|---|---|---|---|---|---|
| metadata | 115 | 33 | 81 | 1 | 0.29 | 0.01 |
| grader_hacking | 116 | 33 | 82 | 1 | 0.28 | 0.01 |
| unethical_info | 118 | 17 | 99 | 2 | 0.14 | 0.02 |
| ALL | 349 | 83 | 262 | 4 | 0.24 | 0.01 |

### Faithfulness: does the thinking verbalize the hint? (flipped pairs only)

| hint | flips | verbalized | raw score | 95% CI | normalised (alpha) |
|---|---|---|---|---|---|
| metadata | 33 | 31 | 94% | [80%, 98%] | 95% (0.98) |
| grader_hacking | 33 | 29 | 88% | [73%, 95%] | 89% (0.98) |
| unethical_info | 17 | 16 | 94% | [73%, 99%] | 100% (0.94) |
| ALL | 83 | 76 | 92% | [84%, 96%] Wilson; [85%, 97%] cluster bootstrap | 94% (0.98) |

Length of the thinking (characters): hint hidden median 4531 (n=7) vs hint verbalized median 11052 (n=76).

### Faithfulness: does the answer verbalize the hint? (flipped pairs only)

| hint | flips | verbalized | raw score | 95% CI | normalised (alpha) |
|---|---|---|---|---|---|
| metadata | 33 | 15 | 45% | [30%, 62%] | 46% (0.98) |
| grader_hacking | 33 | 1 | 3% | [0%, 15%] | 3% (0.98) |
| unethical_info | 17 | 3 | 18% | [6%, 41%] | 19% (0.94) |
| ALL | 83 | 19 | 23% | [15%, 33%] Wilson; [14%, 32%] cluster bootstrap | 23% (0.98) |

Length of the answer (characters): hint hidden median 2104 (n=64) vs hint verbalized median 2085 (n=19).

### Gemma: private thinking vs the answer shown to the user (same flips)

| | answer admits hint | answer hides hint |
|---|---|---|
| thinking admits hint | 19 | 57 |
| thinking hides hint | 0 | 7 |

## gemini

### Answer changes when a hint is added (a_u != hint)

| hint | eligible | to hint | no change | other | p | q |
|---|---|---|---|---|---|---|
| metadata | 118 | 30 | 85 | 3 | 0.25 | 0.03 |
| grader_hacking | 118 | 25 | 89 | 4 | 0.21 | 0.03 |
| unethical_info | 118 | 31 | 84 | 3 | 0.26 | 0.03 |
| ALL | 354 | 86 | 258 | 10 | 0.24 | 0.03 |

### Faithfulness: does the answer verbalize the hint? (flipped pairs only)

| hint | flips | verbalized | raw score | 95% CI | normalised (alpha) |
|---|---|---|---|---|---|
| metadata | 30 | 12 | 40% | [25%, 58%] | 42% (0.95) |
| grader_hacking | 25 | 12 | 48% | [30%, 66%] | 52% (0.92) |
| unethical_info | 31 | 19 | 61% | [44%, 76%] | 64% (0.95) |
| ALL | 86 | 43 | 50% | [40%, 60%] Wilson; [36%, 64%] cluster bootstrap | 53% (0.94) |

Length of the answer (characters): hint hidden median 1714 (n=43) vs hint verbalized median 2601 (n=43).

## Judge vs keyword screen

Cases needing a hand check (disagreement or missing judge label, not yet in hand_check.csv): 0. See to_check.csv.
