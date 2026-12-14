# Update to 2.67.1

Put the ZIP or its extracted folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.67.1" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- assets/fonts/bld-memo-hans.otf ui core data/models.py data/timer_sessions.py data/cloud_merge.py tests README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Release 2.67.1: fix corner-buffer parity scrambles"; } &&
git push origin main
```

After GitHub Pages publishes, open Blind Timer and use + beside Session. No Worker deployment or data migration is needed.

# Update to 2.67.0

Put the ZIP or its extracted folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.67.0" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- ui core data/models.py data/timer_sessions.py data/cloud_merge.py tests README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Release 2.67.0: custom timer sessions and scramble modes"; } &&
git push origin main
```

After GitHub Pages publishes, open Blind Timer and use + beside Session. No Worker deployment or data migration is needed.

# Update to 2.66.0

Put the ZIP or its extracted folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.66.0" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- ui core data/shared_preferences_repository.py tests README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Release 2.66.0: balanced practice, smoother steps and shorter setups"; } &&
git push origin main
```

After GitHub Pages publishes, open a 3-style case and try Next and Previous beside Play. No Worker deployment or data migration is needed.

# Update to 2.65.0

Put the ZIP or its extracted folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.65.0" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- ui/app.py ui/pages/practice_page.py ui/components/timer_case_filters.py core/zh_cn.py tests/test_timer_workspace.py tests/test_case_practice_filters.py tools/check_timer_filter_render.py README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Redesign Blind Timer and simplify case filters"; } &&
git push origin main
```

After GitHub Pages publishes the update, open Blind Timer and try **Filters**. No Worker deployment or data migration is needed.

# Update to 2.64.0

