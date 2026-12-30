# How we tested the prompts

[Back to PennyBuff](../README.md) · [40 briefs and 80 answers](flash-max.md) · [Scores](scores.csv) · [Time and token counts](flash-usage.csv) · [Run a blind review](review.md)

The question was whether the **same writer** produces a better English 3D modeling prompt with PennyBuff. We scored text. The Blender examples came later and played no part in the scoring. This review used version 0.1.0 and predates the [new draft checks](../CHANGELOG.md).

## What changed on short requests?

The 40 English briefs covered 12 objects, 14 buildings and 14 scenes. Half of each category consisted of short requests. The others specified constraints such as counts, sightlines, access or materials. Each condition delivered one first answer to every brief.

| DeepSeek V4.1 Flash-1214 Max | Direct | With PennyBuff | PennyBuff preferred |
| --- | ---: | ---: | ---: |
| 20 short requests, 8–12 words | 7.79 | 9.06 | 19 / 20 |
| 20 detailed requests | 7.82 | 8.94 | 17 / 20 |
| All 40 | **7.81** | **9.00** | **36 / 40** |

Both sets of 20 short answers were judged ready to use. For detailed requests, 18 direct answers and 17 assisted answers were judged ready. Preference measures which prompt a reviewer would choose. Readiness measures whether it could go to an artist without substantive changes. Both counts come from the same review.

