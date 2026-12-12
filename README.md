# AlbaRecomp: the options page, in FINAL FANTASY XIII-2's own look

The in-game options menu is the game's Settings screen remade: the black of its menus, its light rules and the HELP
line above them, the banded rows with their slanted edge, the pointing hand, the pad's own button glyphs in the
footer, and behind it all the clockwork disc of the game's logo and menus, faint. Every picture is the game's own,
decoded at the first frame from the player's install (`XRC_HD_DIR/hd_textures/gui_resident`: `wfnt18`/`wfnt28`,
`cursor001`, `button_set01`, `001`) and never shipped; only the font metrics are in the source. What is new is what
the game's screen never had: every option on one page in two columns, a switch for each ON/OFF, a slider for each
number with its value, the chosen option's explanation in the HELP line, and a themed icon per option and section
(the section's colour: display blue, graphics violet, audio green, controls amber, cutscenes cyan, boosters red).
Everything is drawn in the engine's own code at the back buffer's resolution, so it stays sharp at 4K. The rows,
values and keys are the launcher's Game Options, live, still written back to `AlbaRecomp.cfg`.

**It opens where the game's own Settings screen does**: the pause menu -> **Settings**, and the
page takes that screen's place over it, opaque. Close it (`B` / Esc / a right-click outside the rows) and the game's
own Settings screen is what is left. `F1` still opens the page over the live game, dimmed.

**The mouse works**: the game's hand follows the pointer (the system cursor is hidden while the page is up), hover
picks the row, a click on the row's name only picks it, the switch or the value changes, a slider is dragged, and a
right click goes back. The keyboard (`PgUp` / `PgDn` jump a section) and the pad (`LB` / `RB` jump a section, `A`
changes, `B` closes) work too. The sheets are read at the first frame and the page is drawn before the game's first
Settings frame, so the old box never shows first.

![the page, 4K](docs/settings-page-4k.png)

![the page over the game's own Settings screen](docs/settings-page-settings-screen.png)

## The entry

The game's Settings screen is seen in the GUI manager: `[0x514de0c] + 0x9d0` is the in-game menu's window node,
`+0x154` the window's mode (`0xffff0101` on a system window -- the Settings screen, but the item and map screens too;
`0xffff0100` on the Main Menu and its own screens) and the node's `+0xb8` the screen's id (9 the Settings screen, 6 the
Inventory, 7 the Datalog, 0 the Main Menu; measured from memory dumps). Only all three together open the page in its
place; closing the page leaves that screen behind, and only once it is closed does the next Settings open the page
again. While the page is up the controller is the page's (up/down/left/right/confirm/back)
and the game's screen behind gets a neutral one, with a short release lock after closing so the `B` that closed the
page does not also close the screen behind it.

## What it draws

| part | what |
|---|---|
| backdrop | the game's black, the clockwork disc (`001.dds`) faint in it, a pink glow low left and a blue one high right; over the live game the picture shows through, dimmed |
| head | `HELP` and the chosen option's explanation, the game's double rule, `Settings` centred under it, underlined |
| sections | a small-caps heading in the section's colour with its icon and a rule; two columns of consecutive sections, balanced by row count (three if the rows would get smaller than 21 design px) |
| rows | the game's band: a light line on top, a steel-to-black gradient with a slanted edge; the chosen one lit, with the game's pointing hand and a pink-to-violet line under it |
| controls | silver-rimmed switch (ON/OFF), slider with its value, a value with chevrons and an underline for choices |
| foot | a rule, the pad's glyphs from `button_set01` (select, change, `LB`/`RB` section) and the two buttons, Close (`B`) and Quit game |

The sheets are the player's own (`XRC_HD_DIR/hd_textures/gui_resident`); only their ASCII glyph rectangles and
advances are in the source (`xrc_theme_glyphs.h`), measured from the sheets. Nothing of the game ships here.

The page is painted into the back buffer **before** the HDR pass, as the game's own UI is, so SDR and HDR treat it
alike; it is painted once per change and blended (premultiplied alpha) by `blit_draw`. Without the HD sheets the
old box is drawn, one log line says why; `XRC_MENU_STYLE=plain` forces it.

## Files

The runtime lives in the launcher's `bundle.bin`, not in this repository. `patches/0001-settings-page.patch` applies
to the bundle's source tree (`runtime/...`) with `patch -p1`:

- new: `runtime/xrc_theme.c`, `runtime/xrc_theme.h`, `runtime/xrc_theme_glyphs.h`
- `runtime/xrc_menu.h`: the page's rows (`XrcMenuPage`), `xrc_menu_page`, `xrc_menu_watch_settings`
- `runtime/xrc_menu.c`: the page built from the same `items[]` (section, label, value, pending, speed bar), the
  game's Settings screen's watcher
- `runtime/vk_d3d9.c`: the image, the upload once per change, the blend before the HDR pass, the box skipped when
  the page drew
- `runtime/hle_d3d9.c`: the watcher, once a frame
- `runtime/hle_dinput.c`: the controller's navigation of the page (`LB`/`RB` too) and the neutral one the game's screen gets
- `runtime/hle_user32.c`: the mouse taken away from the game's screen while the page is up (a click on a row picks
  and changes it)

