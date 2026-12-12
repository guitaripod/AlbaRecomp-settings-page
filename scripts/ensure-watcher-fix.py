#!/usr/bin/env python3
"""Keep AlbaRecomp's bundled runtime sources on the fixes the bundle lacks.

The launcher's Build unpacks runtime/*.c from the sources embedded in
AlbaRecompLauncher_linux, so a local fix is gone after every Build. The clang
wrapper named by the launcher runs this before compiling: it rewrites each
watched file in place when it still holds the old code and leaves every other
file alone.

- xrc_menu.c: the Settings-screen predicate (commit 18cf34d); the old one let
  Square and Triangle open the options page.
- hle_dinput.c: LB + RB opens the page only once both are held for
  PAD_MENU_HOLD_MS; the instant combo fired on the Mog throw in the field.
"""

import os
import shlex
import sys
from dataclasses import dataclass


@dataclass(frozen=True)
class Rewrite:
    name: str
    fixed_markers: tuple[str, ...]
    old: str
    new: str


MENU_REWRITE = Rewrite(
    name="the Settings-screen predicate",
    fixed_markers=("M32(node + 0xb8u) == 9u", "M32(gm + 0x984u) == 1u"),
    old=(
        "\tint up = gm >= 0x10000u && gm < 0xfff00000u && M32(gm + 0x9d0u) != 0 && "
        "M32(gm + 0x154u) == 0xffff0101u, gone;"
    ),
    new=(
        "\tu32 node = gm >= 0x10000u && gm < 0xfff00000u ? M32(gm + 0x9d0u) : 0;\n"
        "\tint up = node >= 0x400000u && node < 0xffe00000u && "
        "M32(gm + 0x154u) == 0xffff0101u && M32(node + 0xb8u) == 9u, gone;"
    ),
)

PAD_COMBO_REWRITE = Rewrite(
    name="the LB + RB hold",
    fixed_markers=("PAD_MENU_HOLD_MS",),
    old=(
        "\tstatic unsigned char both[NPAD];\n"
        "\tint open;\n"
        "\tif (slot < 0 || slot >= NPAD) slot = 0;\n"
        "\tif (!(lb && rb)) { both[slot] = 0; return 0; }\n"
        "\tif (both[slot]) return 0;\n"
        "\tboth[slot] = 1;\n"
        "\topen = xrc_menu_is_open();\n"
    ),
    new=(
        "\tenum { PAD_MENU_HOLD_MS = 600 };\n"
        "\tstatic unsigned char both[NPAD];\n"
        "\tstatic long long held_since[NPAD];\n"
        "\tstruct timespec ts;\n"
        "\tlong long now;\n"
        "\tint open;\n"
        "\tif (slot < 0 || slot >= NPAD) slot = 0;\n"
        "\tif (!(lb && rb)) { both[slot] = 0; held_since[slot] = 0; return 0; }\n"
        "\tif (both[slot]) return 0;\n"
        "\topen = xrc_menu_is_open();\n"
        "\tclock_gettime(CLOCK_MONOTONIC, &ts);\n"
        "\tnow = (long long)ts.tv_sec * 1000 + ts.tv_nsec / 1000000 + 1;\n"
        "\tif (!held_since[slot]) held_since[slot] = now;\n"
        "\tif (!open && now - held_since[slot] < PAD_MENU_HOLD_MS) return 0;\n"
        "\tboth[slot] = 1;\n"
    ),
)

WATCHED = {
    "xrc_menu.c": MENU_REWRITE,
    "hle_dinput.c": PAD_COMBO_REWRITE,
}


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


def watched_sources(arguments: list[str]) -> list[tuple[str, Rewrite]]:
    runtime = os.path.join(launcher_root(), "src", "runtime")
    found: list[tuple[str, Rewrite]] = []
    for argument in expanded_arguments(arguments):
        rewrite = WATCHED.get(os.path.basename(argument))
        if rewrite is None:
            continue
        wanted = os.path.join(runtime, os.path.basename(argument))
        if os.path.realpath(argument) == wanted and os.path.exists(wanted):
            found.append((wanted, rewrite))
    return found


def apply(source: str, rewrite: Rewrite) -> bool:
    with open(source, encoding="utf-8", errors="surrogateescape") as handle:
        text = handle.read()

    if any(marker in text for marker in rewrite.fixed_markers):
        return True

    if rewrite.old not in text:
        print(
            f"ensure-watcher-fix: {source}: {rewrite.name} is neither the old code "
            "nor the fixed one; the bundled source changed",
            file=sys.stderr,
        )
        return False

    with open(source, "w", encoding="utf-8", errors="surrogateescape") as handle:
        handle.write(text.replace(rewrite.old, rewrite.new, 1))
    return True


def main() -> int:
    ok = True
    for source, rewrite in watched_sources(sys.argv[1:]):
        ok = apply(source, rewrite) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