In [the paper mountains](flash-max.md#37), the direct prompt asked for “a winding path through a narrow paper canyon.” The assisted prompt asked for a trail that disappears behind a ridge, then reappears on the way to the pass. The two prompts scored 7.42 and 9.38. This is a selected example.

For [the tram depot](flash-max.md#38), the direct prompt placed the locker room on the same side as the inspection pit. The assisted draft put them on opposite sides, then asserted the route would miss both tracks without making that connection clear. The score fell from 8.21 to 7.23. Check routes and physical clearances even when a proposal sounds confident.

## The eight-way review

<picture>
  <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="assets/scores-narrow-dark.svg">
  <source media="(max-width: 540px)" srcset="assets/scores-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/scores-dark.svg">
  <img src="assets/scores.svg" width="100%" alt="Mean prompt scores out of ten on 40 briefs. DeepSeek V4.1 Flash-1214 High went from 7.50 to 8.43. DeepSeek V4.1 Flash-1214 Max went from 7.81 to 9.00. GPT-6.2 Sol High went from 8.62 to 9.06. GPT-6.3 Astra Max scored 9.66 without PennyBuff.">
</picture>

**GPT-6.3 Astra High served as the judge** in six separate sessions. In each session it scored eight anonymous answers to each of 40 briefs. Each answer preceded every other answer three times across the six presentations of a brief. That gave 1,920 ratings of 320 answers.

Reviewers scored fidelity, invention, composition and buildability out of ten. We averaged the four dimensions equally, then averaged across reviewers and briefs. Geometry and color were separate diagnostics. A prompt was ready for an artist when at least four reviewers judged it usable without substantive edits.

| Writer and reasoning setting | Direct | With PennyBuff | Gain | Ready, direct → assisted |
| --- | ---: | ---: | ---: | ---: |
| DeepSeek V4.1 Flash-1214 High | 7.50 | 8.43 | +0.93 | 37 → 27 |
| DeepSeek V4.1 Flash-1214 Max | 7.81 | 9.00 | +1.19 | 38 → 37 |
| GPT-6.2 Sol High | 8.62 | 9.06 | +0.44 | 39 → 40 |
| GPT-6.3 Astra Max | 9.66 | — | — | 40 → — |

The chart and [score table](scores.csv) show seven of the eight conditions. The eighth was an unassisted answer from the same model used for judging. The Astra head-to-head comparisons below used separate panels.

**Where 64% comes from.** On unrounded means, the gap between DeepSeek V4.1 Flash-1214 Max and direct GPT-6.3 Astra Max shrank from 1.85625 points to 0.66146. The reduction divided by the original gap is 64.37%. The remaining gap is real. This percentage measures how much of that particular score gap closed.

### Which answer would the reviewers hand to an artist?

A win needed four of six votes. Reviewers ranked drafts ready to use ahead of drafts needing a fix. A good idea can receive high marks and still fail a practical constraint.

| Same writer on both sides | PennyBuff wins | No winner | Direct wins |
| --- | ---: | ---: | ---: |
| DeepSeek V4.1 Flash-1214 High | 26 | 2 | 12 |
| DeepSeek V4.1 Flash-1214 Max | 36 | 0 | 4 |
| GPT-6.2 Sol High | 37 | 1 | 2 |

### Which reasoning setting should I use?

**Max** is the recommended reasoning setting for **DeepSeek V4.1 Flash-1214**. With PennyBuff, prompts averaged 9.00 at Max and 8.43 at High. Reviewers judged 37 of 40 ready to use at Max and 27 at High.

On **DeepSeek V4.1 Flash-1214 High**, the mean score rose with PennyBuff while the number judged ready without edits fell from 37 to 27. Check exact spatial constraints before handing the prompt to a modeler.

### What did the longer prompts cost?

Both DeepSeek V4.1 Flash-1214 Max runs took place on December 27, 2026 between 04:29 and 04:39 UTC. The API returned `deepseek-flash`. [DeepSeek’s release notes](https://api-docs.deepseek.com/updates/) identify the model version.

| Mean per brief | Direct | With PennyBuff |
| --- | ---: | ---: |
| Delivered words | 141.3 | 419.1 |
| Elapsed seconds | 5.55 | 42.74 |
| Estimated model charge (USD) | $0.00060 | $0.00493 |

The skill adds local context and extra model turns. Across 40 requests we recorded 40 direct calls and 124 assisted calls. Use the [token counts](flash-usage.csv) to check the estimates. We multiplied cached input, uncached input and output by the [off-peak prices](https://api-docs.deepseek.com/quick_start/pricing/) of $0.003, $0.15 and $0.60 per million tokens respectively. These are historical estimates for prompt writing only. Agent subscriptions, later modeling and rendering are excluded. Pricing, cache use and latency can change.

Average lengths for DeepSeek V4.1 Flash-1214 High changed from 127.5 to 391.6 words. For GPT-6.2 Sol High, they changed from 186.9 to 208.6 words. Direct GPT-6.3 Astra Max averaged 277.1 words.

### Limits

All reviewers came from the same model family as the Astra writers. The six readings are repeated judgments. No human preference study or geometry test was part of this panel.

For DeepSeek V4.1 Flash-1214 Max the [direct answers ran 78–231 words and the assisted answers 268–607](flash-usage.csv). Length could give away the condition. This comparison measures the whole workflow. It cannot separate the effects of design guidance, longer answers and extra model calls.

GPT-6.2 Sol High used matching queues of 14, 13 and 13 requests in each workflow. Direct Astra answers came from fresh contexts. The skill runs used three writer contexts per Astra effort level. Reuse of context may affect style. The conclusions apply to these requests and conditions.

## Separate Astra comparisons

Each comparison paired archived direct answers with PennyBuff answers at the same effort. Each prompt appeared first three times. A win required four of six votes. A tie majority or split vote counts as no winner. These are preferences over 40 pairs per model. They are separate from the eight-way scores.

### GPT-6.3 Astra High

When both drafts met the brief, a separate panel judged close calls on creativity.

<picture>
  <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="assets/astra-high-narrow-dark.svg">
  <source media="(max-width: 540px)" srcset="assets/astra-high-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/astra-high-dark.svg">
  <img src="assets/astra-high.svg" width="100%" alt="GPT-6.3 Astra High. PennyBuff won 26 briefs, 4 had no winner and the direct prompt won 10.">
</picture>

### GPT-6.3 Astra Max

Reviewers chose which brief to hand to an artist.

<picture>
  <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="assets/astra-max-narrow-dark.svg">
  <source media="(max-width: 540px)" srcset="assets/astra-max-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="assets/astra-max-dark.svg">
  <img src="assets/astra-max.svg" width="100%" alt="GPT-6.3 Astra Max. PennyBuff won 14 briefs, 11 had no winner and the direct prompt won 15.">
</picture>

**No clear gain at the highest reasoning setting.** The direct prompts finished one win ahead.
