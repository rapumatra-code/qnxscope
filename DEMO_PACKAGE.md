# Paket demo QNXScope — siap rekam/render (deadline 16 Des 2026 02:00 WIB)

Status 9 Des 21:29 WIB: repo publik `rapumatra-code/qnxscope` terverifikasi
(private=false, isi mutakhir), tes lokal 7/7 lolos, 3 screenshot terminal dari
output asli sudah di-push ke `screenshots/` di repo. Video demo SUDAH dirender Muse 9 Des 23:31 WIB: `qnxscope-demo.mp4`
(63 detik, 1280x720, caption teks layar, screenshot terminal asli) di folder
proyek lokal — Rama tinggal upload publik ke YouTube + submit Devpost.

## Naskah video (±2 menit, narasi EN; boleh AI voice + disclosure, atau teks layar saja)
1. (0:00) "QNX images fail in ways host compilers never warn about: debug shells
   shipped to production, blocking calls inside interrupt handlers, mutexes
   without priority inheritance."
2. (0:20) "QNXScope audits your IFS buildfile, C sources and Makefiles before
   you flash a board. Zero dependencies, Python 3.10+, runs on any host."
3. (0:35) [terminal] `python3 -m qnxscope examples/demo-ifs` → "This broken
   image scores 27 out of 100 with 13 findings: printf and usleep inside an
   interrupt handler, sh and qconn in a production image, a duplicate daemon,
   no slogger2, a mutex without PTHREAD_PRIO_INHERIT, and MsgSend with no
   TimerTimeout — a dead server would block that thread forever."
4. (1:20) [terminal] `python3 -m qnxscope examples/clean-ifs` → "The fixed
   image scores 100 out of 100. Add --min-score as a CI gate and regressions
   fail the build."
5. (1:45) [terminal] `python3 -m unittest discover -s tests` → "Seven unit
   tests cover buildfile, C-source and tree audits. QNXScope: audit your
   QNX 8.0 image before it ships."

## Shot list
- Shot 1: judul + tagline (screenshots/1-demo-ifs-score27.png sebagai latar)
- Shot 2: terminal demo-ifs, zoom ke baris ERROR QNX102 + Score 27/100
- Shot 3: terminal clean-ifs, Score 100/100
- Shot 4: terminal tes 7/7 + URL repo + TUTORIAL.md (bonus codelab)

## Teks deskripsi YouTube (paste)
QNXScope — audit your QNX 8.0 image before it ships. Zero-dependency host tool
that parses IFS buildfiles, C/C++ sources and Makefiles and reports
microkernel-specific risks (missing procnto/startup, debug tools in production,
priority inversion, blocking ISR calls, MsgSend without TimerTimeout) as a
scored Markdown/JSON report with a --min-score CI gate.
Repo: https://github.com/rapumatra-code/qnxscope
Tutorial: https://github.com/rapumatra-code/qnxscope/blob/main/TUTORIAL.md
Built for the QNX Global Hackathon (Developer Tooling & Host Tools).
AI assistance (Muse) was used to write code/tests/video script and is disclosed.

## Langkah Rama (±10 menit, sebelum 14 Des target)
1. Upload video (render Muse atau rekam layar sendiri) publik ke YouTube,
   paste deskripsi di atas.
2. Devpost qnx.devpost.com (sudah Join) → buat project, paste SUBMISSION.md,
   kategori Developer Tooling & Host Tools, link repo + video + URL TUTORIAL.md
   di field codelab, upload 3 screenshot dari repo `screenshots/`.
3. Submit sebelum 16 Des 2026 02:00 WIB. Tanpa interview/Q&A live.
