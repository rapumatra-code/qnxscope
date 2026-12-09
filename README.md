# QNXScope — audit your QNX 8.0 image before it ships

A zero-dependency, host-based (Linux/macOS/Windows) audit tool for QNX 8.0
projects. Point it at your project and it parses your **IFS buildfile**,
**C/C++ sources** and **Makefiles**, then reports the microkernel-specific
mistakes that bite in production:

- boot blockers: no `procnto`, no `startup-*` in the image
- debug tools (`sh`, `qconn`, `gdb`, `telnetd`) shipped in production images
- daemons with no explicit scheduling priority, duplicate image entries,
  missing `slogger2` logging
- priority inversion: pthread mutexes without `PTHREAD_PRIO_INHERIT`
- blocking calls (`printf`, `usleep`, `malloc`) inside interrupt handlers
- `MsgSend` with no `TimerTimeout` (a dead server hangs your thread forever)
- world-accessible (0777) resources, busy-wait loops starving other threads
- Makefiles that never reference the QNX toolchain (`qcc`/`nto-*-gcc`)

Output is a scored Markdown or JSON report, with a `--min-score` CI gate.

## Run it
```bash
python3 -m qnxscope examples/demo-ifs      # deliberately broken demo image
python3 -m qnxscope examples/clean-ifs     # clean image -> 100/100
python3 -m qnxscope /path/to/your/project --format json --min-score 80
python3 -m unittest discover -s tests -v   # test suite
```
Requires only Python 3.10+. No QNX SDP needed on the host — QNXScope analyzes
the artifacts you build *for* QNX 8.0 (buildfiles, sources, makefiles), which
is exactly the Developer Tooling & Host Tools category of the QNX Global
Hackathon. Target: QNX 8.0 (QNX Everywhere), any CPU variant.

AI assistance (Muse) was used to write code and tests; disclosed per rules.
