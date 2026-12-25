# Maintaining the profile

The profile belongs in the public Ranjanx23/Ranjanx23 repository on main. The scheduled job runs at 02:17 UTC (07:47 IST). Use **Actions → Refresh profile → Run workflow** on main for an immediate refresh. The workflow needs permission to push generated changes to main. If branch protection blocks it, the job will fail without overwriting the branch.

Use Python 3.12 locally.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s scripts
python scripts/fetch_data.py
git diff -- README.md assets
```

The default Actions token is supplied only to the fetch and publish steps. The fetcher reads public data from GitHub REST search and repository endpoints. With GH_TOKEN it uses GraphQL for pins and daily counts. Without credentials it uses GitHub’s public contribution page and curated repositories. Missing dates, incomplete searches, rate limits after retries, and API errors stop the build before publication. A failed job leaves the published README intact.

Edit CHOICE in scripts/fetch_data.py to change the fallback order. Update the intro, commit references, stack, curated project details and links in scripts/generate_assets.py. README.md and the SVGs are generated. The calendar moves daily, so a date change alone can produce a diff. The footer is a decorative animation, independent of the workflow status.

The 50 × 50 luminance grid in scripts/portrait.txt comes from the supplied GitHub screenshot. The renderer uses it when a fetched avatar looks like a symmetric or low-detail identicon. A failed avatar request aborts the refresh. The initial calendar and source-byte chart come from the 25 December 2026 profile export. A successful refresh replaces them with newly fetched values. Repository descriptions missing on GitHub use short curated summaries for CP_HUD and Bank-Acc-System-java.

The activity timeline uses GitHub's update dates. The command headings are visual labels. The fetcher uses API calls for pinned repositories. Search counts reflect the public GitHub index and can differ from calendar totals.

The arcade renderer splits the panels into real Markdown links after each refresh. Edit scripts/arcade.py for the destinations and skyline. Keep the base panel layout and tile extraction in sync. Run the tests before changing panel coordinates.
