# BLD Letter Memo

A compact training workspace for blindfolded 3×3 Rubik’s Cube solving.
Build a letter scheme and pair dictionary, train memo, time solves, trace
scrambles and study algorithms. Built with Python and Flet; runs in a browser
or as a desktop app. Current version: **2.68.0**.

Copy the address bar to share the screen you're on. For example, `#/timer/stats`
opens Blind Timer statistics, and `#/methods/edges/cases/UB/UL` opens the UF → UB → UL
case. Back and Forward revisit the tabs and cases you've opened. A link uses the
recipient's own history, letter scheme and preferred algorithms; it doesn't send
your solves, scramble or draft.

To practice what you've learned, mark cases **Learned** in Method Library, then turn on
**Learned cases only** beside the scramble in Blind Timer or Progressive Memo. One case
is enough. Full scrambles use both piece types when available; the Timer's **Edges only**
and **Corners only** sessions let you focus on one. Your scheme's usual walkthrough
solves each scramble without a separate parity, twist, or flip algorithm. Switching
the option off returns to regular scrambles.

In **Blind Timer**, click **Filters** beside **Learned cases only** to fine-tune your pool. Choose New, Learning, Learned, favorites,
target layers or the first and second targets. A full session has separate pools
for corners and edges. **Learned only**, **Learning only** and **All cases** reset just the
piece type you're editing. Use **Clear layers** to start with a single subset.
Check the matching counts, then **Apply filters** to start practice. **Cancel** keeps
your scramble. A piece type with no matching cases stays solved.

Filtered practice deals the eligible cases in a shuffled pass for each piece
type. It counts the cases in the verified solve, not the initial draw. A
scramble can be shorter when the remaining cases share pieces. Each activity
keeps its own pass in memory; changing pools or reloading starts a fresh pass.

By default, filtered scrambles trace in one cycle from each active buffer. In
**Practice → Filtered practice scrambles**, turn on **Allow cycle breaks** to
include scrambles checked against your scheme’s break priorities. If you choose a
different break yourself, you may encounter a case outside your filters. This
setting also applies to **Learned cases only** in Progressive Memo.

In **Progressive Memo → Saved attempts**, use the trash icon beside a time to delete
that attempt. It also comes out of Progressive Memo statistics.

## 3-style cases

The 3D player's Previous and Next arrows animate one execution step, including
grouped opposite turns. Repeated clicks adjust the destination. Use the move
track to jump directly to a position. In 2D stepping is instantaneous.

The library shortens setups when a compact equivalent commutator is available.
The original BLDDB moves still drive playback. The setup filter uses the revised
notation for the shortest listed algorithm. For your own notation, **Use shorter
setup** appears when a verified shorter form is available. It changes the draft;
save only if you prefer the new notation.

![Method Library with corner and edge study and trainer shortcuts](docs/method-library.png)

Choose **Corners** (UFR) or **Edges** (UF) in **Method Library**, then browse
cases or start a recall session. The columns stack on phones. The case library
shows BLDDB alternatives in source-count order. Choose an alternative or save
your own moves or commutator; each case keeps its own favorite, notes and
learning status. The edge catalog covers all **440 ordered pairs** on distinct
non-buffer edges and includes **3,394 move spellings**. No BLDDB network
request is needed during training. [Catalog credits and reproducible imports](third_party/blddb/NOTICE.md).

In either case library, open **More filters → Sort cases → Fewest moves first**.
**Setup moves** filters by the number of setup turns on that same shortest listed
algorithm. A longer alternative does not qualify the case. Ties follow library
order; verified personal algorithms can qualify if shorter. **Setup unknown** is
separate from **No setup**. Opening a ranked result previews the winning algorithm
without changing the one you use for practice.

The shared **Algorithm Playground** recognizes pure UFR corner and UF edge
cycles, shows their targets in your scheme, and links to the matching editor.
**Scramble walkthrough** uses the same library choices to demonstrate corner and edge solutions.

## Language / 语言

