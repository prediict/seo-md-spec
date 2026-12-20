"""seomd FILE... : check SEO action briefs. Exit 1 when any file has an error."""

import argparse
import glob
import json
import os
import sys

from .validate import validate_file


def _expand(paths):
    out = []
    for p in paths:
        if os.path.isdir(p):
            out += sorted(glob.glob(os.path.join(p, "**", "*.md"), recursive=True))
        else:
            out += sorted(glob.glob(p)) or [p]
    return out


def main(argv=None):
    ap = argparse.ArgumentParser(prog="seomd", description="Validate SEO action briefs (SPEC.md v0.1).")
    ap.add_argument("paths", nargs="+", help="brief files or folders")
    ap.add_argument("--json", action="store_true", help="print results as JSON")
    ap.add_argument("--strict", action="store_true", help="treat warnings as errors")
    args = ap.parse_args(argv)

    report, failed = {}, False
    for path in _expand(args.paths):
        try:
            issues = validate_file(path)
        except OSError as e:
            issues = []
            report[path] = [{"level": "error", "code": "file.read", "message": str(e)}]
            failed = True
            continue
        report[path] = [i.as_dict() for i in issues]
        if any(i.level == "error" or (args.strict and i.level == "warning") for i in issues):
            failed = True

    if args.json:
        print(json.dumps(report, ensure_ascii=False, indent=2))
    else:
        for path, issues in report.items():
            errs = sum(1 for i in issues if i["level"] == "error")
            warns = len(issues) - errs
            status = "FAIL" if errs or (args.strict and warns) else "ok"
            print("%-4s %s  (%d error%s, %d warning%s)" % (status, path, errs, "" if errs == 1 else "s", warns, "" if warns == 1 else "s"))
            for i in issues:
                print("     %-7s %-22s %s" % (i["level"], i["code"], i["message"]))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
