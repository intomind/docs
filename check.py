"""Build the site and check it, in one command.

A documentation site rots quietly: a page drops out of the build, a link
points at something that was renamed, a heading stops being a heading
because a character changed. None of that raises an error on its own, so
it is checked here and the exit code says whether the site is sound.

The worst rot is an example that no longer works. Every name a Python
example shows is resolved against the installed library, so a rename
breaks this check rather than someone's first hour with the thing. The
JavaScript and Rust examples are not compiled here.

The site also loads nothing from anywhere else, and carries a copy of the
published JavaScript SDK for its interactive parts. Both are checked: a
page that fetched a font from a third party would tell that party who read
it, and a copy of the SDK that drifted from the published one would show
readers something the package does not do.
"""
from __future__ import annotations

import hashlib
import html
import os
import pathlib
import re
import subprocess
import sys

HERE = pathlib.Path(__file__).resolve().parent
BUILD = HERE / "build"

#: The @intomind/sdk 1.4.5 package, file by file, as npm pack puts it in the
#: tarball: every module but capture/node.js, which only Node loads, as the
#: Command Center's web page carries them (tarball sha1
#: aac80f2117e1f691242782186f328a2709c9862c).
VENDORED = HERE / "assets" / "vendor" / "intomind-sdk-1.4.5"
VENDORED_SHA256 = {
    "analysis.js": "1627eac0deab270d49f5583a431211f5381337ebeab64297750e265e25affeb5",
    "audio.js": "5f55d543e73aba13258d1aa4380d9c78fdc9d8d9a133ed0faded48b3d600aa53",
    "boundary.js": "3139bd73a625ce2f3ff06532d6f5f4cc90304c295af76b32c9b253cd93d92ca4",
    "capture/clock.js": "e3d68bd58d3fa7c191723161ae28c89d2b0e581a4216810049c884ccb3b71058",
    "capture/edf.js": "4e7e9c68fed74f07877e6d2039fba98ddf08601f87ce91d569340b4ab514b6ff",
    "capture/errors.js": "f6ff93d9899bf507ffba12de1281b0e85a08a3b5f3020d98e6e995d30bd32f89",
    "capture/export.js": "c0678740e7158bc1b6378226f4d56d20bc52403790f53e61920d4258d48861ac",
    "capture/hdf5.js": "eacc8614b8cc79b9efac189a68a85faecfbc7ac0e3b376c2f999b799569624ed",
    "capture/index.js": "c427c37862186e57dc818e337388fd3282c86eca507786edcd8555b9bb2813d2",
    "capture/kinds.js": "54b89c1dfb1bc678dc735c2309af1509d962033cd9deb3522f33b4c348a3d5bb",
    "capture/montage.js": "0f864273eb227a4f8b740614a8d8ce81e7b3c5ba2a41d55254b77a3567d02e6b",
    "capture/npy.js": "7e21cf08a9f4fe8a17786bfe848182a59ccea5e1328d82a335ef6f701486b20f",
    "capture/placement.js": "98d07298c9cfb331b6531644028fcddd8767caa6d64419e26fc206e12fd05aa1",
    "capture/pyfmt.js": "e2e7bb9c66b1b25b50bf068a3bf3e1a97617c92c337393f1aacbc964ed7ba863",
    "capture/pyjson.js": "bc8bba517a76c270c306f545ad6e4b80f1c2332d03c9fa9ede9d502d18e4225a",
    "capture/record.js": "137962e73af0de6171babff8af4c67cd8d678a1c227821a8bd9203ab771982c7",
    "capture/recording.js": "f89f16dd80d66b1c9d81c574302b9fd6128e2debe612503ef992e7ed16fb1a4c",
    "capture/unprintable.js": "fc6d2da92cfd479b084df36377b45a7a505940968d4496678853ed586e795a53",
    "capture/version.js": "4c8ed3caadd7dd5fe542bf1abbe7465374bdd079b3d056d3e630662d56f1ef90",
    "capture/zip.js": "34c049a494aff388e8fb37bb0cb85d70170ae2efa1d741ce933af042dcd2c149",
    "daisy-chain.js": "65985405128c39cb8d9db9ec20ae6100727de510babcea1a95918d7274174499",
    "digest.js": "8e357d10ea895040331d94e4327a611d58ac3fde22c3b2fee2f74a9fdb38bf47",
    "experiments.js": "37d9a2b4c6862275e49c7fd56d7bb52874b092bf174b95df704413d703354d26",
    "firmware.js": "3493969874175d5307e3a13aa96ef5abdae18b26838ba395d724105e92807601",
    "index.js": "9b76b53a02e690ae8e2e6434cbe13bc38d5cb0879bf2c7c2eced8b8267a293a1",
    "instrument.js": "1b1833cb3964d09780260ef9da6fbcebb313c9bf1c7c4ef8602d0a63a99905f9",
    "model.js": "57c55353a87003446b83214d0002408313ad5da85f7052df4a3af8d5d185ca64",
    "numeric.js": "02811abdf4fd632c60305a0e3648292564745b13e99d6ca235d4ca239c367cea",
    "placement.js": "6a6c569650e803703d6ce011efd3cced9e48799e27a845ef119a05560812a2db",
    "protocol.js": "d2601a53e980fc91b9f2d7e91965d38b0dbda01f5826f1b80ab3e51ccbb06469",
    "py.js": "b15d1dfc9b027d67bbbf13bef6816695f8ad39372d81257babaaa71c167cb405",
    "pyrandom.js": "df638d998f492a5f757338e679cae13edd7293eba61ed07bd921582c5529efa3",
    "refusal.js": "e544df2749f3dd2df5e64d7329c94f4a8ac948a9139253c2f04a257142b0d0da",
    "run.js": "4d6cd6fcde244932286297e9d9f82669fe43631a9cd4602283fbf33c5f33da47",
    "runtime.js": "fa89e680d0107ffac9c4416afdf7134eddda4549e33dab4cf72d887d0900fb8c",
    "session.js": "bbca747c58c90b2d9014d1c9d5311427c260b937dec320cc954ea5b62122e7cb",
    "settings.js": "90e2af87e0ddc1b831c0326883bbb89ab46a3a2190906a127c6a2304023526b4",
    "slot.js": "35e521dcb3eed3e903856cb5639d46d0734dc5e01d7b6da66cc615a372e29f57",
    "stats.js": "e36567a5b79d3183eae66d32f2bee0ebd674f4fb3e5d8aaffee227cfefa791b3",
    "taps.js": "0b2cac1bd6ccd597a0ce1f121dbcfbff7185b224f06bf3b78c8f2045af0820fc",
    "timebase.js": "308d5b6af89e23b59c94a367300f041cf4e98bbe80ac82fad7eab804802da478",
    "timers.js": "10d932c62fc1a3ca58910dc16baf8668540e344555311daf534cb53d20d3fe7f",
    "tones.js": "cfcbdcbaeabe7208224c577d4b6617f25f9f098c6bdd3d1ca79e2347956efd9b",
    "training.js": "2f0bc33e63a9b717f35dba8dc6440d61136785620fb80813741781e8b9098b90",
    "transfer.js": "ee5ac4b87a17e523c6b7d252b1e5bacb5e353fe551561b7c73a7ccb0d7461161",
    "web-bluetooth.js": "2fd2071c64c2a627f0d7d19026e7a0f13c7305a6c340618b3fa6f2f4a65c3709",
}


