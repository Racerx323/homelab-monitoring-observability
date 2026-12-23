# NTP pilot integration

Paused under [NTP W-023](../../../../homelab-ntp/changes/2026-12-13-serial-shm-trial/WORK.md#w-023-pilot-acceptance).
Passive calibration requires none of these tools. NTP owns receiver
reversal, client safety and final acceptance.

Use [native.py](native.py) only with the [source contract](../../README.md#native-reporting-boundary).
Production still requires restricted role qualification, verified clock
bounds and independent recovery. Keep admission and publication separate.

For a fresh [receiver-free rehearsal](../../README.md#receiver-free-rehearsal),
assemble the controller, handler and native sampler from this directory
with [observer.py](../../scripts/observer.py) and
[collector.py](../../scripts/collector.py) in one flat reviewed bundle.
Bind the five original filenames and reviewed content in the operation
manifest. The controller must run from that bundle. Never edit or
relaunch a consumed bundle. The isolated test mounts the full supervision
directory and assembles the same flat source set.
