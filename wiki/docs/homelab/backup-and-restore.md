# :material-backup-restore: Backup and Restore

This page tracks what must be protected and how to prepare for a restore. The Compose repository defines where applications store data, but it does not currently configure a homelab-wide backup job.

!!! warning "Backup setup pending"
    No automated backup system or offsite destination is in place yet. The checklist below is a plan, not a claim that recoverable copies exist. Do not rely on it until a backup has been created and restored successfully in a test environment.

## :material-database-check: Data to Protect

| Stack | Data to account for | Where to check |
| --- | --- | --- |
| `2-security` | Authentik PostgreSQL data, application data, and local templates | `app.authentik.yml` and the stack `.env` |
| `5-media-server` | Plex configuration and the separately mounted media library | `app.plex.yml` and the stack `.env` |
| `6-utilities` | Persistent data for personal services; Wiki and Blog source is in Git | Each included service fragment and its `.env` |
| `8-photos` | Immich uploads and PostgreSQL data | `app.immich.yml`, `UPLOAD_LOCATION`, and `DB_DATA_LOCATION` |
| All stacks | Compose files, local `.env` files, credentials, and recovery instructions | The homelab repository and secure secret storage |

This is a starting inventory, not a complete list of mounts. Check `docker compose config` in each stack and review the resulting volume and bind-mount paths before defining a backup job. Keep secrets and backup archives out of this public wiki and out of Git.

## :material-clipboard-check: Backup Setup Checklist

1. Inventory persistent mounts and databases for every numbered stack. Separate irreplaceable data from caches and files that can be rebuilt.
2. Choose a backup tool and a destination outside the server. Record the schedule, retention period, encryption method, and who receives failure alerts in private operational notes.
3. Use application-aware exports where needed, especially for databases. Capture related uploads, configuration, and secrets so they can be restored together.
4. Confirm a backup job succeeds and that the resulting files are readable. A successful exit code alone does not prove a restore will work.
5. Restore a recent copy into an isolated test location, verify the application, and record the date and outcome. Repeat this after major storage or application changes.

## :material-lifebuoy: Restore Checklist

1. Identify the affected service, its Compose stack, and the last known good backup. Preserve logs and the current data before making changes.
2. Review the service's current Compose fragment, image version, `.env`, mounts, and database dependencies. Confirm that the backup covers all required parts.
3. Restore into an isolated location first. Check file ownership, database access, application startup, and a representative item of user data.
4. Plan the live cutover and stop writes to the affected service before replacing live data. Keep the original data available until the restored service has been verified.
5. After recovery, check health, application access, logs, and dependent services. Record what failed and update the backup procedure.

For routine image changes that do not require data restoration, use [Updates and Rollback](updates-and-rollback.md). The [Troubleshooting Guide](../reference/troubleshooting.md) covers service-level diagnosis.
