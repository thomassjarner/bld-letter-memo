# Changelog

## 2.71.0

- Show clickable progress on Home only for active word lists and case families with learning activity.
- Jump to missing words, follow the live word count and use Enter to advance.
- Change learning status beside the case name and see corner and edge progress separately.
- Open the inverse case in one click and confirm before leaving an unsaved algorithm draft.

## 2.70.0

- Home now groups tools by task, with larger labels, illustrated shortcuts, and a worked example using two edge targets.
- Return to your last activity from Home during the current visit. The desktop header groups related tools and gives the timer its own button.

## 2.69.0

- Buttons gently grow on pointer hover and settle back on exit. The shade follows the current theme and reduced motion keeps buttons still.

## 2.68.0

- Organize global settings into General, Appearance, Account & sync, and Backup & data.
- Open rating settings from Letter Pairs, playback settings from Method Library → Overview, and shared filtered scramble settings from Practice. Existing preferences carry over.

## 2.67.1

- Corner parity scrambles use the corner buffer piece: UFR → UF/UR, UBL → UB/UL.
- Buffer sticker, edge buffer, helper and the scheme's 3-style switch no longer select the physical practice swap.
- Strict corners-only mode still leaves every edge solved. Existing memo-swap settings are retained.

## 2.67.0

- Create named Blind Timer sessions and rename them without moving their solve histories.
- Select random state BLD, strict corners, edges, scheme-based corner parity or random moves.
- Remember each session’s case filters in backups and cloud sync. Preserve the analysis focus of older solves.
- Fit filter presets, layer choices, targets, favorites and counts into a more compact dialog.

## 2.66.0

- Animate single steps and reverse turns in the 3D viewer, including grouped turns and directed halves. Skip redundant end frames and unchanged geometry updates.
- Balance verified filtered scrambles with independent randomized corner and edge passes.
- Shorten compatible library setups, update the setup index and offer a verified shorter draft for personal notation.
- Remember trainer filters and missed cases locally. Refresh the trainer, Progressive Memo and analysis layouts.

## 2.65.0

- Redesigned Blind Timer with a centered clock, named current-scramble and last-solve analysis buttons, a copy action, session metrics and history sorting above the list.
- Added per-piece shortcuts and layer selection to the in-place filter editor. The live match count and Apply/Cancel stay visible when the form scrolls.
- Quick Space taps restore the previous result. Removing an older history entry preserves the displayed solve and its analysis actions.

## 2.64.0

- Added shareable addresses for the workspaces, activity statistics, letter scheme and dictionary tabs, and individual corner and edge cases. Browser Back, Forward and refresh restore the destination.
- Case URLs use physical target stickers and work without a configured scheme. Training answers, private scrambles, filters and playback positions are not written into the URL.

## 2.63.1

- Fixed a blank gray panel when opening Blind Timer’s scramble case filters. Statuses and target layers now wrap within the dialog, and the matching-case count stays visible while you scroll.

## 2.63.0

- Blind Timer can generate scrambles from chosen learning statuses, target layers, individual targets and favorites, independently for corners and edges. A saved Settings switch controls whether filtered practice in Blind Timer and Progressive Memo may require cycle breaks.
- Scramble walkthrough offers hidden, solved or scrambled corners during edge analysis and preserves the playhead when changing displays.
- The cube groups a commutator into setup, the entire inner bracket, and undo setup. Half-turn directions and the listed execution remain available.
- Both case libraries can sort by the shortest listed execution and filter by its setup length. Ranked results preview that algorithm without changing the saved preference.

## 2.62.0

- Choose **Learned cases only** in Blind Timer or Progressive Memo. Scrambles use real face turns and are verified against the active scheme's buffers, cycle breaks and learned 3-style case directions. Focused timer sessions use only that piece type; in a full scramble, piece types without learned cases stay solved.
- Delete one time from Progressive Memo's saved attempts. The confirmation identifies the attempt, statistics update, and the deleted time stays deleted after reopening the site.

- Switch the saved letter scheme directly in Blind Timer, Progressive Memo, Scramble Memo, Method Library and Letter Pairs statistics. Switching retraces an open memo or walkthrough; a timed solve, memo attempt or 3-style recall round keeps the scheme it started with.
- In 3-style cases, Final Alg and full cube playback now follow the selected algorithm’s listed moves. The notation tracker follows that execution, including slice turns formed across a commutator boundary. Components mode still separates the written parts for study.

## 2.61.0

- Open 3-style analysis from any timer scramble or solve. Switch between corner and edge walkthroughs without re-entering the scramble; focused sessions open on their own piece type.
- Select an underlined cycle-break letter to change the target sticker or restore the scheme’s suggestion. The memo, case links and cube replay update together.
- Play matching adjacent face and slice turns as one wide turn. Set the direction of individual half turns in Final Alg without duplicating or re-ranking the selected algorithm. These preferences travel in backups and cloud sync.

## 2.60.0

- Add the 440 UF 3-style edge cases, with 3,394 verified BLDDB move spellings, original source counts, attribution and offline access.
- Share the case editor, interactive cube, favorites, notes, status tracking and recall flow across corners and edges. Filter edge cases by ordered U/E/D layers and your scheme's first and second stickers.
- Split Method Library into corner and edge entry points; keep one Playground, lesson and scramble walkthrough. The Playground now opens matching UF edge cases.
- Add edge trainer shortcuts to Home and Practice, and English and Simplified Chinese interface text. Existing backups, cloud sync and corner preferences keep their format.

## 2.59.0

- Add English and Simplified Chinese under Settings → General. Apply the interface, Material locale and training terminology in place; remember the language on this browser independently of WCA or backups.
- Localize training, editors, statistics, validation, navigation and the Pages sign-in handoff. Include a small local Simplified Chinese interface font. Preserve user content, execution notation and stored case/route identifiers.

## 2.58.0

- The Blind Timer overview now shows success rate, mean of successful solves
  and median successful solve for the selected range. The latest recorded Ao5
  is available in Recent attempts and the Recorded Ao5 chart.

## 2.57.0

- Put session totals, actual elapsed timer time, the latest recorded Ao5, and
  the middle 50% of successful solve times at the top of Blind Timer statistics.
- Show one graph at a time. Time and Accuracy remember their own views; Time
  adds a distribution and the timer also has a recorded Ao5 graph.
- Group forecasts below the chart. A time goal now compares recorded singles
  and Ao5s under the target with the existing recency-weighted odds.
- Add edge and corner accuracy to Progressive Memo's overview using stored
  answers where available. Existing histories and backups need no migration.

## 2.56.0

- Weight timer forecasts by recency, with a half-life of 20 attempts. Added
  single and valid-Ao5 odds for a chosen time goal. Recorded accuracy, medians,
  streaks and personal bests still use the actual results.
- Inspect Timer and Progressive Memo charts by hovering or tapping. Show
  the observed value, the trend at that point, and the range for grouped marks.
- Give each activity’s statistics a bounded scrolling report and an interactive
  scrollbar. The scope filters stay above the report.

## 2.55.0

- Timer and Progressive Memo statistics default to the whole selected history.
  Data range applies to the report, and chart smoothing is independent. Charts
  include all attempts from first to latest, even in sessions longer than 100.
- Moved session PBs to one small reference line. The timer footer takes less
  vertical space and no longer searches for best averages while timing.
- Removed the duplicate projected single. Estimated valid Ao5 now models five
  new attempts; next-five odds distinguish any valid average, a streak of four,
  and a clean five. Recorded average counts and streaks give a direct comparison.

## 2.54.0

- Moved statistics into Blind Timer and Progressive Memo. Each activity has a
  local Statistics tab and remembers its own review filters.
- Kept filters, charts and recent-attempt controls mounted while changing the
  rolling window, session, scheme or timing phase. Empty selections remain navigable.
- Rolling accuracy and median time start with the first saved attempt. Removed
  the two-window comparison and show the actual sample counts instead.
- Added a recent-pace estimate for a successful single and a conditional next
  Ao5 beside the last recorded Ao5. Penalties and DNFs use the timer's rules.

## 2.53.0

- Added Training statistics under Home and Practice, with shortcuts in both
  training histories. Compare rolling accuracy and median time for 5, 12 or
  50 attempts; Timer and Progressive Memo each use their own scoring rules.
- Added short native fades for main pages, Practice destinations and the two
  statistics views, respecting reduced-motion requests reported by the client.
  Navigating no longer lays out and recolors all hidden workspaces on every click.
- Uses existing histories. No change to the backup format, scoring, stored
  preferences, Cloudflare Worker, or the GitHub Pages workflow.

## 2.52.1

- Fixed sign-in stopping after WCA authorization. The Cloudflare Worker now uses its supported manual redirect mode and rejects unexpected redirects from both WCA endpoints.
- When browser sign-in cannot finish, the Worker shows where it stopped and a short public reference. The error page contains no login parameters. The fix works with the 2.52.0 Pages frontend and needs no database migration.

## 2.52.0

- Optional **Sign in with WCA** and **Account & sync** in Settings. An explicit first-device opt-in links local training data; guests keep their current browser workspace and JSON backups.
- Independent changes merge across devices. Conflicting edits show both versions in review; only the user’s choice replaces a conflicting word or algorithm. Remote edits wait while a training or editing screen is active.
- New timer solves carry IDs and recording times. Existing backups remain readable at data version 18; comparable legacy histories can be combined without inventing dates.
- Adds a deployable WCA OAuth Worker, private D1 storage, version-checked writes, device sign-out and cloud deletion. The frontend is still published on GitHub Pages; its clean build stage excludes backend configuration. See [cloud setup](docs/CLOUD_SYNC.md).

## 2.51.0

- The shared cube renderer now draws visible, rigid layers and updates existing
  canvas paths and labels in place. Camera drag events no longer trigger a
  redundant page update; joins between turning slices remain visible in dark mode.
- Playback controls sit under the cube. Select a move to pause before it or
  use Reset view to restore the camera without losing your place. Hidden
  algorithms also hide the written notation.
- The case filters show scheme letters and sticker IDs and can be cleared
  together. The algorithm editor distinguishes an unsaved edit from the selected
  alternative and can restore the selected source and name without saving.
- Practice links directly to the existing 3-style corner trainer alongside
  Blind Timer and Progressive Memo. No new storage keys, dependencies or migration.
- See UI_CHANGES.md for validation and the scope of the performance comparison.

## 2.50.0

- Added separate **Scramble Memo** and **3-style corner analysis** actions for
  the timer's current scramble, last result and saved entries, using the
  original theme-aware feature icons. Corner analysis uses the existing
  Scramble walkthrough. Both full labels remain on compact result controls.
- Added Newest/Oldest and Fastest/Slowest history toggles. Ranking includes +2
  penalties and DNFs, covers the complete session before pagination, preserves
  stored chronology/averages and keeps original solve references for actions.
- Armed 0.00 and fastest valid history results remain green in every palette,
  with contrasting light/dark shades. Very short windows can scroll the timer.
- Fixed stale appearance/scheme restoration: dark mode is no longer a data
  richness tie-breaker. Current workspace preferences save first and overlay
  recovered data when valid. The Saved indicator waits for browser writes.
- Existing BLD tracing, algorithms/catalog, commutator editor, training and
  histories, backup format/data version 18, dependencies and copy/push process
  remain. A small browser-only workspace-preferences key is added.
- Validation: all 763 tests pass, including 21 new timer/preferences regressions.
  Web Python checks pass at four viewport/navigation configurations across
  all five palettes, including routes/icons, sorting, status greens, retained
  data/listener and preferences after restart. Browser-client rendering was
  not measured; no deployment was performed. See UI_CHANGES.md for details.

## 2.49.1

- Fixed the commutator editor's caret round trip. It now restores the intended
  position after the pinned client's formatted-text rebuild, instead of only
  setting a Python selection that the client could overwrite.
- Typing `:` immediately opens an inner `[]` and puts the caret inside.
  Commas keep the caret after the separator for the next part. Habitually
  typing `[` after a colon reuses its automatic pair.
- Protected the enclosing outer pair: collapsed selections stay inside it,
  queued/outside insertions are redirected inside, and redundant closers do
  not move the caret out. Select All and complete/compound pastes still work.
- Kept BLD logic, parser, source catalog, personal algorithms, data/storage
  version 18, preferences, dependencies and the copy/push workflow unchanged.
