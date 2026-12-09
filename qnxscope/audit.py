"""QNXScope — host-based audit tool for QNX 8.0 projects.

Parses QNX IFS buildfiles (.build), common.mk / Makefile fragments and C/C++
sources, and reports real-time / boot / security risks that are specific to
QNX's microkernel architecture:

IFS checks
  QNX001  no procnto kernel line in buildfile
  QNX002  startup-* program missing (image will not boot)
  QNX003  no [pri=...] / scheduling priority on a daemon line
  QNX004  shell / debug tools (sh, gdb, qconn) shipped in a production image
  QNX005  no slog2 / slogger2 logging service in image
  QNX006  duplicate file entries in buildfile
C source checks
  QNX101  pthread mutex without PTHREAD_PRIO_INHERIT (priority inversion)
  QNX102  blocking call (sleep/usleep/printf) inside an ISR / interrupt handler
  QNX103  MsgSend without timeout (MsgSendv_r / TimerTimeout) — deadlock risk
  QNX104  resmgr / channel created world-accessible (0777 / S_IRWXO)
  QNX105  busy-wait loop with no sched_yield / delay
Build checks
  QNX201  common.mk does not target a QNX CPU variant (nto-*-gcc / CPUVARDIR)
"""
from __future__ import annotations
import re
from dataclasses import dataclass, asdict
from pathlib import Path

SEVERITY = {"error": 3, "warning": 2, "info": 1}

@dataclass
class Finding:
    rule: str
    severity: str
    file: str
    line: int
    message: str

DEBUG_TOOLS = {"sh", "ksh", "gdb", "qconn", "telnetd", "ftpd", "pdebug"}
BLOCKING_IN_ISR = [r"\bsleep\(", r"\busleep\(", r"\bprintf\(", r"\bmalloc\(", r"\bpthread_mutex_lock\("]


def audit_buildfile(text: str, name: str) -> list[Finding]:
    out, lines = [], text.splitlines()
    joined = "\n".join(l for l in lines if not l.strip().startswith("#"))
    if "procnto" not in joined:
        out.append(Finding("QNX001", "error", name, 1,
                           "No procnto kernel in IFS buildfile — image has no microkernel"))
    if not re.search(r"\bstartup-[\w-]+", joined):
        out.append(Finding("QNX002", "error", name, 1,
                           "No startup-* program — board will not initialise / boot"))
    if not re.search(r"\bslog(?:ger)?2\b", joined):
        out.append(Finding("QNX005", "warning", name, 1,
                           "No slog2/slogger2 logging service in image; field failures will be invisible"))
    seen: dict[str, int] = {}
    for i, raw in enumerate(lines, 1):
        line = raw.strip()
        if not line or line.startswith("#") or line.startswith("["):
            continue
        # daemon lines look like:  [+session] /sbin/devc-ser8250 -e
        m = re.search(r"(?:^|\s)(/[\w./-]+)\s*(.*)$", line)
        if not m:
            bare = line.rstrip("&").strip().split()
            if bare and bare[0] in DEBUG_TOOLS:
                out.append(Finding("QNX004", "warning", name, i,
                                   f"Debug tool '{bare[0]}' in image — remove from production builds (attack surface)"))
            continue
        path, rest = m.group(1), m.group(2)
        base = Path(path).name
        if path in seen and "=" not in line.split()[0]:
            out.append(Finding("QNX006", "warning", name, i,
                               f"Duplicate entry {path} (first on line {seen[path]})"))
        seen.setdefault(path, i)
        if base in DEBUG_TOOLS:
            out.append(Finding("QNX004", "warning", name, i,
                               f"Debug tool '{base}' in image — remove from production builds (attack surface)"))
        if path.startswith(("/sbin/", "/usr/sbin/")) and base not in DEBUG_TOOLS \
           and "pri=" not in line and "procnto" not in base and not base.startswith("startup-"):
            out.append(Finding("QNX003", "info", name, i,
                               f"Daemon {base} has no explicit [pri=] scheduling priority"))
    return out


