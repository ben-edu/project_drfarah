# Telegram Admin booking notifications — Issue #148

**2026-12-05 | implementation on dev; OFF by default; live staging/production delivery not verified.**

## What happens
A successfully persisted public appointment request (status pending, not yet clinically confirmed) creates one database outbox event in the same transaction when valid opt-in configuration is present. No event for rejected/conflicting or CI smoke-test requests. A separate application worker claims due rows, checks destination is a private channel, sends only a static generic text plus the environment's authenticated Admin portal, and retries transient failures. Telegram never receives appointment IDs, patient names, contact details, service, visit time, diagnosis, tokens for patient access, or any database payload. Booking and existing email behavior are not dependent on Telegram network response. No retrospective alerts are generated while disabled. Queue rows contain internal appointment FK, state and retry timestamps only. The clinic must approve staff membership and privacy/security suitability before enabling; a private Telegram channel is NOT proof of HIPAA compliance, and even notification timing may be sensitive. No clinical data or patient discussion in Telegram.

## Delivery semantics and monitoring
Poll every 2 seconds when enabled, max 8 claims, 120-second lease; retry exponential delay and 429 retry_after, 24-hour age gate for new attempts, permanent errors marked failed. A lost response after Telegram accepts a message may cause duplicate generic alerts; unique logical outbox event and conditional claim prevent normal double sends, not exactly-once external delivery. Staff use secure dashboard as source of truth; email remains unchanged. Logs use fixed error categories only, never raw provider response, URL, token or patient content. Status command returns aggregate pending/sent/failed. Check regularly, and investigate any failed/stuck alerts; do not rely on Telegram alone. No automatic replay of failed rows. Review failed backlog in secure operational tooling; do not export patient IDs to Telegram. Schema migration 0005; existing appointments not modified, no backfill.

## Setup — operator, staging first
1. Create a dedicated private Telegram channel (not a public channel, no username; limit membership to authorized clinic admins, no discussion/comments). Create a bot with BotFather (/newbot), give it channel admin permission to post only as needed. Owner-approved sequential reuse (2026-12-06): test on staging first, disable staging and verify enabled=false and pending=0 before production activation. Never enable both environments for the same channel concurrently. Confirm the clinic approves generic staff alerts and destination.
2. Obtain the numeric channel ID (starts with -100), e.g. through a locally executed Bot API getUpdates request after adding bot and posting a synthetic channel message. Never use a third-party ID lookup bot or paste the token in chat, URL bar, logs, or GitHub. Reference https://core.telegram.org/bots/api#getupdates . Verify the channel via the check command below. Token is a secret.
3. Use your trusted Kubernetes admin terminal with tracing off. Create/update **only the separate optional secret** in the staging namespace; this does not overwrite existing API/database credentials. Example bash (reads token without echo; uses stdin rather than exposing it in process arguments):

```bash
set +x
read -r -s -p 'Staging Bot token: ' TG_TOKEN; printf '\n'
read -r -s -p 'Staging private channel numeric ID: ' TG_CHAT; printf '\n'
printf 'TELEGRAM_ADMIN_ENABLED=true\nTELEGRAM_ADMIN_BOT_TOKEN=%s\nTELEGRAM_ADMIN_CHAT_ID=%s\n' "$TG_TOKEN" "$TG_CHAT" |
  kubectl -n drfarah-staging create secret generic drfarah-staging-telegram-admin --from-env-file=/dev/stdin --dry-run=client -o yaml |
  kubectl apply -f -
unset TG_TOKEN TG_CHAT
kubectl -n drfarah-staging rollout restart deployment/drfarah-staging-api
kubectl -n drfarah-staging rollout status deployment/drfarah-staging-api
```

Set up the optional secret before the new dev deployment if possible to avoid a restart. Avoid shell/CI output of generated YAML. Production equivalent only after acceptance: namespace drfarah, secret drfarah-telegram-admin, deployment drfarah-api, same owner-approved bot/channel after staging disable verified. Keep environment secrets separate; do not expose credentials.

4. After staging dev CI/migration/deployment:

```bash
kubectl -n drfarah-staging exec deployment/drfarah-staging-api -- python -m app.services.telegram_notifications status
kubectl -n drfarah-staging exec deployment/drfarah-staging-api -- python -m app.services.telegram_notifications check
kubectl -n drfarah-staging exec deployment/drfarah-staging-api -- python -m app.services.telegram_notifications test
```

The test explicitly sends a generic **TEST** message, no real booking. For end-to-end acceptance, use a synthetic normal staging appointment with an operator-controlled test email (normal email path remains active) and consented test channel; confirm one pending booking, one generic alert, dashboard login link, queue sent count increments, rejected duplicate does not alert. Clean up synthetic record using authorized existing Admin procedures. Reserved CI source intentionally suppresses all notifications and does not prove real dispatch. Check failed channel permission in test environment only; verify booking still persists. No real patient test. Only after owner/staging acceptance and exact dev CI green, promote dev -> main and repeat production health/check/test against approved private channel after staging disable. Never create a live patient booking to test.

5. Disable quickly by setting TELEGRAM_ADMIN_ENABLED=false in the dedicated secret and restarting deployment; existing queued rows are retained and may be processed after re-enable within age/retry bounds. If token exposed, revoke with BotFather, update secret and restart. For provider 401/403 or public channel detected, fix destination/permission first; check failed counts; don't blindly re-send old alerts.

## Current status
2026-12-06: dev/2 SUCCESS, owner confirmed synthetic test and normal synthetic booking alert (sent=1, pending=0, failed=0), then disabled staging (enabled=false, pending=0). Exact tested dev promoted to main. Production CI, production-only configuration and smoke pending. No credentials in GitHub. See Handoff, Roadmap, Issue #148.
