"""Validate SEO action briefs against SPEC.md, version 0.1."""

import json
import re
from datetime import date
from urllib.parse import urlparse

from .yamlite import YamlError, load

SPEC_VERSIONS = {"0.1"}
CMS = {"wordpress", "shopify", "wix", "webflow", "squarespace", "umbraco",
       "drupal", "joomla", "static", "other"}
ACTIONS = {"metadata", "content-update", "content-create", "internal-links",
           "structured-data", "technical", "redirect", "deindex"}
DESTRUCTIVE = {"redirect", "deindex"}
SCOPES = {"element", "page", "section", "site"}
PRIORITIES = {"P1", "P2", "P3"}
EFFORTS = {"minutes", "hours", "days"}
SOURCES = {"search-console", "crawl", "http-check", "analytics", "serp", "manual"}
SECTIONS = ["Why", "Changes", "Structured data", "Internal links", "Steps",
            "Acceptance", "Rollback"]
REQUIRED_SECTIONS = {"Why", "Changes", "Steps", "Acceptance"}
KNOWN_FIELDS = {"spec", "id", "title", "site", "cms", "cms_detail", "language",
                "action", "scope", "priority", "target", "evidence", "effort",
                "depends_on", "created", "author"}

ID_RE = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LANG_RE = re.compile(r"^[a-z]{2,3}(-[A-Za-z0-9]{2,8})*$")
DATE_RE = re.compile(r"^\d{4}-\d{2}-\d{2}$")
PERIOD_RE = re.compile(r"^(\d{4}-\d{2}-\d{2})/(\d{4}-\d{2}-\d{2})$")
SLUG_RE = re.compile(r"^/[a-z0-9\-._~/%]*$")


class Issue:
    def __init__(self, level, code, message):
        self.level, self.code, self.message = level, code, message

    def as_dict(self):
        return {"level": self.level, "code": self.code, "message": self.message}

    def __repr__(self):
        return "%s %s: %s" % (self.level, self.code, self.message)


def split_front_matter(text):
    text = text.lstrip("\ufeff")
    lines = text.split("\n")
    if not lines or lines[0].strip() != "---":
        return None, text
    for i in range(1, len(lines)):
        if lines[i].strip() == "---":
            return "\n".join(lines[1:i]), "\n".join(lines[i + 1:])
    return None, text


def _is_date(v):
    if not isinstance(v, str) or not DATE_RE.match(v):
        return False
    try:
        date.fromisoformat(v)
        return True
    except ValueError:
        return False


def _origin(url):
    p = urlparse(url)
    return (p.scheme, p.netloc.lower())


def _on_site(url, site):
    return isinstance(url, str) and _origin(url) == _origin(site) and urlparse(url).scheme in ("http", "https")


def sections(body):
    """Return [(name, text)] for level-two headings, ignoring fenced code."""
    out, cur, buf, fence = [], None, [], False
    for line in body.split("\n"):
        if line.lstrip().startswith("```"):
            fence = not fence
        if not fence and line.startswith("## "):
            if cur is not None:
                out.append((cur, "\n".join(buf)))
            cur, buf = line[3:].strip(), []
        elif cur is not None:
            buf.append(line)
    if cur is not None:
        out.append((cur, "\n".join(buf)))
    return out


def _table(text):
    """First Markdown table in text: (header, rows)."""
    rows = []
    for line in text.split("\n"):
        s = line.strip()
        if s.startswith("|") and s.endswith("|"):
            rows.append([c.strip() for c in _split_cells(s[1:-1])])
        elif rows:
            break
    if len(rows) < 2 or not all(re.match(r"^:?-{3,}:?$", c) for c in rows[1]):
        return None, []
    return rows[0], rows[2:]


def _split_cells(s):
    cells, buf, code = [], [], False
    i = 0
    while i < len(s):
        ch = s[i]
        if ch == "\\" and i + 1 < len(s) and s[i + 1] == "|":
            buf.append("|")
            i += 2
            continue
        if ch == "`":
            code = not code
        if ch == "|" and not code:
            cells.append("".join(buf))
            buf = []
        else:
            buf.append(ch)
        i += 1
    cells.append("".join(buf))
    return cells


def _unwrap(cell):
    c = cell.strip()
    if len(c) >= 2 and c[0] == "`" and c[-1] == "`":
        return c[1:-1]
    return c


