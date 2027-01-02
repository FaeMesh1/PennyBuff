<p align="center">
  <a href="README.md">English</a> · <strong>简体中文</strong>
</p>

<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/assets/pennybuff-dark.svg">
    <img src="docs/assets/pennybuff.svg" width="208" alt="PennyBuff">
  </picture>&nbsp;
  <img src="agents/pennybuff.png" width="56" alt="">
</p>

<p align="center">
  用中文说出你的想法，让 AI 帮你写好英文 3D 建模提示词。
</p>

<p align="center">
  <a href="downloads/pennybuff.zip?raw=1"><strong>下载技能</strong></a> ·
  <a href="#怎么安装">安装</a> ·
  <a href="#更多作品">作品</a> ·
  <a href="#提示词好在哪里">原理</a> ·
  <a href="#提示词盲评">盲评</a>
</p>

> **输入**　用 PennyBuff 帮我写个3D建模提示词，我想看一座正在建造蓝色机械巨鲸的造船厂。

**DeepSeek V4.1 Flash-1214 Max** 用 **PennyBuff** 把这句话写成了 448 词的英文提示词。在另一个对话里，同一模型照着提示词用 Blender 搭出了这个场景。

<p align="center">
  <a href="docs/shipyard.md">
    <picture>
      <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/shipyard-still.webp">
      <img src="docs/assets/shipyard.webp" width="896" alt="镜头从蓝色机械巨鲸的头部掠过，起重机吊着一块弧形装甲。鲸尾一侧已装好蓝色外壳，另一侧还露着钢架。">
    </picture>
  </a>
</p>

**注意看鲸尾。** 怎么让人一眼看出它还没造完？DeepSeek 给一侧尾鳍装上了蓝色外壳，另一侧只留下钢架。

<details>
<summary><strong>机械巨鲸造船厂</strong> · 复制完整英文建模指令</summary>

下面第一行告诉 Agent 用 Blender。把整段复制到能运行 Blender 的新对话里，就可以试着搭建这个场景。

```text
Use Blender.

Create a 3D scene of a sunlit shipyard where a colossal blue
mechanical whale is under construction. Stage it in a dry graving
dock on a clear, bright day with strong warm-white sunlight, crisp
cast shadows, and clean industrial realism. Place the viewer on an
elevated quay terrace at the dock’s forward-right corner, slightly
above the whale’s brow, looking diagonally along its near flank
toward the stern. The whale runs from its head at lower left to its
tail at upper right, spanning most of the view and remaining the
unmistakable focal point.

The roughly 100-meter whale has a broad blunt rostrum, a long
toothless mouth line, ventral throat pleats reinterpreted as narrow
intake grilles, two wide pectoral flippers with hinged joints, a
small dorsal fin, and horizontal twin tail flukes. Build it as a
heavy, structurally credible machine: the forward hull and far flank
are clad in fitted deep cobalt and marine-blue enamel armor plates
with crisp seams and a few lighter cerulean trim panels, while the
near mid-rear flank remains open. That stepped opening exposes pale
steel rib frames, a central spine truss, cylindrical drive housings,
brass hydraulic lines, cable looms, and red-oxide primer on
unfinished inner steel. The tail is partly assembled, with one fluke
finished in blue and the other still bare truss. A large unlit
sapphire-glass eye lens sits inside a blue brow ring.

Spanning the open section, a weathered cream-yellow double-girder
gantry crane rides on rails along both quay walls. Its trolley holds
one huge curved blue armor panel, inner stiffeners visible,
suspended on a spreader beam, slings, and taut guide ropes just
outside the exposed ribs, about to be seated. Two tiny riggers in
orange hard hats on rolling scaffolds guide the panel from either
side, clear of the load. A smaller jib crane lifts a tail spar near
the stern. The whale rests on keel blocks and padded steel cradles;
tiny workers, scaffold decks, ladders, tool carts, and neatly
stacked spare blue plates establish its scale.

Keep the foreground low and open: a narrow strip of concrete quay
with bollards, coiled mooring hawsers, a cable reel, and a small
tool trolley at the lower edges. Crane rails and a service road lead
past fabrication sheds and prefabricated rib sections to the closed
caisson gate at the far end, beyond which lie a strip of bright
harbor water, a low breakwater, and pale blue sky with thin clouds.
Use warm gray concrete, cream-yellow steel, red-oxide primer, and
orange safety gear as supporting colors around the whale’s dominant
blue. Favor clean hard-surface forms, readable silhouettes, and
restrained wear. No second whale, no floating components, no storm,
no night lighting, no neon glow.
```

