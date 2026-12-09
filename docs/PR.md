# Options: the in-game menu drawn as the game's own Settings screen

The in-game options menu is the game's own Settings screen remade, instead of the 5x7 debug box: the black of its menus,
its light rules and HELP line, the banded rows with their slanted edge, the pointing hand, the pad's button glyphs in
the footer, and the clockwork disc faint behind it all -- every picture the game's own, decoded from the player's
install at the first frame (`wfnt18`/`wfnt28`, `cursor001`, `button_set01`, `001`), none shipped. New on top of the
game's screen: every option on one page in two columns, switches, sliders with their value, the chosen option's
explanation in the HELP line, a themed icon per option. The rows, values, keys and the `.cfg` round trip are unchanged.

It also opens where the game's screen does: the pause menu's (or the title's) **Settings** shows the page over it,
opaque, so the game's own screen is not seen first; close it and that screen is behind, natively navigable. `F1` still
opens it over the live game, dimmed.

The mouse draws the game's hand at the pointer (the system cursor is hidden), hovers to pick a row, the row's name only
picks it, the switch/value changes and sliders drag (right click back); `PgUp`/`PgDn` (pad `LB`/`RB`) jump a section,
and the sheets load at the first frame, so the old box never flashes first.

The single patch is `patches/0001-settings-page.patch` in this branch; it applies to the bundle's sources
(`runtime/...`) with `patch -p1`. New files: `runtime/xrc_theme.c`, `xrc_theme.h`, `xrc_theme_glyphs.h`. Changed:
`runtime/xrc_menu.h` (the page struct + `xrc_menu_page`), `runtime/xrc_menu.c` (the page built from the same
`items[]`), `runtime/vk_d3d9.c` (the image, one upload per change, the blend before the HDR pass, the box skipped
when the page drew).

How it works:

- The sheets are decoded from the player's own install (`XRC_HD_DIR/hd_textures/gui_resident/wfnt18.dds`,
  `wfnt28.dds`, `cursor001.dds`, `button_set01.dds`, `001.dds`), only the ASCII band. The source carries their glyph rectangles and advances only
  (`xrc_theme_glyphs.h`): no game data, no font bitmaps.
- The page is RGBA8 premultiplied, painted at the back buffer's resolution (once per change), uploaded through the
  frame ring and blended by `blit_draw` (prog 3), exactly like the Android touch controls but into the picture
  *before* the HDR pass, so HDR and SDR see it the same way and `XRC_SHOT` captures it.
- Layout is a card engine: sections are partitioned into contiguous columns, row height follows the count (18 to 36
  px at 1080p), labels shrink to fit.
- No HD pack: the old box, one log line. `XRC_MENU_STYLE=plain` forces it.
- The Settings screen's window: `[0x514de0c] + 0x9d0` is the in-game menu's window node, `+0x154` its mode
  (`0xffff0101` on a system window -- item and map screens included -- and `0xffff0100` on the Main Menu) and the
  node's `+0xb8` the screen's id (9 the Settings screen, 6 the Inventory, 7 the Datalog). The controller drives the page
  while it is up, the game's screen behind gets a neutral one, and the release lock after closing keeps the `B` from
  closing both.

Checked with a tools build under `XRC_VK_HEADLESS=1` + `XRC_SHOT` at 720p and 3840x2160: opens, Up/Down, Left/Right
writes the `.cfg` (`XRC_STRETCH=0` seen) and `XRC_MENU_KEYS`, closes, the 4K page is sharp, the plain box still
works, no frame cost beyond the repaint on a change. A player build (the launcher's flags, `-DXRC_NO_TOOLS`)
boots and plays.

Notes:

- The bundle's `runtime/xrc_menu.c` in the installed v15 launcher does not carry the `FIELD OF VIEW` row, but the
  v15 binary does (and the cfg has `XRC_FOV`). I left the row out of this patch; it is probably worth checking the
  bundle build against your tree.
- The entry is still F1. Reaching this page from the game's own pause menu means intercepting the pause scene's
  choice list, which is Bonsai script (not a C table the way FFXIII's Airship row is). Separate change.
