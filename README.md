# docs

Source for my personal wiki and blog, both built with [Zensical](https://zensical.org/) and served via Docker + nginx.

| Site | URL |
|------|-----|
| Wiki | [wiki.anthonychild.com](https://wiki.anthonychild.com) |
| Blog | [blog.anthonychild.com](https://blog.anthonychild.com) |

## Structure

```
docs/
├── wiki/           # Wiki site (Markdown source + config)
├── blog/           # Blog site (Markdown source + config)
├── Dockerfile.wiki
├── Dockerfile.blog
└── .github/
    └── workflows/  # CI/CD pipelines
```

## How it works

Each site is built independently:

1. **Lint & spellcheck** — markdownlint and pyspelling run against the content directory
2. **Docker build** — Zensical builds the static site, nginx serves it; the image is pushed to GHCR
3. **Release** — eligible changelog entries produce a site-specific Git tag and GitHub release notes. The two sites follow the release rules below.
4. **Link check** — lychee scans all outbound links
5. **Notify** — a Discord notification is sent on completion

Pushing to `main` triggers the workflow for whichever site was changed (`wiki/**` or `blog/**`). Changes to shared dependencies, helpers, or the reusable build workflow trigger both pipelines. The two pipelines are independent.

## Publish a blog post

1. Save the Markdown file under `blog/docs/posts/` and add any images it references.
2. From the repository root, run `zensical serve -f blog/zensical.toml`. Check the post and its images at <http://localhost:8000>.
3. In VS Code Source Control, stage the post and its images, then commit and push. If you worked on a branch, merge it into `main` to start the Blog build.
4. Wait for the Blog success notification in Discord. Once the server is running the new image, open the post on [the public blog](https://blog.anthonychild.com) and check its images. See [Deploying published images](#deploying-published-images) for the manual container update and revision check.

## Changelogs and releases

The [wiki changelog](wiki/CHANGELOG.md) and [blog changelog](blog/CHANGELOG.md)
contain curated, reader-facing descriptions of notable changes. Add a unique
Markdown fragment to `wiki/changelog.d/` and/or `blog/changelog.d/` in the PR,
rather than editing published history or reserving a version. Shared changes
that affect both sites need a fragment in each directory. Minor typo corrections,
routine dependency updates and internal-only changes may omit fragments.

Use descriptive filenames (letters, digits, dots, underscores and hyphens),
such as `fix-navigation.md`. Each nonempty category must contain single-line
bullets. Categories are Added, Changed, Deprecated, Removed, Fixed, Security
and Docs. For example:

```markdown
### Fixed

- Restore the site navigation on mobile.
```

Run `python .github/scripts/changelog_fragments.py` to validate both directories.
The existing Unreleased notes are included with fragments, retaining history.

Wiki releases remain automatic: after successful build checks, CI archives
pending notes and deletes consumed fragments, chooses the next available monthly
version (including .1, .2, etc.), and publishes the matching tag and release notes.

The blog retains one release per month. The first eligible successful build of
the month automatically prepares and archives pending fragments and existing
Unreleased notes. After the month's tag exists, subsequent notes remain pending
for the next monthly release. Manual force_release requires nonempty notes and
cannot bypass an existing tag. Posts still publish with ordinary builds.

CI commits only the site's changelog archive and consumed fragment deletions
to main using GITHUB_TOKEN, as before; no new bot permissions are needed.
Concurrent archives from the other site are preserved; other source changes
are never overwritten. The version tag still points at the image's tested
source revision. Use Actions → Release Wiki or Blog to retry from main.

The changelogs summarize monthly releases from Git history and GitHub release
records. Earlier daily and test releases remain in GitHub Releases.

## Where versions appear

| Where | Routine build | Build that publishes a release |
| --- | --- | --- |
| Discord build alert | Latest Wiki release, such as `wiki-2026.12`, or a prefixed Blog date, such as `blog-2027.01.01` | New release tag, such as `wiki-2027.01` or `blog-2027.01` |
| Dockwatch image version (OCI label) | Latest Wiki release, such as `wiki-2026.12`, or a prefixed Blog date, such as `blog-2027.01.01` | New release tag, such as `wiki-2027.01` or `blog-2027.01` |
| GitHub Releases | No new release entry | Wiki starts at `wiki-YYYY.MM` and adds `.1`, `.2`, and so on for subsequent releases that month. Blog uses `blog-YYYY.MM` once per month. |

The Dockwatch row describes the version stored in the image's
`org.opencontainers.image.version` label. The running container gets the new
label when it is recreated with the new image.
Before the first Wiki release, routine builds show `wiki-unreleased`. Wiki
version labels can be shared by several builds; Blog date labels and date-based
image tags can also be reused. The `sha-<short-commit>` image tag identifies
the source commit when you need to look up a specific build.

## Deploying published images

Build workflows publish images to GHCR. After a successful build, update the
containers on the server from the directory containing the Compose file:

```bash
docker compose pull
docker compose up -d
```

Then open **Actions → Verify Published Sites → Run workflow** in GitHub.
Choose `both`, `wiki`, or `blog`. Leave `expected_sha` blank to verify the selected
branch or tag revision, or enter the full commit SHA of the image you deployed.
The workflow waits for the live sites to report that revision. Verification runs
separately, so manual deployment does not delay or fail image publication.
An Anubis redirect is reported as blocked verification in the run summary.

## Running locally

**Prerequisites:** Python 3, pip, Docker (optional)

```bash
# Install dependencies (Python 3.12 recommended)
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.wiki.txt -r requirements.blog.txt

# Serve one site at a time, from the repository root
zensical serve -f wiki/zensical.toml
zensical serve -f blog/zensical.toml

# Build either site
zensical build --strict -f wiki/zensical.toml
zensical build --strict -f blog/zensical.toml
```

Both sites default to `http://localhost:8000`. Builds write to `wiki/site/` and `blog/site/`. Both sites use native `zensical.toml` configuration and the modern theme.

## Tests

With the virtual environment activated, install the test dependencies and browser once:

```bash
pip install -r requirements.test.txt
python -m playwright install chromium
```

Run the complete suite from the repository root:

```bash
python -m pytest
```

For just the Python macro tests, use `python -m pytest -m "not browser"`.
Lint the test code with `python -m pylint --persistent=n --source-roots=. --ignore-patterns='^\._' tests`.
Browser tests build temporary copies of both sites without loading local
`.env` files, then check search, themes, mobile navigation, wiki rendering,
recipe metadata, and existing blog URLs. Mermaid and MathJax checks require
access to the sites' existing CDN resources. Failure screenshots are saved
in `test-results/` and uploaded by PR CI. To use an installed Chrome instead
of Playwright's Chromium, set `BROWSER_EXECUTABLE` to its executable path.

The Plex token generator tests simulate PIN creation, authorization, polling,
profile lookup, and errors. They also check input validation, timeout/retry,
clipboard copying, and resetting the form. All Plex requests are intercepted;
no real Plex account or credentials are used. Run just these tests with
`python -m pytest tests/test_plex_token.py`.

The generator's markup is in `wiki/docs/plex-token.html`, with styles in
`wiki/docs/css/plex-token.css` and behavior in
`wiki/docs/javascripts/plex-token.js`. nginx revalidates these custom assets
so updates reach visitors without waiting for the general one-year asset cache.

## CI tooling

GitHub Actions uses uv with cached downloads and Python 3.12 environments to
install the existing requirements files. Local pip instructions and Docker builds
remain supported. Dependabot continues to manage dependency updates.

Code Lint runs Pylint, yamllint, and ShellCheck directly. Actionlint checks workflow
syntax and embedded shell scripts. Workflow Security runs zizmor and uploads
findings to GitHub's Security → Code scanning view. GitHub can mark its separate
code-scanning check as failed when changed lines introduce findings, even when
the scanner job succeeds. New findings should be resolved before merging.
The first scan includes existing workflow findings, including action pinning and
permission scope. These tools run on GitHub Actions without an additional hosted
service subscription. The pinning policy permits release tags for setup-uv,
with an exact uv tool version; other actions retain the SHA-pinning policy.

Run the focused checks locally with:

```bash
python -m pylint --persistent=n --source-roots=. --ignore-patterns='^\._' tests
python -m pylint --persistent=n --disable=duplicate-code mkdocs_env.py wiki/main.py blog/main.py
PYTHONPATH=.github/scripts python -m pylint --persistent=n .github/scripts/*.py
git ls-files -z '*.yml' '*.yaml' | xargs -0 yamllint -c .yamllint.yml
actionlint
zizmor --offline .github
```

Install yamllint from `requirements.test.txt`; actionlint, ShellCheck, and zizmor
are separate command-line tools. On macOS-mounted filesystems, exclude untracked
`._*` metadata files when scanning directories locally.

## Contributing

Open an [issue](https://github.com/antwanchild/docs/issues) to suggest content or report a bug.

To report a security vulnerability, see [SECURITY.md](SECURITY.md).

## License

- **Code** (Dockerfiles, workflows, configs) — [MIT](LICENSE)
- **Wiki content** (`wiki/docs/`) — [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
- **Blog content** (`blog/docs/`) — © Anthony Child, all rights reserved