- Validation: all 742 tests pass, including 20 new caret/bracket regressions.
  Both editors also pass in the shipped web Python runtime at four viewport/
  navigation configurations, with modeled client rebuild/property round trips
  and retained saved data. Actual browser typing/rendering was not measured;
  no deployment was performed. See UI_CHANGES.md for details.

## 2.49.0

- Added bracket assistance to the shared case-editor/Playground commutator
  input. It starts with `[]`, pairs new square brackets and parentheses,
  skips existing closing brackets and infers nested setup notation as you type.
- Complete pasted or loaded notation keeps its existing pairs. The caret stays
  inside new pairs, including edits in the middle and UTF-16 comment offsets.
  Clearing restores the empty frame; deleting brackets never deletes moves.
- Empty/incomplete drafts use neutral guidance. The empty frame is never a
  valid/stored algorithm and cannot override Final alg when reverse search has
  no match. Pending reverse searches cannot overwrite newer commutator edits.
- BLD logic, parser rules, BLDDB catalog, personal algorithms, saved data,
  preferences, storage keys/data version 18, dependencies and copy/push workflow
  remain unchanged.
- Validation: all 722 tests pass, including 28 new editing regressions. Both
  editors also pass in the shipped web Python runtime across four viewport/
  navigation configurations, with unchanged saved data and transport-safe
  helper colors. Actual browser keyboard/rendering behavior was not measured;
  no deployment was performed. See UI_CHANGES.md for details.

## 2.48.0

- Named BLDDB alternatives by their actual move sequences, with the existing
  source count appended. The default/most-popular option also includes its
  moves, and numbered BLDDB names are removed from the source line. Long
  selected names have a tooltip. IDs, ordering, algorithms and counts are unchanged.
- Added **3-style corner trainer** under **Practice** on Home, using its
  existing theme-aware icon and the same Method Library trainer. The original
  entry point remains; filters and an ongoing recall session survive the shortcut.
- Personal names/algorithms and all saved training data, browser keys, data
  version 18, BLDDB snapshot, dependencies and deployment workflow are retained.
- Validation: all 694 tests pass. Existing catalog checks now verify move-based
  names and source counts for every variant; Home routing checks include the
  trainer. Three new session checks cover re-entry, grades/cards, filters and
  resizing. Web Python checks pass at four viewport/navigation configurations,
  including labels, counts/IDs, the Home shortcut and retained data/session.
  App browser-client layout was not measured; no deployment was performed.

## 2.47.0

- Replaced every offered built-in UFR corner alternative with BLDDB v2's
  manmade data: 378 cases, 2,252 popularity groups and 2,423 algorithm spellings.
  The pinned snapshot was retrieved on 2026-11-09.
- Preserved BLDDB's descending source-sheet counts, tie order and spellings
  within each group. Menus identify group/spelling rank and source count;
  provenance shows the snapshot date and links to the exact BLDDB case.
- Verified all variants against the original tracer and cube-state engine.
  Supplied commutators also match the actual move execution. The case editor,
  Playground lookup, Scramble walkthrough and trainer share the new defaults.
- Personal algorithms and explicit personal preferences remain, along with
  case notes/status/favorites and all other app data. Previous built-in IDs
  remain round-trippable in backups but do not reappear as choices; the new
  most-popular choice is used when an old builtin preference has been retired.
- Included original data, source attribution, GPL-3.0-or-later license, exact
  input hashes and a deterministic validating import script. Algorithms work
  from the bundled snapshot; no live database dependency was introduced.
- Existing Home/layout/themes, BLD tracing and cycle-break logic, training
  constraints/history, storage format/version 18, dependencies, import/export
  and deployment workflow are preserved.
- Validation: all 691 tests pass, including 15 new catalog/import/integration
  checks. Legacy fixture tests now explicitly exercise the archived source;
  preference tests reflect the requested replacement of retired menu options.
  The web Python runtime also verifies all 2,423 variants and passes four
  viewport/navigation configurations with source links, component playback,
  shared defaults and unchanged saved data. Two live BLDDB cases were checked
  independently for order/counts. App browser-client layout was not measured;
  no deployment was performed.

## 2.46.0

- Reorganized Home into **Set up your memo**, **Analyze a scramble**,
  **Learning material**, and **Practice**, with two clear feature links per
  group. Compact full-row buttons replace the previous mixed activity cards
  and duplicate quick-action area. Groups reflow into one scrolling column
  on phones, with more room for wrapped text.
- Added direct Home links to Scramble walkthrough, Algorithm Playground and
  Progressive Memo. They use the existing Method Library/Practice controls;
  the original routes, top-level destinations and Timer remain available.
  The Home Method Library link opens the overview.
- Added original two-tone feature icons to Home, all navigation styles and
  Practice/Method Library overview cards. Native Canvas shapes follow the
  selected light palette or dark mode; focus/selected states remain readable.
- BLD logic, progressive constraints and cycle-break handling, histories,
  algorithms, saved preferences, storage keys, backup format/data version 18,
  dependencies and the branded-preview deployment workflow are unchanged.
- Validation: all 676 tests pass, including 21 new Home routing/palette checks.
  Three existing tests now locate the grouped Home links or expect the new
  route list. Web Python checks pass for all five light palettes and dark mode
  across four viewport/navigation configurations, including native icon
  transport and unchanged saved data. Icon primitives were visually inspected;
  actual browser-client layout was not measured and no deployment was performed.

## 2.45.0

- Replaced generic Flet share metadata with the BLD Letter Memo name, a
  training-focused description and a branded 1200×630 cube card. Added
  Open Graph/Twitter tags, canonical URL and matching favicon/PWA icons.
- Added a standard-library post-publish step to the GitHub Pages workflow.
  Images are bundled; no extra deployment/runtime dependency is needed.
  Flet bootstrap, repository base path and manifest navigation are preserved.
  The updated hidden `.github` folder must be copied with this release.
- Verified that Progressive Memo already follows the active scheme's saved
  cycle-break order and exact preferred stickers. Added regressions for
  corners/edges, both orientation modes, 3-style parity, switching schemes and
  changing priorities between attempts. Existing tracing logic is unchanged.
- Prior recall protections, constraints, training histories, data version 18,
  browser storage keys, algorithms, import/export and all other tools are retained.
- Validation: all 655 tests pass, including 23 new preview/active-scheme checks.
  The pinned Flet 0.86.3 publish template retains its four startup scripts and
  base path byte-for-byte after metadata processing. Artwork was visually
  inspected; no live deployment or chat-service card rendering was performed.

## 2.44.0

- Fixed recall review erasing answers: Right Arrow/Next preserves entered text
  and only skips a never-answered prompt. Empty changes/submissions retain
  existing answers and drafts; only new letters replace them.
- Each recall visit has its own prompt-bound input, so delayed edits or Enter
  events from an old field cannot blank or advance a different answer.
- Added a **Constraints** section before starting Progressive Memo: **Allow
  memo navigation** (off by default) and **Show category overview** (on by default).
  Memo navigation includes Previous/Left Arrow and Next/Right Arrow; disabling
  overview omits the end-of-category all-letters display.
- Constraint choices save in browser preferences/backups, freeze for each
  attempt, and appear in saved result metadata. Existing data imports default
  to the previous one-pass/overview-shown behavior. Old scores and timing are retained.
- Memo revisits retain the original clock. Delayed intro tasks are revision
  checked; an obsolete task cannot skip a new category title.
- Validation: all 632 tests pass, including 22 new protection/constraint checks.
  The earlier Right Arrow test now expects retained text instead of deletion.
  Web Python runtime checks pass for all four constraint combinations across
  four viewport/navigation configurations. Actual browser keyboard/focus
  rendering was not measured; no deployment was performed.

## 2.43.0

- Progressive Memo recall adds Previous before Confirm, Left Arrow to go back,
  and Right Arrow/Skip to leave a blank answer at the current position.
- Returning to a prompt restores and selects its previous input for immediate
  replacement. Corrections overwrite the answer in place; later answers and
  unconfirmed drafts remain available. Timing continues and the attempt saves once.
- Single-letter prompts accept one letter. Result tiles represent only actual
  expected letters; additional input in older results is listed separately,
  with existing accuracy/scoring retained.
- The ready screen identifies the selected scheme's 3-style setting. The
  existing buffer/helper parity trace is unchanged; an explicit Progressive
  Memo check rejects inconsistent odd edge plans instead of padding/dropping letters.
- Existing histories, data format, storage keys, timer, Method Library and
  deployment steps are unchanged.
- Validation: all 610 tests pass, including 20 new correction/parity/feedback
  checks; all previous tests are unchanged. Web Python runtime checks pass in
  four viewport/navigation configurations. Actual browser keyboard/selection
  rendering was not measured; no deployment was performed.

## 2.42.0

- Added **Corner trainer** in Method Library, accessible from the overview,
  section tabs and compact Workspace selector.
- Filter by multiple layer subsets and learning statuses, first/second target
  stickers labelled with your scheme, and favorites. Each matching case is
  presented once in a shuffled round.
- Generate and verify a physical-cube setup, hide target letters and algorithms
  until reveal/rating, then show the preferred commutator and cleaned full moves.
  Every setup and selected solution is checked against the full cube state;
  invalid imported choices fall back without overwriting user algorithms.
- Self-rate Remembered/Missed, advance explicitly, inspect a detailed summary,
  retry misses, or open a case editor and return to the same round. Reveals are
  counted separately. Partial rounds can be resumed after navigation.
- Session results stay in the current page session. Learning statuses, existing
  histories, data format, storage keys, dependencies and deployment steps are unchanged.
- Validation: all 590 tests pass, including 24 trainer checks. All 378 portable
  setups and their solutions are verified, with real solver checks on native
  Python and the web Python runtime. Four viewport/navigation configurations
  pass the full recall flow. Actual browser-client rendering was not measured;
  no live deployment was performed.

## 2.41.0

- Added **Light color theme** in Settings → Appearance: Classic Teal, Cobalt Blue,
  Lavender, Warm Sand and Rose, with a compact palette preview.
- Themes coordinate surfaces, text, accents and controls across all workspaces,
  navigation, dialogs and playback captions. Theme changes apply immediately.
- The choice is saved in the existing browser data and included in backups.
  Older backups default to Classic Teal. Dark mode keeps its existing colors and
  restores the selected light palette when switched off.
- Cube sticker colors, memo-cycle colors, rating colors, BLD logic, algorithms,
  timer/practice histories, storage keys and deployment steps are unchanged.
  Data version remains 18 with one optional `light_theme` preference.
- Validation: all 566 tests pass (550 existing and 16 new). Web Python runtime
  checks pass for all five palettes across four screen sizes and all navigation
  styles, including dark/light return and playback. Actual browser-client
  rendering was not measured; no live deployment was performed.

## 2.40.0

- General UI pass: consistent headings, button/icon sizes, tighter action groups
  and shorter supporting copy. Existing training logic and data format are unchanged.
- Compact navigation uses a complete page menu and a visible current-page name.
  Sidebar labels are single-line with Settings anchored outside its scrolling list.
  Dismissing navigation restores keyboard focus to the active training tool.
- Home adds Timer/Method Library shortcuts and balanced cards; Practice separates
  ready activities from collapsed planned modes.
- Letter Schemes moves renaming into a dialog. Letter Pairs puts phone filters
  in a readable dialog, keeps more list space, and labels rating sorting explicitly.
- Scramble Memo shows the active scheme/orientation and first-time setup route;
  the words/letters button now labels the displayed mode correctly.
- Method Library adds a compact workspace selector and clearer overview cards.
  Cube-hover help moves into View options and speed text has more room.
- Settings uses grouped, responsive panels with backups earlier and compact
  colour/rating fields. The Timer's layout and keyboard handling are preserved.
- Validation: all 550 tests and web Python runtime checks at six viewport sizes,
  all navigation styles and both themes pass. Actual browser-client rendering
  is not measured here; no deployment was performed.

## 2.39.0

- Added **Components** playback next to the speed selector in Method Library
  cube viewers. It pauses after each complete setup/A/B/undo component and
  continues when requested, including nested setup layers.
- Added synchronized commutator notation below the expanded move tracker.
  A/B colours, current-move highlights and component labels also explain undo
  phases. Normal cleaned execution tracks combined turns back to their written
  contributors; Components follows the written form to preserve each boundary.
