# The mechanical whale

[Back to the scene](../README.md#shipyard) · [Full Blender request](shipyard-request.txt?raw=1) · [Try the searches](#try-the-searches)

**What’s the crane carrying?** A piece of the whale. Look at the gap between the blue plates and the tail.

![A gantry crane holds a curved armor plate next to the whale’s exposed ribs. One tail fluke is still a steel frame.](assets/shipyard-panel.webp)

> Its trolley holds one huge curved blue armor panel, inner stiffeners visible, suspended on a spreader beam, slings, and taut guide ropes just outside the exposed ribs, about to be seated.

## From a sentence to a shipyard

The original request was in Chinese. Here’s the English translation.

> Use PennyBuff to write a 3D modeling prompt for a sunlit shipyard where a giant blue mechanical whale is under construction.

**DeepSeek V4.1 Flash-1214 Max** wrote three prompts in three fresh OpenCode chats. The 448-word prompt chosen for the scene describes the whale, the dock and the moment just before the next panel goes on.

PennyBuff’s scene guidance asked for a route or sightline connecting the foreground, middle distance and background. DeepSeek used crane rails and a service road to lead the eye toward the harbor. The original run used general scene guidance without selecting a particular study or palette.

[Open the full request](shipyard-request.txt?raw=1) and send it to a fresh chat with an agent that can use Blender. It starts with `Use Blender.` and includes the full prompt. DeepSeek built the scene in Blender. The camera moves and editing came later.

## Try the searches

These are two separate examples you can run locally. Open the extracted `pennybuff` folder or the repository root and use Python 3.11 or later. Neither search needs an API key.

### Find a study

```sh
python -I -B scripts/agent.py prepare "A sunlit shipyard where a giant blue mechanical whale is under construction." --kind scene
```

Of 138 design studies, 48 cover scenes. Seven need an explicit water cue. The word `shipyard` alone leaves those out. Among the remaining 41, `construction` matches [Construction horizon](../meshbrief/data/studies.json).

The study describes a conduit running from a trench to a shed. Here’s the suggestion PennyBuff passes to the writer.

> Carry one continuous physical line through adjoining areas to make the wider site readable.

Try changing *under construction* to *in dry dock*.

```sh
python -I -B scripts/agent.py prepare "A sunlit shipyard where a giant blue mechanical whale is in dry dock." --kind scene
```

The match changes to `two-freight-routes`. The writer now gets a different suggestion.

> Provide a distinct transfer point between paths while keeping both approaches usable.

[How the study lookup works](design.md#scope-and-studies)

### Check a color

The brief asks for blue. To look for a particular blue, try `#1561B7`.

```sh
python -I -B scripts/agent.py search "#1561B7" --section palettes --limit 1
```

The match is **p117 · Poster Red & Clear Yellow**. Its four swatches are `#E33A29`, `#213450`, `#1561B7` and `#FBC724`.

Now ask for the exact shade and give PennyBuff a draft that only says *blue*.

```sh
echo "Create a 3D model of a mechanical whale with blue armor." | python -I -B scripts/agent.py finish "Use #1561B7 for the armor."
```

| Draft wording | Check result |
| --- | --- |
| `blue armor` | `Check the missing literal color values: #1561b7.` |
| `#1561B7 armor` | No missing color flag |

[Install PennyBuff](../README.md#try-it) · [See the other scenes](../README.md#more-scenes)
