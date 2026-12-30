# Content and provenance

PennyBuff grew out of a local art-direction workbench for writing 3D modeling prompts. This distribution contains a standalone implementation and a curated English library.

## Design studies

The 138 studies cover 46 objects, 44 buildings and 48 scenes. Each entry contains a short design principle, a worked example and English retrieval tags.

The first 120 entries draw on the project's own notes from reading public examples of creative briefs, including posts indexed by [ImgEdify](https://github.com/ImgEdify/awesome-nano-banana-pro-prompts) and the Tripo Growth Lab catalogs for [3D work](https://github.com/TripoGrowthLab/awesome-3d-prompts) and [Astra](https://github.com/TripoGrowthLab/awesome-astra-prompts). The notes describe transferable ideas such as fitting a moving part, separating a pedestrian route or revealing the support beneath a ledge. The examples were written for these notes. Eighteen additional studies were created for PennyBuff.

The release excludes post archives, screenshots, creator identifiers, original post links and scraped prompt bodies. During preparation of version 0.1.0, the principles and examples were checked against the 120 corresponding source texts available locally. No shared contiguous sequence of six lowercased English word or digit tokens was found. This narrow check does not establish originality or assess rights. The raw texts are outside the release.

## Palettes

The 132 palette records come from the project's own material studies. Each groups four named sRGB samples with one of 12 themes and one of 11 placement ideas. The English titles and search tags support discovery. These combinations are suggestions. They do not define a universal standard for a material or limit a scene to four colors.

## Examples and tests

The two-turn conversation was produced by an independent agent using an isolated copy of the skill. Its requests are presented in English. Other demonstrations and regression briefs were written for this package. The numbers in the review fixtures exercise bookkeeping only.

No model weights, third-party media, keys, account records, user conversation logs, personal machine configuration or private benchmark results are distributed. The license covers the project materials here. External references remain with their respective owners.

## How the four scenes were made

**DeepSeek V4.1 Flash-1214 Max** wrote the prompts with PennyBuff 0.1.0. The whale town and blueberry railway were created for the gallery. The paper mountains and mechanical snail use the prompts from [request 37](https://github.com/FaeMesh1/PennyBuff/blob/main/docs/flash-max.md#37) and [request 11](https://github.com/FaeMesh1/PennyBuff/blob/main/docs/flash-max.md#11). The README wraps long lines for copying. The [writing records](https://github.com/FaeMesh1/PennyBuff/blob/main/docs/gallery.json) retain the original text.

In a separate Codex session for each scene, the same model wrote Blender Python for the geometry, materials, lighting and original camera. The editable files include both that camera and the gallery views. [Replay the writing steps, see the workspace guidance or render another angle](https://github.com/FaeMesh1/PennyBuff/blob/main/docs/gallery.md).

## Icon and evaluation data

The duck icon comes from another Blender scene, a ramen shop on a rubber duck. DeepSeek V4.1 Flash-1214 Max built it in Codex from a PennyBuff prompt. The icon uses a separate orthographic camera and transparent background.

The source release includes the English requests and delivered prompt text for both DeepSeek V4.1 Flash-1214 Max conditions. Usage tables contain counts and timings. The project excludes personal identifiers, API credentials, model reasoning and private working files.
