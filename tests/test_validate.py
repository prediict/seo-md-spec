"""Run: python tests/test_validate.py"""

import glob
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

from seomd.validate import validate_text  # noqa: E402
from seomd.yamlite import YamlError, load  # noqa: E402


def read(name):
    with open(os.path.join(ROOT, "examples", name), encoding="utf-8") as fh:
        return fh.read()


def codes(text, level="error"):
    return {i.code for i in validate_text(text) if i.level == level}


def mutate(name, old, new):
    text = read(name)
    assert old in text, "fixture anchor not found: %r" % old
    return text.replace(old, new, 1)


CASES = [
    # (description, file, old, new, expected error code)
    ("no front matter", "wordpress-metadata.fr.md", "---\nspec", "spec", "front-matter.missing"),
    ("unknown version", "wordpress-metadata.fr.md", 'spec: "0.1"', 'spec: "9.0"', "spec.version"),
    ("bad id", "wordpress-metadata.fr.md", "id: debouchage-laval-metas", "id: Debouchage Laval", "id.format"),
    ("bad cms", "wordpress-metadata.fr.md", "cms: wordpress", "cms: frontpage", "cms.enum"),
    ("bad action", "wordpress-metadata.fr.md", "action: metadata", "action: magic", "action.enum"),
    ("target off site", "wordpress-metadata.fr.md",
     "url: https://www.plomberie-riviere.example/services", "url: https://other.example/services", "target.url"),
    ("missing period", "wordpress-metadata.fr.md", "  period: 2026-09-01/2026-11-30\n", "", "evidence.period"),
    ("reversed period", "wordpress-metadata.fr.md", "period: 2026-09-01/2026-11-30", "period: 2026-11-30/2026-09-01", "evidence.period"),
    ("negative clicks", "wordpress-metadata.fr.md", "clicks: 14", "clicks: -3", "evidence.queries"),
    ("title too long", "wordpress-metadata.fr.md",
     "| Débouchage à Laval 24 h/24 - intervention en 1 h |",
     "| Débouchage à Laval 24 h/24, 7 jours sur 7, intervention garantie en moins d'une heure partout |", "changes.title"),
    ("meta too short", "wordpress-metadata.fr.md",
     "| Drain ou toilette bouché à Laval ? Un plombier arrive en moins d'une heure, jour et nuit, avec caméra d'inspection et prix annoncé avant de commencer. |",
     "| Débouchage rapide. |", "changes.meta"),
    ("missing Steps", "wordpress-metadata.fr.md", "## Steps", "## Etapes", "section.missing"),
    ("missing Rollback", "wordpress-metadata.fr.md", "## Rollback", "## Notes", "section.missing"),
    ("sections out of order", "wordpress-metadata.fr.md", "## Why", "## Zz", "section.missing"),
    ("acceptance not a task list", "wordpress-metadata.fr.md", "- [ ] Le code source", "- Le code source", "acceptance.list"),
    ("steps not numbered", "wix-internal-links.en.md", "1. In the Wix dashboard", "- In the Wix dashboard", "steps.list"),
    ("redirect from a 200", "wordpress-redirect.fr.md", "http_status: 404", "http_status: 200", "destructive.proof"),
    ("redirect without status", "wordpress-redirect.fr.md", "  http_status: 404\n  checked_on: 2026-12-18\n", "", "destructive.proof"),
    ("redirect without http-check", "wordpress-redirect.fr.md", "source: [http-check, search-console, crawl]", "source: [search-console, crawl]", "destructive.proof"),
    ("status without date", "wordpress-redirect.fr.md", "  checked_on: 2026-12-18\n", "", "evidence.checked_on"),
    ("content-create on existing", "webflow-content-create.fr.md", "status: to-create", "status: existing", "target.url"),
    ("to-create without slug", "webflow-content-create.fr.md", "  slug: /blog/thermopompe-grand-froid\n", "", "target.slug"),
    ("slug with capitals", "webflow-content-create.fr.md", "slug: /blog/thermopompe-grand-froid", "slug: /Blog/Thermopompe Grand Froid", "target.slug"),
    ("link to another site", "wix-internal-links.en.md",
     "| https://www.studio-lotus.example/post/breathing-for-labour |", "| https://blog.other.example/breathing |", "links.url"),
    ("invalid JSON-LD", "shopify-structured-data.en.md", '"sku": "NL-MWB-150",', '"sku": "NL-MWB-150",,', "schema.json"),
    ("JSON-LD without context", "shopify-structured-data.en.md", '"@context": "https://schema.org",\n', "", "schema.context"),
    ("structured-data without block", "shopify-structured-data.en.md", "## Structured data", "## Schema notes", "schema.missing"),
    ("changes wrong columns", "squarespace-technical.en.md", "| Element | Current | New |", "| What | Before | After |", "changes.columns"),
    ("yaml tab indent", "wordpress-metadata.fr.md", "  status: existing", "\tstatus: existing", "front-matter.yaml"),
]


