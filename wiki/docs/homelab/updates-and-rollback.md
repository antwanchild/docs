# :material-update: Updates and Rollback

Run these commands from the homelab repository root unless a step says to enter a stack directory. The root `update-all.sh` discovers numbered stack directories with a `docker-compose.yml` file; the Compose files remain the source of truth for deployed image references.

## :material-clipboard-check: Before an Update

1. Review the intended Compose or image change and check the repository for local edits with `git status --short`.
2. Record the current image tag or digest for any service you may need to roll back. For Wiki and Blog, the `sha-<short-commit>` image tag identifies an exact published build.
3. Review the selected stack and planned updater commands:

```bash
./update-all.sh --list
./update-all.sh --stack monitoring --dry-run
```

`--dry-run` shows planned commands. It does not validate the live Compose configuration or service names. The updater runs those checks during a real update.

## :material-play-circle: Update a Stack

```bash
./update-all.sh --stack monitoring
```

Replace `monitoring` with a numbered directory name or its unnumbered name. To update all stacks, run `./update-all.sh`; add `--wiki`, `--blog`, or `--all` when you also want the packaged site containers refreshed. Use `--build` for locally built images. The `--sync-env` option replaces each selected stack's `.env` from `shared/base.env`, after saving a local backup, so review stack-specific values before using it.

The updater leaves orphaned containers alone by default. Use `--remove-orphans` only after reviewing what the changed Compose configuration no longer defines.

## :material-check-circle: Verify the Result

From the updated stack directory, check container state and logs:

```bash
cd 3-monitoring
docker compose ps
docker compose logs --tail=100
```

Then check the affected application's normal route and a representative function. For Wiki or Blog images, run **Actions → Verify Published Sites** in the docs repository after the new image is deployed; the workflow checks that the live site reports the expected source revision. A successful pull or container start alone is not an application check.

## :material-backup-restore: Roll Back an Image

1. Find the last known good image tag or digest and the Compose service that uses it. Check that the image is still available before changing the deployment.
2. Change that service's image reference in the homelab Compose fragment to the known good tag or digest. For Wiki and Blog, `6-utilities/app.mkdocs.yml` currently uses `:latest`; a release tag or `sha-<short-commit>` tag can select an earlier published image.
3. In the affected stack directory, review the resolved configuration with `docker compose config`, then pull and recreate only the affected service:

```bash
cd 6-utilities
docker compose config
docker compose pull wiki
docker compose up -d wiki
docker compose ps wiki
```

Replace `wiki` and its stack directory for another service. Verify the application and logs before returning the image reference to its normal update channel. Image rollback does not restore database or file changes; use [Backup and Restore](backup-and-restore.md) when data recovery is required.

## :material-link-variant: Related Pages

- [Docker Stacks](stacks.md) lists the current stack directories.
- [Quick Commands](../reference/quick-commands.md) collects common one-line commands.
- [Troubleshooting](../reference/troubleshooting.md) helps diagnose a failed update.
