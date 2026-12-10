# GitHub profile package — setup

1. Extract this ZIP.
2. Copy the **contents** of the extracted `MohanVamsi237` folder into the root of `https://github.com/MohanVamsi237/MohanVamsi237` (the profile repository). Keep the `.github`, `assets`, `docs`, and `scripts` folders.
3. Commit and push to the `master` branch. The profile README must be named exactly `README.md` at the repository root.
4. In **Settings → Pages**, set the source to **GitHub Actions**. The `Deploy Contribution City` workflow will publish the interactive map to `https://mohanvamsi237.github.io/MohanVamsi237/`.
5. In **Actions**, run **Refresh LeetCode Heatmap** once manually. It also runs daily. If the workflow cannot push, check **Settings → Actions → General → Workflow permissions → Read and write permissions**.

## What's included

- `README.md`: profile layout, activity cards, tech arsenal, projects, map preview, LeetCode heatmap, exactly four achievements, and social links.
- `assets/profile-banner.gif`: existing animated banner.
- `assets/blue-fire.svg`: animated blue-violet fire accent.
- `assets/contribution-city-preview.svg`: README preview image.
- `assets/leetcode-heatmap.svg`: static calendar refreshed by the workflow.
- `docs/`: interactive Three.js contribution city and dynamically loaded LeetCode calendar for GitHub Pages.
- `.github/workflows/`: Pages deployment and heatmap refresh automation.

## Notes

GitHub README files do not execute arbitrary JavaScript, so the interactive 3D city runs on GitHub Pages and the README links to it. The live city and heatmap depend on public third-party data endpoints; if an endpoint is unavailable, the page shows a fallback message. The initial SVG heatmap is a visual placeholder until the first successful workflow run. Replace project links or descriptions only when you have the exact repository URLs and final details.
