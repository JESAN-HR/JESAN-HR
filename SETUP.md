# JESAN-HR living ASCII profile

## Preview the project

Extract the ZIP first. Open `index.html` in a browser with the `assets` folder beside it. To use a local server, run `python -m http.server 3000` in this folder and open [the local profile](http://localhost:3000/).

Move the pointer or drag to disturb the portrait. Click or tap to send a wave. Space pauses or resumes the animation, R resets it, F switches focus mode, and Escape closes the controls or exits focus mode. Reduced motion starts the portrait paused.

The README uses `assets/terminal.gif` because GitHub does not run JavaScript in a README. The whole image opens the interactive page. Each individual account link is also available under **Official links**.

## Update the profile

1. Edit the details, quotes, and links in `profile.json`. The card uses three rows of three accounts, ordered by research, code, and contact. The bio and selected projects are ordinary Markdown in `README.md`.
2. Install Python 3.12, DejaVu Sans Mono, and FriBidi. On Ubuntu, run `sudo apt-get install fonts-dejavu-core libfribidi0`. On other systems, set the `MONO_FONT` environment variable to your DejaVu Sans Mono font file if needed.
3. Run the commands below from the project folder.

```sh
python -m pip install -r requirements.txt
python scripts/render.py
```

The renderer uses the existing portrait animation and the bundled [Noto Sans Bengali font](assets/fonts/OFL.txt). It regenerates `assets/terminal.gif` and `assets/preview.png`, plus the sections between the profile markers in `index.html` and `README.md`. Keep those markers in place. The saved values also work offline.

Run `python scripts/render.py --refresh` to fetch public repository and starred repository totals from GitHub. The starred total counts repositories Jesan starred. The hosted page also reads these two values from `profile.json`.

## Publish on GitHub

1. Copy the contents of the extracted `JESAN-HR` folder to the root of the existing `JESAN-HR/JESAN-HR` repository. Include `.github/workflows/refresh.yml`, `.nojekyll`, and `assets/fonts`. Keep the existing local Git history and unrelated files.
2. Commit and push the changes. In **Settings → Pages**, select **Deploy from a branch**, **main**, and **/(root)**. The portrait links in the README point to [the project page](https://jesan-hr.github.io/JESAN-HR/).
3. In **Actions → Refresh ASCII profile**, use **Run workflow** to test the daily refresh. It runs at 03:23 UTC and needs permission to commit updates. If the Pages site stays stale after an automated commit, redeploy Pages or push a manual change.
