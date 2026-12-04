# Optional Mapperly HD Maps

These ZIPs target WoW Forever 1.60.1.70959, Interface 16001. Nothing is installed automatically.

## Install and roll back

Close WoW Forever. Use a test client if available. Move the previous Mapperly folder outside Interface/AddOns first, especially when replacing the all-in-one HD preview. Extract the small core ZIP into Interface/AddOns. To enable the optional artwork, extract the HD ZIP into the same directory. The folders Mapperly and Mapperly_HDMaps must be siblings, each containing its own same-named TOC. Enable both in the AddOns list, then enter the game. New addon folders may require restarting the client. Do not move or delete WTF or SavedVariables.

For standard maps, switch off Use HD maps. To reclaim space, exit and remove only Mapperly_HDMaps. To roll back the core, exit and replace the Mapperly folder with the original backup.

## In-game checks

- With the game closed, leave only Mapperly_HDMaps in AddOns and reopen the client. Check the AddOns list for the missing Mapperly dependency. Restore the core, enable both, and verify HD is available. Disabling or removing only HD Maps must leave Mapperly usable.

- Start with the core alone. In both compact and full-size map layouts, hover the grey footer button. It should say “Install and enable Mapperly HD Maps to use HD maps.” Clicking it should leave the map alone. Check the same help in Display settings.
- Add the HD pack. On the first use, open Elwynn Forest. The HD surroundings should appear without opening the tester. Pan to Goldshire, zoom in, and click the footer button twice. Compare the lettering while watching a pin or road junction for movement.
- Open Display. Toggle Use HD maps there and check the footer reflects it. Leave Standard selected, reload the UI, disable and re-enable the pack, and confirm Standard remains selected. Re-enable HD when ready.
- Check the west edge of Elwynn, Stormwind’s western coast and Darkshore’s Veiled Sea. Compare modes at fractional zoom, hover and click pins, and check the coordinates fit alongside the footer button.
- Open the continent overview. Standard art should appear automatically. Return to a supported zone and confirm the saved HD choice takes effect.
- Use /mapperly hdtest with the pack enabled. In Elwynn select Tower of Azora, reveal the other patches, and cycle the Tower through hidden, dimmed and revealed. On closing the tester, normal exploration and the saved Standard/HD choice should resume. Repeat once with Standard selected before opening the tester.


## Controls
Type /mapperly hdtest outside combat. Search by map name, continent or map ID. Click a row to view it remotely. Previous and Next wrap within the search results. The counter is the map's place in the full list.
Switch to Native / Switch to HD preserves your view. Mode cycles Live, All Hidden, All Dimmed (35%), All Revealed. Live honors actual discoveries and Mapperly’s reveal setting. Click Patch and select an area by name and overlay ID. Selected cycles 0%, 35%, 100%. Others toggles all remaining patches. Tile outlines show visible tile edges. On a city the base is always visible and patch controls are disabled.
The drawn count refers to visible HD texture regions and includes the base. The denominator includes all available HD tiles. The three documented empty overlay records contribute no textures. Away from a supported map/art pair rendering falls back to Native. Changing maps resets the simulation and outlines. Closing the tester clears the simulation and restores your saved map-art choice. Notes, marks and comparison settings last for this UI session. Use Export checklist and Ctrl+C before reloading or logging out. Copy diagnostics includes the selected IDs, tile counts and fallback details.

## In-game smoke test
All 49 manual reviews start Untested.
1. Open Elwynn Forest (1429). Select Tower of Azora (5167), set Others to revealed so Crystal Lake (5157) stays visible. At maximum zoom cycle Selected. Follow the road east across the boundary and look for a jump, doubled line or seam. Compare Goldshire lettering using the Native / HD button.
2. In Durotar (1411), select Razor Hill (5362), set Others to revealed, and cycle Selected while following the road west into Razormane Grounds (5363).
3. In Stormwind City, confirm “No exploration patches”, 12 of 12 HD tiles, and working tooltips and pins. At fractional zoom, pan across streets and toggle Native / HD while keeping a pin under the cursor.
4. Rapidly step through zones on both continents. Switch to a continent overview with the map's zoom-out button. Check for Native and “Unsupported map”, then pick a supported zone and confirm HD returns in Live. Close the tester. Confirm the saved map-art choice, normal fog, pins, tooltips, route lines and clicks work.
5. Mark Pass or Needs Fix only after inspecting the map. Record a short note and export. The offline checks do not set any manual review result.