Open **Settings → General → Language / 语言** and choose **English** or
**简体中文**. The interface switches immediately and remembers the choice in
this browser, including when signed out. New browsers start in English.
Your scheme names, sticker letters, mnemonics, notes, algorithms and times
keep their original values. Language is separate from backups and cloud sync.

在 **设置 → 常规 → 语言 / Language** 中选择界面语言。此设置会保存在当前浏览器中。
编码方案、字母对联想词、公式和训练记录不会被翻译或改写。

## Training statistics

Open **Blind Timer → Statistics** or **Progressive Memo → Statistics**. Both
start with **all attempts** in the selected session or memo scheme. **Data
range** can restrict the report to the last 5, 12 or 50 attempts. The separate
**Chart view** setting changes the graph without changing your sample, odds
or training setup.

- **Timer overview:** success rate uses every attempt in the selected range.
  The mean gives every successful time equal weight; the median shows the
  middle successful time, with the middle 50% of times underneath. Both
  exclude DNFs and include +2 penalties. Total time on the timer includes
  failed attempts and excludes breaks and added penalties.
  The single, Ao5 and Ao12 **session PBs** share one small line below the
  charts in Statistics; they always refer to the whole timer session.
- **Forecasts & time goal:** below the chart, **Estimated valid Ao5** is the estimated time *if a new set of five produces
  a valid average*. It gives recent outcomes and successful times more weight.
  Relative to the latest attempt, one 20 attempts back has half the weight;
  one 40 back has a quarter. DNFs count as attempts. The forecast
  accounts for both five successes (drop fastest and slowest) and four
  successes with one DNF (drop the DNF and fastest success). The estimate
  appears after three successful times. No projected solves are saved.
- **Odds for the next five:** valid Ao5 (four or five successes in any order),
  four consecutive successes somewhere in the five, and all five successful.
  These estimates use the recency-weighted success rate and assume independent
  attempts. **Recent attempts** shows the latest recorded Ao5, the count of
  valid overlapping five-attempt windows, and current/longest success streaks.
- **Time goal:** enter a time such as `90` or `1:30.00` to estimate the chance
  of beating it with the next single or a valid Ao5 over five new attempts.
  Compare that with actual attempts and completed Ao5s under the same goal,
  using the selected range. Equal times do not beat the goal.
  A DNF single or DNF average does not beat a goal. With varied time histories,
  an ≈ beside the Ao5 odds identifies a repeatable sampling estimate.
- **Progressive Memo:** letter accuracy is correct letters divided by scored
  letters. The overview shows rounds, scored letters, perfect rounds, typical
  memo and recall times, and separate edge and corner accuracy when saved
  answers are available. Older summary-only rounds still count in the
  overall numbers. Filter by scheme without switching your active scheme.
- **Charts:** switch between **Time** and **Accuracy**. Time includes a
  distribution with exact counts per band; **Recorded Ao5** in Blind Timer
  plots consecutive five-attempt averages, starting at the fifth attempt in
  the selected range. Two DNFs make an Ao5 a DNF. The default trend line
  accumulates every attempt from the start of the selected range. Rolling
  median and accuracy lines of 5, 12 or 50 are optional. Long histories
  span the full horizontal axis: nearby attempts share a mark (their observed
  accuracy or median time). Hover or tap to see the attempt number or group
  range, the plotted value and the trend there. A × indicates a DNF; a single
  DNF shows its elapsed time in parentheses. Scroll the report below the
  pinned session/scheme and range filters to reach recent attempts and PBs.

## Optional WCA sign-in

Use **Settings → Account & sync → Sign in with WCA** on a configured site. Select
**Enable sync** to combine this device’s training history with your private cloud
workspace. Added solves from separate devices are kept. If you edited the same
letter-pair word differently, you can read both versions and pick one. A WCA
competition ID is optional. Training and JSON backups still work without signing in.

Site owner: [turn on WCA sign-in](docs/CLOUD_SYNC.md). New deployments default
to local storage until you connect your own WCA application and sync service.
See [patching instructions](PATCHING.md) for a routine update or the earlier 2.52.0 Worker repair.

## Workspaces