def _fences(text):
    return re.findall(r"```([A-Za-z0-9_+-]*)[^\n]*\n(.*?)```", text, re.S)


def validate_text(text):
    issues = []

    def err(code, msg):
        issues.append(Issue("error", code, msg))

    def warn(code, msg):
        issues.append(Issue("warning", code, msg))

    fm_text, body = split_front_matter(text)
    if fm_text is None:
        err("front-matter.missing", "the file must start with a front matter block between two '---' lines")
        return issues
    try:
        fm = load(fm_text)
    except YamlError as e:
        err("front-matter.yaml", str(e))
        return issues
    if not isinstance(fm, dict):
        err("front-matter.type", "front matter must be a mapping")
        return issues

    # ---- front matter -------------------------------------------------
    for k in ("spec", "id", "title", "site", "cms", "language", "action",
              "scope", "priority", "target", "evidence", "created"):
        if fm.get(k) in (None, ""):
            err("field.required", "missing required field '%s'" % k)
    for k in fm:
        if k not in KNOWN_FIELDS:
            warn("field.unknown", "unknown field '%s'" % k)

    spec = fm.get("spec")
    if spec is not None and str(spec) not in SPEC_VERSIONS:
        err("spec.version", "unknown spec version '%s' (known: %s)" % (spec, ", ".join(sorted(SPEC_VERSIONS))))
        return issues
    if isinstance(spec, float):
        warn("spec.type", "quote the version: spec: \"0.1\"")

    if fm.get("id") is not None and not (isinstance(fm["id"], str) and ID_RE.match(fm["id"])):
        err("id.format", "id must use lowercase letters, digits and single dashes")
    site = fm.get("site")
    site_ok = isinstance(site, str) and urlparse(site).scheme in ("http", "https") and urlparse(site).netloc
    if site is not None and not site_ok:
        err("site.format", "site must be an origin such as https://www.example.com")
    elif site_ok and urlparse(site).path not in ("", "/"):
        warn("site.path", "site should be an origin without a path")
    for key, allowed in (("cms", CMS), ("action", ACTIONS), ("scope", SCOPES),
                         ("priority", PRIORITIES), ("effort", EFFORTS)):
        v = fm.get(key)
        if v is not None and v not in allowed:
            err(key + ".enum", "%s must be one of: %s" % (key, ", ".join(sorted(allowed))))
    lang = fm.get("language")
    if lang is not None and not (isinstance(lang, str) and LANG_RE.match(lang)):
        err("language.format", "language must be a BCP 47 tag such as fr-CA or en")
    if fm.get("created") is not None and not _is_date(fm.get("created")):
        err("created.format", "created must be a date YYYY-MM-DD")
    dep = fm.get("depends_on")
    if dep is not None and not (isinstance(dep, list) and all(isinstance(d, str) and ID_RE.match(d) for d in dep)):
        err("depends_on.format", "depends_on must be a list of brief ids")

    action = fm.get("action")

    # target
    target = fm.get("target")
    new_slug = None
    if target is not None:
        if not isinstance(target, dict):
            err("target.type", "target must be a mapping")
        else:
            st = target.get("status")
            if st not in ("existing", "to-create"):
                err("target.status", "target.status must be 'existing' or 'to-create'")
            if st == "existing":
                if not target.get("url"):
                    err("target.url", "an existing target needs target.url")
                elif site_ok and not _on_site(target["url"], site):
                    err("target.url", "target.url must be an absolute URL on %s" % site)
                if action == "content-create":
                    err("target.status", "content-create needs target.status: to-create")
            if st == "to-create":
                if action in DESTRUCTIVE:
                    err("target.status", "%s cannot apply to a page that does not exist" % action)
                pu = target.get("parent_url")
                if not pu:
                    err("target.parent_url", "a page to create needs target.parent_url")
                elif site_ok and not _on_site(pu, site):
                    err("target.parent_url", "target.parent_url must be an absolute URL on %s" % site)
                slug = target.get("slug")
                if not slug:
                    err("target.slug", "a page to create needs target.slug")
                elif not (isinstance(slug, str) and SLUG_RE.match(slug)):
                    err("target.slug", "slug must be lowercase, start with '/' and contain no spaces")
                else:
                    new_slug = slug

    # evidence
    ev = fm.get("evidence")
    if ev is not None:
        if not isinstance(ev, dict):
            err("evidence.type", "evidence must be a mapping")
            ev = {}
        src = ev.get("source")
        if isinstance(src, str):
            src = [src]
        if not src:
            err("evidence.source", "evidence.source is required")
            src = []
        elif not isinstance(src, list) or any(s not in SOURCES for s in src):
            err("evidence.source", "evidence.source values must be among: %s" % ", ".join(sorted(SOURCES)))
            src = [s for s in src if s in SOURCES] if isinstance(src, list) else []
        if {"search-console", "analytics"} & set(src):
            per = ev.get("period")
            m = PERIOD_RE.match(per) if isinstance(per, str) else None
            if not m:
                err("evidence.period", "search-console or analytics evidence needs period: YYYY-MM-DD/YYYY-MM-DD")
            elif not (_is_date(m.group(1)) and _is_date(m.group(2))) or m.group(1) > m.group(2):
                err("evidence.period", "period dates are invalid or reversed")
        q = ev.get("queries")
        if q is not None:
            if not isinstance(q, list):
                err("evidence.queries", "queries must be a list")
            else:
                for i, row in enumerate(q, 1):
                    if not isinstance(row, dict) or not row.get("query"):
                        err("evidence.queries", "query %d needs at least a 'query' field" % i)
                        continue
                    for k in ("clicks", "impressions"):
                        if k in row and not (isinstance(row[k], int) and row[k] >= 0):
                            err("evidence.queries", "query %d: %s must be a non-negative integer" % (i, k))
                    if "position" in row and not (isinstance(row["position"], (int, float)) and row["position"] >= 1):
                        err("evidence.queries", "query %d: position must be a number >= 1" % i)
        hs = ev.get("http_status")
        if hs is not None:
            if not (isinstance(hs, int) and 100 <= hs <= 599):
                err("evidence.http_status", "http_status must be an HTTP status code")
            if not _is_date(ev.get("checked_on")):
                err("evidence.checked_on", "http_status needs checked_on: YYYY-MM-DD")
        if action in DESTRUCTIVE:
            if hs is None:
                err("destructive.proof", "%s needs evidence.http_status checked on a stated date" % action)
            elif action == "redirect" and hs not in (404, 410):
                err("destructive.proof", "a redirect is only allowed from a URL answering 404 or 410 (got %s)" % hs)
            if "http-check" not in src:
                err("destructive.proof", "%s needs 'http-check' in evidence.source" % action)
            if action == "deindex" and "search-console" not in src:
                warn("destructive.gsc", "deindex should show Search Console evidence that the URL earns no clicks")

    # ---- body ---------------------------------------------------------
    secs = sections(body)
    names = [n for n, _ in secs]
    by = {}
    for n, t in secs:
        if n in by and n in SECTIONS:
            err("section.duplicate", "section '%s' appears twice" % n)
        by.setdefault(n, t)
    for n in REQUIRED_SECTIONS:
        if n not in by:
            err("section.missing", "missing section '## %s'" % n)
    if action and action != "content-create" and "Rollback" not in by:
        err("section.missing", "missing section '## Rollback' (required for %s)" % action)
    known = [n for n in names if n in SECTIONS]
    if known != sorted(known, key=SECTIONS.index):
        err("section.order", "sections must follow the order: " + ", ".join(SECTIONS))
    last_known = max((i for i, n in enumerate(names) if n in SECTIONS), default=-1)
    for i, n in enumerate(names):
        if n not in SECTIONS and i < last_known:
            warn("section.unknown", "extra section '## %s' should come after Rollback" % n)

    why = by.get("Why", "")
    if "Why" in by:
        words = len(re.findall(r"\w+", why))
        if words < 15:
            warn("why.short", "'Why' should link the evidence to the change in a few sentences")

    # changes table
    if "Changes" in by:
        header, rows = _table(by["Changes"])
        if header is None:
            err("changes.table", "'Changes' must contain a table with columns Element | Current | New")
        else:
            h = [c.lower() for c in header]
            if h[:3] != ["element", "current", "new"]:
                err("changes.columns", "the 'Changes' table columns must be Element | Current | New")
            elif not rows:
                err("changes.empty", "the 'Changes' table has no rows")
            else:
                h1 = 0
                for r in rows:
                    if len(r) < 3:
                        err("changes.row", "a 'Changes' row has fewer than 3 cells")
                        continue
                    el, new = r[0].strip().lower(), _unwrap(r[2])
                    if new == "":
                        err("changes.new", "row '%s' has an empty New value" % r[0])
                    if el in ("title", "title tag", "seo title"):
                        if len(new) > 70:
                            err("changes.title", "title is %d characters (max 70)" % len(new))
                        elif len(new) > 60:
                            warn("changes.title", "title is %d characters (60 or fewer reads best)" % len(new))
                    if el in ("meta description", "description"):
                        if not 70 <= len(new) <= 160:
                            err("changes.meta", "meta description is %d characters (70 to 160)" % len(new))
                    if el == "h1":
                        h1 += 1
                    if el in ("slug", "url") and not SLUG_RE.match(new) and not (site_ok and _on_site(new, site)):
                        err("changes.slug", "slug '%s' must be lowercase, start with '/' and contain no spaces" % new)
                if h1 > 1:
                    err("changes.h1", "more than one h1 row")

    # structured data
    if "Structured data" in by:
        blocks = [b for lang_, b in _fences(by["Structured data"]) if lang_.lower() in ("json", "jsonld", "json-ld")]
        if not blocks:
            err("schema.block", "'Structured data' needs a ```json block")
        for b in blocks:
            try:
                obj = json.loads(b)
            except ValueError as e:
                err("schema.json", "JSON-LD does not parse: %s" % e)
                continue
            objs = obj if isinstance(obj, list) else [obj]
            for o in objs:
                if not isinstance(o, dict) or "@context" not in o:
                    err("schema.context", "each JSON-LD object needs @context")
    elif action == "structured-data":
        err("schema.missing", "structured-data briefs need a '## Structured data' section")

    # internal links
    if "Internal links" in by:
        header, rows = _table(by["Internal links"])
        if header is None or [c.lower() for c in header][:3] != ["from", "anchor", "to"]:
            err("links.table", "'Internal links' needs a table with columns From | Anchor | To")
        else:
            for r in rows:
                if len(r) < 3:
                    err("links.row", "an 'Internal links' row has fewer than 3 cells")
                    continue
                for col, val in (("From", _unwrap(r[0])), ("To", _unwrap(r[2]))):
                    if not ((site_ok and _on_site(val, site)) or (new_slug and val == new_slug)):
                        err("links.url", "%s '%s' must be an absolute URL on the site or the new page slug" % (col, val))
                if not _unwrap(r[1]).strip():
                    err("links.anchor", "an internal link has an empty anchor")
                elif _unwrap(r[1]).strip().lower() in ("click here", "cliquez ici", "here", "ici", "read more", "en savoir plus"):
                    warn("links.anchor", "anchor '%s' says nothing about the destination" % _unwrap(r[1]))
    elif action == "internal-links":
        err("links.missing", "internal-links briefs need a '## Internal links' section")

    # steps
    if "Steps" in by:
        steps = re.findall(r"^\s*\d+[.)]\s+\S", by["Steps"], re.M)
        loose = re.findall(r"^[-*+] (.+)$", by["Steps"], re.M)
        if not steps:
            err("steps.list", "'Steps' must be a numbered list")
        elif loose:
            err("steps.list", "'Steps' mixes bullets with numbered steps: '%s'" % loose[0][:60])

    # acceptance
    if "Acceptance" in by:
        checks = re.findall(r"^\s*[-*] \[[ xX]\]\s+(.+)$", by["Acceptance"], re.M)
        loose = [l for l in re.findall(r"^[-*] (.+)$", by["Acceptance"], re.M) if not re.match(r"^\[[ xX]\]\s", l)]
        if not checks:
            err("acceptance.list", "'Acceptance' must be a task list (- [ ] ...)")
        elif loose:
            err("acceptance.list", "every check must be a task item (- [ ] ...): '%s'" % loose[0][:60])
        for c in checks:
            if re.search(r"\b(looks? (better|good|nice)|improved?|optimi[sz]ed|plus beau|meilleur)\b", c, re.I) and not re.search(r"\d|https?://|`", c):
                warn("acceptance.vague", "check is not observable: '%s'" % c.strip())

    if action in DESTRUCTIVE and "Rollback" in by and len(by["Rollback"].strip()) < 20:
        err("rollback.empty", "a destructive action needs a real rollback")

    return issues


def validate_file(path):
    with open(path, encoding="utf-8") as fh:
        return validate_text(fh.read())
