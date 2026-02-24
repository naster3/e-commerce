# On-Call Alerting Matrix (Production)

## Objective
Define ownership and escalation for critical alerts across all backend services.

## Service Ownership

| Service | Team | Primary Channel | Escalation |
|---|---|---|---|
| auth-service | Identity | `#oncall-auth` | PagerDuty `identity-critical` |
| catalog-service | Catalog | `#oncall-catalog` | PagerDuty `catalog-critical` |
| cart-service | Commerce Core | `#oncall-cart` | PagerDuty `commerce-critical` |
| orders-service | Commerce Core | `#oncall-orders` | PagerDuty `commerce-critical` |
| notifications-service | Messaging | `#oncall-notifications` | PagerDuty `messaging-critical` |
| payments-service | Payments | `#oncall-payments` | PagerDuty `payments-critical` |

## Alert Severity Policy
- `warning`: Slack channel + ticket.
- `critical`: Slack + PagerDuty + incident commander assignment.
- `critical` duration > 15 minutes: escalate to Engineering Manager.

## Required Labels in Alert Rules
All alerts must include:
- `service`
- `severity`
- `team`
- `runbook`

## Escalation Timeline
1. T+0m: notify service channel.
2. T+5m: page primary on-call.
3. T+10m: page secondary on-call.
4. T+15m: escalate to engineering manager.

## Verification Checklist
- Alert appears in Alertmanager.
- Slack notification delivered.
- PagerDuty incident created for critical severity.
- Runbook link resolves and includes mitigation steps.
