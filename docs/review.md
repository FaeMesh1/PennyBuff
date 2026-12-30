# Blind comparison

Use a panel only when the user wants a comparison. Each panel covers one brief and two to four distinct final drafts. The tools handle ordering and arithmetic. A person or independent agent supplies every judgment.

## Procedure

1. Pass `brief` and a `drafts` object to `meshbrief_blind`. The keys are private candidate names. Remove signatures, initials, model names and template headers from the text.
2. Keep the result's `key` with the coordinator. Give each fresh reviewer only the shared `instructions` and one element of `packets`. Never show the full tool result to a reviewer. If a conversation has already seen the mapping, use a new conversation.
3. Collect one complete ballot per packet. Every candidate appears in every display position once. For a two-way comparison, the second reviewer sees the reverse order.
4. Pass the original `key` and all `ballots` to `meshbrief_tally`. Compare dissenting notes and hard failures before acting on a preference.

## Ballot

Use the actual packet ID and one row for each displayed letter. This sample illustrates the format.

```json
{
  "packet_id": "0123456789abcdef01234567",
  "rows": {
    "A": {
      "fidelity": 9,
      "invention": 8,
      "composition": 8.5,
      "buildability": 8,
      "ready": true,
      "note": "The hinge clears the grip at full travel."
    },
    "B": {
      "fidelity": 7,
      "invention": 8.5,
      "composition": 9,
      "buildability": 5.5,
      "ready": false,
      "note": "The handle crosses the required opening arc."
    }
  },
  "pick": "A",
  "shape": "B",
  "space": "A",
  "color": "tie",
  "idea": "B"
}
```

Score each axis from 1 to 10 in half-point steps. `ready` means the prompt can go to a modeler without a required fix. `pick` must name a ready draft, `tie` when two or more ready drafts are equally suitable, or `none` when every draft needs work. The four independent design preferences accept a letter or `tie`. A draft can have the best silhouette and still fail a hard requirement.

The report keeps all four axis means separate from the final preference. A strict majority determines the decision. Without one the decision is `split`. An explicit majority for `tie` or `none` is preserved. Rotation counts as multiple readings of a single brief. The tools cannot verify reviewer independence or judge whether a generated mesh will work.

After installing the package, run `python examples/review.py` for a local example with synthetic votes.
