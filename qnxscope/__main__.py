import argparse, json, sys
from .audit import audit_tree, report_markdown, findings_as_dicts, score

def main(argv=None):
    ap = argparse.ArgumentParser(prog="qnxscope",
        description="Audit a QNX 8.0 project (IFS buildfile, C sources, Makefiles) for real-time/boot/security risks.")
    ap.add_argument("path", help="project directory to audit")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    ap.add_argument("--min-score", type=int, default=0, help="exit 1 if score below this (CI gate)")
    a = ap.parse_args(argv)
    findings = audit_tree(a.path)
    if a.format == "json":
        print(json.dumps({"target": a.path, "score": score(findings),
                          "findings": findings_as_dicts(findings)}, indent=2))
    else:
        print(report_markdown(findings, a.path))
    return 1 if score(findings) < a.min_score else 0

if __name__ == "__main__":
    sys.exit(main())
