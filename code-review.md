# Code Review

## Scope
- Repo: ProfitPath
- Reference: OWASP Top 10:2025 (https://owasp.org/Top10/2025/)
- Review type: Static code/config review + dependency audit
- Included working tree: yes
- Date: 2026-02-19

## Findings (ordered by severity)

### Critical issues (must fix)

- [High][A01:2025 Broken Access Control] Object-level authorization is inconsistent in data mutations.
  - Location:
    - `packages/shared/src/hooks/useTradeManagement.js` (update and delete mutations by `id` only)
    - `apps/mobile/src/hooks/useAppState.js` (account update/delete by `id` only)
    - `apps/web/src/hooks/useAppState.js` (balance `upsert` by selected account `id` without user constraint)
  - Issue: Multiple update/delete flows trust client-controlled resource IDs without consistently constraining mutations to the authenticated owner in query filters.
  - Risk: If RLS/policies are incomplete or drift over time, this becomes an IDOR path that allows cross-tenant updates/deletes.
  - Fix:
    - Enforce strict RLS for `accounts`, `trades`, and `trade_tags` with owner checks on `SELECT/INSERT/UPDATE/DELETE`.
    - Add explicit ownership predicates in client mutations (e.g., `.eq('user_id', user.id)` / `.eq('auth_user_id', user.id)` and account scoping) as defense in depth.
    - Do not accept mutable ownership fields from client payloads.

- [High][A03:2025 Software Supply Chain Failures] Dependency tree contains known high-severity vulnerabilities.
  - Location:
    - `apps/web/package.json` (includes `react-router-dom` and `react-scripts` dependency chain)
    - Audit output from `npm audit --omit=dev --audit-level=moderate`
  - Issue: `npm audit` reports 87 vulnerabilities (65 high), including high-severity advisories affecting runtime and build-chain packages.
  - Risk: Includes vulnerabilities such as React Router open redirect/XSS advisory range and multiple DoS/SSRF-class issues in transitive dependencies.
  - Fix:
    - Prioritize upgrade of `react-router-dom` to a patched version outside vulnerable ranges.
    - Plan migration off legacy `react-scripts` stack (major source of vulnerable transitives).
    - Add CI dependency scanning + fail thresholds for high/critical vulnerabilities.

### Warnings (should fix)

- [Medium][A04:2025 Cryptographic Failures] Mobile auth/session tokens are persisted in plaintext app storage.
  - Location: `apps/mobile/App.js` (`createClient(..., { auth: { storage: AsyncStorage, persistSession: true } })`)
  - Issue: Supabase session artifacts are stored via `AsyncStorage`, which is not hardware-backed secure storage.
  - Risk: Token disclosure on compromised/rooted devices or via insecure backups.
  - Fix: Use platform secure storage adapter (`expo-secure-store`/Keychain/Keystore) for auth token persistence.

- [Medium][A09:2025 Security Logging and Alerting Failures] Security-relevant failures are frequently swallowed.
  - Location:
    - `packages/shared/src/hooks/useAuth.js`
    - `packages/shared/src/hooks/useTradeManagement.js`
    - `apps/web/src/hooks/useAppState.js`
  - Issue: Many catch blocks suppress errors or return null without emitting structured telemetry.
  - Risk: Security incidents and abuse patterns become hard to detect and investigate.
  - Fix: Add centralized structured logging for auth/data-access failures (without sensitive payloads), plus alerting thresholds.

- [Medium][A10:2025 Mishandling of Exceptional Conditions] Error handling is non-deterministic in core data flows.
  - Location: same hooks above; multiple `catch` paths silently continue.
  - Issue: Failure paths often suppress errors and continue execution without consistent user/system signaling.
  - Risk: Inconsistent state, hidden integrity issues, and degraded incident response.
  - Fix: Normalize error handling (typed error states + user-safe messages + telemetry + retry/backoff where appropriate).

- [Low][A02:2025 Security Misconfiguration] Demo-mode data access depends on environment IDs and policy correctness.
  - Location:
    - `apps/web/src/context/DemoModeContext.jsx`
    - `apps/web/src/hooks/useAppState.js`
    - `apps/web/src/context/TagContext.jsx`
  - Issue: Unauthenticated demo mode fetches data for env-configured demo identities.
  - Risk: If demo data isolation or RLS is misconfigured, demo exposure can expand unintentionally.
  - Fix: Keep demo tenant fully isolated + read-only, and enforce explicit policy tests in CI.

### Suggestions (consider improving)

- Add automated policy verification tests for Supabase RLS (per table and verb).
- Add pre-merge SAST + dependency scanning (`npm audit`, GitHub Dependabot/Snyk).
- Create a security checklist per release mapped to OWASP Top 10:2025.

## Tests
- Ran:
  - Static grep/search review across `apps/web`, `apps/mobile`, `packages/shared`
  - `npm audit --omit=dev --audit-level=moderate`
- Gaps:
  - No automated verification of Supabase RLS policies in this repo review.
  - Dynamic runtime testing (auth bypass attempts, IDOR probes) not executed.

## Notes
- Access-control risk severity depends on actual Supabase RLS configuration; findings above treat current client behavior as high-risk until strict policies are verified.