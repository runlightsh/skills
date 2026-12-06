#!/usr/bin/env python3
"""Build and lint UTM-tagged links. Standard library only.

Usage:
  utm.py build URL --source S --medium M --campaign C [--content X] [--term T]
  utm.py build-csv FILE.csv            (columns: url,source,medium,campaign,content,term)
  utm.py lint FILE.txt [--on-site example.com]   (use --on-site only for links found ON your own pages)
  utm.py lint-values FILE.csv          (columns: param,value[,visits])
"""
import argparse
import csv
import re
import sys
import unicodedata
from collections import defaultdict
from urllib.parse import parse_qsl, unquote_plus, urlencode, urlsplit, urlunsplit

ALLOWED_MEDIUMS = {
    "email", "social", "paid-social", "cpc", "display", "referral",
    "affiliate", "sponsorship", "qr", "podcast", "video", "sms", "push",
}
PARAMS = ["utm_source", "utm_medium", "utm_campaign", "utm_content", "utm_term"]
REQUIRED = ["utm_source", "utm_medium", "utm_campaign"]
EMAIL_RE = re.compile(r"[^@\s]+@[^@\s]+\.[a-z]{2,}", re.I)
LONG_ID_RE = re.compile(r"\d{6,}")


def ascii_fold(value):
    """Strip accents (Caf\u00e9 -> Cafe) and drop anything else outside ASCII."""
    return unicodedata.normalize("NFKD", value).encode("ascii", "ignore").decode("ascii")


def normalise(value):
    v = ascii_fold(value).strip().lower()
    v = re.sub(r"[\s_]+", "-", v)
    v = re.sub(r"[^a-z0-9\-.]", "", v)
    v = re.sub(r"-{2,}", "-", v).strip("-")
    return v


def collision_key(value):
    return re.sub(r"[^a-z0-9]", "", value.lower())


def value_issues(param, value):
    issues = []
    if value != value.strip():
        issues.append("leading/trailing whitespace")
    if value != value.lower():
        issues.append("uppercase letters")
    if " " in value.strip():
        issues.append("spaces")
    if "_" in value:
        issues.append("underscores (use hyphens)")
    if not value.isascii():
        issues.append("accented or non-ASCII characters")
    if EMAIL_RE.search(value):
        issues.append("looks like an email address (PII)")
    elif LONG_ID_RE.search(value):
        issues.append("long numeric ID (possible PII)")
    if param == "utm_medium" and normalise(value) not in ALLOWED_MEDIUMS:
        issues.append(f"medium '{value}' not in allowed list")
    return issues


def tag(url, source, medium, campaign, content=None, term=None):
    parts = urlsplit(url.strip())
    if not parts.scheme or not parts.netloc:
        raise ValueError(f"not an absolute URL: {url!r}")
    # Keep the existing query byte for byte (signed URLs, valueless flags), dropping only old UTM tags.
    kept = [s for s in parts.query.split("&") if s and unquote_plus(s.split("=", 1)[0]) not in PARAMS]
    added = []
    values = {"utm_source": source, "utm_medium": medium, "utm_campaign": campaign,
              "utm_content": content, "utm_term": term}
    warnings = []
    for p in PARAMS:
        raw = values[p]
        if not raw:
            continue
        for issue in value_issues(p, raw):
            if issue.startswith(("uppercase", "spaces", "underscores", "leading", "accented")):
                continue  # fixed by normalising
            warnings.append(f"{p}: {issue}")
        value = normalise(raw)
        if not value:
            if p in REQUIRED:
                raise ValueError(f"{p} {raw!r} is empty once normalised; use letters or digits")
            warnings.append(f"{p}: {raw!r} is empty once normalised, so it was left out")
            continue
        added.append((p, value))
    query = "&".join(kept + ([urlencode(added)] if added else []))
    return urlunsplit((parts.scheme, parts.netloc, parts.path, query, parts.fragment)), warnings


def cmd_build(a):
    try:
        url, warnings = tag(a.url, a.source, a.medium, a.campaign, a.content, a.term)
    except ValueError as e:
        sys.exit(f"error: {e}")
    print(url)
    for w in warnings:
        print(f"warning: {w}", file=sys.stderr)