- Walkthrough jumps, algorithm selection, edge-view changes and editor return
  retain correct offsets in either playback view. Simultaneous turns do not
  cross component boundaries.
- Validation: 532 automated tests and web Python runtime checks at six viewport
  sizes pass. Actual browser-client rendering is not measured here.
- Saved sources, case preferences, BLD tracing, UF edge preview, remaining twists,
  timer/practice data, persistence format and update/deployment steps are unchanged.

## 2.38.1

- In the solved-edge preview, odd corner parity swaps **UF** with the chosen
  helper, independently of the scheme's edge buffer. UF/self or invalid helper
  choices use UR for this display only; stored tracing preferences are unchanged.
- Removed routine parity and edge-swap announcements. Memo, counts, buffer,
  twists and cycle-break information are in **Walkthrough details**, collapsed
  beneath the algorithm cards. The cube starts directly below the controls and
  uses the recovered vertical space.
- Replaced README with a project guide. The previous README is preserved below
  as release history.
- Update/deployment steps and data version 18 are unchanged.
- Validation: 501 automated tests and web Python runtime checks at six viewport
  sizes pass. Actual browser-client rendering is not measured here.

The following text is the complete README from 2.38.0, retained as historical
release notes. Earlier runtime observations and setup notes describe those
versions; use the current README and PATCHING guide for current instructions.

---

# BLD Letter Memo Web 2.38.0

## Scramble walkthrough

Open **Method Library → Scramble walkthrough**, choose a scheme, paste a real
scramble and select **Generate walkthrough**. The walkthrough executes corner
permutation pairs using your exact corner buffer, memo orientation, own-
orientation mode and saved cycle-break priorities/stickers. Saved preferred
algorithms are used after full-sticker verification, with a warning and a
verified built-in fallback when a saved choice is invalid. Other buffers use
whole-cube setups around the fixed UFR case library.

### Follow each algorithm

**Play walkthrough** starts at the first pair. **Pause between algs** is on by
default: playback stops after each complete algorithm and shows **Continue to
next alg**. The finished algorithm and its affected pieces stay in view until
you continue. Turn the switch off for continuous playback. Each card also has
jump-to-start and play-this-algorithm controls. Previous/next and restart remain.
The simultaneous-moves preference in Settings still applies.

Highlighting follows the three actual corner pieces affected by the current
algorithm, throughout its turns. It does not keep the original buffer piece
highlighted after it has moved somewhere unrelated. Show letters, Highlight
pieces and Pause between algs are switches directly below the cube.

### Algorithm cards and editing

Cards show the memo pair, physical target stickers, cleaned final moves,
commutator notation, move statistics, subset, algorithm origin and learning
status. Move counts treat a double turn as one move; quarter-turn counts treat
it as two. Whole-cube rotations are counted separately. Commutator notation
must describe the same execution, including any buffer setup. If bounded
recovery cannot find a short form, the card says so and keeps the actual moves.
It never substitutes another algorithm just because it solves the same case.

Click a pair title or **Open case & edit alg** to open the exact underlying UFR
case and algorithm alternative. The editor remains open and supports the
existing linked Commutator / Final alg fields. A back arrow returns to the
walkthrough at the same move. Viewing a case does not save or replace anything.
After changing an algorithm or scheme, regenerate the plan to use the new data.

### Twists and parity

No corner-twist algorithms are added. In-place twists are left alone whether
your scheme memos them visually or as letters. Twist-only letter targets are
removed before execution pairs are formed; the ordinary memo engine and
practice modes retain their existing behavior. The final state is verified
against the corner permutation, and remaining twists are listed explicitly.

For odd permutation parity, the final unmatched ordinary target remains for
your separate parity algorithm. It is never paired with a twist target or
executed by itself. The status distinguishes solved corners, remaining twists,
and remaining parity. A scramble containing only twists or one parity target
can have zero paired algorithms.

### Edge display and Timer shortcuts

- **Hide edge colors** masks edge colors and letters.
- **Show solved edges** starts with solved edges. When corner parity is odd,
  the configured physical edge buffer and parity helper are swapped so the
  displayed permutation has matching parity. A note identifies the two edges.
  Missing or conflicting edge settings produce a clear configuration note;
  corner-only training still works.
- **Show scrambled edges** uses the physical edges of the original scramble.

Edges move naturally during an algorithm and return to their initial display
state at each algorithm boundary. These modes only change the visualization;
the source scramble, trace, plan and saved preferences remain unchanged.
Changing edge view preserves the move and any completed-algorithm pause.

Cube-icon shortcuts on the Timer open the current scramble or a saved solve's
exact scramble. Timer sessions, history, layout and keyboard handling are
preserved. These shortcuts remain blocked during a solve or a held Space key.

Data version remains **18**. Existing letter schemes, pairs, aliases, ratings,
case algorithms, timer/practice history, browser storage and import/export
remain compatible. No dependency, storage reset or manual migration is needed.
Update by copying every release file into the existing project, then commit
and push. See **PATCHING.md**.

**485 automated tests pass**, including the original BLD gold tests. Coverage
includes all 24 corner-buffer stickers in both twist memo modes, memo frames,
cycle-break preferences and temporary overrides, exact oriented execution,
untouched twists, parity edge displays for all 24 edge-buffer stickers,
three-piece highlighting, paused/continuous playback, stale tasks, editor
navigation and unchanged saved data. The Flet web Python runtime additionally
checks these flows and both themes at six viewport sizes. Actual browser-client
rendering is not measured here; no live deployment is performed.

---

# BLD Letter Memo Web 2.36.1

## More responsive cube dragging

Camera dragging now keeps one pending frame and paints only the newest pointer
position. It updates the canvas directly, without repeatedly updating the full
viewer and controls. Frames share a 60 Hz maximum scheduling rate; busy devices
skip intermediate pointer positions instead of replaying a queue of old frames.
Actual rendering speed still depends on the device and browser.

Drag tracking uses absolute pointer positions between events, so native/client
throttling does not lose movement or accumulate a cumulative delta repeatedly.
The final pointer position is included on release. Late events from a finished
or cancelled gesture are ignored. Reset camera, 2D mode, case changes, seeking
and unmounting invalidate pending drag frames. During algorithm playback, the
existing animation loop paints camera changes without starting another loop;
dragging can continue when the last turn finishes.

The projection also reuses camera/turn trigonometry within each frame. This
retains exactly the same geometry, colors, labels and highlights while reducing
CPU work. Drawing/stepping, simultaneous moves, case browsing, Playground
comparison, all training logic and saved data retain their behavior. Data
version remains 18; dependencies and deployment are unchanged.

PC Chrome latency cannot be measured here. The change addresses the event and
redraw bottlenecks in the current implementation; real-device confirmation is
still needed after deployment.

**375 automated tests pass.** Drag regressions cover burst coalescing,
frame-rate scheduling across separate tasks, final pointer positions,
canvas-only updates, cancellation, replacement gestures, playback and 2D/
unmounted behavior. A separate comparison confirmed exact drawing output
against 2.36.0 for 160 camera/view/turn samples. The Flet web Python runtime
also checked burst/live dragging, final positions, stale-frame cancellation,
prior simultaneous playback, case browsing/comparison, conversion, saving,
backups and themes at six screen sizes. PC Chrome rendering latency was not
measured; no live deployment was performed.

Patching is unchanged: copy all release contents into the existing project,
then commit and push. See PATCHING.md.

---

# BLD Letter Memo Web 2.36.0

## Optional simultaneous turns

Enable **Settings → Algorithm playback → Simultaneous moves** to execute
consecutive opposite outer-face turns together in the Method Library viewer.
It is off by default and is saved with your browser preferences and backups.
Older data and backups default to off without changing any existing fields.

Examples in the cube's move list:

- `D' U'` is shown as `(D' U')`.
- `U D'` is shown as `(U D')`.
- `R2 L'` is shown as `(R2 L')`.

Both faces rotate together over one playback beat in 3D. Next/previous move
buttons step through the pair together. In 2D, the caption groups the pair
and the next exact cube state includes both turns. The atomic move counter
still counts two moves for a pair. Turning the setting off restores separate
captions and steps, keeping the current exact cube state.

Grouping only uses consecutive U/D, R/L or F/B turns, including primes and
doubles. It does not reorder moves or combine wide turns, slices, rotations
or unrelated faces. Original commutator-stage boundaries remain separate,
so setup, A/B and undo-stage lessons can still be played independently.
Playing to a position inside a pair still stops at that exact atomic move.
Changing the setting cancels any old animation before applying the new view.

This is a display/playback preference. Saved algorithm text, converter fields,
commutator search, move simplification, verification, sticker states and
case identification retain their behavior. The earlier compact workspace,
letters/highlight switches, stable case browsing and Playground case/preferred
algorithm comparison are retained.

Data version 18 adds one boolean preference. Storage keys, timer sessions and
history, practice modes, schemes, pairs, ratings, aliases, cycle breaks,
existing algorithms/preferences, imports and exports retain their behavior.
No new package or manual migration is required.

**364 automated tests pass.** Checks cover all 54 combinations of opposite
face order and prime/double direction, exact combined-turn geometry, grouped
captions and steps, cancellation, stage boundaries, partial endpoints, old-data
migration, backup import and the Settings switch. Prior case browsing,
comparison, data and training checks are retained. The Flet web Python runtime
also checked the preference, geometry/endpoints, old-data migration, navigation,
conversion, saving/backups and themes at six screen sizes. Live browser client
rendering remains unverified here; no deployment was performed.

Patching is unchanged: copy all release contents into the existing project,
then commit and push. See PATCHING.md.

---

# BLD Letter Memo Web 2.35.0

Show letters and Highlight pieces became visible switches below the cube.
Turning highlighting off removes colored outlines and dimming in both cube
views. The case browser and its rows stay mounted during ordinary selection,
retaining loaded cases and list position. The Playground identifies matching
UFR cases using the selected scheme, shows the saved preferred algorithm and
offers Open case in library. Edit this alg for the case retains the explicit
Playground-draft editing route without saving it automatically.

# BLD Letter Memo Web 2.34.0

The case workspace gives the algorithm editor a wider right-hand panel.
Learning status and notes moved into a box below the shorter, narrower cube.
Secondary algorithm actions share a wrapping row. Narrow screens keep a
scrollable cube-first layout. Existing data and logic are preserved.

---

# BLD Letter Memo Web 2.33.0

## Simpler Method Library navigation

The Method Library overview now has two destinations:

- **3-style corner cases**: find an algorithm for two targets, edit it and
  track progress. The library still uses UFR as its buffer. Subset, target,
  search, favorite and status filters are inside this workspace.
- **Algorithm Playground**: paste any supported algorithm or commutator,
  inspect its cube effect and save it independently of a case.

The duplicate **Jump to a subset** section and **Learn the basics** card have
been removed. The existing Commutator Lesson remains available from its tab.
The site Home page also describes the two Method Library workspaces clearly.
Opening the overview does not load the case catalog or modify saved data.

## Open editor and status checkmarks

**Edit / replace alg** is now a permanent open section, with no expansion
arrow or extra click. Both linked fields, name and save actions are directly
available. On wide screens, the editor and cube retain separate scroll panes;
on narrow screens, the cube stays first and the editor follows in the same
scrollable view. Random matching case still focuses the algorithm field.
The separate Hide algorithm action remains available for recall practice.

Learning status is now three compact checkboxes: **New**, **Learning** and
**Learned**. Choosing one unchecks the others. One status always remains
selected, and changes save immediately using the existing per-case status.
Status filters, progress counts, imports and exports retain their behavior.
The status filter is labeled **Filter by status** to distinguish it from the
case's current status.

Data version remains 17. Existing schemes, pairs, ratings, aliases, case
algorithms, preferences, notes, favorites, Playground saves, tracing, cycle
breaks, timers, histories and practice data are preserved. The algorithm
catalog, converter, cube playback, storage keys and dependencies are unchanged.

**338 automated tests pass.** Checks cover exclusive status selection and
saving, draft preservation, filters, random-case focus, navigation and the
cube staying in view. The Flet web Python runtime also checked the two-route
landing page, status persistence, linked conversion, Playground saves/notes,
backups and themes at four screen sizes. Live browser client rendering remains
unverified here; no live deployment was performed.