## Build and test

Fetched and built like any other change to the bundle; the local loop used the launcher's own flags from
`obj/runtime.stamp` (plus `-DXRC_TEST_ESCAPE` for a test build) and the objects in `obj/`:

```
clang -m64 -O1 -w -march=native -flto=thin -DXRC_FRAME_LIMIT=60 ... -DXRC_NO_TOOLS -c runtime/xrc_theme.c -o obj/rt_xrc_theme.o
clang -Wl,-S -no-pie -flto=thin -O1 -o AlbaRecomp-test @link.rsp ... libav*.a -l:libssl.so.3 -l:libcrypto.so.3 -pthread -lm -ldl
```

## A Build restores the old watcher

The launcher's Build unpacks `runtime/xrc_menu.c` from the sources embedded in `AlbaRecompLauncher_linux`, and that
bundled revision predates `18cf34d`: a Build silently puts back the old predicate, and the page opens over the item
and map screens again (Square, Triangle). `scripts/ensure-watcher-fix.py` restores the screen-id check before the
file is compiled. The clang wrapper the launcher is configured with (`~/.local/share/clang-lld/clang`) runs it on
every compiler call; it rewrites only that file's predicate, does nothing to the other sources, and fails the Build
with a clear line if the bundled source no longer contains either form. The object is compiled with the launcher's
own flags afterwards, so a Build no longer loses the fix.

The same script keeps a second fix in `runtime/hle_dinput.c`: the pad's LB + RB opened the page the instant both were
down, so the Mog throw in the field popped it up mid-play. It now opens only once both are held for 600 ms; a quick
press passes through to the game, and closing with LB + RB stays instant.

Checked (an ASAN/UBSAN offline harness over 12 sizes from 64x64 to 3840x2160 and 12 selections each, clean; tools build, `XRC_VK_HEADLESS=1`, `XRC_SHOT`, 1080p and 3840x2160): F1 opens it; Up/Down move, Left/Right
change (STRETCH TO FILL written to the `.cfg` and `XRC_MENU_KEYS`); Esc/F1 close; the page scales at 4K; the game's frame limiter and the HDR pass are unaffected. (`XRC_MENU_STYLE=plain`
returns the old box, which draws into the swap chain image after the HDR pass, as before -- not into a headless
`XRC_SHOT`.)

## Still open

- The page needs the HD GUI pack for the game's font; without it the box is drawn (and the game's
  Settings screen would need `XRC_MENU_STYLE=plain` to show at all — the page still takes its place).
- The signal is XIII-2's own: an update to the game that moves the GUI manager's fields would need it re-measured.
