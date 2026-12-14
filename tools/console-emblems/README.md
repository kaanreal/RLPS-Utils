# Console emblem restoration

The original Switch version of Rayman Legends: Definitive Edition has native VIP
and developer groups, name colors and emblems. This patch adapts those visuals to
the PC version and uses the role decorations already provided by RLPS. It does
not add roles or change account identity, network requests, challenge mechanics,
scores or ghosts.

Credit: Kaan (reverse engineering and PC port); thanks to 2sneaky for the earlier
icon replacement patch that inspired this work. Original artwork belongs to Ubisoft.

## Switch evidence

Addresses below are relative to the extracted Switch executable image, not PC
addresses. Tested base game's .text SHA-256:
`e6c1d20e0a56cc16ca3933a40987474087966ca9a8faf5de297eae1343864485`.

| Evidence | Address / asset |
| --- | --- |
| Native group names | `group/vip` at 0x10FD0F6, `group/developers` at 0x10FD100 |
| Group request selection | 0xA23990: state 0 selects `group/vip`, state 1 selects `group/developers` |
| Name classifier | 0xA3A834; checks developer membership via 0xA3A66C, VIP membership via 0xA3A74C |
| Name formatting | 0xA3AB08, color table 0x143B360; optional prefixes `[Dev]` and `[Vip]` |
| Emblem properties | `emblemDev` at 0x10CF85C, `emblemVip` at 0x10CF866 |
| Original actors | `world/common/ui/icons/emblemdev.act` and `emblemvip.act` |
| Artwork | `world/common/ui/icons/textures/icons_emblems.tga`, gold VIP and purple DEV shields |
| Emblem dimensions | Small 32 x 32, large 45 x 45 engine units |

Native default VIP text is peach (#FFB077); developer text is light purple
(#D49FEC). RLPS's custom colors are intentionally kept, rather than forcing those
defaults onto all existing users. This is a PC adaptation, not a byte-for-byte
port of the Switch renderer. The original role checks use membership lists; PC
uses existing RLPS name decorations, not the original Switch group service.

Original extracted emblems: ![VIP](vip-badge.png) ![DEV](dev-badge.png)

## Implementation

- Existing RLPS Utils bytes are retained unchanged; the executable delta is the
  union of the original patch and the console-emblem restoration.
- The original Uplay marker is recognized only in supported display-name formats.
  For the existing explicit colored DEV decoration with a trailing Uplay marker,
  the patch selects the purple DEV emblem and removes the redundant DEV label.
  It does not identify developers by username. Other names and unknown formats
  are left alone.
- Leaderboard rows reserve a fixed badge slot while the name can scroll
  independently. Profile cards use the larger actor; the challenge recap path
  uses color-only text. PC-specific scaling and offsets compensate for differences
  in layout.
- Six UI callsites are redirected (PC VAs 0x6965B3, 0x788ED3, 0x7919E8,
  0x7A080C, 0x7A0AE1, 0x8BDB50). The code is position-independent, located in
  verified zero padding at RVA 0xBB3000 / raw offset 0xB88400 in .reloc, past
  the relocation directory. That section becomes executable/read-only and
  non-discardable. The relocation records are untouched. The invalidated
  Authenticode directory is cleared. No new PE sections are appended, so this
  does not depend on Native FPS or its added sections.
- The cooked assets are adapted to the PC actor/template format; no complete
  executable or console dump is included.

## Rebuilding and reviewing

`patches.json` is the canonical exact-byte specification for both sets of
changes; it is deliberately separate from the generated RCP delta to make the
merge reproducible. `normalize.c` is the original display parser source;
`hooks.txt` is an annotated disassembly of the final linked x86 rendering
code (including the wrapper and DEV selection). The latter is a review
listing, not an assembler input. The Python builder emits the tested bytes;
it does not recompile the C or disassembly.

From the repository root, with Python 3:

```sh
python tools/console-emblems/build_delta.py --check
python -m unittest discover -s tools/console-emblems -p "test_*.py"
```

Omit --check to regenerate the RCP delta. Optional --stock points to a locally
owned original Ubisoft Connect executable and checks the exact target hash.
No dependencies are required for these checks.

Optional linked-code rendering tests (requires the Python `unicorn` package):

```sh
python tools/console-emblems/verify_rendering.py
```

These exercise the actual merged patch code with mocked game text setters;
no game executable or server connection is needed.

## Validation and limitations

- Combined delta replay matches the original RLPS Utils and standalone
  restoration applied separately; all original patch bytes are preserved.
- Tested exact replay with and without Native FPS and with the local active
  mod stack (excluding any personal username override).
- The standalone payload passed 120 emulated wrapper cases at two image bases.
  These were UI unit tests with mocked engine text setters, not full game tests.
- VIP and DEV badges were visually tested in the PC Cups Ranking screen.
- Still needs maintainer testing of self-VIP presentation in My Stuff,
  additional UI screens, and the integrated package in-game.
- The executable target is the verified Ubisoft Connect build; Steam and other
  binary revisions have not been verified. See patches.json for the target
  SHA-256. Do not apply to a different executable without validating offsets.
- Remove the separate Console VIP & DEV Restoration mod before installing the
  integrated version to avoid duplicate executable and archive edits.