No package installation or manual migration is required. Patching is unchanged:
copy all release contents into the existing project, then commit and push.
See PATCHING.md.

---

# BLD Letter Memo Web 2.32.0

## Two linked fields

The case editor and Playground now use **Commutator** and **Final alg** fields.
Paste or edit either one and the other updates automatically. Commutator input
expands immediately into clean final moves. Final-move input searches for a
verified commutator after a short typing pause. There are no separate Find
commutator or Use notation steps.

The last edited field supplies the algorithm for preview and saving. Existing
saved notation stays unchanged until explicitly saved. Incomplete or invalid
input clears the opposite result; late searches cannot replace a newer draft.
When no short commutator is found, the final moves remain valid and usable.
The same verified finder and bounded notation engine remain in use.

## Algorithm Playground

Open **Method Library → Playground**. This replaces the old Algorithm Explorer
with a general workspace that starts blank and is independent of a case or
buffer. Paste plain moves or a commutator, play the result from solved in 3D
or 2D, and inspect:

- Clean execution move count and affected corner/edge counts.
- Physical piece cycles, showing where pieces move from solved.
- Twists/flips of pieces that stay in place.
- Detailed oriented sticker mappings with the selected scheme's letters.
- Whole-cube reorientation, reported separately from piece effects relative
  to the centers.
- Matching UFR case targets when the alg is a pure supported corner cycle.

**Save algorithm** stores any valid supported algorithm in the Playground
collection, including algs that affect edges, many pieces, other buffers or
only cube orientation. Add a name and notes, reopen a saved entry, update it,
save a separate copy, or remove it. A commutator form is not required. Invalid
algorithms in imported backups are retained for repair rather than discarded.

Opening a matching UFR case is an optional separate route. It opens the normal
case editor with the same draft; it does not automatically add or overwrite a
case alternative. The case editor also offers **Open in Playground** for free
exploration. Random case editing and ordinary cube-first browsing are preserved.

Wide screens place the cube/effects and conversion/save controls beside each
other in bounded scroll panes. Narrow screens stack them. Letter labels are
local to the selected scheme; existing global buffers/settings are unchanged.

## Data and checks

Data version 17 adds a saved Playground collection. Older backups and browser
data upgrade automatically with an empty collection while retaining all old
fields. Playground entries and notes are included in browser persistence,
recovery and export/import. Import keeps its existing replace-all behavior.
Storage keys, supplied algorithm IDs, personal case alternatives/preferences,
BLD logic, schemes/pairs/ratings/aliases, Timer, focused scrambles, Progressive
Memo and smooth playback are preserved.

**338 automated tests pass**, including prior checks. New coverage includes
both conversion directions, partial input and stale searches, navigation/draft
restoration, general effects/orientation, unrestricted save/update/copy/delete,
import repair, old-data migration, backups, fresh-browser use and viewport
bounds. The Flet web Python runtime also checked automatic conversion,
async cancellation, effects, saving/notes, migration/backups, case routing,
themes and navigation at four viewport sizes. Live browser client rendering
remains unverified here; no deployment was performed.

No new packages or deployment changes are required. Patching is unchanged:
copy every release file into the existing project, then commit and push.
See PATCHING.md.

---

# BLD Letter Memo Web 2.31.0

All **332 algorithms** in the attached table have been added and verified
against their stated corner cycles. The old and new lists contain 349 unique
submissions. UFR entries are available directly; entries with UFL, UBR or UBL
buffers contribute valid one-move UFR setup variants. Multiple algorithms for
the same targets remain alternatives.

The supplied/setup collection now covers **all 378 UFR cases**, with 6,508
execution choices. Duplicate executions are folded in the menu while all
7,001 registered choice IDs remain addressable. All 765 earlier built-in IDs
and their exact notation are retained, including preferred choices that would
otherwise be hidden as duplicate executions. Personal alternatives, notes,
progress, favorites and preferences are preserved. Built-ins may still be
non-optimal, as stated in the overview and editor.

## Find commutator notation from moves

Plain moves remain valid input; knowing commutator notation is optional.
In **Case Library → Edit / replace alg**, paste the moves and press **Find
commutator**. The same button is available in **Algorithm Explorer**.

The finder recognizes supplied forms and searches for setup/A/B structure.
A returned expression is checked against the entered execution after same-axis
turn cleanup and equivalent wide/slice/rotation notation, then checked again
against the exact full sticker state. A different algorithm for the same case
is never substituted as a recovered form. Both "Not found" rows in the attached
table now have recoverable forms through this feature.

Press **Use this notation** to put the result in the editor and preview it.
That action does not save or overwrite anything. **Save & use my alg** or
**Save changes & use** explicitly saves the chosen notation. Editing the
input or switching cases clears the old result so stale suggestions cannot
replace another draft.

A short commutator form cannot be guaranteed for every input. Structural
search is limited in input length, checks, depth and time. When no form is
found, the app says so; the original plain moves can still be saved and
practised if they solve the selected case. This is a notation finder rather
than an optimal-algorithm search.

## Random case editing

**Random matching case** now opens the normal selected-case editor with the
algorithm visible and **Edit / replace alg** expanded. It scrolls/focuses the
algorithm field so a replacement can be pasted. Existing filters still apply,
and a single matching case resets to its starting cube state. Ordinary list
selection retains the compact cube-first view and collapsed editing. Hide
algorithm remains available as a separate manual action.

The larger collection uses a bundled verified index for fast loading. It does
not run setup generation when a user opens the library. Maintainers can rebuild
it with `python3 tools/build_corner_algorithm_index.py` after changing the
supplied data, or use `--check` to verify it. Normal personal-alg editing needs
no rebuild, extra package or deployment change.

Data version stays 16. Models, persistence keys, import/export, BLD tracing,
cycle-break overrides, letter schemes/pairs/ratings/aliases, Timer, focused
scrambles, Progressive Memo and smooth cube playback retain their behavior.

**314 automated tests pass.** The Flet web Python runtime independently checked
all 6,508 catalog choices against the original tracer, recovered verified forms
for all 332 attached algorithms and unknown examples, retained all older IDs,
and exercised random editing, finder/use/save, backups and navigation at three
viewport sizes. Live browser client rendering remains unverified here; no
live deployment was performed.

Patching is unchanged. Copy all release contents, including every new core
file, then commit and push as described in PATCHING.md.

---

# BLD Letter Memo Web 2.30.0

The Method Library case workspace now leads with the **cube**. A compact case
header replaces the stack of messages and buttons. On larger screens, the
cube and algorithm tools sit beside each other with separate scroll panes,
so opening the editor or notes cannot move the cube down. At narrower widths,
the cube comes before the editing controls. Choosing a case returns to the
top and closes the editor, notes and mobile browser.

The library header uses one row when space allows. The case browser is
narrower, has denser rows and fields, and folds learning-status/favorite
filters into More filters. Favorites and viewer checkboxes use their natural
size. Empty feedback messages no longer leave blank rows. Editing remains
one clearly labeled **Edit / replace alg** section with the same preview,
save/preference, copy and delete actions. Notes and viewer options are also
collapsed initially. The notice about non-optimal built-ins remains available.

## Clean execution

The main move display and default playback now combine matching turns and
remove cancellations, including matching turns separated by commuting moves
on the same axis. R R becomes R2, R2 R' becomes R, R R' disappears, and
R L R' becomes L. Wide, slice and rotation moves are supported without
rewriting distinct move types or changing unrelated turn order.

For the screenshot example, the expanded 14-turn sequence becomes:

`D' R' D R U2 R' D' R U2 D`

Cleanup shortens 564 of the 765 supplied/setup alternatives. Exact full cube
effects are unchanged. The cube state sequence, counter, stepping and normal
playback all use the cleaned execution. Saved algorithm/commutator text is
preserved exactly. To study the original setup and A/B stages, open **View
options & stages → Original commutator stages**. The default on loading a
new algorithm remains clean execution; the introductory lesson retains its
unchanged four stages.

All case identities, supplied alternatives, preferred IDs, personal algorithms,
notes/progress/favorites, schemes, pairs/ratings/aliases, BLD tracing, temporary
cycle breaks, focused scrambles, Timer and Progressive Memo data are preserved.
Data version remains 16, and no storage/dependency/deployment changes are needed.

**294 automated tests pass**, covering cube-first desktop/mobile bounds,
independent editing panes, navigation scroll reset, themes and natural-size
checkboxes, safe cleanup, exact effects of all 765 supplied options, mixed
notation, original stage mode, persistence and existing training behavior.
The Flet web Python runtime also verified layout/control behavior, clean cube
effects, saves/backups, original stages and smooth timed playback. Actual
browser client rendering remains unverified here; no deployment was performed.

Patching is unchanged. Copy all extracted contents into the existing project,
then commit and push as shown in PATCHING.md.

---

# BLD Letter Memo Web 2.29.0

Method Library now has an optional **Second target sticker** filter. Use either
target alone, or combine both to find one ordered case. Existing subset,
status, favorite and text filters still apply. Subset shortcuts clear both
target filters.

## Supplied algorithms and wide setups

All 38 supplied algorithms and their commutator forms were checked against
their stated sticker cycles. The 34 UFR algorithms are included directly.
The four UFL algorithms contribute valid UFR cases through one-move setups.
Every distinct one-move setup using U/R/F/D/L/B or Uw/Rw/Fw/Dw/Lw/Bw, including
prime and double turns, is considered. Setups that leave the same case or
produce a non-UFR cycle are omitted. Equivalent expanded sequences are deduplicated.

The collection contains **765 supplied/setup alternatives across 251 of the
378 UFR cases**: 34 direct submissions and 731 setup variants, including 366
wide-turn variants. Direct submissions take priority, then shorter supplied
setup variants; remaining cases retain a generated fallback. Algorithm origin
and setup are displayed. Built-ins may not be optimal in this version; the
notice is visible in the overview and case editor. No fingertrick-optimality
claim is made.

The editor and player accept wide moves such as **Fw / Fw' / Fw2** and their
lowercase forms **f / f' / f2**. The wide-move engine already existed; this
release exposes it in the collection and setup choices. The supplied shorthand
**setup:[A,B]** can now be pasted directly, including f:[U2,R' D' R], as well
as the existing [setup: [A,B]] notation. Expansion and nesting remain bounded.

## Replace an algorithm

The editable algorithm field and save controls are placed above the viewer.
Paste a replacement, optionally name it, and press **Save & use my alg**.
The exact ordered case is validated, the alg is saved as your personal
alternative, and it becomes preferred immediately. When editing a personal
alternative, **Save changes & use** updates it in place. **Save as another
alternative** keeps the previous version too. Preview remains available.

Saved personal preferences stay selected over new built-ins. You can also
choose a built-in setup and press **Use selected alg** to keep it preferred.
Built-ins are not copied into your personal collection automatically. Existing
alternatives, notes, favorites and learning progress are preserved, and backups
include personal alternatives and chosen preferences.

Data version stays 16. Storage keys, import/export behavior, schemes, letter
pairs/ratings/aliases, BLD tracing, temporary cycle breaks, focused scrambles,
Timer, Progressive Memo, navigation and smooth cube playback are preserved.
No new dependencies or deployment changes are required.

**268 automated tests pass.** Every supplied/setup alternative was also verified
by the original tracer in the Flet web Python runtime. Runtime checks covered
all 38 pasted commutators, both target filters, replacement saves, preferences,
backups, navigation and continued smooth playback. Live browser client
rendering remains unverified here; no deployment was performed.

Patching is unchanged: copy all release contents and commit/push as described
in PATCHING.md. Include the new core files containing the supplied algorithms.

---

# BLD Letter Memo Web 2.28.0

**Method Library** now has its own main navigation tab and a card on Home.
It opens on an overview with clear routes to the Commutator Lesson, Case
Library and Algorithm Explorer, plus direct shortcuts to all four UFR subsets.
Selected section buttons show where you are, and the overview summarizes
learning progress, favorites and saved algorithms. Practice contains the
training activities; the library is a separate destination.

