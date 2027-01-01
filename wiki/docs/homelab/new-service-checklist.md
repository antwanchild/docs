# :material-plus-circle: New Service Checklist

Use this checklist when adding a service to the homelab. Keep the Compose configuration in the homelab repository authoritative; this Wiki records the purpose, access path, and operating notes.

## :material-folder-plus: Choose a Stack and Define the Service

1. Choose the numbered stack whose purpose fits the service. See [Docker Stacks](stacks.md) before creating a new stack.
2. Add a service fragment to that stack and include it from its root `docker-compose.yml` when it should run with the stack. Use a Compose service name that is easy to recognize in `docker compose ps` and logs.
3. Define persistent mounts, environment variables, health checks, and restart behavior. Put deployment-specific secrets in the stack `.env` or another appropriate secret store, not in Git or this Wiki.
4. Identify data that needs a backup and add it to the [Backup and Restore](backup-and-restore.md) inventory before treating the service as production-ready.

## :material-network-check: Plan Access

1. Connect only the Docker networks the service needs. Avoid publishing a host port unless local or LAN access requires one.
2. For browser access, define the intended Traefik route and confirm whether Authentik, CrowdSec, or Anubis protection applies. A service does not need a public route merely because it has a web UI.
3. Decide whether access should use Cloudflare Tunnel, Tailscale, or only the local network. Check the [Networking](networking.md) page for the current access model.
4. Record the expected URL and who should be able to reach it. Keep credentials and private endpoints out of public documentation.

## :material-test-tube: Validate and Deploy

From the homelab repository root, review the planned update and validate the Compose configuration in the selected stack:

```bash
./update-all.sh --stack utilities --dry-run
cd 6-utilities
docker compose config --quiet
docker compose config --services
```

Replace `utilities` and `6-utilities` with the chosen stack. The dry run shows planned commands but does not prove the live service will start. After reviewing the configuration, use `./update-all.sh --stack utilities --service <service>` from the repository root, replacing both names with the actual stack and Compose service. The updater checks the service name during the real run.

1. Check `docker compose ps` and the new service's logs. Exercise a representative task, not just its health endpoint.
2. Test access from the intended local and remote paths. Confirm that an unintended path does not expose the service.
3. Add the service to Homepage, Beszel, Dockwatch, or other monitoring where it is useful. Decide who receives failure notifications.
4. Update [Services](services.md) with its purpose and access pattern. Add troubleshooting notes only when they are based on an observed issue.
5. Record a known good image reference and review [Updates and Rollback](updates-and-rollback.md) before the first upgrade.