def test_examples_are_valid():
    files = sorted(glob.glob(os.path.join(ROOT, "examples", "*.md")))
    assert len(files) >= 6
    for f in files:
        with open(f, encoding="utf-8") as fh:
            issues = validate_text(fh.read())
        bad = [i for i in issues if i.level == "error"]
        assert not bad, "%s: %s" % (os.path.basename(f), bad)


def test_cases():
    failures = []
    for desc, name, old, new, expected in CASES:
        got = codes(mutate(name, old, new))
        if expected is None:
            if not got:
                failures.append("%s: expected an error, got none" % desc)
        elif expected not in got:
            failures.append("%s: expected %s, got %s" % (desc, expected, sorted(got)))
    assert not failures, "\n".join(failures)


def test_section_order():
    text = read("wordpress-metadata.fr.md")
    why = text[text.index("## Why"):text.index("## Changes")]
    swapped = text.replace(why, "", 1).replace("## Steps", why + "## Steps", 1)
    assert "section.order" in codes(swapped)


def test_deindex_warns_without_gsc():
    text = mutate("wordpress-redirect.fr.md", "action: redirect", "action: deindex")
    text = text.replace("source: [http-check, search-console, crawl]", "source: [http-check, crawl]")
    text = text.replace("  period: 2026-09-01/2026-11-30\n", "")
    warn = {i.code for i in validate_text(text) if i.level == "warning"}
    assert "destructive.gsc" in warn


def test_vague_acceptance_warns():
    text = mutate("wix-internal-links.en.md", "- [ ] The three links are plain",
                  "- [ ] The page looks better\n- [ ] The three links are plain")
    warn = {i.code for i in validate_text(text) if i.level == "warning"}
    assert "acceptance.vague" in warn


def test_yamlite():
    data = load("""
a: 1
b: "x: y"   # comment
c: [one, 'two', 3]
d:
  e: true
  f: null
g:
  - query: hello
    clicks: 2
  - query: "world"
h:
- plain
- 2.5
i: {k: v, n: 4}
""")
    assert data == {"a": 1, "b": "x: y", "c": ["one", "two", 3], "d": {"e": True, "f": None},
                    "g": [{"query": "hello", "clicks": 2}, {"query": "world"}],
                    "h": ["plain", 2.5], "i": {"k": "v", "n": 4}}, data
    assert load("url: https://a.example/x#frag") == {"url": "https://a.example/x#frag"}
    assert load("d: 2026-12-19") == {"d": "2026-12-19"}
    for bad in ("a: &anchor 1", "a: 1\na: 2", "a: \"open", "a:\n    b: 1\n  c: 2"):
        try:
            load(bad)
        except YamlError:
            continue
        raise AssertionError("should fail: %r" % bad)


if __name__ == "__main__":
    tests = [(n, f) for n, f in sorted(globals().items()) if n.startswith("test_") and callable(f)]
    failed = 0
    for n, f in tests:
        try:
            f()
            print("ok  ", n)
        except AssertionError as e:
            failed += 1
            print("FAIL", n, "\n   ", e)
    print("%d/%d passed" % (len(tests) - failed, len(tests)))
    sys.exit(1 if failed else 0)
