# Kuma dashboard alert relay

See [W-036 acceptance](../../../../homelab-notification/changes/2026-12-19-fleet-notification-security/RESULT.md#december-24-client-cutover).
Use a dedicated Doppler production config on the workstation. Provision
only the alert password to /etc/kuma-alerts/apprise-password as root
0400 in a private directory. Do not install a Doppler token on the Pi.
Keep the weekly and supervision accounts independent.

Install namespace.py and sender.py as root-owned files under
/usr/local/libexec using the names in the two units. Install both units.
Validate the running rootful bridge, unique network namespace, absence
of shared namespace peers and the systemd credential before activation.
Include /run/systemd/generator in SYSTEMD_UNIT_PATH during verification
so the verifier can see the generated Quadlet. Enable kuma-alerts.service
only after the credential and namespace checks. The root-owned systemd
runtime copy may be 0440 under the private service mount. Keep the
stored file 0400.

Refresh the namespace on every container replacement. Verify the service
follows a Kuma restart and fails closed on a missing or shared namespace.
Verify DNS and TLS from inside that namespace. Block cutover if another
container or the host can submit on the relay socket.

The relay accepts POST at `http://127.0.0.1:9487/alert` from within
the Kuma namespace. Use the JSON template from
[the intercepted webhook test](../../tests/check-alert-webhook.cjs)
with only the Content-Type header set to application/json. Never copy
the synthetic Authorization header. It accepts only text, body and success or failure
type. The relay derives the Apprise title from that validated type.
Expect `Uptime Kuma DOWN` for failure and `Uptime Kuma UP` for success.
Keep monitor details in the body. Never accept a webhook title override.
It fixes the HTTPS destination, makes one request, refuses redirects
and returns HTTP 424 on partial delivery. Do not replay uncertain results.
Confirm DOWN and UP at each destination, both probes, all 26 assignments
and the unassigned independent heartbeat. On regression restore the prior
dashboard route and stop the new units after reconciling in-flight sends.