def audit_c_source(text: str, name: str) -> list[Finding]:
    out, lines = [], text.splitlines()
    if "pthread_mutex_init" in text and "PTHREAD_PRIO_INHERIT" not in text \
       and "pthread_mutexattr_setprotocol" not in text:
        for i, l in enumerate(lines, 1):
            if "pthread_mutex_init" in l:
                out.append(Finding("QNX101", "warning", name, i,
                                   "Mutex without PTHREAD_PRIO_INHERIT — priority inversion risk on QNX"))
                break
    in_isr = False
    for i, l in enumerate(lines, 1):
        if re.search(r"\b(isr|interrupt_handler|irq_handler)\w*\s*\(", l) and "{" in l or \
           re.search(r"const struct sigevent\s*\*\s*\w*(isr|handler)", l):
            in_isr = True
        if in_isr:
            for call in BLOCKING_IN_ISR:
                if re.search(call, l):
                    out.append(Finding("QNX102", "error", name, i,
                                       f"Blocking call {call[2:-2]}() inside interrupt handler — return a sigevent instead"))
            if l.strip() == "}":
                in_isr = False
        if re.search(r"\bMsgSend\s*\(", l) and "TimerTimeout" not in text:
            out.append(Finding("QNX103", "warning", name, i,
                               "MsgSend with no TimerTimeout in file — a dead server blocks this thread forever"))
        if "0777" in l or "S_IRWXO" in l:
            out.append(Finding("QNX104", "warning", name, i,
                               "World-accessible permissions (0777/S_IRWXO) on QNX resource/channel"))
        if re.search(r"while\s*\(\s*1\s*\)\s*\{?\s*$", l) and \
           not any(k in "\n".join(lines[i:i + 6]) for k in ("sched_yield", "delay(", "MsgReceive", "nanosleep")):
            out.append(Finding("QNX105", "warning", name, i,
                               "Busy-wait loop with no yield/block — starves lower-priority QNX threads"))
    return out


def audit_makefile(text: str, name: str) -> list[Finding]:
    if re.search(r"nto-\w+-gcc|CPUVARDIR|QNX_TARGET|qcc\b", text):
        return []
    return [Finding("QNX201", "warning", name, 1,
                    "No QNX toolchain reference (qcc / nto-*-gcc / CPUVARDIR) — does this build for QNX 8.0?")]


def audit_tree(root: str | Path) -> list[Finding]:
    root = Path(root)
    findings: list[Finding] = []
    for p in sorted(root.rglob("*")):
        if not p.is_file() or ".git" in p.parts:
            continue
        try:
            text = p.read_text(errors="ignore")
        except OSError:
            continue
        rel = str(p.relative_to(root))
        if p.suffix == ".build" or p.name.endswith(".build"):
            findings += audit_buildfile(text, rel)
        elif p.suffix in (".c", ".cc", ".cpp", ".h", ".hpp"):
            findings += audit_c_source(text, rel)
        elif p.name in ("common.mk", "Makefile") or p.suffix == ".mk":
            findings += audit_makefile(text, rel)
    return sorted(findings, key=lambda f: (-SEVERITY[f.severity], f.file, f.line))


def score(findings: list[Finding]) -> int:
    """100 = clean; errors cost 15, warnings 5, info 1 (floor 0)."""
    cost = sum({"error": 15, "warning": 5, "info": 1}[f.severity] for f in findings)
    return max(0, 100 - cost)


def report_markdown(findings: list[Finding], target: str) -> str:
    lines = [f"# QNXScope report — `{target}`", "",
             f"**Score: {score(findings)}/100** · {len(findings)} finding(s)", ""]
    if not findings:
        lines.append("No findings. Image and sources pass all QNXScope checks.")
    for f in findings:
        lines.append(f"- **{f.severity.upper()} {f.rule}** `{f.file}:{f.line}` — {f.message}")
    return "\n".join(lines) + "\n"


def findings_as_dicts(findings: list[Finding]) -> list[dict]:
    return [asdict(f) for f in findings]
