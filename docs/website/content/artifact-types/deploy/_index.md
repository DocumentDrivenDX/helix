---
title: "Deploy"
linkTitle: "Deploy"
weight: 60
generated: true
---

Ship to users with appropriate operational support, monitoring, and rollback plans.

Deploy artifacts cover four first-class surfaces in the current HELIX contract: `deployment-checklist`, `monitoring-setup`, `runbook`, and `release-notes`.

## Core Artifacts

{{< cards >}}
  {{< card link="deployment-checklist/" title="Deployment Checklist" subtitle="Short, execution-ready release readiness checklist that captures the pre-deploy checks (plan, ordering, config, access), validation gates, rollout stages, and…" >}}
  {{< card link="release-notes/" title="Release Notes" subtitle="Release-scoped communication artifact that summarizes shipped user-visible and operator-visible changes, required actions, and known caveats for one rollout." >}}
{{< /cards >}}

## Supporting Artifacts

{{< cards >}}
  {{< card link="monitoring-setup/" title="Monitoring Setup" subtitle="Service-specific observability and alerting setup required before or during rollout." >}}
  {{< card link="runbook/" title="Runbook" subtitle="Service-specific operational procedures for on-call response, rollback, recovery, and routine maintenance tied to a deployed system. Two scopes, set in frontma…" >}}
  {{< card link="engagement-template/" title="Engagement Template" subtitle="A reusable document for one moment in a client engagement, such as a statement of work, onboarding checklist, service report, or exit checklist, with the input…" >}}
  {{< card link="go-to-market-plan/" title="Go-to-Market Plan" subtitle="How a service reaches its first buyers and then more of them: target accounts, message, channels, sales steps, launch materials, and the measures that show whe…" >}}
{{< /cards >}}
