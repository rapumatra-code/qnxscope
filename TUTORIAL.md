# Codelab: Catch QNX 8.0 image & real-time bugs on your host with QNXScope

*For the QNX Global Hackathon Best Codelab/Tutorial bonus. ~10 minutes, no
QNX SDP install required — everything runs on your Linux/macOS/Windows host.*

## What you will learn
1. How a QNX IFS buildfile describes your boot image (startup, procnto, daemons).
2. Three real-time bugs that only exist because QNX is a microkernel RTOS:
   priority inversion, blocking in an ISR, and unbounded MsgSend.
3. How to gate them in CI with a scored audit.

## Step 1 — Run the audit on a broken image
```bash
git clone <this-repo> && cd qnxscope
python3 -m qnxscope examples/demo-ifs
```
You should see a score below 70 and findings like `QNX004` (qconn + sh shipped
in the image — a remote shell in production), `QNX006` (the same driver twice),
`QNX101` (mutex without priority inheritance) and `QNX102` (printf inside an
interrupt handler).

## Step 2 — Read one finding properly: priority inversion
On QNX, threads have fixed priorities. If a low-priority thread holds a mutex
a high-priority thread needs, a medium-priority thread can starve both.
QNX's fix is `PTHREAD_PRIO_INHERIT`:
```c
pthread_mutexattr_t attr;
pthread_mutexattr_init(&attr);
pthread_mutexattr_setprotocol(&attr, PTHREAD_PRIO_INHERIT);
pthread_mutex_init(&lock, &attr);
```
`examples/clean-ifs/app.c` shows the fixed pattern — QNXScope stays silent.

## Step 3 — Fix the image, re-run, gate it
Remove `sh`/`qconn`, de-duplicate the driver, add `slogger2`, give daemons
explicit `[pri=...]` values (see `examples/clean-ifs/qnx800.build`), then:
```bash
python3 -m qnxscope examples/clean-ifs        # 100/100, no findings
python3 -m qnxscope . --format json --min-score 80   # CI gate: exit 1 if worse
```

## Step 4 — Point it at your own QNX 8.0 project
Any directory containing `.build` files, `.c/.h` sources and `common.mk`
works. Findings carry file + line so they drop straight into code review.

## Recap
Your IFS buildfile is your product's attack surface and boot contract; your
mutex and message-passing choices are your real-time contract. QNXScope checks
both on the host, in seconds, before you ever flash a board.