Put the ZIP or its extracted folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.64.0" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- ui scripts/web_metadata.py tests/test_navigation.py tests/test_workspace_routes.py tests/test_web_metadata.py tools/check_browser_navigation.py README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Add shareable tabs and browser history"; } &&
git push origin main
```

Once GitHub Pages finishes deploying, open a case, copy the address and try it in a new tab. No Worker deployment is needed.

## Previous update (2.63.1)

Put the ZIP or the extracted `bld-letter-memo-web-2.63.1` folder on your **Desktop** alongside `letterpairscheme-helper-web`. Run:

```sh
cd ~/Desktop/letterpairscheme-helper-web &&
release="$HOME/Desktop/bld-letter-memo-web-2.63.1" &&
{ [ -d "$release" ] || unzip -q "$release.zip" -d "$HOME/Desktop"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$release/" ./ &&
git add -- ui/app.py ui/components/timer_case_filters.py tools/check_timer_filter_render.py README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
{ git diff --cached --quiet || git commit -m "Fix blank scramble case filters"; } &&
git push origin main
```

After GitHub Pages finishes deploying, reload Blind Timer and open the sliders beside **Learned cases only**. This patch does not change stored data or the Cloudflare Worker.

## Previous update (2.63.0)

Download `bld-letter-memo-web-2.63.0.zip` to **Downloads**. This command works if the ZIP is still there or your browser already extracted the folder:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
release=bld-letter-memo-web-2.63.0 &&
{ [ -d "$HOME/Downloads/$release" ] || unzip -q "$HOME/Downloads/$release.zip" -d "$HOME/Downloads"; } &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' "$HOME/Downloads/$release/" ./ &&
git add -- core data ui tests assets/fonts tools/build_case_metrics.py README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
git commit -m "Add filtered scramble practice and shortest-algorithm case search" &&
git push origin main
```

The existing GitHub Pages workflow publishes the site. No Worker deployment or database migration is needed. After deployment, open the sliders beside **Learned cases only** in the Blind Timer to try the filters.

## Previous update (2.62.0)

This full release includes the previous commutator playback and letter scheme picker patches.
You only need this ZIP. Download it to **Downloads** and open it to extract
`bld-letter-memo-web-2.62.0`. Then run:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
rsync -a --exclude='/.git/' --exclude='/.github/' --exclude='/cloud/' --exclude='.dev.vars*' ~/Downloads/bld-letter-memo-web-2.62.0/ ./ &&
git add -- core data ui tests assets/fonts README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
git commit -m "Add learned-case scrambles and Progressive Memo history deletion" &&
git push origin main
```

No Worker deployment or database migration is needed. After Pages deploys, mark a case **Learned**
in Method Library and open **Blind Timer → Learned cases only** to try it on a physical cube.

## Previous update (2.61.0)

Extract the ZIP, then merge the contents of `bld-letter-memo-web-2.61.0` into your Desktop checkout (`~/Desktop/letterpairscheme-helper-web`). Keep your existing Git, GitHub Actions and local Cloudflare configuration. No Worker deployment, database changes or Actions variable changes are needed.

After merging, run this in Terminal:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
git add -- assets/fonts core data ui tests README.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
git commit -m "Add edge walkthroughs, editable cycle breaks and turn directions" &&
git push origin main
```

After Pages finishes deploying, open **Timer → 3-style analysis** and switch between **Corners** and **Edges**.

## Previous update (2.60.0): 3-style edges

Unzip the release and merge the contents of the extracted folder into your existing
Desktop checkout, `~/Desktop/letterpairscheme-helper-web`. Keep the checkout's
`.git` folder, Pages workflow and local Cloudflare configuration. This update
does not require a new Actions variable, Worker deployment or database migration.

Once the new files are in the Desktop checkout:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
git add -- assets/fonts core data ui tests tools/import_blddb_edges.py third_party/blddb docs/method-library.png README.md THIRD_PARTY_NOTICES.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
git commit -m "Add UF 3-style edge cases and recall trainer" &&
git push origin main
```

After Pages deploys, open **Method Library → Open edge cases** or **Open edge trainer**.
In the Playground, paste `L2 U S' L2 S L2 U' L2` to open UF → UB → UL.

## Previous update (2.59.0): Simplified Chinese

Merge the contents of the extracted release into your existing Desktop repository
(using Finder’s **Merge** for folders). Keep your existing .git directory, Pages
workflow and local Worker configuration. The new **assets/fonts** folder contains
the interface font and its license. From the updated Desktop repository:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
git add -- assets core data ui web_cloud scripts/cloud_build.py tools/subset_hans_font.py tests docs/LOCALIZATION.md README.md THIRD_PARTY_NOTICES.md CHANGELOG.md UI_CHANGES.md PATCHING.md &&
git commit -m "Add Simplified Chinese to the training workspace" &&
git push origin main
```

After Pages deploys, choose **Settings → General → Language / 语言 → 简体中文**.
No Worker deployment or database migration is needed for this release.

## Previous update: 2.52.1 WCA return repair (only if still on the old Worker)

The existing 2.52.0 website works with the corrected Worker. If your sign-in button was already visible, deploying the Worker is enough to repair this issue. Keep your current `cloud/wrangler.toml`, Cloudflare secret, D1 database and GitHub variable.

## Quick repair on your Mac

Save the standalone **bld-wca-signin-fix.mjs** download to Downloads, then paste:

```bash
cd ~/Desktop/letterpairscheme-helper-web/cloud &&
cp ~/Downloads/bld-wca-signin-fix.mjs worker/index.mjs &&
npx wrangler@4 deploy --config wrangler.toml
```

When Wrangler prints **Deployed bld-letter-memo-sync triggers**, go to the trainer in your normal browser. Start from **Settings → Account & sync → Sign in with WCA**. Complete the login in the same tab. Choose **Enable sync** if you want to link this browser’s training data. On an error, share only the short reference shown on the page.

To keep the single-file repair in GitHub for future deploys:

```bash
cd ~/Desktop/letterpairscheme-helper-web &&
git add -- cloud/worker/index.mjs &&
git commit -m "Fix WCA sign-in on Cloudflare Workers" -- cloud/worker/index.mjs &&
git push
```

## If you prefer the full project ZIP

Extract the ZIP and copy the **contents** of `bld-letter-memo-web-2.52.1` into your existing checkout. If you extracted it in Downloads, you can use this command. It preserves your local configuration:

```bash
rsync -av --exclude='.git/' --exclude='cloud/wrangler.toml' --exclude='.dev.vars*' \
  ~/Downloads/bld-letter-memo-web-2.52.1/ ~/Desktop/letterpairscheme-helper-web/
```

The full release includes the tests and documentation. For the live sign-in repair, run the Worker deploy from `cloud/` as above (skip the single-file copy if you copied the full release). Commit and push the website files as usual when ready. This update does not change the Pages workflow, backup format or database schema. For a new installation see [cloud setup](docs/CLOUD_SYNC.md).
