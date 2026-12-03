# Local WordPress stack (retained)

**Status: Retained.** This is the original local development stack for the V1 automation toolkit in `scripts/` ([scripts/README.md](../scripts/README.md)). The live site does not use it: the current native stack (`db`, `web`, a non-root read-only nginx `gateway` and a `cli` tools profile) is [`wordpress-native/compose.yaml`](../wordpress-native/compose.yaml), set up as described in [docs/DEVELOPMENT.md](../docs/DEVELOPMENT.md).

| Service | Purpose | Local address |
|---|---|---|
| `wordpress` | WordPress with the original plugin set | <http://localhost:8889> |
| `db` | MySQL 8.0 | host port 3307 |
| `phpmyadmin` | Database admin UI | <http://localhost:8082> |
| `cloudflared` | **Optional** public tunnel (profile named `demo-tunnel`) | — |

```bash
cd docker
cp .env.docker.sample .env             # Compose reads .env from this folder; set local-only passwords
docker compose up -d                   # no public tunnel
bash setup.sh                          # installs WP-CLI and the plugins, activates the API bridge
```

**Do not start the tunnel** (`docker compose --profile demo-tunnel up -d cloudflared`) unless the WordPress admin is protected by an access policy such as Cloudflare Access. Otherwise a local admin is exposed to the internet.

The compose file binds its ports to `127.0.0.1` only (for example `127.0.0.1:3307:3306`), so they are not reachable from other machines; `tests/test_native_hardening.py` checks this. The sample passwords are weak defaults: never reuse the local passwords anywhere else.