The 3D cube now targets 60 animation frames per second instead of eight frames
per move. That allows up to 18 / 36 / 72 interpolated frames at Fast / Normal /
Slow speed. Turns ease in and out. Rendering uses a clock-based schedule and
skips overdue frames to keep playback responsive on slower devices. Only the
cube canvas updates between move boundaries; move captions and other controls
are reused. Camera dragging also accepts more frequent updates. Actual frame
rate depends on the device and browser. Playback, stepping, pause, stage
controls and exact cube states are preserved.

All existing case alternatives, preferences, progress, notes and favorites
remain available. Data version stays 16, browser storage keys and import/export
are unchanged. BLD logic, letter schemes/pairs/ratings/aliases, cycle-break
behavior, focused scrambles, Timer and Progressive Memo code are unchanged.

250 automated tests pass. Navigation, overview actions, subset shortcuts,
responsive scrolling, themes, animation cadence, slow-render scheduling,
seeking/cancellation and restarting playback are covered. The Flet web Python
runtime also checked the new routes, sections and shortcuts at three viewport
sizes, unchanged data, and increased interpolated turn frames. Actual browser
client rendering remains unverified here; no deployment was performed.

Patching is unchanged: copy all extracted release contents into your existing
project, then commit and push. No new dependencies or deployment changes are
required. See PATCHING.md.

---

# BLD Letter Memo Web 2.27.0

Open **Practice → Learn** for a UFR corner case library, algorithm explorer,
and an introductory commutator lesson. Main navigation and the approved Timer
layout remain unchanged.

## Case Library

- UFR is always the learning library's corner buffer. The catalog contains
  378 ordered target-sticker pairs on different non-buffer corners.
- Subsets use the target pieces' layers in memo order: U/U (54), U/D (108),
  D/U (108), D/D (108). Filter further by first target, learning status,
  favorites, sticker IDs, or your letter labels. Lists scroll and paginate.
- Every case has a verified generated starter commutator. These are working
  conjugated examples, not an optimized or fingertrick-rated alg sheet.
- Save multiple named personal alternatives, choose a preferred alg, keep
  notes and favorites, and mark cases New, Learning or Learned. Save/update
  verifies the exact ordered case and checks that edges and other corners
  are restored. Imported invalid algs are retained for correction and shown
  with an explanation; the verified starter remains available.
- Case identity uses permanent sticker IDs. Your selected letter scheme is
  used only for labels and colors; existing tracing buffers and the active
  global scheme are not changed. Unassigned letters fall back to sticker IDs.
- Random matching case hides the alg and resets the case for practice.
  Notes save when leaving their field; alg edits use Save as new/Update selected.

## Visualization and learning

- Native Flet Canvas provides a rotatable animated 3D cube and a 2D net,
  play/pause, first/last and single-move stepping, playback speeds, optional
  letters, and a focus toggle that dims pieces restored by the final effect.
- Case playback starts from the case pattern and executes the selected alg.
  The explorer starts solved and reports the final affected corners/edges,
  including orientation. A pure UFR case can be opened directly in the library.
- A/B and their undo sequences share colors; setup/undo setup are grouped.
  The current move is highlighted, and stage buttons play individual sections.
- The explorer supports face turns, wide/lowercase turns, M/E/S slices,
  x/y/z rotations, repeated/inverted groups, [A, B] and [setup: alg] notation.
  Parsing is bounded to 600 expanded moves, 8,000 input characters and limited
  nesting. The existing scramble tracer/parser is unchanged.
- The first lesson walks through [R, U' L' U], showing all four commutator
  stages. Further method curricula can build on the same viewer/library.

## Data and verification

Data version is now 16. The migration adds an empty case library to old data;
all existing schemes, pairs, ratings, aliases, timer sessions and histories,
Progressive Memo history, preferences and browser storage keys are preserved.
Backups include case alternatives, preferences, notes and learning progress.
Import retains its existing replace-all behavior and explicitly names the library.

233 automated tests pass. New checks cover all 378 starters against the existing
tracer, notation equivalences and expansion limits, case validation, storage,
old-backup migration, labels/buffers, filters, drafts, note blur, themes,
responsive scroll bounds, exact animated-turn endpoints and cancellation.
The Flet web Python runtime also verified all 378 cases, notation, backup
round-trips, and Learn control construction at desktop/mobile widths. Projected
cube frames were inspected. Live browser/client rendering remains unverified;
no deployment was performed.

No new packages, external visualization service, SDK upgrade or deployment
change is needed. Copy all release contents; the patching process is unchanged.
See PATCHING.md.

---

# BLD Letter Memo Web 2.26.0

The Timer's three sessions now offer full-cube and focused training:

- Session 1 keeps normal full-cube scrambles.
- **edges only** (formerly Session 2) randomizes edges while leaving every
  corner solved, including corner orientation.
- **corners only** (formerly Session 3) randomizes corners. Without 3-style,
  edges remain solved and corner permutation is even. With 3-style enabled,
  every draw has a 50% chance of odd corner parity. Those cases physically
  swap the configured edge buffer and parity helper; all other edges remain
  solved. The existing 3-style memo swap then removes that pair from edge memo.

Focused scrambles follow the active scheme's memo orientation and
scramble-from-own-orientation setting. Changing relevant settings regenerates
the focused scramble stack. Running solves cannot change sessions. Next,
previous, automatic advance, penalties, history, statistics and analysis keep
using the selected session. Invalid parity settings produce a useful message
and cannot time a stale or empty scramble.

Existing session IDs and histories are preserved under the new display names.
Models, storage keys, backups, rating data, BLD tracing, cycle-break settings
and other practice modes are preserved. Data version remains 15.

The web runtime uses the bundled MIT-licensed min2phase solver for uniformly
sampled legal restricted states. The 192 web-runtime checks all produced
scrambles of at most 21 moves. Generation needs no external service or new
Python dependency. Native Python can use Node when present; without a JS
runtime, a longer construction-based fallback still preserves the category
and parity constraints. These are training scrambles, not official WCA output.
See THIRD_PARTY_NOTICES.md for the bundled source's license.

145 automated tests pass. An additional 192 generation checks passed in the
Flet web Python runtime across all 24 memo orientations, both orientation
modes and both 3-style settings. Tests cover all 132 buffer/helper edge pairs,
sample legality, parity distribution, session switching, history, backup
round trips, invalid settings and retained Timer layout. Browser visuals
remain unverified; no live deployment was performed.

The patching process is unchanged. Copy all release contents, including the
new core/vendor folder; see PATCHING.md.

---

# BLD Letter Memo Web 2.25.3

Scramble Memo's temporary cycle-break picker offers every sticker on each
available piece: two choices per edge and three per corner. The choices show
your scheme letter and sticker ID, mark the saved preferred sticker, and
highlight the exact current selection. Pieces keep their saved priority order.

Click an underlined cycle-break target, then a sticker to retrace the memo
from that exact target. A different sticker on the highest-priority piece
is also a valid temporary override. Reset to priority restores the saved
choice. Changing the scramble or scheme clears temporary selections.

Existing piece-only overrides keep their preferred-sticker behavior. Invalid
or unavailable exact targets fall back to the recommendation. Saved schemes,
preferences, data formats, browser persistence and all other features are
preserved; data version remains 15 and no migration is needed.

113 automated tests pass. New regressions cover every available sticker in
both categories, custom preferred stickers, rotated/parity/own-orientation
tracing, invalid targets, both theme modes, picker clicks, reset behavior and
unchanged saved data. Browser rendering remains unverified in this environment.
The patching process is unchanged; see PATCHING.md.

---

# BLD Letter Memo Web 2.25.2

The 2D cube now enters corners and edges together, clockwise around each face.
Start at a face's top-left corner, continue around its perimeter, then move
to the next face in U / L / F / R / B / D order. Locked buffer stickers and
centers are skipped. Clicking any editable sticker continues from there;
Backspace follows the same path in reverse. Letters still save immediately
to their own edge or corner scheme. The entry hint describes this order.

Face cards retain their category-specific entry order. Existing letters,
buffers, data formats and all other training features are preserved.

100 automated tests pass, including typing through all six faces with default
and changed buffers, both prior Face cards tabs, mixed-category saves and
Backspace. Browser rendering remains unverified in this environment.
The patching process is unchanged; see PATCHING.md.

---

# BLD Letter Memo Web 2.25.1

Fixes for first-time setup, clockwise cube entry and Progressive Memo flip recall.

- An empty browser now has a visible scheme-name field and Create button in
  the main Letter Schemes area. Creation works by button or Enter, saves the
  scheme and opens it immediately. Existing users' newly created schemes also
  open immediately, including when an old active selection is empty or stale.
- The scheme sidebar and list have explicit height bounds. Its name field and
  plus button fit within the sidebar; first-time setup uses the full main area.
- Cube entry uses exactly the Face cards category order: clockwise around
  each face, edges across all six faces, then corners across all six faces.
  Clicking a corner keeps entry moving through corners. Buffers and centers
  are skipped. Both categories remain editable on the same cube, and its
  physical net, blank centers, colors and size behavior are preserved.
- Progressive Memo still shows all letter-based flips together during memo.
  Recall now asks for one flip's letter pair per answer: for example JP, then
  VO, rather than JPVO together. Space/Enter confirms each answer separately.
- Results identify Flip 1, Flip 2, etc. Older saved grouped flip answers remain
  readable and are never rewritten. Grouped corner twists and visual flips
  retain their previous behavior.

98 automated tests pass, including clean-data setup across navigation styles,
button/Enter creation, stale selections, cross-category keyboard behavior,
clockwise entry, real two-flip scrambles, Space confirmation, saved results,
legacy history and backup round trips. A live browser rendering check could
not be completed in this environment.

Data version remains 15. Models, AppState, browser storage, imports/exports,
ratings, aliases, timer sessions/history, scramble generation and BLD tracing,
cycle-break preferences and overrides, Timer, and Letter Pairs are unchanged.
Copy all release contents into your existing project; see PATCHING.md.

---

# BLD Letter Memo Web 2.25.0

A consistent compact workspace for **Face cards** and **2D cube**.

- Face cards use the same fixed colored square inputs, contrast, focus outline
  and buffer symbols as the cube. Sticker IDs sit above the inputs, avoiding
  floating labels. Six cards reflow into three, two or one column as needed.
- Both views use the compact heading, scheme controls and bounded scrolling
  workspace. Face cards size themselves to the available width and height.
- The 2D cube shows an **All stickers** tab with every non-buffer edge and
  corner editable at once. Centers stay blank; buffer pieces remain locked.
- Both edge and corner buffer selectors appear together on the cube. Each
  changes its own category and leaves the other category's buffer untouched.
- Cube auto-advance follows the visible sticker positions face by face,
  skipping centers and locked stickers. Backspace can move between categories
  and clears the letter in the correct category.
- Face cards retain the Edges/Corners tabs and canonical category entry order.
  The last card category is remembered when switching views or visiting
  Preferences. Both views edit the same letters and saved editor preference.
- Duplicate warnings stay separate for edges and corners, so matching letters
  across the two schemes are allowed.

83 automated tests pass, including mixed-category typing and Backspace,
independent buffer selectors, cube/card interchange, responsive cards, square
geometry, contrast, category-scoped duplicates and backup round trips.
Browser rendering remains unverified in this environment.

Core logic, models, AppState, persistence, Timer, Progressive Memo, Letter Pairs,
history, dependencies and deployment are unchanged. Data version remains 15;
no migration is needed. Copy all release contents, including the new shared
tile component, into your existing project; see PATCHING.md.

---

# BLD Letter Memo Web 2.24.2

Plain cube centers and a layout that fits laptop screens more comfortably.

- Center stickers show only their face color. No U/L/F/R/B/D letters appear
  on them; face information remains available on hover.
- Cube sizing uses both available width and height. The full net scales down
  when the window is shorter, with letter sizes adjusting to match.
- The cube view has a shorter page heading and compact scheme, category and
  buffer controls. Its body receives an explicit scrolling viewport.
- Resizing preserves the same input fields, focus, square shapes and values.
  Very small windows retain readable minimum-size stickers and scrolling.
- Face cards and Preferences retain their existing layouts and behavior.

79 automated tests pass, including height-only resizing on laptop-sized
viewports, complete-net bounds, very short windows, plain centers, focus,
theme contrast, locked buffers and data continuity. Browser rendering remains
unverified in this environment.

Core logic, data models, persistence, Timer, Progressive Memo and Letter Pairs
are unchanged. The patching process is unchanged; see PATCHING.md.

