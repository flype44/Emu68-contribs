# Emu68-contribs

My AmigaOS tools for PiStorm / Emu68, gathered in one place and in one archive.

Each tool keeps its own repository, documentation and releases; they are linked here as Git submodules. The
[releases of this repository](https://github.com/flype44/Emu68-contribs/releases) give all of them in a single
`.lha`, one drawer per tool.

## Tools

| Tool | What it does |
|---|---|
| [Emu68DeviceTree](https://github.com/flype44/Emu68DeviceTree) | MUI browser of `devicetree.resource` |
| [Emu68Edid](https://github.com/flype44/Emu68Edid) | dumps and decodes the EDID of the screen |
| [Emu68Info](https://github.com/flype44/Emu68Info) | reports on Emu68, the Raspberry Pi and the Amiga |
| [Emu68Meter](https://github.com/flype44/Emu68Meter) | CPU meter commodity (MUI 3.8) |
| [Emu68Reboot](https://github.com/flype44/Emu68Reboot) | reboot command |
| [Emu68Version](https://github.com/flype44/Emu68Version) | version command |
| [vcgencmd](https://github.com/flype44/vcgencmd) | `vcgencmd` of the Raspberry Pi |
| [vcmailbox](https://github.com/flype44/vcmailbox) | `vcmailbox` of the Raspberry Pi |

## Utilities

These do not need Emu68.

| Utility | What it does |
|---|---|
| [DiskFlush](https://github.com/flype44/DiskFlush) | flushes the pending writes of the file systems (AmigaOS 2.0 or later) |
| [SolidWindow](https://github.com/flype44/SolidWindow) | solid window move and size, as a commodity (AmigaOS 3.x) |
| [WebSpeedTest](https://github.com/flype44/WebSpeedTest) | Internet speed test, `webspeedtest.library` and MUI client (AmigaOS 3.x) |

The requirements of each program (Emu68 version, MUI...) are given in its own documentation.

## Sources

    git clone --recurse-submodules https://github.com/flype44/Emu68-contribs.git

Some tools build with bebbo's `m68k-amigaos-gcc`, others with SAS/C: see each repository.

## Building the archive

    python3 pack.py

It downloads the latest release of every submodule and writes `dist/Emu68-contribs_<date>.lha`. It needs Python 3
and `lha` (or `7z`). Nothing is compiled.

To add a tool, publish a release with an `.lha` or `.zip` in its repository, then:

    git submodule add https://github.com/flype44/<Tool>.git tools/<Tool>

## Licence

[Mozilla Public License 2.0](LICENSE) for this repository. Each tool has its own licence file; third-party code keeps
the licence written in its sources.
