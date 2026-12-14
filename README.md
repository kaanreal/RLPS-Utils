# RLPS Utils

A small quality-of-life mod for the [Rayman Legends Private Servers](https://rlps.moonwar.eu).

## Features

- Original RLPS Utils ghost-duration and Ubisoft Connect friend-list patches.
- Original console VIP and DEV emblems in the PC interface, with console-style
  badge positioning and scrolling names. RLPS custom name colors are preserved.
  This is a client-side visual change, inspired by 2sneaky's icon patch.

## Installation

Download the latest .zip from the [releases](https://github.com/kikMine0/RLPS-Utils/releases).

Open [Rayman Control Panel](https://github.com/RayCarrot/RaymanControlPanel), select
Rayman Legends, click **Manage mods**, then **Install from file** and choose the
.zip.

If you have the standalone Console VIP & DEV Restoration mod installed, remove
it before installing the integrated version. Native FPS is optional.

## FAQ

### Why does RCP warn that this mod modifies sensitive executable files?

The mod changes the game executable for its existing ghost-duration and
friend-list patches and for console-style emblem rendering. The emblem code
only changes local presentation; it does not change server-assigned roles,
player identity, scores or networking.

The changes target the tested Ubisoft Connect executable. Other executable
revisions, including Steam, have not been verified. See the
[technical notes and patch verification](tools/console-emblems/README.md)
for implementation details, exact byte patches and Switch evidence.
