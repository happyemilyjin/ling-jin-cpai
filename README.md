# Ling Jin · Creative Practice with AI

Semester portfolio for DDA500 Creative Practice with AI, built from the [portfolio-cpai template](https://github.com/languel/portfolio-cpai).

| Folder | Work |
| --- | --- |
| [01-essay/](assignments/01-essay/) | **Text** · *The Singularity as a Slope* |
| [02-code/](assignments/02-code/) | **Code** · *WindowMoew* |
| [03-image/](assignments/03-image/) | **Image** · *The Instrument* |
| [04-video/](assignments/04-video/) | **Video** · *One Bowl, Two Kittens* |
| [05-world/](assignments/05-world/) | **World** · *Nine O’Clock Lie* |

## Build and preview

```sh
python3 portfolio/build.py
python3 scripts/check_portfolio.py
python3 -m http.server 8000 --bind 127.0.0.1
```

Then open http://localhost:8000/portfolio/. To publish on GitHub Pages, push to `main` in a repository whose **Settings → Pages → Source** is **GitHub Actions**; `.github/workflows/pages.yml` checks and deploys it.
