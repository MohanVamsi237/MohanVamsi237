# Install this GitHub profile update

1. Open `https://github.com/MohanVamsi237/MohanVamsi237`.
2. Extract this ZIP and copy **the contents of this folder** into the repository root. Do not upload the outer ZIP folder as a nested directory.
3. Commit and push the files to the `master` branch. The repository's default branch is currently `master`.
4. In GitHub, open **Settings → Actions → General → Workflow permissions** and select **Read and write permissions**. Save if you changed it.
5. Open **Actions → Generate Contribution Snake → Run workflow** and run it once. This creates/updates the `output` branch with the two SVG files referenced by `README.md`.
6. Wait for the workflow to finish, then refresh your profile README.

The snake is an animated SVG, not a playable browser game. GitHub README images cannot host interactive gameplay; the animation shows the snake moving across your contribution graph.

## Files

- `README.md` — profile content, live repository/contribution badges, analytics, and snake display.
- `assets/profile-banner.gif` — animated profile banner.
- `.github/workflows/snake.yml` — daily, manual, and `master`-push workflow that publishes the snake SVGs to `output`.
