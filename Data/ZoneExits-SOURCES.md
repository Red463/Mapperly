# Zone exit locations

The map layer uses a list of passages with positions in the local zone map's coordinates. The route planner uses its own road, floor and terrain connections. Some of those connections are samples of the same border.

The main reference is the `Arrow` landmark list in `Leatrix_Maps_Icons.lua` from the [Leatrix Maps 1.60.39 Forever release](https://www.curseforge.com/wow/addons/leatrix-maps/files/9959095). The included facts are the destination map, approach coordinates and relevant place or access information. Mapperly draws and handles its own pins. Same-zone landmarks and the lethal Dun Morogh cliff shortcut are omitted. Separate passes to one zone can each have a marker. For instance, Hillsbrad has both the north road and the eastern path through Ravenholdt Manor.

Two additional Forever passages have published location evidence.

- **Valley of Bones** connects Desolace and Shen'dralas. The Shen'dralas approach is at 21.2, 22.4. The same landmark projects to 58.8, 88.7 on Desolace using Mapperly’s build 70959 map bounds. [WoW Handbook travel guide](https://wowhandbook.com/how-to-get-to/)
- **Darkwhisper Gorge** connects Winterspring and Mount Hyjal. The reported tunnel mouths are 51.0, 83.9 and 50.2, 83.1 on the Winterspring map. The latter projects to 85.2, 73.6 on Mount Hyjal. [In-game tunnel walkthrough](https://conquestcapped.com/guides/wow-forever/how-to-get-to-mount-hyjal/)

The map also displays links supplied by the running client. A client link within 100 world yards of a listed approach to the same destination supplies the displayed position. Live links can therefore add exits beyond the bundled counts. A marker identifies an approach and opens its destination map. Walking route availability and access requirements can differ.

Run `python tools/audit_zone_exit_markers.py` for the map-by-map inventory. To compare the bundled coordinates to the published addon file again, pass the downloaded 1.60.39 Forever ZIP as the argument.
