# Homelab monitoring and observability

For consequential unattended work, review [independent supervision](supervision/README.md#reuse-decision) during planning.

The [Netdata](netdata/README.md) Parent runs on svmf. Caddy serves the
[LAN dashboard](https://netdata.local.theama.co) over IPv4 and IPv6.
Sign in through Netdata Cloud to view charts. See [Child enrollment and rollout](changes/2026-12-14-netdata/WORK.md).

This repository also owns fleet Munin configuration and the
[Uptime Kuma application](uptime-kuma/README.md). Munin profiles remain candidates
unless their component records state live acceptance. Uptime Kuma service foundation
and guarded backend are accepted; the Caddy route and private HTTPS application acceptance are accepted; DNS and ordinary-name HTTPS over both address families were accepted November 12, 2026. There is no Prometheus, Grafana, or Alertmanager configuration here.

The [Munin component](Munin/README.md) contains node plugin source, plugin
settings, candidate profiles, and the master-configuration contract. The
`homelab-server-configs/Apache2` directory owns the supplied Munin vhost and its
[IPv6 access review](../homelab-server-configs/Apache2/docs/munin-ipv6-access-review.md). Its four ULA ACL
additions were deployed through an approved
[sealed Apache transaction](../homelab-server-configs/Apache2/docs/acl-deployment.md), with sampled
IPv4/IPv6 HTML/CSS/PNG acceptance. That consumed approval grants no further
live authority; static networking, DNS and fleet monitoring remain separate.

No repository file currently selects a host or authorizes a live Munin change.