def cmd_build_csv(a):
    with open(a.file, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    if not rows:
        sys.exit("error: CSV is empty")
    fields = list(rows[0].keys()) + ["tagged_url", "warnings"]
    out = csv.DictWriter(sys.stdout, fieldnames=fields)
    out.writeheader()
    for i, r in enumerate(rows, start=2):
        try:
            url, warnings = tag(r.get("url", ""), r.get("source", ""), r.get("medium", ""),
                                r.get("campaign", ""), r.get("content"), r.get("term"))
            missing = [k for k in ("source", "medium", "campaign") if not (r.get(k) or "").strip()]
            warnings += [f"missing {k}" for k in missing]
        except ValueError as e:
            url, warnings = "", [str(e)]
        r["tagged_url"] = url
        r["warnings"] = "; ".join(warnings)
        out.writerow(r)
        if warnings:
            print(f"row {i}: " + "; ".join(warnings), file=sys.stderr)


def report_collisions(values_by_param):
    found = False
    for param, counter in values_by_param.items():
        groups = defaultdict(dict)
        for value, visits in counter.items():
            groups[collision_key(value)][value] = visits
        for variants in groups.values():
            if len(variants) > 1:
                found = True
                canonical = normalise(max(variants, key=lambda v: variants[v]))
                listing = ", ".join(f"'{v}' ({n})" if n else f"'{v}'" for v, n in
                                    sorted(variants.items(), key=lambda kv: -kv[1]))
                print(f"COLLISION {param}: {listing} -> use '{canonical}'")
    return found


def cmd_lint(a):
    with open(a.file, encoding="utf-8") as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith("#")]
    site = a.on_site.lower().lstrip(".") if a.on_site else None
    values = defaultdict(lambda: defaultdict(int))
    problems = 0
    for url in urls:
        parts = urlsplit(url)
        q = dict(parse_qsl(parts.query, keep_blank_values=True))
        issues = []
        tagged = any(p in q for p in PARAMS)
        host = parts.netloc.lower()
        if site and tagged and (host == site or host.endswith("." + site)):
            issues.append("internal link carries UTMs (overwrites the real source)")
        if tagged:
            issues += [f"missing {p}" for p in REQUIRED if not q.get(p)]
            for p in PARAMS:
                if q.get(p):
                    values[p][q[p]] += 1
                    issues += [f"{p}: {i}" for i in value_issues(p, q[p])]
        elif not site:
            issues.append("untagged")  # links on your own pages don't need tags
        if issues:
            problems += 1
            print(f"{url}\n  - " + "\n  - ".join(issues))
    collided = report_collisions(values)
    print(f"\n{len(urls)} URLs checked, {problems} with issues" + (", collisions found" if collided else ""))


def cmd_lint_values(a):
    values = defaultdict(lambda: defaultdict(int))
    with open(a.file, newline="", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            param = (r.get("param") or "").strip()
            if param and not param.startswith("utm_"):
                param = "utm_" + param
            value = r.get("value") or ""
            try:
                visits = int(float(r.get("visits") or 0))
            except ValueError:
                visits = 0
            if param and value:
                values[param][value] += visits
    total_issues = 0
    for param, counter in values.items():
        for value, visits in sorted(counter.items(), key=lambda kv: -kv[1]):
            issues = value_issues(param, value)
            if issues:
                total_issues += 1
                print(f"{param}='{value}'" + (f" ({visits} visits)" if visits else "") + ": " + "; ".join(issues))
    report_collisions(values)
    print(f"\n{sum(len(c) for c in values.values())} values checked, {total_issues} with issues")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    b = sub.add_parser("build")
    b.add_argument("url")
    b.add_argument("--source", required=True)
    b.add_argument("--medium", required=True)
    b.add_argument("--campaign", required=True)
    b.add_argument("--content")
    b.add_argument("--term")
    b.set_defaults(fn=cmd_build)
    bc = sub.add_parser("build-csv")
    bc.add_argument("file")
    bc.set_defaults(fn=cmd_build_csv)
    l = sub.add_parser("lint")
    l.add_argument("file")
    l.add_argument("--on-site", help="the URLs were collected from pages on this domain; flags tagged internal links")
    l.set_defaults(fn=cmd_lint)
    lv = sub.add_parser("lint-values")
    lv.add_argument("file")
    lv.set_defaults(fn=cmd_lint_values)
    a = ap.parse_args()
    a.fn(a)


if __name__ == "__main__":
    main()
