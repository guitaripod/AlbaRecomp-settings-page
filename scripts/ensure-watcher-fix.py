#!/usr/bin/env python3
"""Keep AlbaRecomp's bundled xrc_menu.c on the fixed Settings-screen predicate.

The launcher's Build unpacks runtime/xrc_menu.c from the sources embedded in
AlbaRecompLauncher_linux. That revision predates commit 18cf34d, so every Build
brings back the bug where Square and Triangle open the options page. The clang
wrapper named by the launcher runs this before compiling: it rewrites the old
predicate in place and leaves every other file alone.
"""

import os
import shlex
import sys

FIXED_CHECK = "M32(node + 0xb8u) == 9u"
UPSTREAM_FIXED_CHECK = "M32(gm + 0x984u) == 1u"
OLD_PREDICATE = (
    "\tint up = gm >= 0x10000u && gm < 0xfff00000u && M32(gm + 0x9d0u) != 0 && "
    "M32(gm + 0x154u) == 0xffff0101u, gone;"
)
NEW_PREDICATE = (
    "\tu32 node = gm >= 0x10000u && gm < 0xfff00000u ? M32(gm + 0x9d0u) : 0;\n"
    "\tint up = node >= 0x400000u && node < 0xffe00000u && "
    "M32(gm + 0x154u) == 0xffff0101u && M32(node + 0xb8u) == 9u, gone;"
)


def launcher_root() -> str:
    custom = os.environ.get("ALBA_RECOMP_TREE")
    if custom:
        return os.path.realpath(os.path.expanduser(custom))
    return os.path.realpath(os.path.expanduser("~/.local/share/ff13-2-launcher"))


def expanded_arguments(arguments: list[str]) -> list[str]:
    expanded: list[str] = []
    for argument in arguments:
        if not argument.startswith("@"):
            expanded.append(argument)
            continue
        try:
            with open(argument[1:], encoding="utf-8", errors="surrogateescape") as response:
                expanded.extend(shlex.split(response.read(), comments=False))
        except OSError:
            expanded.append(argument)
    return expanded


def watched_source(arguments: list[str]) -> str | None:
    wanted = os.path.join(launcher_root(), "src", "runtime", "xrc_menu.c")
    for argument in expanded_arguments(arguments):
        if not argument.endswith("xrc_menu.c"):
            continue
        if os.path.realpath(argument) == wanted:
            return wanted
    return None


def main() -> int:
    source = watched_source(sys.argv[1:])
    if source is None or not os.path.exists(source):
        return 0

    with open(source, encoding="utf-8", errors="surrogateescape") as handle:
        text = handle.read()

    if FIXED_CHECK in text or UPSTREAM_FIXED_CHECK in text:
        return 0

    if OLD_PREDICATE not in text:
        print(
            f"ensure-watcher-fix: {source}: the Settings-screen predicate is neither "
            "the old one nor the fixed one; the bundled source changed",
            file=sys.stderr,
        )
        return 1

    with open(source, "w", encoding="utf-8", errors="surrogateescape") as handle:
        handle.write(text.replace(OLD_PREDICATE, NEW_PREDICATE, 1))
    return 0


if __name__ == "__main__":
    sys.exit(main())
