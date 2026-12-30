# From a sentence to a scene

[See the renders](../README.md) · [Copy the prompts](../README.md#the-prompts) · [Writing records](gallery.json) · [Download the Blender files](../README.md#blender-files)

**PennyBuff helps write the prompt.** The model decides what to build. Here are the actual suggestions DeepSeek V4.1 Flash-1214 Max received and what it did with them.

## Whale town

> I want a seaside town built on the skeleton of a giant whale.

PennyBuff found [`many-roofs`](../meshbrief/data/studies.json) and supplied this idea.

> Keep the number of buildings legible by grouping roofs around open gaps. Let homes, shops and gathering spaces have different profiles.

DeepSeek specified twelve houses in four groups of three. The gaps reveal the ribs. It also worked out how to hang the town from the skeleton.

> Timber saddles and crossbeams, clamped across the ribs without cutting them, carry the town.

Try the same lookup in the extracted `pennybuff` folder or the repository root with Python 3.11+.

```sh
python -I -B scripts/agent.py prepare "I want a seaside town built on the skeleton of a giant whale." --kind scene --text
```

That prints the writing task. Your chat model writes the answer.

## Paper mountains

The [direct prompt](flash-max.md#37) described a winding path. For the second prompt PennyBuff found `valley-bend`.

> Let a continuous feature disappear briefly behind a near mass and lead toward the far landmark.

DeepSeek turned that into a switchback trail. The near ridge hides the climbers for a moment and the pass tells you where they're headed. [Compare the full texts](flash-max.md#37).

## Mechanical snail

The study `lever-travel` suggested placing the end of one motion where it can start the next. The [assisted prompt](flash-max.md#11) describes a crankshaft, a rocker at each leg and the rods that connect them. The direct prompt called for articulated legs.

## Blueberry railway

No individual study matched this request. PennyBuff supplied its general object guidance on silhouette, connections and clearance. DeepSeek specified a steady rise of about 6.5 cm per turn to leave room for the train.

## Replay the writing steps

The [four records](gallery.json) contain the original inputs to `prepare`, the selected studies, the writing tasks and the delivered English prompts. The town and railway were written for the gallery. The mountains and snail use the answers from the 40-request review. All four used PennyBuff 0.1.0.

From the [source checkout](agents.md#local-setup), run this offline check. The small upload ZIP leaves out the examples.

```sh
python -I -B examples/replay.py
```

The check reconstructs the local guidance and runs `finish` on each **saved answer**. Add `paper-pass` to print that example. No model or API key is needed. To try the creative step yourself, give your agent the [original request](../README.md) in a new chat. Expect your own wording and design choices.

## Build from a prompt

Use a modeling agent with access to Blender. The gallery used DeepSeek V4.1 Flash-1214 Max in a fresh Codex workspace for each scene. The modeling request was the full English prompt prefixed with the Chinese equivalent of `Use Blender.` The workspace supplied Blender Python tools and the same art direction across scenes.

Here is a portable version of the workspace setup. Give it to the modeling agent separately from your design.

```text
Build an editable scene in Blender 5.2.2 LTS from an empty file.
Use Blender Python for geometry, materials, a world, lighting and a camera.
Use Z up, no external assets and a landscape 3:2 frame for the first view.
Set the main proportions, supports and sightlines before adding surface detail.
Keep the silhouette legible at thumbnail size. Check the view in Cycles.
Keep the objects editable and the file self-contained.
```

<details>
<summary>Read the original art direction shared by all four workspaces</summary>

> Aim for the kind of image that would make an artist open the file to see how it was built. Each key motif should come through in one camera view, even at a thumbnail size. Put the design where the audience can see it. Keep hard borders on manufactured shapes crisp and silhouettes of rounded forms fluid. Make the color relationships, highlight placement, reflected light, contact shadows and atmosphere carry the depth. Give the smallest meaningful detail enough screen area. Keep small surface texture subordinate to large designed shapes.
>
> Before working on fine detail, identify the main forms, proportions, supporting structure, traversable paths, view corridors, camera position and source of light. Plan how the viewer will see the subject and the surrounding space. Check roof intersections, legible access, scale, openings, structural supports, hills and terrain contact, and that repeated forms are orderly and purposeful. Maintain physical logic. Check the rendered silhouette and depth at a distance and then look for defects up close. Refine anything blocking a key feature or hurting the composition. The camera should feel deliberately chosen. Allow room for a large focal point. Preserve every explicit request.

</details>

## Render a saved scene

Open a [scene file](../README.md#blender-files) in Blender 5.2.2 LTS. Press `F12` to use its active gallery camera. To compare framing, select another camera in the Outliner, then choose **View → Cameras → Set Active Object as Camera** in the 3D Viewport.

| Scene | Original camera | Gallery camera | Output |
| --- | --- | --- | ---: |
| Whale town | `ThreeQuarter_Shore_Camera` | `View - promenade` | 2400 × 1350 |
| Blueberry railway | `Three-Quarter Camera` | `View - railway` | 2160 × 1420 |
| Paper mountains | `Camera_ThreeQuarter` | `View - diagonal` | 2160 × 1338 |
| Mechanical snail | `Hero_Camera` | `View - march` | 2160 × 1360 |

For the water drop, open the snail file and choose `View - dew` under **PennyBuff | Extra views**. Set the output to 2160 × 1326. To see the original composition in any scene, switch to its original camera and use a 3:2 frame.