</details>

[下载完整指令 TXT](docs/shipyard-request.txt?raw=1) · [查看造船厂制作记录](docs/shipyard.md) · [下载其他作品的 Blender 文件](#下载模型)

## 怎么安装

**先试一句，不用安装。** 把 [SKILL.md](SKILL.md?raw=1) 的内容和下面这段话一起发给你常用的 AI。它会在聊天里给你一段完整的英文提示词。

```text
用 PennyBuff 帮我写一段 3D 建模提示词。
我想把一家自助洗衣店开在灯塔里。
```

想局部修改，接着说就行。模型会把改好的完整提示词发给你。

> 螺旋楼梯保留。六台洗衣机全放在一楼，给门口留一条能走人的过道。

要用本地设计参考、调色盘和提示词检查，请下载 **[pennybuff.zip](downloads/pennybuff.zip?raw=1)**。按你用的工具选一行就好。

| 你用的工具 | 安装方法 |
| --- | --- |
| [Claude](docs/agents.md#claude) | 在 **Plugins → Add → Upload plugin** 上传 ZIP，无需解压。 |
| [WorkBuddy](docs/agents.md#workbuddy) | 在 **Skills → Add skill → Upload skill** 上传 ZIP，无需解压。 |
| [Claude Code](docs/agents.md#claude-code) | 解压，把 `pennybuff` 文件夹放进 `~/.claude/skills/`。 |
| [Codex](docs/agents.md#codex) | 放进 `~/.agents/skills/`，在新对话里输入 `$pennybuff`。 |
| [Hermes Agent](docs/agents.md#hermes-agent) | 放进 `~/.hermes/skills/`，重开会话后输入 `/pennybuff`。 |
| [DeepSeek Harness（dsh）](docs/agents.md#deepseek-harness) | 放进 `~/.dsh/skills/`。如果已按 Codex 的方式装好，可以共用。 |

在 Windows 上，`~` 就是资源管理器地址栏里输入 `%USERPROFILE%` 后打开的文件夹。解压后确认 `pennybuff` 里面直接就是 `SKILL.md`、`scripts` 和 `meshbrief`。

本地工具需要 Python 3.11 或更高版本，也可以通过 [MCP](docs/agents.md#mcp-over-stdio) 接入。用 **DeepSeek V4.1 Flash-1214** 时，建议把[思考强度设为 **Max**](docs/benchmarks.md#which-reasoning-setting-should-i-use)。

[其他 Agent 和安装方式](docs/agents.md) · [只在一个项目里使用](docs/agents.md#try-one-project) · [命令行安装](docs/agents.md#local-setup)

想留着下次建模时用？在[仓库首页](https://github.com/FaeMesh1/PennyBuff)点一下 **Star**，以后就能在[你的 Stars](https://github.com/stars) 里找到它。

## 更多作品

这四个场景也由 **DeepSeek V4.1 Flash-1214 Max** 完成。图上方是用户输入的中文译文，图下方是英文提示词原文。复制时在开头加上 `Use Blender.`，就可以交给能操作 Blender 的 Agent。

**输入**　我想要一个建在巨大鲸鱼骨架上的海滨小镇。<br>
**Blender 效果**

![木栈道穿过鲸鱼肋骨下的红顶小屋，通往头骨上的灯塔。](docs/assets/whalebone.jpg)

<details>
<summary><strong>鲸骨小镇</strong> · 复制完整英文提示词</summary>

```text
Create a 3D scene of a compact seaside town built directly onto the
150-meter skeleton of a giant whale, resting on its back across a
shallow tidal shelf. The skeleton runs diagonally from its broad tail
flukes planted on a pale shingle beach in the lower left to its skull at
the water's edge on the middle right. Seven pairs of huge curved ribs
rise from the half-buried spine to form a row of open, cathedral-like
vaults, their weathered ivory bone clearly visible above and between the
buildings. Timber saddles and crossbeams, clamped across the ribs
without cutting them, carry the town. Compose the scene from an elevated
three-quarter viewpoint on the shore side, about 35 degrees above the
horizon, looking diagonally along the skeleton so the tail, market, rib
arches, skull gate, and harbor all read at once.

Under the two central rib vaults, a timber market square holds fish
stalls under faded rust-red canvas awnings, stacked crates, and a small
crowd. Twelve compact, gabled houses are grouped in four clusters of
three along the tail, the two outer rib shoulders, and the back of the
skull. They sit on staggered timber terraces bridged between the bones,
with deliberate gaps that expose the rib curves. Walls are chalk-white
plaster and salt-gray vertical boards; roofs alternate weathered
oxidized-copper teal and muted terracotta. The tallest structure is a
small square harbor tower set in a timber cradle on the upturned skull,
with a green copper roof and a harbor lamp.

At the seaward end, the whale's open jaws form a narrow harbor gate: the
lower jaw rests on a basalt ledge as a landing quay, and two small
fishing boats are moored inside the sheltered jaw. A continuous
boardwalk of salt-bleached planks links the tail landing in the
foreground, climbs a short stair to the market under the ribs, and
descends to the jaw quay, with small lantern posts marking the route.
The uplifted tail flukes frame the landward entrance and shelter the
smallest house cluster.

Set the scene at low tide with clear late-afternoon sun from the seaward
side: wet dark sand, charcoal basalt ledges, pale turquoise water, white
foam around the lowest bones, and a dark tidal stain along the base of
the skeleton. Use believable construction and clean, restrained
stylized-realistic forms; keep the palette limited to ivory bone,
charcoal basalt, salt-gray timber, chalk white, rust red, and teal
copper. Tiny people, boats, and gulls establish the vast scale. Keep the
town compact around the skeleton, with no buildings scattered over the
headland, no living whale, and no modern towers.
```

</details>

**输入**　一条绕着一摞蓝莓松饼盘旋而上的玩具铁路。<br>
**Blender 效果**

![樱桃红的小火车沿着木支架托起的螺旋轨道向松饼顶端爬升。](docs/assets/blueberry-express.jpg)

<details>
<summary><strong>蓝莓松饼小火车</strong> · 复制完整英文提示词</summary>

```text
Create a 3D model of a toy railway that spirals up a tall stack of
blueberry pancakes, presented as one isolated tabletop sculpture on a
plain light warm-gray ground and viewed from a three-quarter angle
slightly above the front so the rising spiral reads clearly. The stack
consists of five thick golden pancakes, each roughly 3.5 cm high and 24
cm across, with slightly irregular crowns, pale toasted rims, and softly
offset edges. Deep-indigo blueberries are baked into the exposed sides
and top of the stack. A shallow pool of glossy amber syrup with a violet
tint rings the top pancake and runs down one side in three short,
controlled drips.

A continuous narrow-gauge toy track of beechwood sleepers and dark
graphite-colored rails wraps around the outside of the pancakes in three
gentle turns, climbing at a steady pitch of about 6.5 cm from a small
rounded wooden launch platform on the ground to a terminus platform
sitting on the top pancake. Slender turned-beech posts with curved
brackets support the track from the exposed pancake rims, spaced so they
stay subordinate to the train and never block the spiral. Every loop
sits high enough above the one below to leave clear air over the train.

On the front lower turn, a small toy train climbs clockwise: a
cherry-red tank locomotive with a brass dome, cream cab, and navy funnel
pulls a coal tender and two cream-and-navy passenger coaches. Beside the
top terminus stands a miniature water tower made from an oversized
glossy indigo blueberry on a little wooden trestle, its spout aimed over
the track. Give the pancakes a soft baked sheen, the syrup a wet gloss,
the berries a dusty bloom, and the train a smooth enamel finish. Keep
the forms crisp and the composition uncluttered, with no sprinkles,
cutlery, plates, figures, or text.
```

</details>

**输入**　一支正在翻越折纸山脉的探险队。<br>
**Blender 效果**

![六名穿红衣的纸人沿赭色山路，向象牙白纸折成的山口攀登。](docs/assets/paper-pass.jpg)

<details>
<summary><strong>折纸山脉</strong> · 对比同一模型的两份英文提示词</summary>

**使用 PennyBuff**

```text
Create a 3D scene of a small expedition crossing a mountain range made
entirely of folded paper. Build the terrain from large sheets of matte
cardstock: an accordion-creased foreground spur on the left, a deeper
series of interlocking zigzag ridges across the middle distance, and a
high saddle between an angular peak and a lower sawtooth ridge at upper
right. Every slope should read as a continuous folded plane with sharp
creases, layered pleat edges, and visible paper thickness; vary the
folds from broad valleys to tight pleats to shape the ridgeline. Keep
the material unmistakably paper—subtle fiber grain, clean edges, no
stone, snow, soil, wood, or foliage—and do not make it look like
low-poly rock.

Run a narrow ochre paper trail from the lower-left foreground up a
sequence of switchbacks toward the saddle. Let it disappear briefly
behind the near spur, then reappear above and continue to the pass so
the route remains readable. Place a small paper base camp with two tents
near the bottom left, clear of the trail. A single-file party of six
tiny folded-paper mountaineers, with backpacks and walking poles, climbs
the trail: several figures in the foreground, two mid-slope near the
occlusion, and the leader almost at the pass. Give them vermilion outer
layers with charcoal packs, echoed by four small vermilion paper route
flags along the trail.

Use a slightly elevated three-quarter viewpoint looking across the
valley toward the saddle, with the foreground spur framing rather than
hiding the destination. Warm ivory and cool pale blue-gray paper sheets
define sunlit and shaded faces; keep the light directional from the
upper left, soft and clear, against a plain warm-white studio backdrop.
```

**同一模型直接写**

```text
Create a detailed 3D model scene of an expedition crossing a vast
mountain range made entirely of folded paper, featuring sharply creased
origami peaks, layered faceted ridges, visible paper grain, and
intricate fold lines; a tiny expedition team with backpacks, trekking
poles, and pack animals traverses a winding path through a narrow paper
canyon, emphasizing monumental scale and delicate geometric detail, with
soft directional lighting, subtle atmospheric haze, realistic matte
paper materials, and a high-quality stylized render composition.
```

[查看第 37 题的两份评分](docs/flash-max.md#37)

</details>

**输入**　一座会走路的迷你温室，由一只机械蜗牛驮着。<br>
**Blender 效果**

![黄铜与发蓝钢制成的机械蜗牛背着一座拱顶玻璃温室。](docs/assets/greenhouse.jpg)

<p align="center">
  <img src="docs/assets/raindrop.jpg" width="548" alt="一滴水从温室铜制排水管的末端落入蜗牛头顶的玻璃水箱。">
</p>

<details>
<summary><strong>机械蜗牛</strong> · 对比同一模型的两份英文提示词</summary>

**使用 PennyBuff**

```text
Create a 3D model of a tiny walking greenhouse carried by a mechanical
snail: a freestanding tabletop automaton about 34 cm long, 18 cm wide
and 25 cm tall, isolated with no base, ground plane or background. The
snail has no spiral shell; a miniature glasshouse takes the shell's
place on its back, leaving the front half of its brass-and-steel body
clear and readable as a snail.

The mechanical snail faces forward and slightly left. Its low, elongated
hull is blued gunmetal steel plate, riveted and slightly overlapping in
three segments that taper to a raised tail. The domed head carries two
telescoping brass eyestalks angled up and forward, each ending in a
round glass lens in a brass bezel, with two shorter jointed sensory
feelers below and a pair of small brass palps at the mouth. Under the
hull's flat skirt, six short two-segment legs run along each flank, each
with a brass hip pivot, a knee joint, a slim steel shin and a round flat
foot pad. Along each flank, between the rivet line and the leg roots, a
bright steel crankshaft drives a rocker arm at every leg through short
connecting rods. Freeze the gait mid-stride, legs on one side advanced
and on the other trailing, and keep clear space around the swinging legs
and between hull and greenhouse cradle.

The greenhouse is a Victorian miniature glasshouse about 17 cm long, 11
cm wide and 13 cm tall, seated in a shallow copper drip tray on a brass
cradle of four short stanchions, with two wing-nut clamps on its base
corners. It has a dark green cast-iron base, slender glazed walls of
rectangular panes, and a barrel-vaulted glass roof with thin glazing
bars divided into three bays. On the left flank, a small arched glazed
door with brass hinges and a round brass knob opens for tending the
plants. The front roof pane nearest the snail's head is propped open as
a vent by a slender brass stay. Through the clear panes: two planted
beds of dark soil with moss, small ferns and leafy seedlings, plus a
shallow seedling tray. A thin copper gutter runs along the front eave
and drains into a bent copper spout that reaches forward over the head,
ending in open air above a small glass cistern held in a brass cradle on
the snout below the eyestalk bases, with one bead of water at the spout
tip.

Materials: satin brass, brushed blued steel, dark green enameled cast
iron, clear glass with a faint aqua tint, copper with brown-green patina
confined to the gutter and spout, dark soil and fresh green foliage.
Clean shapes, restrained wear only at the leg joints and door edge,
crisp glass highlights, no decals and no text.
```

**同一模型直接写**

```text
Create a stylized 3D model of a tiny walking greenhouse carried on the
back of a mechanical snail, with a riveted brass-and-weathered-steel
chassis, articulated robotic walking legs, flexible antennae, and a
large glass conservatory dome mounted on its shell featuring arched
metal ribs, a miniature hinged door, a small roof vent, and lush tiny
plants visible inside; pose the snail in a gentle mid-step, emphasize a
charming readable silhouette, layered mechanical and botanical details,
grounded PBR materials, and game-ready geometry suitable for a
high-quality 3D asset.
```

[查看第 11 题的两份评分](docs/flash-max.md#11)

</details>

## 提示词好在哪里

拿[折纸山脉](docs/flash-max.md#37)来说。面对同一句话，**DeepSeek V4.1 Flash-1214 Max** 写出了两种不同的山路。

| 来源 | 山路怎么走（中文译意） |
| --- | --- |
| 模型直接写 | 一条小路蜿蜒穿过狭窄的纸峡谷。 |
| [PennyBuff 找到的构图建议](docs/gallery.md#paper-mountains) | 让一条连续的线在近处被短暂遮住，再把视线引向远处的地标。 |
| 模型用上这条建议后 | 小路在近处的山脊后消失一小段，从更高处重新露出来，一直通向山口。 |

这一小段遮挡拉开了前后两座山的距离。顺着重新露出的小路看过去，正好能看到探险队的目的地。

鲸骨小镇换了个问题。十二栋房子怎么排，才不会把鲸骨挡得严严实实？PennyBuff 建议[把屋顶分成几组，中间留空](docs/gallery.md#whale-town)。DeepSeek 把房子分成四组，每组三栋，还设计了夹在肋骨上的木鞍座和横梁，连骨头都不用切。

### 怎么查设计参考

拿造船厂做一次[本地检索演示](docs/shipyard.md#try-the-searches)。在英文需求里写上 *under construction*（正在建造），PennyBuff 会从 138 条设计参考里找到 **Construction horizon**。它建议用一条连续的线把不同区域串起来。放在码头上，这条线可以是从近处一直延伸到港口的起重机轨道。

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/shipyard-lookup-still.webp">
    <img src="docs/assets/shipyard-lookup.webp" width="680" alt="138 条设计参考中有 48 条与场景相关。筛选后剩下 41 条候选，construction 匹配到 Construction horizon。">
  </picture>
</p>

### 蓝色装甲配什么颜色

试着搜一下 `#1561B7`。在 132 套调色盘里，`p117` 正好用到了这个蓝色，另外三色是红、藏青和亮黄。

<p align="center">
  <picture>
    <source media="(prefers-reduced-motion: reduce)" srcset="docs/assets/shipyard-palette-still.webp">
    <img src="docs/assets/shipyard-palette.webp" width="680" alt="调色盘展开，展示 p117 中的红色、藏青、蓝色和亮黄色。">
  </picture>
</p>

如果你指定了 `#1561B7`，草稿里却只写了“蓝色”，PennyBuff 会[提醒模型漏掉了色号](docs/shipyard.md#check-a-color)。

这两次检索可以离线复现。造船厂原作采用了通用的场景构图建议，具体配色由 DeepSeek 决定。[查看原始创作记录](docs/shipyard.md#from-a-sentence-to-a-shipyard) · [复现其余四组检索](docs/gallery.md#replay-the-writing-steps)

## 提示词盲评

**DeepSeek V4.1 Flash-1214 Max 的提示词均分从 7.81 提高到 9.00，满分 10 分。** 与直接作答的 GPT-6.3 Astra Max（9.66 分）相比，分差缩小了约 **64%**。

**评委是 GPT-6.3 Astra High。** 评测共 40 道题，每题 8 份匿名答案，分 6 次独立会话盲评。评委只看英文提示词，按需求遵循、创意、构图和建模可行性打分。Blender 作品在评测结束后制作。

<picture>
  <source media="(max-width: 540px) and (prefers-color-scheme: dark)" srcset="docs/assets/scores-narrow-dark.svg">
  <source media="(max-width: 540px)" srcset="docs/assets/scores-narrow.svg">
  <source media="(prefers-color-scheme: dark)" srcset="docs/assets/scores-dark.svg">
  <img src="docs/assets/scores.svg" width="100%" alt="40 题英文提示词均分。DeepSeek V4.1 Flash-1214 High 从 7.50 升至 8.43，Max 从 7.81 升至 9.00，GPT-6.2 Sol High 从 8.62 升至 9.06，GPT-6.3 Astra Max 直接作答得 9.66。">
</picture>

图中空心点表示模型直接写，实心点表示使用 PennyBuff。

同样由 DeepSeek V4.1 Flash-1214 Max 写提示词，评委在 20 条简短需求中有 **19 次** 更喜欢使用 PennyBuff 的版本。在 20 条详细需求中，这个数字是 **17 次**。

能不能直接交给美术师，还要看具体限制。详细需求里，直接写的有 18 份可以原样交稿，使用 PennyBuff 的有 17 份。例如在[电车库这道题](docs/flash-max.md#38)里，模型没交代清楚人怎样才能避开两条轨道。

[评测方法](docs/benchmarks.md) · [逐题对照全部 40 组提示词](docs/flash-max.md) · [下载评分 CSV](docs/scores.csv?raw=1)

### 换成 Astra 呢

以下是另外两组独立盲评。每个模型都用两种方式回答同样的 40 道题，每题 6 票，至少拿到 4 票才算赢。

| 写提示词的模型 | 用 PennyBuff 胜 | 未分胜负 | 直接写胜 |
| --- | ---: | ---: | ---: |
| GPT-6.3 Astra High | **26** | 4 | 10 |
| GPT-6.3 Astra Max | 14 | 11 | **15** |

在 GPT-6.3 Astra Max 上，两边只差一题，没看到明显提升。

## 下载模型

这四个场景分别在独立的 Codex 会话中用 Blender 搭建。下载 `.blend` 文件，用 Blender 5.2.2 LTS 打开，按 `F12` 就能渲染主视角。

**[鲸骨小镇](docs/assets/whalebone.blend?raw=1)** · **[蓝莓松饼小火车](docs/assets/blueberry-express.blend?raw=1)** · **[折纸山脉](docs/assets/paper-pass.blend?raw=1)** · **[机械蜗牛](docs/assets/greenhouse.blend?raw=1)**

[切换摄像机](docs/gallery.md#render-a-saved-scene) · [查看 Blender 工作环境和建模指令](docs/gallery.md#build-from-a-prompt)

## 写一条提示词要花多少钱

PennyBuff 直接用你当前对话里的模型，无需训练或另买模型服务。查参考、检查草稿会多花一些时间和 token。

在上面 40 道题里，**DeepSeek V4.1 Flash-1214 Max** 直接写平均用时约 6 秒，费用约 0.00060 美元。配合 PennyBuff 平均用时约 43 秒，费用约 **0.00493 美元**。这是按[测试当时的低峰时段价格](docs/benchmarks.md#what-did-the-longer-prompts-cost)估算的提示词成本，建模和渲染另计。

---

[下载 PennyBuff](downloads/pennybuff.zip?raw=1) · [返回安装说明](#怎么安装) · [参与贡献](CONTRIBUTING.md) · [MIT 许可证](LICENSE) · [English](README.md)