---

# BLD Letter Memo Web 2.24.1

A cleaner, more realistic **2D cube** letter-scheme editor.

- Every sticker uses its face color, with contrasting letters and a dark cube frame.
- Stickers and faces keep their square dimensions while empty, filled or focused.
  A fixed outer square owns the shape; the centered input has no floating label
  or form border. Focus changes only the outer outline color.
- Face captions such as "U · White" are removed. Centers retain U/L/F/R/B/D;
  sticker names are available through tooltips and accessible field labels.
- The net is shorter, with smaller gaps between faces. Its physical arrangement,
  memo orientation colors and horizontal/vertical scrolling are preserved.
- The selected category, locked buffer pieces, duplicate warnings, autosave,
  auto-advance, capitalization and Backspace retain their existing behavior.

78 automated tests pass, including focus/blur, empty/filled square geometry,
all-sticker light/dark contrast, buffer locking and editor interchange.
Browser rendering remains unverified in this environment.

Core logic, data models, persistence, Timer, Progressive Memo and Letter Pairs
are unchanged. No data migration is needed. Copy the release contents into your
existing project and commit/push; see PATCHING.md.

---

# BLD Letter Memo Web 2.24.0

A switchable 2D cube editor in **Letter Schemes**.

Choose **Editor → 2D cube** on the Edges or Corners tab. Choose **Face cards**
to return to the original editor. Both views edit the same saved letters; the
view choice is remembered in browser data and backups. Existing users and older
backups default to Face cards.

- The cube unfolds as U above F, L/F/R/B across the middle, and D below F.
- Every canonical corner and edge sticker appears exactly once in its physical
  position; Back and Down are mapped with the correct face orientation.
- The selected category is editable directly on the cube. The other category
  displays its letters read-only; switch tabs to edit it.
- Center colors follow the scheme's selected memo orientation.
- Buffer stickers and every sticker on their physical pieces stay locked.
  A star identifies the exact tracing buffer; dots mark the rest of that piece.
- Single-letter autosave, capitalization, auto-advance and Backspace behavior use
  the existing scheme-entry callbacks. Duplicate-letter warnings remain.
- Small windows stack the scheme list above the editor and allow horizontal net
  scrolling. The existing editor body retains its vertical scrollbar.
- Light/dark labels and editable text use existing theme roles. Face centers have
  contrasting text against their cube colors.

Data version 15 adds only the editor preference. Existing scheme data, letters,
buffers, preferences, words, aliases, ratings, timer sessions, Progressive Memo
history and backups are preserved. Core tracing and scrambling, Timer,
Progressive Memo, Letter Pairs and the browser-storage backend are unchanged.

77 automated tests pass. New checks cover all 54 face positions, adjoining
cubies, all 24 color orientations, buffer locking, cross-editor data continuity,
typing without rebuilding fields, buffer changes, Backspace, resizing, duplicate
warnings, light/dark contrast and preference/backup compatibility.
Browser rendering remains unverified in this environment.

Copy the release contents into your existing project, then commit and push as
usual. The patching process is unchanged; see PATCHING.md.

---

# BLD Letter Memo Web 2.23.0

First Progressive Memo release, available from **Practice → Progressive Memo**.

- Uses the existing Blind Timer scramble generator and Scramble Memo tracer.
- Applies the selected letter scheme, buffers, cube orientation, own-orientation
  scramble setting, saved cycle-break priority/stickers, and 3-style parity.
- Displays categories in memo order (default CE); recall follows execution order
  (default EC). Each attempt freezes its scheme and expected answer.
- Start shows the category name for one second. The clock starts with the first
  actual letters, then continues until the final recall answer is confirmed.
- Space shows the next ordinary pair. An odd final target stays a single letter.
- Letter-based twists are displayed together, and letter-based flips together.
  Visual orientation annotations are omitted from this activity.
- After the last prompt in each category, all of that category's letters remain
  visible until Space starts the next category or the recall phase.
- Recall accepts typed letters, confirmed with Space or Enter. Skip records a
  missing answer. No expected letters are displayed during recall.
- Results compare your answer with the correct solution using green/red tiles,
  including explicit missing and extra letters, and show letter accuracy.
- Finished attempts save total time, memo time, recall time, accuracy, scramble,
  answers, timestamp and scheme snapshot in a separate Progressive Memo history.
  They are included in browser persistence and exported/imported backups.
- History is scrollable; Older attempts makes every saved result reachable.
- Cancel or navigation away ends unfinished work without creating a record.

Accuracy uses a minimum-edit comparison within each prompt. Green positions are
correct; red positions are substituted, missing or extra letters. Accuracy is
correct positions divided by all comparison positions. Letter case and whitespace
are ignored, including composed/decomposed Unicode scheme letters.

The initial category title is excluded from timing. Once the first letters
appear, the timer runs continuously through category reviews, the second category
intro and recall typing. Results show memo and recall portions separately.

Existing Timer and Letter Pairs pages, all pre-existing AppState methods,
category/letter-scheme/timer-solve models, tracing and scramble generation are
unchanged. Data version 14 adds Progressive Memo history; version-13 backups
load with an empty history and preserve their existing fields. Storage keys,
dependencies and deployment workflow remain unchanged.

67 automated tests pass. These cover the original 39 checks plus real-scramble
practice plans, custom and temporary cycle breaks, orientation/parity preferences,
CE/EC ordering, grouped twists/flips, intro timing, empty categories, Unicode
recall, mistake scoring, held Space, cancellation, focus, resizing, theme changes,
saving once, history pagination, old backups and SharedPreferences save/reload.
Browser rendering remains unverified in this environment.

Apply by copying the release contents into your existing project and committing
and pushing as usual. See PATCHING.md. No live deployment was performed here.

---

# BLD Letter Memo Web 2.22.2

Letter Pairs presentation refinement:
- Summary labels now say "Filtered rating average" and "Overall rating average".
- Search checkboxes use compact native sizing and smaller labels, without forced
  rectangular dimensions that distort the boxes and text.
- Pair rows have less vertical padding, slightly smaller type and 32px editors.
- Existing two-column layout, scrolling, aliases, word editing and ratings remain.
- The Timer page and all core, data and persistence code are unchanged.

39 automated tests pass. Browser rendering remains unverified here.
Apply by copying the release contents into your existing project, then committing
and pushing as usual. The patching process is unchanged; see PATCHING.md.

---

# BLD Letter Memo Web 2.22.1

Letter Pairs layout and scrolling fix:
- Compact heading and full-width filter toolbar replace the tall filter block.
- Search, scheme/status/grade filters, search modes, progress, and averages use horizontal rows on wide screens.
- Dictionary rows have an explicit viewport and a visible scrollbar, including large filtered results.
- Wide screens retain two pair columns; medium screens use one; narrow screens place row metadata below the mnemonic.
- Stats uses a separate bounded scrolling area and fills the available width.
- Word entry, aliases, ratings, filtering, progress and letter statistics retain their data behavior.
- The Timer page is byte-identical to 2.22.0.

39 automated tests pass, including all 650 filtered pairs remaining available,
resizing, typing without rebuilding fields, word commits, alias/rating edits,
and Stats scrolling. Browser rendering remains unverified here.
Update by copying the release contents into your existing project, then committing
and pushing as usual. See PATCHING.md.

---

# BLD Letter Memo Web 2.22.0

A more spacious timer workspace:
- Previous / Next scramble controls now sit beside the scramble.
- On wide screens, a large timer sits beside a separately scrollable history panel.
- Narrow screens stack the same panels, with statistics available from the history header.
- History has a visible scrollbar and explicit height bounds so it stays inside the app viewport.
- The newest 50 solves are shown initially. Older solves loads another 50; all saved solves remain reachable.
- History rows retain time/scramble copying, memo analysis, and deletion actions.
- Timer text scales with the available space and the result length.
- The corner brand is now a static, unboxed outline cube with no click behavior.
- Version 2.22.0 appears in the header and browser-tab title.

32 automated tests pass. The new tests cover viewport bounds, a running timer
through resize, older history access and actions, penalties after resizing,
and the noninteractive brand mark. Browser rendering remains unverified here.
Core, data, persistence, theme-color handling and keyboard/timing methods are
unchanged. Copy the release contents and commit/push as usual; see PATCHING.md.

---

# BLD Letter Memo Web 2.21.2