def main() -> int:
    built = subprocess.run([sys.executable, str(HERE / "build.py")], cwd=HERE)
    problems: list[str] = []
    if built.returncode != 0:
        problems.append("the build itself reported a problem")

    pages = sorted(BUILD.glob("*.html"))
    if not pages:
        problems.append("nothing was built")

    ids = {f.name: set(re.findall(r' id="([^"]+)"', f.read_text())) for f in pages}
    sitemap = (BUILD / "sitemap.xml").read_text() if (BUILD / "sitemap.xml").exists() else ""
    llms = (BUILD / "llms.txt").read_text() if (BUILD / "llms.txt").exists() else ""
    for f in pages:
        text = f.read_text()
        m = re.search(r"<main[^>]*>(.*)</main>", text, re.S)
        body = m.group(1) if m else ""
        # Code blocks are not prose and are not Markdown. A backtick or a
        # pair of asterisks inside one is the code saying what it says.
        prose = re.sub(r"<pre[^>]*>.*?</pre>", "", body, flags=re.S)
        for pattern, why in [
            (r"^\s*#{1,4} ", "a heading that was not rendered"),
            (r"\|\s*---", "a table rule that was not rendered"),
            (r"&lt;(p|h1|h2|table|code)&gt;", "a tag that was escaped instead of rendered"),
            (r"\*\*", "emphasis that was not rendered"),
            (r"`[^`]+`", "a code span that was not rendered"),
            (r"<p>\s", "a wrapped bullet rendered as a paragraph"),
        ]:
            if re.search(pattern, prose, re.M):
                problems.append(f"{f.name}: {why}")
        for href, anchor in re.findall(r'href="/?([^":#]+\.html)(?:#([^"]+))?"', text):
            if not (BUILD / href).exists():
                problems.append(f"{f.name}: links to {href}, which is not there")
            elif anchor and anchor not in ids.get(href, set()):
                problems.append(f"{f.name}: links to {href}#{anchor}, which has no such section")
        for anchor in re.findall(r'href="#([^"]+)"', text):
            if anchor not in ids[f.name] and anchor != "content":
                problems.append(f"{f.name}: links to #{anchor}, which this page does not have")
        if "<title>" not in text:
            problems.append(f"{f.name}: no title")
        if not re.search(r'<meta name="description" content="[^"]{40,}">', text):
            problems.append(f"{f.name}: no description for search engines")
        if "\u2014" in text:
            problems.append(f"{f.name}: an em dash, which the public pages do not use")
        # The pages we write keep to the house style. The contract's own
        # documents are assembled as written and keep theirs.
        if '<p class="source">' not in text:
            words = html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"<(code|pre)[^>]*>.*?</\1>", "", prose, flags=re.S)))
            if ";" in words:
                problems.append(f"{f.name}: a semicolon in the text, which the public pages do not use")
            # A product manual, not development notes: no qualifiers about
            # where a number was measured, and rates are per second.
            for pattern, why in ((r"pre-production|prototype|\bunit one\b|\bbench\b|\bour test", "development notes"),
                                 (r"\b(?:\d+|samples) a second\b", "a rate written as 'a second' rather than 'per second'")):
                if m := re.search(pattern, words, re.I):
                    problems.append(f"{f.name}: '{m.group(0)}', {why}")
        if 'class="anchor"' in text:
            problems.append(f"{f.name}: a link mark on a heading")
        # Nothing loads from another site: no script, style, font or image.
        for tag in re.findall(r"<(?:script|img|link|source|iframe|video|audio)\b[^>]*>", text):
            if 'rel="canonical"' in tag or 'rel="alternate"' in tag:
                continue
            if m := re.search(r'(?:src|href)="((?:https?:)?//[^"]+)"', tag):
                problems.append(f"{f.name}: loads {m.group(1)} from another site")
        if f.name != "404.html":
            url = "https://docs.intomind.com/" + ("" if f.name == "index.html" else f.name)
            if f"<loc>{url}</loc>" not in sitemap:
                problems.append(f"{f.name}: missing from the sitemap")
            if not (BUILD / (f.stem + ".md")).exists():
                problems.append(f"{f.name}: has no Markdown twin")
            if not f.name.startswith("protocol-1-") or f.name == "protocol-1-4.html":
                if f"/{f.stem}.md)" not in llms and f.name != "index.html" or (f.name == "index.html" and "/index.md)" not in llms):
                    problems.append(f"{f.name}: missing from llms.txt")

    problems += names_that_do_not_exist()
    problems += vendored_copy_drifted()
    for asset in sorted((BUILD / "assets").rglob("*")):
        if asset.suffix not in (".css", ".js") or "vendor" in asset.parts:
            continue
        for m in re.finditer(r"url\(\s*['\"]?(?:https?:)?//|(?:fetch|import)\s*\(?\s*['\"](?:https?:)?//|from\s+['\"](?:https?:)?//",
                             asset.read_text()):
            problems.append(f"{asset.relative_to(BUILD)}: loads from another site: {m.group(0)}")

    problems += names_that_must_not_appear(pages)
    problems += gate_blind_spots()

    print("-" * 52)
    if problems:
        print(f"{len(problems)} problems:")
        for p in problems:
            print(f"  {p}")
        return 1
    print(f"{len(pages)} pages, every link resolves, nothing unreleased is named")
    return 0


