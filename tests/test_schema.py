"""Check that the JSON schema and the validator agree on the examples.

Needs the jsonschema package (pip install jsonschema). Run: python tests/test_schema.py
"""

import glob
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)

import jsonschema  # noqa: E402

from seomd.validate import split_front_matter  # noqa: E402
from seomd.yamlite import load  # noqa: E402

with open(os.path.join(ROOT, "schema", "brief.schema.json"), encoding="utf-8") as fh:
    SCHEMA = json.load(fh)
jsonschema.Draft202012Validator.check_schema(SCHEMA)
V = jsonschema.Draft202012Validator(SCHEMA)


def front(path):
    with open(path, encoding="utf-8") as fh:
        return load(split_front_matter(fh.read())[0])


def errors(data):
    return list(V.iter_errors(data))


ok = 0
for f in sorted(glob.glob(os.path.join(ROOT, "examples", "*.md"))):
    e = errors(front(f))
    assert not e, "%s: %s" % (os.path.basename(f), [x.message for x in e])
    ok += 1

redirect = front(os.path.join(ROOT, "examples", "wordpress-redirect.fr.md"))
for change, label in (
    (lambda d: d["evidence"].__setitem__("http_status", 200), "redirect from 200"),
    (lambda d: d["evidence"].pop("checked_on"), "status without date"),
    (lambda d: d["evidence"].__setitem__("source", ["crawl"]), "redirect without http-check"),
    (lambda d: d.__setitem__("cms", "frontpage"), "bad cms"),
):
    d = json.loads(json.dumps(redirect))
    change(d)
    assert errors(d), "schema accepted: " + label

create = front(os.path.join(ROOT, "examples", "webflow-content-create.fr.md"))
d = json.loads(json.dumps(create))
d["target"].pop("slug")
assert errors(d), "schema accepted a page to create without slug"

print("schema ok: %d examples valid, 5 invalid variants rejected" % ok)