- **Home** — choose a setup, training or analysis activity.
- **Letter Schemes** — assign corner and edge letters with face cards or a 2D
  cube. Configure buffers, memo orientation and cycle-break priorities/stickers.
- **Letter Pairs** — build and rate your pair dictionary, with aliases and
  filters for focused editing.
- **Scramble Memo** — trace a real scramble using your scheme. Explore temporary
  cycle-break alternatives without changing saved preferences.
- **Method Library** — browse 378 UFR corner cases and 440 UF edge cases, save preferred
  algorithms, use linked move/commutator fields, explore arbitrary algorithms
  in the Playground, watch a Scramble walkthrough and train case recall.
- **Practice** — open Blind Timer, Progressive Memo, or the 3-style corner and edge trainers.
- **Timer** — a dedicated destination with sessions, history, averages and
  full-cube, edges-only and corners-only training.
- **Settings** — optional WCA sign-in and cloud sync, five light color themes, dark mode, navigation and backup import/export.

## Finding your way around

Desktop tabs keep all eight workspaces together. On compact screens, the header
shows your current page and **Open navigation** opens the complete page menu.
Sidebar and pop-out navigation remain available in Settings; their saved
preferences are retained across screen sizes.

Home groups its shortcuts by what you want to do:

| Category | Destinations |
| --- | --- |
| **Set up your memo** | Set up your letter scheme; Build your letter pairs |
| **Analyze a scramble** | Scramble Memo; Scramble walkthrough |
| **Learning material** | Method Library; Algorithm Playground |
| **Practice** | Blind Timer; Progressive Memo; 3-style corner and edge trainers |

Each full-width feature row is one keyboard-accessible link. The four groups
sit in two columns on wider screens and stack into one scrolling column on
phones. Descriptions and icon badges stay compact, with extra text room on
narrow screens. Home is a route chooser; it does not embed the tools.

Walkthrough and Playground open their sections directly in the existing
Method Library. The Method Library Home link opens its overview. Progressive
Memo opens directly in Practice; its back button still returns to the practice
menu. The **3-style corner trainer** and **3-style edge trainer** shortcuts open their
Method Library trainers, with separate filters and sessions. The top navigation and
the original routes remain available, including
Timer as its own destination. Planned modes stay under **More practice modes**.

Original two-tone line icons identify the features in Home, navigation and
the Practice/Method Library cards. They are drawn with Flet's native Canvas;
their colors follow all five light palettes and dark mode. Standard action
symbols such as Play, Save and Back keep their familiar meanings.

- **Letter Schemes:** use **Rename** beside the active scheme to edit its name
  in a dialog. Face cards, 2D cube entry order and buffer controls are unchanged.
- **Letter Pairs:** on smaller screens, **Filters** opens full-width scheme,
  status and rating controls. The main page keeps search and the pair list in
  view. Rating summaries remain explicit, and short screens put them in Filters.
- **Scramble Memo:** the input identifies the active scheme and orientation.
  First-time users get a direct setup link. Empty diagnostics stay out of the
  way until there is a trace to inspect.
- **Method Library:** compact screens use a **Workspace** selector so every
  section is reachable. Cube help lives under View options rather than hovering
  over the cube; playback controls have clearer, consistent sizes.
- **Settings:** language and navigation are under General. Appearance, account sync and backups have dedicated sections. Open the gear in Letter Pairs for rating options, or Method Library → Overview for algorithm playback.

See [UI_CHANGES.md](UI_CHANGES.md) for the page-by-page UI review.

## Progressive Memo corrections

Before starting, the **Constraints** section has two saved switches:

- **Allow memo navigation** — off by default for one-pass training. Enable it
  to use Previous/Left Arrow and Next/Right Arrow during memo, including moving
  back to the preceding category before recall begins.
- **Show category overview** — on by default. Disable it to move directly from
  the final prompt to the next category title or recall without showing all
  the category's letters again.

Recall correction is always available. Both choices freeze when an attempt
starts and are recorded with its result/history. Older attempts retain the
original one-pass/overview-shown defaults. Category titles still last one
second, and revisiting memo prompts does not restart the clock.

