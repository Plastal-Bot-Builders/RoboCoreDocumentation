#!/usr/bin/env python3
"""Puts the app in web/ on the internet with GitHub Pages.

    python3 tools/publish_pages.py           dry run: lists what would change on the site
    python3 tools/publish_pages.py --push    commits it to the gh-pages branch and pushes

The site: https://plastal-bot-builders.github.io/RoboCoreDocumentation/wheel-leg/

How it is kept safe: the RoboCore repository is private, and GitHub Pages is set to publish its gh-pages branch only,
never main. That branch holds nothing but what the site serves: this app's web/ folder under wheel-leg/, a page at
the top that sends visitors there, and an empty .nojekyll file. This script is the only thing that writes to it.

A page from the internet (https) cannot talk to the real robot's hotspot: phone browsers block that. So the site
runs the simulated robot only. The real robot serves its own copy of the app at http://192.168.4.1.
"""
import pathlib
import shutil
import subprocess
import sys
import tempfile

APP = pathlib.Path(__file__).resolve().parent.parent
REMOTE = "https://github.com/Plastal-Bot-Builders/RoboCoreDocumentation.git"
BRANCH = "gh-pages"
FOLDER = "wheel-leg"
TOP = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="robots" content="noindex">
<meta http-equiv="refresh" content="0; url=wheel-leg/">
<title>RoboCore Wheel-Leg</title>
</head>
<body><p><a href="wheel-leg/">RoboCore Wheel-Leg app</a></p></body>
</html>
"""


def git(*args, cwd=None, quiet=False):
    done = subprocess.run(["git", *args], cwd=cwd, capture_output=True, text=True)
    if done.returncode and not quiet:
        sys.exit(f"git {' '.join(args)} failed:\n{done.stderr.strip()}")
    return done


def main():
    push = "--push" in sys.argv[1:]
    web = APP / "web"
    if not (web / "index.html").exists() or not (web / "model.bin").exists():
        sys.exit("web/index.html or web/model.bin is missing")
    with tempfile.TemporaryDirectory() as work:
        site = pathlib.Path(work) / "site"
        if git("ls-remote", "--exit-code", "--heads", REMOTE, BRANCH, quiet=True).returncode == 0:
            git("clone", "--quiet", "--depth", "1", "--branch", BRANCH, REMOTE, str(site))
        else:                                           # the first time: a branch with no history of its own
            site.mkdir()
            git("init", "--quiet", "--initial-branch", BRANCH, cwd=site)
            git("remote", "add", "origin", REMOTE, cwd=site)
        target = site / FOLDER
        if target.exists():
            shutil.rmtree(target)
        shutil.copytree(web, target, ignore=shutil.ignore_patterns(".DS_Store"))
        (site / ".nojekyll").write_text("")
        (site / "index.html").write_text(TOP)
        git("add", "--all", cwd=site)
        changed = git("status", "--short", cwd=site).stdout.strip()
        if not changed:
            print("Nothing to publish: the site already has this version.")
            return
        print(changed)
        if not push:
            print("\nDry run. Add --push to publish.")
            return
        git("commit", "--quiet", "-m", "Wheel-leg app: publish web/", cwd=site)
        git("push", "--quiet", "origin", f"HEAD:{BRANCH}", cwd=site)
        print(f"\nPublished. GitHub takes about a minute to show it at\n"
              f"https://plastal-bot-builders.github.io/RoboCoreDocumentation/{FOLDER}/")


if __name__ == "__main__":
    main()
