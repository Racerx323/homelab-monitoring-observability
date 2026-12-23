# Configuration inventory

Keep site values and secrets off Git. Generate each operation's protected
inputs from the owning procedures. Never install test identities or
copy an earlier database.

| Input | Owner and source |
| --- | --- |
| Policy, identities, deadlines and database | Monitoring [integration contract](../README.md#integration) and [offline example](../tests/test_observer.py) |
| SSH aliases, distinct keys and pins | Collector owner, [placement and restrictions](../README.md#w-021-placement-candidates) |
| Incident grant, credential projection and delivery | [Dispatch](../README.md#independent-alert-handoff) and [Notification](../../../homelab-notification/supervision/README.md) |
| Clock record and publisher identity | [NTP integration only](../integrations/ntp/README.md) |

Use the installed paths in the [unit templates](../systemd/). Recheck
credentials, access and cleanup whenever roles or hosts change.
