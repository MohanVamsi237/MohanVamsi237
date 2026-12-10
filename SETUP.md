# GitHub Profile Setup

## Install

1. Extract this ZIP.
2. Copy the **contents** of the extracted repository folder into the root of `MohanVamsi237/MohanVamsi237` (the profile repository). Keep the folders such as `assets`, `docs`, `scripts`, and `.github` in their original locations.
3. Commit and push the files to the `master` branch.
4. In GitHub, open **Settings → Pages** and set **Build and deployment → Source** to **GitHub Actions**.
5. In **Settings → Actions → General → Workflow permissions**, enable **Read and write permissions** so the stats workflow can update `assets/github-stats.svg`.
6. Open **Actions → Refresh GitHub Profile Stats → Run workflow** once. This replaces the initial `—` placeholders with fetched repository count, rolling 365-day contributions, current streak, and all-time maximum streak. The workflow then refreshes daily.
7. Open **Actions → Deploy Contribution City** and confirm the deployment completes. The interactive city is published at `https://mohanvamsi237.github.io/MohanVamsi237/`.

## What is included

- `README.md` — profile README with the raw LeetCard heatmap and a single-row GitHub stats dashboard.
- `assets/github-stats.svg` — generated horizontal stats row; includes animated blue flames for streak metrics.
- `scripts/update_github_stats.py` — fetches the public GitHub repository count and contribution calendar, calculates the rolling 365-day contribution total, current streak, and all-time maximum streak, and writes the SVG only after successful responses.
- `.github/workflows/refresh-github-stats.yml` — daily and manual refresh workflow.
- `docs/` — Three.js contribution city with drag rotation, zoom, pan, and optional auto-rotation.
- `.github/workflows/deploy-pages.yml` — deploys the 3D city to GitHub Pages.
- `assets/leetcode.svg` and `assets/codechef.svg` — local logo assets so those two icons do not depend on third-party logo image URLs.

## External data services

- The LeetCode heatmap is served dynamically by LeetCard using the `ext=heatmap` option. GitHub may cache remote images temporarily.
- The stats workflow uses the public GitHub user API and `github-contributions-api.jogruber.de`.
- The 3D city fetches the same public contribution calendar when the page loads. If the contribution API is unavailable, the page shows an error and a Retry control rather than silently displaying a fake city.
- These public services are external dependencies and can occasionally rate-limit or be unavailable. The stats workflow retries transient fetch failures and keeps the last successful SVG if a refresh fails.
