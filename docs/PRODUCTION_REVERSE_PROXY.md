# Production deployment behind a same-origin reverse proxy

This is a deployment template, not a claim that a public production deployment exists.

## Required production environment

Set these values in the deployment environment (never commit real secrets):

```dotenv
# Empty means the browser calls /api/... on the same HTTPS origin.
NEXT_PUBLIC_API_BASE_URL=
CORS_ORIGINS=https://oj.example.cn
SESSION_COOKIE_SECURE=true
SESSION_COOKIE_SAMESITE=lax
POSTGRES_PASSWORD=replace-with-a-long-random-secret
CSRF_SECRET=replace-with-a-long-random-secret
RATE_LIMIT_SECRET=replace-with-a-long-random-secret
```

Replace `oj.example.cn` with the actual domain. Generate independent random secrets. The frontend variable is embedded at build time: rebuild the web image whenever it changes.

For local development, leave `NEXT_PUBLIC_API_BASE_URL` unset to retain the Compose localhost default, or set it to `http://localhost:8000` in the frontend development environment.

## Reverse proxy routing

The public ingress must terminate HTTPS and route:
- `/` to `web:3000`
- `/api/` to `api:8000`, preserving the complete request URI (including `/api/v1`).

Example Nginx locations:

```nginx
location /api/ {
    proxy_pass http://api:8000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto https;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
    proxy_set_header X-Real-IP $remote_addr;
    proxy_read_timeout 60s;
}

location / {
    proxy_pass http://web:3000;
    proxy_http_version 1.1;
    proxy_set_header Host $host;
    proxy_set_header X-Forwarded-Proto https;
    proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
}
```

The proxy must share a Docker network with the services. Do not publish PostgreSQL, Redis, or judge-worker control ports. The current Compose loopback bindings are intended for local host access; production ingress and network policy must be reviewed before deployment.

## Release verification

1. Build the web image with `NEXT_PUBLIC_API_BASE_URL` explicitly empty.
2. Verify browser requests go to `https://oj.example.cn/api/...`, not localhost or an unrelated cross-origin host.
3. Verify CSRF bootstrap, login, logout, session cookies, and role-based access over HTTPS.
4. Verify `Secure` cookie behavior and CSRF checks through the actual proxy.
5. Verify health checks, logs, backups, restore, and rollback.
6. Run the end-to-end workflow tests from multiple mainland China networks before claiming mainland availability.

A successful image build or overseas CI run does not establish mainland China reachability.