#: Patterns that give nothing away by being written down. The first holds
#: for the built pages only, whose links must stay inside the site.
PAGES_ONLY = [(r"\.\./\.\.", "a path outside the site")]
PUBLIC = [
    (r"(?i)[\w.+-]+@gmail\.com", "a personal address"),
    (r"(?i)/home/[a-z]", "a path on somebody's machine"),
]


def private_words() -> list[tuple[str, str, str]]:
    """What nothing published may name: unreleased devices and projects,
    part numbers, register names, people, private repositories.

    These are themselves what they protect, so they are not written here:
    they live on the maintainers' machines, in the file
    INTOMIND_PRIVATE_WORDS names or ~/.config/intomind/private-words.tsv,
    one pattern per line, then what it is, "fold" or "exact", and an
    example the check must catch, separated by tabs. Without the file the
    check fails and says why: a check that quietly does not run is not a
    check. Returns (pattern with its case flag, what it is, example)."""
    path = pathlib.Path(os.environ.get("INTOMIND_PRIVATE_WORDS",
                                       "~/.config/intomind/private-words.tsv")).expanduser()
    if not path.is_file():
        raise SystemExit(f"the private word list is not on this machine ({path}), so what "
                         "this site may publish cannot be checked. Set INTOMIND_PRIVATE_WORDS to it.")
    out = []
    for line in path.read_text().splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        pattern, why, case, example = line.split("\t")
        out.append(((("(?i)" if case == "fold" else "") + pattern), why, example))
    return out


