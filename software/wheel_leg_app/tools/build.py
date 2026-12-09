#!/usr/bin/env python3
"""Packs the app in web/ into ONE html file, and into a C header the robot's firmware serves.

    python3 tools/build.py

Writes:
    dist/wheel-leg.html                     the whole app in one file (styles, script, font and logo inside)
    dist/model.bin                          the robot's 3D model, which the page fetches from beside itself
    firmware/v2_bringup/app_page.h          the page gzipped, as a byte array for the board
    firmware/v2_bringup/app_model.h         the 3D model gzipped, the same way

The 3D model (web/model.bin, made by tools/make_model.py) stays a second file: the page shows at once with a sketch
of the robot and swaps in the model when it has arrived.

The phone has no internet while it is on the robot's hotspot, so the page cannot load anything from anywhere else.

The script modules are joined without a bundler. Each file becomes a function that returns what it exports, so
names in different files cannot clash. For that the files keep to a plain style:
    import { a, b } from './file.js';        one line, named imports only
    export function / const / class NAME     at the start of a line
"""
import base64
import gzip
import hashlib
import pathlib
import re
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
WEB, DIST, FIRMWARE = ROOT / "web", ROOT / "dist", ROOT / "firmware" / "v2_bringup"
IMPORT = re.compile(r"^import \{([^}]+)\} from '\./(\w+)\.js';[ \t]*$", re.M)
EXPORT = re.compile(r"^export (?=(?:async function|function|const|class) ([\w$]+))", re.M)


def module(name, seen, order):
    """Reads js/NAME.js and the files it imports, in the order they must run."""
    if name in seen:
        return
    seen.add(name)
    text = (WEB / "js" / f"{name}.js").read_text()
    for wanted in IMPORT.finditer(text):
        module(wanted.group(2), seen, order)
    if re.search(r"^\s*(import|export)\b", IMPORT.sub("", EXPORT.sub("", text)), re.M):
        sys.exit(f"js/{name}.js has an import or export this script does not understand")
    exports = EXPORT.findall(text)

    def take(found):
        names = ", ".join(part.strip().replace(" as ", ": ") for part in found.group(1).split(","))
        return f"const {{ {names} }} = M_{found.group(2)};"

    body = EXPORT.sub("", IMPORT.sub(take, text))
    body = "\n".join(line for line in body.splitlines() if not line.lstrip().startswith("//"))
    order.append(f"const M_{name} = (() => {{\n{body}\nreturn {{ {', '.join(exports)} }};\n}})();")


def data_uri(path, kind):
    return f"data:{kind};base64,{base64.b64encode(path.read_bytes()).decode()}"


def build():
    parts = []
    module("main", set(), parts)
    script = "(() => {\n'use strict';\n" + "\n".join(parts) + "\n})();"
    script = script.replace("</script", "<\\/script")

    css = (WEB / "css" / "app.css").read_text()
    font = 'url("../brand/BarlowCondensed-700.woff2")'
    if font not in css:
        sys.exit("app.css no longer names the font file as this script expects")
    css = css.replace(font, f'url("{data_uri(WEB / "brand" / "BarlowCondensed-700.woff2", "font/woff2")}")')
    css = re.sub(r"/\*.*?\*/", "", css, flags=re.S)

    html = (WEB / "index.html").read_text()
    html, cut = re.subn(r"<!-- web-only.*?<!-- /web-only -->\n", "", html, flags=re.S)
    if cut != 1:
        sys.exit("index.html should have exactly one web-only block (the lines a web server copy adds)")
    swaps = {
        '<link rel="stylesheet" href="css/app.css">': f"<style>\n{css}</style>",
        '<script type="module" src="js/main.js"></script>': f"<script>\n{script}\n</script>",
        'src="brand/robocore.svg"': f'src="{data_uri(WEB / "brand" / "robocore.svg", "image/svg+xml")}"',
    }
    for old, new in swaps.items():
        if html.count(old) != 1:
            sys.exit(f"index.html should contain exactly one: {old}")
        html = html.replace(old, new)
    if re.search(r'(src|href)="(?!data:|#)[^"]', html):
        sys.exit("index.html still loads a file from outside the page")

    DIST.mkdir(exist_ok=True)
    (DIST / "wheel-leg.html").write_text(html)
    check = DIST / "bundle-check.js"
    check.write_text(script)
    done = subprocess.run(["node", "--check", str(check)], capture_output=True, text=True)
    check.unlink()
    if done.returncode:
        sys.exit("The joined script does not parse:\n" + done.stderr)

    model = WEB / "model.bin"
    if not model.exists():
        sys.exit("web/model.bin is missing: run tools/make_model.py first")
    (DIST / "model.bin").write_bytes(model.read_bytes())
    FIRMWARE.mkdir(parents=True, exist_ok=True)
    print(f"dist/wheel-leg.html              {len(html.encode()) / 1024:6.1f} kB")
    print(f"dist/model.bin                   {model.stat().st_size / 1024:6.1f} kB")
    header("app_page.h", "APP_PAGE", html.encode(), "The wheel-leg phone app as one gzipped page. Made by tools/build.py from web/")
    header("app_model.h", "APP_MODEL", model.read_bytes(), "The robot's 3D model for the phone app, gzipped. Made by tools/build.py from web/model.bin")


def header(file, name, content, what):
    """Writes bytes into the firmware folder as a gzipped C array with a tag that changes when the content does."""
    packed = gzip.compress(content, compresslevel=9, mtime=0)
    tag = hashlib.sha1(packed).hexdigest()[:12]
    rows = [",".join(f"0x{b:02x}" for b in packed[i:i + 32]) for i in range(0, len(packed), 32)]
    (FIRMWARE / file).write_text(
        f"// {what}: do not edit by hand.\n"
        "#pragma once\n#include <stddef.h>\n#include <stdint.h>\n\n"
        f'constexpr char {name}_ETAG[] = "\\"{tag}\\"";\n'
        f"constexpr size_t {name}_GZ_LEN = {len(packed)};\n"
        f"const uint8_t {name}_GZ[] = {{\n" + ",\n".join(rows) + "\n};\n")
    print(f"firmware/v2_bringup/{file:13s}{len(packed) / 1024:6.1f} kB gzipped, tag {tag}")


if __name__ == "__main__":
    build()
