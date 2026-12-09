# SUBMISSION — QNX Global Hackathon (siap paste Devpost)

- **Hackathon:** QNX Global Hackathon (BlackBerry QNX, Devpost) — pool US$50,000 tunai:
  Grand US$10,000; 5 kategori × US$4,000; 5 runner-up × US$2,000; 3 honorable
  mention × US$1,000; bonus Best Codelab/Tutorial US$3,500; bonus Best Use of
  QNX-specific Technologies US$3,500. Satu proyek bisa menang 1 overall + 1 bonus.
- **Deadline:** **15 Des 2026 14:00 ET = 16 Des 2026 02:00 WIB** (target submit 14 Des).
- **Peserta terdaftar:** 4.241 (9 Des 2026, LaunchPanda/Devpost) — di atas 1.000,
  tapi niche RTOS + 16 hadiah tunai = payout lebar; submission nyata biasanya jauh di bawah registrant.
- **Eligibility:** rules resmi mengecualikan Brazil/Rusia/Crimea/Kuba/Iran/Korut +
  negara sanksi OFAC — **Indonesia tidak dikecualikan** ✔. 18+ ✔. Gratis ✔.
  Tanpa interview/presentasi live ✔ (judging dari submission+video; coffee chat hanya hadiah pemenang).
- **Kategori:** Developer Tooling & Host Tools (+ bonus Codelab/Tutorial via TUTORIAL.md)

## Project name
QNXScope — audit your QNX 8.0 image before it ships

## Tagline
Zero-dependency host tool that catches QNX boot, security and real-time bugs
in your IFS buildfile and C sources — before you flash a board.

## Description (paste)
QNXScope is a host-based audit tool (Linux/macOS/Windows, Python 3.10+, zero
dependencies) for QNX 8.0 projects. It parses IFS buildfiles, C/C++ sources
and Makefiles and reports microkernel-specific risks: missing procnto or
startup-* in the boot image, debug tools (sh/qconn/gdb/telnetd) shipped in
production, daemons without explicit scheduling priority, duplicate image
entries, missing slogger2 logging, pthread mutexes without
PTHREAD_PRIO_INHERIT (priority inversion), blocking calls inside interrupt
handlers, MsgSend without TimerTimeout, world-accessible resources,
busy-wait loops, and Makefiles that never reference the QNX toolchain.
Output is a scored (0-100) Markdown/JSON report with file+line findings and
a --min-score CI gate. Demo: the included broken image scores 27/100 with 13
findings; the clean image scores 100/100. 7/7 unit tests pass. Evidence of
QNX use: qnxscope/audit.py implements QNX IFS buildfile semantics
(startup/procnto/[pri=]/slogger2) and QNX real-time APIs (PTHREAD_PRIO_INHERIT,
MsgSend/TimerTimeout, ISR sigevents); examples/ contains QNX 8.0 buildfiles.
Target: QNX 8.0 (QNX Everywhere), host tool per rules section 4(2).
AI assistance (Muse) was used to write code/tests and is disclosed here.

## Built with
Python, QNX 8.0 IFS buildfile format, QNX Neutrino APIs (analysis targets)

## Checklist syarat resmi
- [x] Repo publik + LICENSE — https://github.com/rapumatra-code/qnxscope (ter-push & terverifikasi)
- [x] Build/run instructions + versi QNX + target + toolchain — ada di README repo
- [x] Video demo 63 detik (<3 menit) dirender Muse: qnxscope-demo.mp4 lokal — Rama upload publik ke YouTube (deskripsi paste di DEMO_PACKAGE.md)
- [ ] Kategori saat submit: Developer Tooling & Host Tools
- [ ] URL codelab bonus tutorial saat submit: https://github.com/rapumatra-code/qnxscope/blob/main/TUTORIAL.md
- [ ] Proyek baru dibuat dalam periode 2 Nov–15 Des 2026 ✔ (dibuat 9 Des 2026)
