# Jev in Sorted

Sorted integrates TypeSafe Jev as an optional provider for structured decisions
during email processing. The repository configures `typesafe/jev-1.13` through
OpenRouter's Decisions endpoint.

When the local agents request additional evidence, the backend can make a
shared request for multiple decisions on one email. The bundle can include
category, importance, action-candidate judgments, deadline types, a priority
adjustment, and a human-review judgment. The decision service validates
responses, and the agents apply confidence thresholds before using them.
Local agent logic and configured fallbacks continue when a judgment is
unavailable or falls below its threshold.

## Enable Jev

Set the following values in your local `backend/.env` and restart FastAPI:

```dotenv
DECISION_PROVIDER=jev
OPENROUTER_API_KEY=
JEV_MODEL=typesafe/jev-1.13
JEV_ENDPOINT_URL=https://openrouter.ai/api/alpha/decisions
```

Fill in the API key locally. A persisted AI mode can override the default
provider, so check the active mode in the app after startup. The mode selector
supports Conventional, Jev, and Laya. Jev requests send a bounded representation
of email context to the configured external provider. Review the
[decision service](../backend/app/services/decision_service.py) before enabling
it for a mailbox.

The [mode comparison](benchmarks/AI_MODE_COMPARISON_2026-09-23.md) and
[post-integration results](benchmarks/POST_JEV_IMPLEMENTATION_2026-09-23.md)
describe the repository's recorded evaluation runs and their inputs. The
[benchmark script](../backend/scripts/benchmark_jev_implementation.py) is
included for reproducing the integration evaluation.
