# AlbaRecomp: a modern options page over the game's own Settings screen

The in-game options menu no longer draws a debug-font box. It is a modern card page in the game's own typeface
(`wfnt18`, `wfnt28` from the HD GUI pack): a gradient backdrop, one rounded card per section (display blue, graphics
violet, audio green, controls amber, cutscenes cyan, boosters red) in up to three columns, every option with a
coloured icon tile, real controls (a toggle for ON/OFF, a slider with a value for numbers and speeds, a pill for
choices), a help line that explains the selected option, and keycap hints. All of it is drawn in the engine's own
code, anti-aliased, so it stays sharp at 4K. The rows, values and keys are the launcher's Game Options, live, still
written back to `AlbaRecomp.cfg`.

**It opens where the game's own Settings screen does**: the pause menu (or the title's) -> **Settings**, and the
page takes that screen's place over it, opaque, so nothing of the game's screen shows through. Close it (`B` / Esc /
a right-click outside the rows) and the game's own Settings screen is what is left. `F1` still opens the page over
the live game, dimmed.

**Every option on one page**, no scrolling: the card layout fits the count at any size or aspect (16:9, 16:10,
4:3, ultrawide). **The mouse works**: hover picks the row, a left click toggles, steps or sets a slider where it is
clicked, a right click goes back; the controller and the keyboard still work (`PgUp` / `PgDn` jump a section).
The sheets are read at the first frame and the page is drawn before the game's first Settings frame, so the old
box never shows first.

![the page, 4K](docs/settings-page-4k.png)

![the page over the game's own Settings screen](docs/settings-page-settings-screen.png)

## The entry

The game's Settings screen is seen in the GUI manager: `[0x514de0c] + 0x9d0` is the Settings window's node while
that screen is up, and 0 at the title and in the Load screen (measured from memory dumps of all three). While it is
up the page opens in its place; closing the page leaves that screen behind, and only once it is closed does the next
Settings open the page again. While the page is up the controller is the page's (up/down/left/right/confirm/back)
and the game's screen behind gets a neutral one, with a short release lock after closing so the `B` that closed the
page does not also close the screen behind it.

## What it draws

| part | what |
|---|---|
| backdrop | a cached vertical gradient with a soft glow; translucent over the live game, opaque over the game's Settings screen |
| header | `Settings` in `wfnt28`, the subtitle, a rainbow hairline |
| cards | one per section, a tinted header with the section icon, rows inside; the sections are partitioned into columns of contiguous sections, balanced by row count |
| rows | an icon tile (30 vector icons, `XRC_IC_*`), the label (shrunk to fit), the control; the selected row is a lit rounded bar |
| controls | toggle (ON/OFF), slider with the value (numbers, speeds), pill (choices, with arrows on the selected one) |
| help | one line about the selected option, in a bar above the footer |
| footer | keycap hints, and CLOSE / QUIT GAME buttons |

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
- `runtime/hle_dinput.c`: the controller's navigation of the page and the neutral one the game's screen gets
- `runtime/hle_user32.c`: the mouse taken away from the game's screen while the page is up (a click on a row picks
  and changes it)

## Build and test

Fetched and built like any other change to the bundle; the local loop used the launcher's own flags from
`obj/runtime.stamp` (plus `-DXRC_TEST_ESCAPE` for a test build) and the objects in `obj/`:

```
clang -m64 -O1 -w -march=native -flto=thin -DXRC_FRAME_LIMIT=60 ... -DXRC_NO_TOOLS -c runtime/xrc_theme.c -o obj/rt_xrc_theme.o
clang -Wl,-S -no-pie -flto=thin -O1 -o AlbaRecomp-test @link.rsp ... libav*.a -l:libssl.so.3 -l:libcrypto.so.3 -pthread -lm -ldl
```

Checked (an ASAN/UBSAN offline harness over 13 sizes from 1x1 to 3840x2160 and 11 selections each, clean; tools build, `XRC_VK_HEADLESS=1`, `XRC_SHOT`, 1080p and 3840x2160): F1 opens it; Up/Down move, Left/Right
change (STRETCH TO FILL written to the `.cfg` and `XRC_MENU_KEYS`); Esc/F1 close; the page scales at 4K; the game's frame limiter and the HDR pass are unaffected. (`XRC_MENU_STYLE=plain`
returns the old box, which draws into the swap chain image after the HDR pass, as before -- not into a headless
`XRC_SHOT`.)

## Still open

- The page needs the HD GUI pack for the game's font; without it the box is drawn (and the game's
  Settings screen would need `XRC_MENU_STYLE=plain` to show at all — the page still takes its place).
- The signal is XIII-2's own: an update to the game that moves the GUI manager's fields would need it re-measured.
