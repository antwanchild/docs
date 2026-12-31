#!/usr/bin/env bash
# Only the other site's changelog changes may be carried through a concurrent archive.
set -euo pipefail
mode=$1
site=$2
source=$3
case "$site" in
  wiki) other=blog ;;
  blog) other=wiki ;;
  *) echo "Unknown site: $site" >&2; exit 1 ;;
esac

refresh_base() {
  git fetch --no-tags origin main || return 1
  base=$(git rev-parse FETCH_HEAD)
  git merge-base --is-ancestor "$source" "$base" &&
    git diff --quiet "$source" "$base" -- . \
      ":(exclude)$other/CHANGELOG.md" ":(exclude)$other/changelog.d/**"
}

if [[ "$mode" == check ]]; then
  refresh_base
  exit
fi
[[ "$mode" == archive ]]
for attempt in 1 2 3; do
  if ! refresh_base; then
    echo "Main advanced with changes outside the other site's changelog; retry from main." >&2
    exit 1
  fi
  git checkout --detach "$base"
  cp release-plan/changelog.md "$site/CHANGELOG.md"
  while IFS= read -r name; do
    [[ "$name" =~ ^[A-Za-z0-9][A-Za-z0-9._-]*\.md$ && "$name" != README.md ]]
    git rm -- "$site/changelog.d/$name"
  done < release-plan/consumed-fragments.txt
  git add -- "$site/CHANGELOG.md"
  if git diff --cached --quiet; then
    exit 0
  fi
  git commit -m "docs: archive ${RELEASE_TAG:?} changelog"
  if git push origin HEAD:refs/heads/main; then
    exit 0
  fi
  echo "Archive push failed (attempt $attempt); checking for concurrent archive." >&2
done
echo "Unable to archive release notes; no release tag published." >&2
exit 1
