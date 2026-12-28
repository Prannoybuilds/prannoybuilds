name: Update profile panels
on:
  schedule:
    - cron: "30 0 * * *"   # 06:00 IST every day
  workflow_dispatch:
  push:
    branches: [main]
    paths: ["scripts/**", ".github/workflows/profile.yml"]
permissions:
  contents: write
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with:
          python-version: "3.12"
      - run: python scripts/build.py
        env:
          GITHUB_TOKEN: ${{ github.token }}
          EXTRA_REPO: ${{ secrets.EXTRA_REPO }}
          EXTRA_TOKEN: ${{ secrets.EXTRA_TOKEN }}
      - name: Commit changed panels
        run: |
          git config user.name "${{ github.actor }}"
          git config user.email "${{ github.actor_id }}+${{ github.actor }}@users.noreply.github.com"
          git add assets
          git diff --cached --quiet || (git commit -m "Refresh profile panels" && git push)