During recall, **Previous** (to the left of Confirm) or **Left Arrow** returns
to the preceding answer, including across a category boundary. Its previous
text is selected so typing replaces it immediately. Later answers and the
current draft stay in place; confirming a correction replaces the original
answer instead of shifting the sequence.

**Right Arrow / Next** keeps the current answer and moves forward. It acts as
**Skip** only when that prompt has never had any letters. Empty edits, clearing
a selection and passing through answers cannot erase retained input: only
replacement letters overwrite it. Space/Enter also keeps a retained answer
when no new letters were typed. Late events from an old prompt are ignored.
The clock continues while correcting, and only
the final answers save when the attempt finishes. Completed results are not
editable after the correct solution has been revealed.

Recall inputs accept the number of letters in their prompt: a final single
letter uses one letter, without an unused Extra tile. Older saved attempts
keep their original scoring; additional typed letters are listed separately.

The ready screen shows whether the selected scheme has **3-style** enabled.
When enabled, the existing tracer applies its configured edge-buffer/helper
swap for odd corner parity; Progressive Memo requires complete ordinary edge
pairs. It never pads or drops a target. Without 3-style, a final single edge
letter remains valid, and corners can also finish with one letter.

Progressive Memo follows the **active letter scheme's saved cycle-break
priority order and preferred sticker for each piece**, using the same tracer
as Scramble Memo. Each Start freezes those preferences for the attempt;
switching schemes or editing their order takes effect on the next Start.
Temporary alternatives explored in Scramble Memo do not replace the scheme's
saved choices. This behavior is covered for both corners and edges, including
3-style and orientation-letter memo.

## Sharing the site

Shared links have a branded **BLD Letter Memo | Blindfold Cube Training**
title, a short feature description and a 1200×630 cube image. Browser and
installed-app icons use the matching cube mark. The metadata is in the static
HTML, so preview services can read it before the Python app starts.

The GitHub Pages workflow runs `scripts/web_metadata.py` immediately after
`flet publish`, before uploading `dist`. It derives the public URL from the
repository owner/name and preserves Flet's base path, runtime scripts and
manifest navigation. **Include the updated hidden `.github` folder when
installing this release**; see [PATCHING.md](PATCHING.md).

For a manual static build or a custom domain, run the same step with the actual
public URL after publishing:

```bash
python scripts/cloud_build.py --stage build/web-src
(cd build/web-src && flet publish main.py --base-url /bld-letter-memo/ --distpath ../../dist)
python scripts/cloud_build.py --output dist
python scripts/web_metadata.py --output dist --site-url https://thomassjarner.github.io/bld-letter-memo/
```

Publish uses the bundled `web_preview/` PNGs with no new dependency. Developers
can regenerate them with `python scripts/render_preview.py` if Pillow is
installed. Existing chat messages may retain a previously cached preview;
the release does not edit those messages or force external cache refreshes.

## 3-style corner and edge trainers

In **Method Library**, choose **Open corner trainer** (UFR) or **Open edge trainer**
(UF). You can also enter from **Practice** or Home. In either trainer, the
**Corners / Edges** switch changes pieces without ending the other session.

1. Choose target-layer subsets (U and D for corners; U, E and D for edges, where E is the middle layer), optional first
   and second target stickers, and learning statuses. Target choices show your
   scheme's letters beside sticker IDs. Favorites can narrow the selection.
   The matching count updates before you start.
2. Start a session. Each matching case appears once, in shuffled order. From a
   **solved physical cube**, apply the displayed setup in your scheme's U/F
   orientation. The preview shows that case without letters or highlighting.
3. Recall and execute your algorithm. **Show alg** reveals the letter pair,
   physical targets, commutator and cleaned full moves. Valid saved preferred
   algorithms are used; invalid imported choices get a verified built-in
   fallback without changing the saved record. Some raw algs may have no
   recoverable commutator; their verified full moves are still shown.
4. Rate **Remembered** or **Missed**. The solution is then shown automatically;
   this automatic reveal does not count as a hint. Use the solution to restore
   your cube before pressing **Next case**. A reveal before rating is counted
   separately, and recall percentages are self-rated.
