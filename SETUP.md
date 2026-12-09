# JESAN-HR — Living ASCII profile V5 — Monochrome

## Install
1. Back up your existing profile repository README. Clone or create the public `JESAN-HR/JESAN-HR` repository.
2. Copy the contents of this package into the repository root (including hidden `.github` and `.nojekyll`), preserving unrelated files. Commit and push.
3. In Settings → Pages, select Deploy from a branch, your default branch (usually `main`), and `/(root)`. Save. After deployment, use the site URL shown in Settings; by default it should be https://jesan-hr.github.io/JESAN-HR/. Change the two README links if your actual URL differs.
4. On the profile README the animated card links to the interactive page. GitHub README cannot run this JavaScript directly.
5. In Actions select Refresh ASCII profile → Run workflow. The existing schedule is 03:23 UTC daily. Branch protection and action permissions may prevent commits; inspect logs if necessary.

## Preview offline
Open `index.html` in Chrome or Edge. It includes the derived ASCII portrait grid, not the original full-resolution photo. The side-by-side layout stacks vertically on smaller screens. Mouse move = repel, click = shockwave, Controls = wind, strength, radius and interaction mode; Focus mode = portrait only. Saved metrics are shown offline. Hosted page reads `profile.json`; the Actions workflow refreshes that file and the animated card. Note that commits made with the default Actions token may not trigger a Pages rebuild automatically; if hosted metrics are stale, redeploy Pages or manually push a change. The local renderer uses the bundled portrait GIF as source and does not require the original photo. Stats are a saved snapshot until the workflow succeeds. Starred repos are repositories the user has starred, not stars earned.

To regenerate the profile card: `python -m pip install -r requirements.txt`, then `python scripts/render.py`. To refresh metrics online use `python scripts/render.py --refresh`. The deployment has not been performed on your account.
