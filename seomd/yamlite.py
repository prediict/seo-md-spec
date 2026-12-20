"""A small YAML subset reader for brief front matter.

Supported: block mappings, block lists (of scalars or of mappings),
flow lists of scalars ([a, b]), flow mappings of scalars ({a: 1, b: 2}),
plain, single- and double-quoted scalars, integers, floats, true/false,
null and comments. Anchors, tags, multi-line scalars and documents
separators are not supported and raise YamlError.
"""

import re


class YamlError(ValueError):
    pass


_INT = re.compile(r"^[-+]?\d+$")
_FLOAT = re.compile(r"^[-+]?(\d+\.\d*|\.\d+|\d+)([eE][-+]?\d+)?$")


def _strip_comment(line):
    out, quote = [], None
    for i, ch in enumerate(line):
        if quote:
            out.append(ch)
            if ch == quote and (quote == "'" or line[i - 1] != "\\"):
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch == "#" and (i == 0 or line[i - 1] in " \t"):
            break
        out.append(ch)
    return "".join(out).rstrip()


def _split_flow(text):
    parts, depth, quote, buf = [], 0, None, []
    for ch in text:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
        elif ch in "[{":
            depth += 1
        elif ch in "]}":
            depth -= 1
        elif ch == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
            continue
        buf.append(ch)
    if "".join(buf).strip():
        parts.append("".join(buf).strip())
    return parts


def scalar(text):
    text = text.strip()
    if text == "":
        return None
    if text[0] == '"':
        if len(text) < 2 or text[-1] != '"':
            raise YamlError("unterminated string: " + text)
        body = text[1:-1]
        return (body.replace('\\"', '"').replace("\\n", "\n")
                .replace("\\t", "\t").replace("\\\\", "\\"))
    if text[0] == "'":
        if len(text) < 2 or text[-1] != "'":
            raise YamlError("unterminated string: " + text)
        return text[1:-1].replace("''", "'")
    if text[0] == "[":
        if text[-1] != "]":
            raise YamlError("unterminated list: " + text)
        return [scalar(p) for p in _split_flow(text[1:-1])]
    if text[0] == "{":
        if text[-1] != "}":
            raise YamlError("unterminated mapping: " + text)
        out = {}
        for p in _split_flow(text[1:-1]):
            k, sep, v = p.partition(":")
            if not sep:
                raise YamlError("bad flow mapping entry: " + p)
            out[scalar(k)] = scalar(v)
        return out
    if text[0] in "&*!|>":
        raise YamlError("unsupported YAML feature: " + text)
    low = text.lower()
    if low in ("true", "yes"):
        return True
    if low in ("false", "no"):
        return False
    if low in ("null", "~"):
        return None
    if _INT.match(text):
        return int(text)
    if _FLOAT.match(text):
        return float(text)
    return text


def _key_value(content, lineno):
    # key: value, where key may be quoted
    if content[0] in "\"'":
        q = content[0]
        end = content.find(q, 1)
        if end < 0:
            raise YamlError("line %d: unterminated key" % lineno)
        key = content[1:end]
        rest = content[end + 1:].lstrip()
        if not rest.startswith(":"):
            raise YamlError("line %d: expected ':' after key" % lineno)
        return key, rest[1:].strip()
    m = re.match(r"^([^:#]+?):(\s+(.*))?$", content)
    if not m:
        raise YamlError("line %d: expected 'key: value'" % lineno)
    return m.group(1).strip(), (m.group(3) or "").strip()


def load(text):
    lines = []
    for n, raw in enumerate(text.splitlines(), 1):
        if "\t" in raw[: len(raw) - len(raw.lstrip())]:
            raise YamlError("line %d: tabs are not allowed for indentation" % n)
        line = _strip_comment(raw)
        if line.strip() == "":
            continue
        if line.strip() in ("---", "..."):
            raise YamlError("line %d: document markers are not allowed" % n)
        lines.append((len(line) - len(line.lstrip(" ")), line.strip(), n))
    if not lines:
        return {}
    value, pos = _block(lines, 0, lines[0][0])
    if pos != len(lines):
        raise YamlError("line %d: unexpected indentation" % lines[pos][2])
    return value


def _block(lines, pos, indent):
    if lines[pos][1].startswith("- ") or lines[pos][1] == "-":
        return _list(lines, pos, indent)
    return _map(lines, pos, indent)


def _map(lines, pos, indent):
    out = {}
    while pos < len(lines):
        ind, content, n = lines[pos]
        if ind < indent:
            break
        if ind > indent:
            raise YamlError("line %d: unexpected indentation" % n)
        if content.startswith("- "):
            raise YamlError("line %d: list item where a key was expected" % n)
        key, rest = _key_value(content, n)
        if key in out:
            raise YamlError("line %d: duplicate key '%s'" % (n, key))
        pos += 1
        if rest == "":
            if pos < len(lines) and lines[pos][0] > ind:
                out[key], pos = _block(lines, pos, lines[pos][0])
            elif pos < len(lines) and lines[pos][0] == ind and lines[pos][1].startswith("- "):
                out[key], pos = _list(lines, pos, ind)
            else:
                out[key] = None
        else:
            out[key] = scalar(rest)
    return out, pos


def _list(lines, pos, indent):
    out = []
    while pos < len(lines):
        ind, content, n = lines[pos]
        if ind < indent or not (content.startswith("- ") or content == "-"):
            break
        if ind > indent:
            raise YamlError("line %d: unexpected indentation" % n)
        item = content[1:].strip()
        pos += 1
        if item == "":
            if pos < len(lines) and lines[pos][0] > ind:
                val, pos = _block(lines, pos, lines[pos][0])
                out.append(val)
            else:
                out.append(None)
            continue
        is_map = (re.match(r"^[^\"'\[{][^:]*:(\s|$)", item)
                  or re.match(r"^\"[^\"]*\"\s*:(\s|$)", item))
        if is_map:
            # first key of a mapping inside a list item
            child_indent = ind + 2
            sub = [(child_indent, item, n)]
            while pos < len(lines) and lines[pos][0] >= child_indent:
                sub.append(lines[pos])
                pos += 1
            val, used = _map(sub, 0, child_indent)
            if used != len(sub):
                raise YamlError("line %d: bad mapping in list item" % sub[used][2])
            out.append(val)
        else:
            out.append(scalar(item))
    return out, pos