Explicit control-color update:
- Dark mode uses near-white primary text (#F0F4F3), muted secondary text
  (#BACBC6), and soft turquoise accents (#6DD8C3).
- Semantic colors are resolved to concrete colors before sending UI controls
  to Flet, on startup, navigation, updates, and theme switches.
- Labels, fields, tabs, buttons, and dialogs receive explicit foregrounds.
- Light/dark switching retains each control's color role; user rating colors
  and memo cycle highlights retain their meaning.
- The header and browser tab display version 2.21.2.

26 automated tests pass, including concrete control colors across repeated
mode changes, newly created controls, dialogs, and button wire styles.
Browser visual verification remains outstanding in this environment.
Core logic, data models, persistence and backup formats are unchanged.
See PATCHING.md to apply this release.

---

# BLD Letter Memo Web 2.21.1

Dark/light text contrast hotfix:
- All Material text roles now have explicit foreground colors for each theme.
- Screen text, editable values, dropdowns, labels, and hints use theme-aware colors.
- Warning, error, timer, and pair-status colors adapt to the selected mode.
- Existing memo cycle highlights refresh immediately when switching themes.
- Core logic, saved data, storage keys, and import/export formats are unchanged.

Validation: 22 automated tests pass, including contrast checks for both palettes.
Browser rendering remains unverified in this environment.

Copy the contents of this release folder into your existing project, replacing
files, then commit and push as usual. See PATCHING.md.

---

# BLD Letter Memo Web 2.21.0

A new Home-first interface for the existing BLD training app.

- Home explains the workflow and routes into Letter Schemes, Letter Pairs,
  Practice, and Scramble Memo. It contains no embedded training tools.
- Main navigation: **Home · Letter Schemes · Letter Pairs · Scramble Memo ·
  Practice · Timer · Settings**.
- Timer remains available directly and through Practice → Blind Timer.
- Shared neutral/teal light and dark themes, compact navigation, consistent
  headings, bordered workspace panels, and a quick theme switch.
- All three saved navigation styles remain available. On narrow screens,
  a saved compact sidebar temporarily becomes a scrollable top navigation
  without changing the preference.
- Refreshed Practice hub, compact timer surface, dictionary filters, scheme
  panels, memo input/output, and Settings sections.
- Progressive Memo, Delayed Recall, and Letter Pair Drill remain planned
  activities, as in 2.20.2.

**Update instructions:** see [PATCHING.md](PATCHING.md). The existing patch and
GitHub Pages deployment process is unchanged; include the two new UI modules.

**Preservation:** core logic, repositories, models, state management, dependency
versions, original tests, entrypoint, and deployment workflow are byte-identical
to 2.20.2. Browser storage keys and import/export formats are unchanged.

**Validation:** 19 automated checks pass (13 existing + 6 navigation/theme tests).
Browser visual and keyboard testing remains unverified because Chromium could
not be downloaded in the development environment. See PATCHING.md for the
post-deployment checks. No live deployment was made.

---

# BLD Letter Memo Web 2.20.2

Timer hotfix:
- Timer and Practice now use separate mounted controls instead of sharing one custom control across two navigation destinations.
- Removed the invisible TextField keyboard-focus workaround. The timer page itself is fixed-height, so only solve history scrolls.
- KeyboardListener now receives focus directly.
- Flet 0.86 focus() is awaited asynchronously, so returning to the Timer tab reliably restores Space-key control.
- Practice -> Blind Timer still opens the main Timer destination.

Regression status:
- Existing automated test suite passes.


# BLD Letter Memo Web 2.20.1

Hotfix:
- Fixes the Timer view becoming inaccessible from both the main Timer tab and Practice -> Blind Timer.
- The shared Practice/Timer control is now mounted before its child view is switched and explicitly updated.
- Keeps the bounded solve-history layout from 2.20.

# BLD Letter Memo Web 2.20

Changes:
- Added **Timer** as its own main navigation tab in all navigation styles.
- The Blind Timer remains accessible from the **Practice** hub; opening it there switches to the Timer main tab.
- Reworked Blind Timer layout so the timer page itself stays fixed to the available app viewport.
- Session solve history now lives in its own expanding, internally scrollable panel instead of making the whole page taller after every solve.
- Removed the old page-scroll-position workaround; Space is still consumed by the timer keyboard input, while the main timer page no longer has a scrolling document to move.
- The timer's Back button returns to the Practice hub.
- Scramble Memo's cycle-break reset button now says **Reset to priority**.

Regression status:
- 13/13 automated tests pass.

# BLD Letter Memo Web 2.19.1

Changes:
- Temporary cycle-break choices now use the word "priority" instead of "recommended".
- The reset action is now "Reset to priority".
- Blind Timer now locks its current scroll position while Space is held, including repeated Space key events, so Space is reserved for timer arming rather than page scrolling.

Regression status:
- 13/13 automated tests pass.


# BLD Letter Memo Web 2.19

Changes:
- Scramble Memo now supports one-off cycle-break overrides without changing the saved scheme priority.
- Cycle-break starts are underlined/clickable in the generated memo.
- Clicking one shows only valid unsolved alternatives, ordered by the scheme's saved cycle-break priority.
- Choosing an alternative retraces the memo from that break onward; Reset to priority returns to the saved-priority trace.
- Diagnostic trace now lists the chosen corner/edge cycle breaks.
- Letter Pairs -> Stats now includes average mnemonic-word length for every letter used in the active scheme.
- Mnemonic length defaults to longest -> shortest; the Length button toggles shortest/longest.
- Alphabetical sorting toggles A->Z / Z->A, with Danish Æ/Ø/Å placed after Z.
- Word length counts letters/numbers and ignores spaces/punctuation.

Regression status:
- 13/13 automated tests pass, including new one-off cycle-break override tests.


# BLD Letter Memo Web 2.18

Changes:
- Added Settings -> General -> Navigation style with three persistent choices:
  - Top tabs (default)
  - Compact sidebar
  - Pop-out menu
- Top tabs place the five main app sections in a compact header at the top-right.
- Compact sidebar keeps a slim always-visible navigation bar on the left.
- Pop-out menu keeps navigation tucked into a small left-side Menu button.
- Blind Timer now focuses an invisible input while timing so Space is consumed by the timer instead of scrolling the browser page.
- Letter Pair Stats is simplified to one ranked list of every letter currently used in the active letter scheme, highest average rating first.
- Letters with no rated pairs remain visible at the bottom with an em dash.

Persistence:
- Navigation style is saved in browser storage and included in backup/import.
- Existing data migrates with Top tabs as the default.

Regression status:
- 11/11 automated tests pass.

# BLD Letter Memo Web 2.17

UI cleanup release:
- Replaced the permanent left navigation rail with a compact floating **Menu** button in the bottom-left.
- The Menu opens the five main sections and marks the current section.
- Save status now sits unobtrusively beside the Menu button.
- Main content gets nearly the full browser width.
- Letter Scheme list and scheme editor use tighter spacing, narrower controls, and smaller action icons.
- Letter Pair filters, headers, rows, status chips, and rating controls are more compact.
- Practice cards and headings are tightened up.
- Settings uses denser controls and puts related controls on the same row where possible.
- Bottom content padding keeps the floating Menu from covering page content.

Regression status: 11/11 existing tests pass.


# BLD Letter Memo Web 2.16.3

Changes:
- Stats now shows only Strongest letters and Weakest letters. Pair rankings are handled by grade sorting instead.
- Sort by grade now lists only grade values that actually exist in saved rating data.
- Grade choices are shown as plain numeric values such as 4, never labels like "Color 4 · 4".
- Old grades remain selectable after changing rating systems or color scales, as long as those grades still exist in saved data.

Regression status:
- 11/11 tests pass.


# BLD Letter Memo Web 2.16

Changes:
- Ratings are always visible in Letter Pairs. Missing words stay ungraded.
- Color grading now includes an explicit reset/ungraded control.
- Replacing a mnemonic resets that pair's old grade instead of inheriting it.
- Changing the color grading scale preserves old numeric grades exactly.
- Scale changes create an "Update grades" status filter so older grades can be reviewed.
- Added a separate "Sort by grade" control with high/low, exact-grade, and ungraded options.
- Renamed averages to "Overall average" and "Filter average"; both remain visible.
- Added a "Stats" tab with strongest/weakest pairs and strongest/weakest letters.
- Letter stats average all rated mnemonics whose displayed pair contains that letter.
- Rating-scale metadata is included in autosave and backup/import.

Regression status:
- 11/11 tests pass, including all scramble/orientation/3-style tests and rating persistence tests.


# BLD Letter Memo Web 2.15

New in this build:
- Optional **Scramble from own orientation** setting under Letter Scheme -> Preferences -> General.
- Letter-pair quality ratings stored on a shared 1–5 scale.
- Rating display modes: numerical 1–5 (default), color levels, or Bad/Mid/Good.
- Color rating system supports 3, 4, or 5 levels, with editable hex colors and editable grade values.
- Letter Pairs shows an average grade for the current page/search/filter and a global average for all rated words.
- Missing words and unrated words are excluded from averages.
- Rating and orientation preferences are included in autosave/export/import data.

# BLD Letter Memo Web 2.14

Changes:
- Added optional 3-style mode under Letter Scheme -> Preferences -> General.
- 3-style is OFF by default, so existing tracing behavior is unchanged.
- When enabled, an Edge parity partner selector appears (default: UR).
- Corners are always traced normally first.
- If the corner target count is even, edge tracing is unchanged.
- If the corner target count is odd, the edge buffer and configured parity partner are
  memo-swapped before tracing edges, producing an even edge target count for 3-style.
- The normal corner/edge matching-parity error is intentionally bypassed only when that
  3-style parity memo-swap has been applied.
- Diagnostic trace reports whether the 3-style parity memo-swap was used.
- Existing scheme data migrates automatically; 3-style defaults to disabled.

Regression status:
- 4 original gold-standard scrambles still pass in normal mode.
- all-orientation regression still passes.
- new 3-style odd/even parity tests pass.
- 7/7 tests pass.


# BLD Letter Memo Web 2.13

Changes in this build:
- Timer arms after a 0.10 second Space hold.
- Search is truly global while text is entered: `-L` shows every matching *L pair together, independent of the selected letter page.
- Twist/flip target highlighting is now blue and deliberately separated from the cycle-1 green.
- Light and dark themes use separate higher-contrast memo palettes.
- Browser persistence keeps the original storage key and now also maintains a shadow copy plus a rollback snapshot for recovery from accidental empty/stale writes.

# BLD Letter Memo Web 2.12

Changes in this build:
- Fixed alternate memo orientations correctly: scrambles are always interpreted in White-top/Green-front, then the finished cube is reframed to the selected scheme orientation before tracing.
- Added regression coverage for all 24 legal cube orientations.
- Letter-pair search is explicitly global across all A/B/C... pages before page grouping.
- Added scheme preference: **Show cycles with colors**. Cycle 1 = green, cycle 2 = gold/yellow, cycle 3 = red, cycle 4 = purple, with separate light/dark palettes.
- Added scheme preference: **Highlight twist/flip targets** for trace/shoot orientation memo. Those targets use a teal accent and take visual priority over cycle colors.
- Cycle/twist highlighting works in both Show Letters and Show Words modes; missing words still fall back to the visible pair letters.
- Existing persistent browser storage key is unchanged, so updating to 2.12 does not intentionally reset saved user data.

Regression status:
- 5/5 tracer tests pass, including the four gold-standard scrambles and the 24-orientation frame test.


# BLD Letter Memo Web 2.11

Changes:
- Letter Pairs A/B/C pages now use two side-by-side columns, so a full letter group fits much better on shorter laptop screens without scrolling.
- Each compact pair row still shows Pair, Word, Status and Active in.
- Fixed the Flet dialog API for timer session reset.
- Fixed the same dialog API issue for Import Backup confirmation.
- Uses page.show_dialog(...) / page.pop_dialog() instead of removed page.open(...) / page.close(...).

Regression status:
- 4/4 gold-standard scramble tests pass.


# BLD Letter Memo Web 2.10

Changes:
- Letter Pairs no longer depends on scrolling: results are paged by canonical first letter (A pairs, B pairs, ...).
- Search/filtering happens before page grouping.
- Aliases stay grouped by their underlying canonical pair (for example ØB/AB stays on the A page).
- Search controls are arranged horizontally: search field on the left, both search checkboxes to its right.
- Renamed “Show letter pairs” to “Search letter pairs”.
- Letter Scheme Preferences is split into compact General / Corners tracing / Edges tracing sections.
- Corner/edge cycle-break preferences are shown in two compact columns to avoid vertical overflow.
- Buffers remain under the Edges and Corners tabs.

Regression status:
- 4/4 gold-standard scramble tests pass.


# BLD Letter Memo Web 2.9

Changes in this build:
- Letter Scheme now has three tabs: Edges, Corners, Preferences.
- Buffer selection stays inside Edges/Corners.
- Memo orientation and the former Advanced Settings content live under Preferences.
- Scheme letters automatically use uppercase.
- Pair display aliases automatically use uppercase, while mnemonic words remain exactly as typed.
- Pair alias editing only saves on Enter/blur, avoiding per-keystroke refreshes.
- Letter Pairs now uses a dedicated expanding ListView for the rows, with filters/header fixed above it.

Regression status:
- 4/4 gold-standard scramble tests pass.


# BLD Letter Memo Web 2.8

This build adds:
- explicit web scrolling for Letter Schemes and Letter Pairs;
- inline editable pair aliases on double-click;
- automatic focus advance while entering scheme letters;
- Backspace-to-previous-cell behavior for scheme entry;
- Practice keyboard shortcuts: D = DNF, + or 2 = +2;
- restored click-on-time copy for `time - scramble`;
- copy confirmation fades after 2 seconds.

The gold-standard scramble regression tests pass.


# BLD Letter Memo

A [Flet](https://flet.dev) app (desktop **and** browser, same codebase) for
managing 3x3 blindfolded (3BLD) letter schemes, a global letter-pair
mnemonic dictionary, a Scramble → Memo BLD tracing engine, and blind-solve
practice timing with Ao5/Ao12 statistics.

## Status

This is a mature, working app — see the version history at the bottom of
this file for the full feature timeline. Current major pieces:

- **Letter Schemes** — create/rename/duplicate/delete/switch schemes, exact
  buffer sticker selection, grouped sticker grid, memo orientation, and
  advanced tracing settings (cycle-break priority/stickers, twist/flip
  handling)
- **Letter Pairs** — global, searchable, inline-editable word table shared
  across all schemes
- **Scramble Memo** — full BLD tracing engine (cube simulation, orientation,
  cycle tracing with configurable cycle-breaks, twist/flip detection,
  parity check) — verified against 4 gold-standard scrambles (see
  `## Gold-standard scramble tests` below)
- **Practice** — Blind Timer with hold-to-start, Success/+2/DNF, Ao5/Ao12,
  solve history, and a shortcut from any solve to Scramble Memo
- **Settings** — dark mode, Export/Import JSON backup

## Migrated for Flet 0.86 / GitHub Pages web publishing

This project was originally built and pinned against `flet==0.24.1`
(desktop-only). It has been migrated to `flet==0.86.3` so it can be
published as a static site via `flet publish` (Pyodide-based, no server
needed) and deployed to GitHub Pages. **The migration touched only the
`ui/` layer's Flet API calls — `core/` (including the entire tracer) and
`data/` were not touched at all**, so the verified BLD engine behavior is
unchanged. Specifically:

- `ft.icons.X` / `ft.colors.X` → `ft.Icons.X` / `ft.Colors.X` (Flet renamed
  these to PascalCase after 0.24)
- `page.dialog = d; d.open = True; page.update()` → `page.open(d)` /
  `page.close(d)` (in Settings' import-confirmation dialog and Practice's
  reset-session dialog)
- `ft.app(target=main)` → `ft.run(main)`

**This migration has not been run end-to-end** (same sandbox limitation as
the original build — no network access to install Flet here). Everything
was verified with `python -m py_compile` (no syntax errors) and against
Flet's documented breaking changes, but runtime verification needs to
happen on your machine.

The Practice timer's keyboard handling (`ui/pages/practice_page.py`) was
**redesigned, not just patched**: the original background-thread/key-repeat
workaround (built around Flet 0.24 only exposing key-*down* events) crashes
outright under `flet run --web` / `flet publish`, because that runtime is
Pyodide (Python compiled to WebAssembly) and cannot create real OS threads
(`threading.Thread(...).start()` raises `can't start new thread`). Current
Flet has a proper `ft.KeyboardListener` control with real `on_key_down` /
`on_key_up` events, so the timer now uses those directly instead of
inferring release from a key-repeat stream, and all timed/delayed behavior
(arm delay, live elapsed-seconds display, copy-notice fade) runs as
`asyncio` tasks via `page.run_task(...)` instead of background threads —
`asyncio` works fine in Pyodide, real threads don't. **The one thing I
could not verify:** the exact string Flet's `KeyDownEvent.key` uses for the
spacebar. The code checks for both `"Space"` and `" "` to cover the likely
possibilities, but if holding Space does nothing at all, that's almost
certainly the culprit — tell me what (if anything) prints/happens and I can
narrow it down immediately.

## Running it

**As a desktop app** (unchanged):
```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

**As a local web app** (test before publishing):
```bash
flet run --web main.py
```

**Publish as a static site** (what the GitHub Actions workflow below does
automatically on every push to `main`):
```bash
flet publish main.py --base-url /your-repo-name/
```
This writes a static site to `dist/`. `--base-url` must match your repo
name for a GitHub Pages *project* site
(`https://<username>.github.io/<repo-name>/`) — the included workflow
derives this automatically.

## Where your data lives

Schemes and words are saved to your OS's standard per-user data
directory (via `platformdirs`), **not** inside this repository:

- Linux: `~/.local/share/BLDLetterMemo/data.json`
- macOS: `~/Library/Application Support/BLDLetterMemo/data.json`
- Windows: `%APPDATA%\BLDLetterMemo\data.json`

This means pulling app updates from GitHub (or reinstalling) never
touches your saved schemes or the word dictionary. The Settings page
shows the exact path and has an "Export backup" button.

If the data file is ever unreadable (corrupted), it's copied aside as
`data.corrupt-backup.json` next to it rather than silently discarded.

## Architecture

```
core/       Pure logic, no I/O, no Flet import. Sticker/piece definitions
            and the valid-letter-pair rules live here so BLD rules can be
            refined later without touching the GUI. Also the stub for the
            future scramble tracer.
data/       Storage layer. models.py defines the data shapes; repository.py
            is an abstract interface; json_repository.py is the current
            JSON-backed implementation. Swapping to SQLite later means
            writing a new repository implementation, not touching ui/.
ui/         Flet widgets/pages. state.py is the single place pages read
            and mutate data through (every mutation autosaves).
```

### A note on the global word dictionary

Per your call: a pair like `AB` has exactly **one** word regardless of
whether it comes from a corner scheme, an edge scheme, or several
different schemes at once (`core/pairs.get_active_pairs` reports *where*
a pair is active, for display, but there's only ever one word for it).

### Known trade-offs worth knowing about

- The Letter Schemes grid does **not** rebuild itself on every keystroke
  (that would steal keyboard focus). Duplicate-letter warnings refresh
  when you switch tabs/schemes, not instantly as you type.
- The Letter Pairs table renders all matching rows at once. Flet's
  `ListView` doesn't virtualize in the classic API, so if you get into
  the high hundreds/low thousands of pairs and it feels sluggish, that's
  the place to optimize next (e.g. pagination or a virtualized list).
- `flet==0.86.3` is pinned deliberately — Flet is pre-1.0 and doesn't
  guarantee backward compatibility between releases. Bumping this pin later
  should be treated as a real migration (check Flet's changelog for
  breaking changes), not a routine dependency update.

## Deploying to GitHub Pages

`.github/workflows/deploy.yml` runs `flet publish` and deploys the result
to GitHub Pages automatically on every push to `main`. One-time setup in
the repo's settings:

1. Go to **Settings → Pages**.
2. Under **Build and deployment → Source**, choose **GitHub Actions** (not
   "Deploy from a branch").
3. Push to `main` (or run the workflow manually from the **Actions** tab).
   The site will be live at `https://<your-username>.github.io/<repo-name>/`.

## Gold-standard scramble tests

Four scrambles with hand-verified expected corner/edge memo, orientation
flags, and cycle-break behavior are the ground truth for the tracer, now
encoded as automated tests in `tests/test_gold_scrambles.py`. Run them with:

```bash
pip install -r requirements-dev.txt
pytest
```

All four currently pass (verified without pytest itself, by running the
identical assertions directly, since this sandbox has no network access to
install pytest — worth re-running properly with `pytest` on your machine).
One naming caveat is documented in the test file: gold test 1's flipped
edges are engine-labeled `FR`/`DR` rather than the hand-notes' `RF`/`RD` —
same physical edges, just a piece-naming convention difference, not a
tracing bug (see "Migrated for Flet 0.86" above).

**Do not change `core/tracer.py` without these tests passing.** If a future
change breaks one, stop and re-verify the expected memo by hand before
"fixing" the test.

## Development

The BLD-validity rules are unit-testable without any GUI dependency:

```python
from data.models import LetterScheme
from core.pairs import generate_letter_pairs, find_duplicate_letters
```

See the module docstrings in `core/pairs.py` and `core/cube_definitions.py`
for the exact rules currently implemented.

## 2.2 changes
- Buffer selection now chooses the exact buffer sticker (for example `LUB`, not just the UBL physical corner). The whole physical buffer piece remains excluded from valid letter pairs.
- Letter Pairs can be limited to one saved letter scheme.
- Duplicate mnemonic words are flagged without blocking entry.
- The saved scheme format now has forward-compatible fields for memo orientation, orientation-memo mode, preferred cycle-break stickers, and cycle-break priority. These are groundwork for the BLD tracing engine; the full editor/tracer is not enabled yet.
- Existing v1 JSON data remains loadable. A legacy piece-only buffer migrates to that piece's canonical sticker until the user explicitly chooses the exact buffer sticker.

## 2.3 experimental engine
- First working Scramble -> Memo engine: sticker-level cube simulation, standard/wide move parsing, memo-orientation normalization, buffer tracing, deterministic cycle breaks, and visual twist/flip detection.
- Scramble Memo page now accepts a scramble and shows corner/edge memo plus a diagnostic target trace.
- This is intentionally marked experimental: OP-style corner tracing matches the agreed cycle-break example; M2 edge tracing still needs method-specific refinement against the gold-standard examples before it should be trusted for real memo.


## Engine preview v2
- Cycle breaks close when tracing returns to the starting physical piece, even through a different sticker.
- The closing sticker is not added as another memo target.
- Corner and edge ordinary target-count parity is validated; orientation-only twist/flip annotations are excluded.


## 2.4 engine correction

Cycle-break closure is now piece-based **and the closing shot is retained as a memo target**.
This is required for broken cycles such as the verified examples ending in `... G`, `... P`, or `... A`.
The corner/edge target-count parity invariant remains enabled as a development safety check.

## 2.5 additions

- Scheme-level memo orientation (top/front colors), automatically used by Scramble Memo.
- Advanced per-scheme BLD settings for visual vs trace/shoot twist/flip handling.
- Per-piece preferred cycle-break sticker and reorderable cycle-break priority.
- Memo/Execution order fields with standard placeholders CE / EC; execution order controls Scramble Memo section order.
- Scramble Memo Show words / Show letters toggle; pairs without a saved word stay as letters.
- New schemes open on Edges first for faster letter entry.

## 2.6 timer preview

Practice now includes a BLD timer with persistent session solves, two-decimal
storage, Success/DNF status, Ao5/Ao12, best single, saved scrambles, and a
shortcut from a solve to Scramble Memo.

The current Flet 0.24 desktop environment does not expose key-up through the
existing global keyboard handler, so the timer infers Space release from the
OS key-repeat stream. Hold Space until READY appears, then release. Any key
stops the running timer.

Scramble generation is currently a long competition-style random-move
scramble with optional BLD orientation wide turns. The generator is isolated
so it can be replaced by a true uniform random-state solver without changing
saved solve data or the timer UI.

## 2.6.1 timer fixes

- Practice now opens to an activity menu; Blind Timer is one selectable activity.
- Blind Timer hold-to-arm behavior was reworked for Flet 0.24.1/macOS. The timer turns green when armed and starts when Space is released (inferred from the end of key-repeat events).
- Added a hidden keyboard focus sink to prevent repeated macOS alert beeps while Space is held.
- Added Success / +2 / DNF result states. +2 is included in averages and best-single calculations.
- Individual solve deletion remains available.
- Added Previous / Next scramble navigation. Going back to a scramble restores its latest saved result when available.
- The fastest successful solve in the session is highlighted in green.
- Times continue to be persisted as centiseconds (two decimal places).

## 2.6.2 fixes
- Blind Timer now autofocuses the keyboard capture control and refocuses after the timer view mounts, so the first Space hold should arm the timer without a preliminary tap.
- While the timer is running, any keyboard key stops it.
- "Take to Scramble Memo" now uses the same central navigation path as the sidebar and switches the visible page as well as the selected tab.
- Click a saved scramble to copy the scramble.
- Click a saved time to copy `time - scramble`.
- Advanced Letter Scheme tracing settings stay expanded when a setting change rebuilds the page.

## 2.6.3 fixes
- Blind Timer Space handling now uses the focused input sink itself for the initial Space press and repeats. This is intended to make the first held Space arm immediately on macOS/Flet 0.24.1 while still avoiding the alert beep. Any keyboard key stops a running timer.
- Session-history scrambles are dedicated click targets for copying only the scramble; clicking the time copies `time - scramble`.
- Copy confirmations use a separate notice that remains for about three seconds and then fades away, without overwriting timer status text.
- Letter Scheme keeps one persistent scrollable body mounted, so edits inside Advanced settings no longer rebuild the entire scroll container and jump back to the top.
- Added a persistent Dark mode switch under Settings > General. Dark mode uses a muted teal accent while Flet supplies the dark surfaces and light text automatically.

## 2.6.4 timer + twist cleanup

- Blind Timer no longer shows instructional hold-Space text. The timer itself turning green is the ready cue.
- A stopped result remains visible while browsing to the next scramble; it resets to green `0.00` only when the next solve is armed.
- The timer area is taller and less cramped.
- Corner twist `+` / `-` is now defined geometrically instead of being calibrated from a single example: the sign is the direction the corner must be twisted to solve it when viewed directly from outside the cube toward its centre (`+` clockwise, `-` counter-clockwise).
- Scramble generation is intentionally unchanged from 2.6.3.

## Flet 0.86 migration + GitHub Pages publishing

- Migrated from `flet==0.24.1` (desktop-only) to `flet==0.86.3` so the app
  can be published as a static site via `flet publish` and deployed to
  GitHub Pages. Only `ui/` API calls changed (icon/color casing, dialog
  API, app entry point) — `core/` and `data/` are untouched.
- Added `.github/workflows/deploy.yml`: publishes and deploys to GitHub
  Pages automatically on every push to `main`.
- Added `tests/test_gold_scrambles.py`: the four gold-standard scrambles
  are now automated tests (target counts, twist/flip detection, parity,
  and — for test 2 — the exact cycle-break stickers), run with `pytest`.
- Not yet verified at runtime (this sandbox can't install Flet) — see the
  "Migrated for Flet 0.86" section above for what to test first, especially
  the Practice timer's keyboard handling.

## Fix: threading crash under Pyodide ("can't start new thread")

The first real-world test of the web build hit `RuntimeError: can't start
new thread` — Pyodide (the WebAssembly Python runtime `flet run`/`flet
publish` use) cannot create OS threads at all. Root-caused to three
`threading.Thread(...)` calls in the Practice timer. Fixed by redesigning
the timer's keyboard handling around `ft.KeyboardListener`'s real
`on_key_down`/`on_key_up` events (not available when this app was first
built against Flet 0.24) and `page.run_task`/`asyncio` for all delayed/timed
behavior. Also fixed, found only by testing: `ft.Dropdown`'s `on_change` →
`on_select`, and `ft.padding`/`ft.border`/`ft.alignment` module functions →
`ft.Padding`/`ft.Border`/`ft.Alignment` classmethods.
