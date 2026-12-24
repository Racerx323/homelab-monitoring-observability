# Netdata W-059 release checker
if [[ -n ${SSH_AUTH_SOCK:-} && -S $SSH_AUTH_SOCK && -f $HOME/.local/state/netdata-release/identity.pub ]]; then
    /usr/bin/python3 -IB "$HOME/code/homelab-monitoring-observability/netdata/bind_release_agent.py" 2>/dev/null || true
fi