5. After the last case, open the summary for remembered/missed lists, recall
   rate and reveal count. Expand a result to review its alg or open its editor.
   **Retry missed cases** starts a new shuffled pass of those cases only.

Subset/status selections combine within their groups, then intersect with the
target and favorite filters. Empty selections cannot start a round. The round
freezes its scheme and algorithm choices. Navigation, theme changes, resizing,
and returning from the editor retain the current round; **End session** shows
a partial summary with **Resume session** available. Results live in the current
page session and are not added to browser backups or retained after a reload.
The trainer remembers filters and a separate **Review missed cases** list
for corners and edges on this device. Review uses the entire missed list,
regardless of current filters. A remembered rating clears a miss only when
you did not reveal the answer first. Neither preference is part of cloud
sync or exported backups. Recall ratings do not change learning status.

Setups use the bundled solver via an independent route, and are checked against
the complete cube state. A verified generated setup remains available when a
native installation has no JavaScript runtime. No additional dependency is needed.

## BLDDB corner algorithms

The Method Library's built-in corner choices now come exclusively from
[BLDDB v2's manmade database](https://v2.blddb.net/corner?position=UFR-UBL-UBR&mode=manmade),
with **UFR fixed as the buffer**. The **2026-11-09** snapshot covers all
**378 cases**, **2,252 popularity groups** and **2,423 algorithm spellings**.
It replaces the previously offered supplied algorithms, one-move setup choices
and generated fallback menu option.

- Groups sort by the number of **source sheets**, highest first, with BLDDB's
  original order retained for ties. Equivalent spellings stay in their group
  and original order. Choices are named by their **actual moves**, followed by
  the unchanged source count, for example
  `R' B' R2 D R' U' R D' R' U R' B R · 23 sources`.
  The most-popular/default choice also shows its moves. Long selected names
  have a full-name tooltip, and the source count remains in the provenance line.
  Source counts belong to the group and are not measured execution speeds.
- **Most popular** uses the first BLDDB choice by default. You can select and
  pin a different choice with **Use selected alg**. IDs depend on the physical
  case and move spelling, so later popularity changes do not change their identity.
- The selected choice shows its source-sheet count and snapshot date.
  Hover the source text for contributor names; **BLDDB** opens that exact case
  and the original source-sheet links. Popularity does not guarantee optimality.
- The case editor, Playground case lookup, Scramble walkthrough and both recall
  trainers use the same catalog. All move sequences are verified as their stated
  pure three-cycles. Available upstream commutators must also match the exact
  execution signature and full cube effect before being bundled.
- Your personal algorithms, preferences for them, notes, learning statuses and
  favorites are retained. Earlier built-in preference IDs remain unchanged in
  backup data, but no longer add old alternatives to the menu; those cases use
  the new most-popular choice until you select another. The internal legacy
  source is retained for historical fixtures and exact-execution notation recovery.

Algorithms load from a bundled snapshot. No live BLDDB fetch occurs while
using the app. The original public data, contributor/source URLs, input hashes,
GPL-3.0-or-later license and rebuild instructions are included under
[third_party/blddb/NOTICE.md](third_party/blddb/NOTICE.md). Validate the snapshot
with `python tools/import_blddb_corners.py --check`; `--download` fetches and
rebuilds the same pinned source revision for reproducibility.

## Light color themes

Open **Settings → Appearance → Light color theme** and choose **Classic Teal**,
**Cobalt Blue**, **Lavender**, **Warm Sand**, or **Rose**. The preview shows the
selected palette. Each coordinates backgrounds, panels, text, accents and
controls across the site, including dialogs and algorithm playback.

The choice applies immediately in light mode and saves automatically. Dark
mode keeps its existing palette; returning to light restores your chosen theme.
You can also choose a light theme while dark mode is on and see it in the preview.
Cube sticker colors, memo-cycle colors, rating colors and training data are
unchanged. Backups include your selection. Older backups and first-time users
default to the original **Classic Teal** appearance.

## Run locally

Use Python **3.12**. From the project directory on macOS or Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
flet run --web main.py
```

On Windows, create the environment with `py -3.12 -m venv .venv` and activate
it with `.\.venv\Scripts\Activate.ps1` in PowerShell. Then run the same install
and Flet commands. For the desktop app, use `python main.py` instead of the
web command. Dependencies are pinned in `requirements.txt`.

## Scramble walkthrough

Open **Method Library → Scramble walkthrough**, paste a scramble, and choose **Corners** or **Edges**. Switching tabs keeps the scramble and scheme. The cube starts in the scramble’s actual state. The right panel shows the memo and its paired algorithms, using your preferred library choices, including any buffer setup required by your scheme.

Select an **underlined letter** to change where you shoot into a cycle. Choose a piece and sticker, or **Reset to priority** to return to the suggestion. The walkthrough retraces immediately and takes the cube to the first affected pair. Choices are independent for corners and edges and apply to this scramble only.

Use **Pause between algs** to stop at each pair. **Components** pauses after setup, after the entire inner commutator (including its inverses), and after undoing the setup. A commutator without setup plays as one component. Each card links to its case editor. Corner twists, edge flips and any unpaired final shot are left for separate execution.

When analyzing edges, choose **Hide corner colors**, **Show solved corners** or **Show scrambled corners**. Corner analysis offers the corresponding edge options. Changing the display keeps your place in the algorithm. On odd scrambles, the solved-corner display retains the necessary corner swap, and the solved-edge display retains its UF/helper swap. Neither changes your memo or the algorithms for the scramble.

Compatible adjacent face and slice turns play together as one wide move: for example, `M' L'` becomes `Lw'`. In **Final alg**, add or remove a prime on any individual half turn (such as `R2'`, `M2'` or `Rw2'`) to choose its visual direction. The change is remembered for that variant and included in backups and cloud sync. The original commutator, BLDDB sources, preferred choice and move count stay intact.

## Timer sessions

Use **+** beside the Session dropdown to create a named session, or the pencil
to rename the current one and change its scramble type. New sessions start with
an empty history. Changing a name keeps the current scramble. Changing the type
starts a fresh scramble and keeps past results in the same statistics.

- **Random state BLD** samples legal full-cube states with matching permutation
  parity and balanced twists and flips. The bundled solver generates the moves,
  followed by a random choice of 24 centre orientations. Native Python needs Node
  for this mode; the web build uses its bundled JavaScript solver.
- **Corners only** always leaves the edges solved.
- **Edges only** always leaves the corners solved.
- **Corners with parity** uses the physical corner buffer: UFR swaps UF/UR,
  and UBL swaps UB/UL on odd scrambles (about half). Any buffer sticker on that
  corner works. The edge buffer, parity-helper setting and 3-style checkbox do not
  control this scramble mode. Choose **Corners only** to keep every edge solved.
  Other corner buffers need **Corners only** until a fixed pairing is defined.
  These physical practice swaps are separate from the configured virtual edge
  memo swap in Scramble Memo.
- **Random moves** uses the previous 22-turn generator with a blind orientation.

Each session remembers its filters. When the switch is on, the timer builds
practice scrambles from the selected 3-style cases instead of sampling a random
state, and shows the matching pool size. Turn the switch off for regular
scrambles. Changing type turns filters off but retains your choices. Session names,
modes, filter choices and histories are included in backup and cloud sync.

## Timer analysis and history

Hold Space until the digits turn green, release to start, and press any key to
stop. The scramble panel immediately shows the next scramble. The result controls
beneath the time are for the completed solve. Choose Success, +2 or DNF; the
selected result has a colored outline.

The session strip shows success rate, the mean of successful solves including
+2 penalties, best single, Ao5 and Ao12. On narrow screens use the chart button
in Session history for this summary, or open Statistics for full charts.

Choose the analysis shortcut in the area that matches the scramble you want:

| Location | Scramble used |
| --- | --- |
| **Scramble Memo** / **3-style analysis** in the scramble panel | Current displayed scramble |
| **Scramble Memo** / **3-style analysis** below the time | Last recorded solve |
| The two icons beside a history entry | That entry's scramble |

**3-style analysis** opens the existing Method Library **Scramble
walkthrough** with Corners and Edges tabs. Edges-only sessions open Edges; full and corners-only sessions open Corners. The current/last-result actions disable when their target is
unavailable or the timer is held/running. Saved history retains its analysis,
copy and deletion actions.

History defaults to **Newest**. Click it again for **Oldest**. Click **Fastest**
to rank the whole session by effective time, including +2; click again for
**Slowest**. Changing between the two controls starts with Newest or Fastest.
DNFs sort after valid times in Fastest and before them in Slowest. Equal times
retain their stored order. Sorting resets the displayed window to 50; the
expand button loads 50 more in the selected order. Sorting only changes the
view: solve numbers, original history order and all averages remain intact.
The chosen order survives navigation/resizing; a new page load starts Newest.

Armed `0.00` and fastest valid history times use a semantic green in every
light color theme and dark mode. The green shade changes for light/dark
contrast, independently of the decorative accent. Arming delay and timer
keyboard behavior are unchanged. Very short phone windows can scroll the
workspace so both named analysis actions and the history footer stay reachable.

## Remembered workspace

Use **Letter scheme** in Blind Timer, Progressive Memo, Scramble Memo, Method
Library or Letter Pairs → Stats. Changing it selects the same scheme across the
site. A generated memo or walkthrough updates for the same scramble. On the timer,
a full-cube scramble stays put; a focused session generates a new scramble if its
constraints change. While you're timing, memorizing, recalling or doing a 3-style
recall round, the picker shows the scheme that attempt started with. History and
dictionary filters only change which records you see.

The active letter scheme, light/dark mode and selected light palette restore
on reopening this site in the same browser. These preferences are written
before the larger history/backup snapshots. An older recovery copy no longer
wins because it had dark mode enabled, and recovering richer scheme/history
data keeps valid current workspace preferences. Unknown/deleted scheme names
and malformed preferences are ignored safely.

The header says **Saved** after asynchronous browser writes finish, and shows
a failed-save status if storage rejects the write; the next change retries.
Existing main/shadow/rollback keys, data version 18 and backup import/export
are retained. One small browser preference key is added. No setup or migration
step is required.

## Writing commutators

The linked **Commutator** field in the case editor and Algorithm Playground
starts with `[]`. Click inside it and type the parts; leave the outer closing
bracket in place.

| Type inside the empty field | Displayed notation |
| --- | --- |
| `R, U` | `[R, U]` |
| `R:U, D` | `[R:[U, D]]` |
| `R:U:F, D` | `[R:[U:[F, D]]]` |

Typing `[` or `(` creates its matching closing bracket and leaves the caret
inside. Typing that closing bracket moves past the existing one. Habitually
typing `[` at the empty field reuses its outer pair; a second `[` nests it.
Typing `:` immediately opens a nested pair and places the caret inside it:
`R:` becomes `[R:[]]`. Continue with `U, D`; the comma leaves the caret after
it so you can write the interchange. A manually typed `[` just after `:` reuses
the automatic pair, including after a space. The outer pair keeps the caret
and newly typed moves inside it; Home/End, clicks and redundant closing brackets
cannot put new text outside that frame. Select All still works for copying and
replacement. Complete pasted/loaded notation keeps its existing pairs,
including shorthand such as `f:[U2,R' D' R]`.

Clear the field to start again with `[]`. Bracket deletion never removes move
text. If you want a plain conjugate such as `[R: U]`, paste it complete or
delete the empty inner pair before typing `U`. Ambiguous notation such as
`[R,U,D]` still needs correction; the editor does not guess which algorithm you
mean. An unfinished draft does not show a
red error merely because its second part is not written yet.

The empty frame is not an algorithm. Plain moves still belong in **Final alg**,
and the reverse finder works as before. If no short commutator is found, `[]`
remains visible while your final moves stay authoritative and usable. Edits
remain drafts until you explicitly save them. There is no new setting or data
migration for bracket assistance.

## Finding and editing 3-style cases

Both target filters in the **Method Library → Case library** show your scheme
letter alongside the sticker ID (for example, **Æ · UBL**). An unassigned sticker
keeps its ID. **Clear filters** removes the search and filters together without
changing the case or the draft in the editor.

The editor shows **Unsaved edit** when the notation or algorithm name differs
from the selected alternative. **Restore** puts that alternative back into both
linked fields and restores its name. It does not change the preferred algorithm
or write to your library. Use **Save & use my alg** to keep an edit.

## Algorithm playback

Play and the step controls sit directly below the cube. Select a turn on the
**Go to move** line to pause just before it, then press Play to study it again.
Paired simultaneous turns act as one step. The **Notation** line tracks the
written commutator. **Reset view**, beside the display switches, restores the
3D camera without changing the current move. A hidden algorithm also hides
its move and notation lines.

Every Method Library cube can show commutator notation beneath the move list.
The current written move is underlined and highlighted in sync with the
expanded moves. During an undo section, the
highlight points to the written move being undone, while the move list shows
the actual inverse turn. A small label identifies the current component.

Choose **Components** beside the speed selector to pause after **Setup**, the
whole **Commutator**, and **Undo setup**. Everything inside the inner brackets
plays together, including nested moves and their inverses. With no setup the
commutator is one component.
**Continue** advances to the next complete component. Simultaneous opposite
turns stay within their component. This works in edge and corner cases, Playground,
Commutator Lesson and Scramble walkthrough.

**Full alg** plays the moves shown in **Final alg**, in order. For a BLDDB
alternative, these follow the listed execution. For example, in UF → BD → RF,
the final three moves are `U M' U'`. The notation tracker highlights both parts
of the commutator that contribute to `M'`. **Components** separates the
corresponding `L` and `Lw'` so you can pause before Undo setup.
The move counter follows the selected view. Switching modes restarts the
current algorithm; both views reach the same cube state.

If a raw algorithm has a recoverable commutator, its verified notation is used.
An unavailable form is kept as moves; another algorithm for the same case is
never substituted to provide a commutator display.

## Saved data

By default, the published web app stores schemes, dictionaries, preferences, algorithm
libraries and training history in that browser for that site. Use
**Settings → Export backup** and import/export controls to back up or move your
data. Desktop saves use the system's application-data directory. Application
updates retain the existing persistence format and storage keys.

## Development

To check the timer filter dialog in a running local web build, use
`python tools/check_timer_filter_render.py http://localhost:8000` with Playwright, Chromium and Pillow installed. This checks visible checkbox pixels as well as browser interactions at desktop and phone widths.

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
# Optional sync service and browser login contract (Node.js 24+)
node --test cloud/tests/*.test.mjs
```

To measure cube frame preparation and patch encoding locally, run
`python tools/benchmark_cube.py` with the normal app dependencies installed.
The timings cover the renderer and Flet updates, not display FPS.

| Folder | Purpose |
| --- | --- |
| `core/` | Cube simulation, BLD tracing, algorithms and training logic |
| `data/` | Data models, persistence and backups |
| `ui/` | Flet pages, shared controls, themes and navigation |
| `tests/` | Logic, persistence and UI-control regression tests |
| `tools/` | Maintenance and catalog utilities |
| `cloud/` | WCA login service, D1 schema, configuration example, and service tests |
| `web_cloud/` | Static browser sign-in return page and session adapter |

## Updates and publishing

For a downloaded release, copy the extracted folder's **contents** into your
existing project, including new files, then commit and push. Exact terminal
commands are in [PATCHING.md](PATCHING.md).

The included GitHub Actions workflow publishes `main.py` and deploys to GitHub
Pages on pushes to `main`. It derives the Pages base URL from the repository
name. For a manual static build, follow the staged build example above, using a fresh staging directory and your actual Pages base URL. Staging includes only browser application files, excluding private backend configuration.

See [CHANGELOG.md](CHANGELOG.md) for release history and
[THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md) for dependency notices.
