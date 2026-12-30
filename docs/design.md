# How guidance is selected

A modeling prompt needs to describe something an artist can build. The agent makes the design decisions. PennyBuff contributes an optional precedent, a small number of checks and a clean handoff.

## Where the controls matter

| Argument to `prepare` | Default | Effect |
| --- | --- | --- |
| `kind` | `auto` | Set `object`, `building` or `scene` to override English subject matching. Uncertain automatic matches can return `open`. |
| `mode` | `balanced` | Suggest one relevant principle when one matches. `explore` leaves automatic examples out of the writing task. `direct` sends the task and brief alone. |
| `study` | `auto` | Use `off` or pin a compatible study ID. In explore mode an explicit study can still be used. |
| `palette` | `auto` | Let the agent choose, set `off` to omit color advice, or suggest one palette by ID. |
| `variation` | `0` | Rotate among up to six relevant options. The same inputs yield the same choices. |
| `references` | `false` | Request full records for up to three matches per library. Compact mode normally returns only IDs and matched tags. |
| `draft` | Empty | Select revision mode, omit new references and focus on the requested change. |
| `keep` | Empty | Identify invariants for revision. Requires a draft. |

Direct and revision modes reject pinned studies and palettes. If `draft` is present, revision mode takes precedence. A pinned palette supplies names, color samples and an application idea. Use `references=true` to see full automatic suggestions. The writer always has the final say.

## Scope and studies

A village bakery and a village with a bakery describe different scales. The matcher considers the main noun phrase, groups, counts and spatial relationships. Common negative phrases and decorative motifs are omitted from the search text. The original brief remains intact apart from outer whitespace. An English translation helps when the user writes in another language. The agent must still preserve original labels and check the actual request.

Study retrieval uses phrases, normalized tags and the main subject. Generic style words alone rarely identify a useful study. A floating island does not establish water. A tower belonging to a castle does not automatically imply an entire settlement. These are heuristics. Explicit scope and unassisted writing remain available for ambiguous subjects.

## Material and color

The agent decides which surfaces share materials. Keep a room, street or settlement coherent through repeated relationships while allowing different groups to have their own colors. An agent can look up alternatives by material, atmosphere or palette ID.

To find supporting materials for a fixed color, pass one `#RGB` or `#RRGGBB` value as the complete palette query. For example, `meshbrief search "#85B9CA" --section palettes` returns the exact sky blue in `p113` first. With no exact match, results are ordered by the smallest Euclidean distance to a swatch in Oklab. The `nearest` field identifies the query, sample, name, distance and exact-match flag. Keep the user's color unchanged even when borrowing the rest of a palette.

Automatic ranking uses theme tags and, for some mood words, lightness and chroma derived from sRGB swatches in Oklab. These values support retrieval and have no bearing on the evaluation score. A named color, recognizable literal value, excluded color or request for unpainted geometry can suppress a palette, even a pinned one. The detector is intentionally cautious. A term like “rose” may refer to a flower. If uncertain, preserve the original subject and apply the user's actual intent.

## Delivery

`finish` trims outer whitespace, adds a 3D modeling instruction if needed and rejects recognizable reasoning blocks, tool markup and code fences. It checks the draft against the brief and, on edits, any `keep` text. It leaves design changes to the writer.

For example, “six windows and two doors” and “two windows and six doors” contain the same numbers. The English checks can flag both swapped counts. They also look for missing values, unit changes, literal colors, quoted lettering, common exclusions and some misplaced objects or blocked entrances. A flag asks the writer to inspect a passage. Equivalent wording can still trigger one.

### What the writer still needs to check

`flags` lists possible text discrepancies. `checks` gives the agent design questions to answer even when that list is empty. These three prompts from the 0.1.0 review illustrate the difference.

| Request | What the reviewers noticed | How to check the design |
| --- | --- | --- |
| [Rescue sled](flash-max.md#08) | Raised rails and lower runners were meant to share a hinge axis. | Trace the pivot line in side view. Show how both parts reach that line. |
| [Noodle shop](flash-max.md#20) | The draft assigned four meters to the alley and left the shop width unresolved. | Put the dimension next to the storefront and fit the counter, supports and separate stair entrance within it. |
| [Tram depot](flash-max.md#38) | The staff route ran from the left wall to a pit on the right without a clear way past the tracks. | Walk the route. Place both endpoints on the same side or show exactly where the route bypasses the tracks. |

The [regression tests](../tests/test_showcase.py) check that the writer receives the relevant question. The original drafts and review scores stay unchanged.

The content ID is a short deterministic fingerprint for matching outputs. It does not authenticate a writer.

## Testing a change

For a same-agent comparison, use the same brief, model settings and number of attempts. Give one fresh writer the `direct` writing task alone and another the `balanced` task. Suppress other skill instructions for the direct writer if the goal is to compare against an unassisted baseline. Commit to first drafts or a shared revision policy in advance. Review complete prompts using [independent packets](review.md). For downstream quality, compare actual assets under controlled generation settings and record failures separately.