#: The wire field is spelled this way in the contract every
#: implementation is held to, so it is our word and not a borrowed one.
#: Renaming it would change the contract and hide nothing: the gain
#: ladder and the converter width say as much to a reader who is looking.
#: Listed so the choice is deliberate rather than an oversight.
ALLOWED = [re.compile(r"loff_statp", re.I)]


def _hits(text: str, patterns) -> list[str]:
    out = []
    for pattern, why in patterns:
        for m in re.finditer(pattern, text):
            if any(a.fullmatch(m.group(0)) for a in ALLOWED):
                continue
            out.append(f"names {m.group(0)}, which is {why}")
    return sorted(set(out))


def names_that_must_not_appear(pages) -> list[str]:
    """Every banned name, in every built page and every tracked file.

    The built HTML is read because what is served is what matters and a
    page can be assembled from somewhere else (see `ASSEMBLED` in the
    build). The tracked files are read because the repository is
    published too: a path in the build script is as public as a page.
    """
    private = [(p, w) for p, w, _e in private_words()]
    problems: list[str] = []
    for f in pages:
        for hit in _hits(f.read_text(), PAGES_ONLY + PUBLIC + private):
            problems.append(f"{f.name}: {hit}")
    listed = subprocess.run(["git", "ls-files"], cwd=HERE, capture_output=True, text=True, check=True).stdout.split()
    for name in listed:
        try:
            text = (HERE / name).read_text()
        except (UnicodeDecodeError, FileNotFoundError):
            continue
        # This file writes the public patterns down, so it is held to the
        # private words alone, which it never writes.
        patterns = private if name == "check.py" else PUBLIC + private
        for hit in _hits(text, patterns):
            problems.append(f"{name}: {hit}")
    return problems


def vendored_copy_drifted() -> list[str]:
    """The site's copy of the SDK, byte for byte the published one."""
    problems = []
    found = {str(p.relative_to(VENDORED)) for p in VENDORED.rglob("*.js")}
    if found != set(VENDORED_SHA256):
        problems.append(f"the vendored SDK holds {sorted(found)}, not {sorted(VENDORED_SHA256)}")
    for name, want in VENDORED_SHA256.items():
        path = VENDORED / name
        if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest() != want:
            problems.append(f"the vendored SDK's {name} is not the published file")
    return problems


def gate_blind_spots() -> list[str]:
    """A gate never seen to fail is not a gate: every private pattern must
    catch its own example."""
    problems = []
    for pattern, why, example in private_words():
        if not re.search(pattern, example):
            problems.append(f"the pattern for {why} does not catch its own example {example!r}")
    return problems


def names_that_do_not_exist() -> list[str]:
    """Every dotted name a Python example shows, resolved for real.

    An example is a promise. A name that moved, or a keyword argument that
    became positional, costs a reader their first hour and costs us their
    trust, and neither shows up in a link check.
    """
    problems: list[str] = []
    try:
        import intomind  # noqa: F401
    except ImportError:
        return ["the instrument library is not installed, so no example was checked"]

    import importlib

    checked = 0
    for page in sorted((HERE / "pages").glob("*.md")):
        text = page.read_text()
        for block in re.findall(r"```python\n(.*?)```", text, re.S):
            for module, rest in re.findall(
                    r"\b(intomind(?:\.\w+)*)\b(?:\s+import\s+([\w, ]+))?", block):
                try:
                    m = importlib.import_module(module)
                except Exception as e:
                    problems.append(f"{page.name}: {module} does not import ({e})")
                    continue
                checked += 1
                for name in (rest or "").replace(" ", "").split(","):
                    if name and not hasattr(m, name):
                        problems.append(f"{page.name}: {module} has no {name}")
                    elif name:
                        checked += 1
            # Attribute chains off a module this page imported.
            for owner, attr in re.findall(r"\b(\w+)\.(\w+)\(", block):
                mod = f"intomind.{owner}"
                if f"import {owner}" not in block and f"from intomind import" not in block:
                    continue
                try:
                    m = importlib.import_module(mod)
                except Exception:
                    continue
                if not hasattr(m, attr):
                    problems.append(f"{page.name}: {mod} has no {attr}()")
                else:
                    checked += 1
    if not checked:
        problems.append("no example name was checked, so this gate proves nothing")
    return problems


if __name__ == "__main__":
    sys.exit(main())
