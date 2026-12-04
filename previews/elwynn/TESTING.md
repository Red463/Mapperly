# Elwynn Forest HD comparison

Private test build for WoW Forever, Interface 16001. The supplied artwork targets build 1.60.1.70959, Elwynn map 1429, art 2153. Other zones and other art IDs use stock rendering. The preview starts in Stock and saves no art or test preferences.

## Install and remove

1. Exit WoW. Move your current **Mapperly** addon folder out of the game's **Interface/AddOns** directory and keep it as your backup. Leave **WTF** and SavedVariables alone.
2. Extract the ZIP into the Forever client's **Interface/AddOns** directory. Check that **Mapperly/Mapperly.toc** is directly inside it. Start WoW and enable Mapperly.
3. To roll back, exit WoW, remove the preview **Mapperly** folder, and put the backed-up folder back. Do not overlay one folder on the other. Normal Mapperly settings remain shared between builds.

## Controls

Open Elwynn Forest on the world map. Use the **Map art: Stock** button at the right end of the coordinate strip. Left-click to swap Stock and HD in place. Right-click to enter HD road testing, then right-click again to advance through **Tower 0% → 35% → 100% → normal HD exploration**. During these three test states Crystal Lake is fully visible and Tower of Azora uses the indicated opacity. The other ten patches still follow your real exploration and Reveal setting. Left-click during testing to cancel into Stock. Closing the map or leaving the matching Elwynn art ends the test. No exploration flags are written.

## In-game checks

- Zoom all the way in on the road east from Crystal Lake, near **60.3%, 72.6%** of the Elwynn map. Cycle Tower through hidden, 35%, and full. Watch both ink strokes where they enter Tower of Azora. Look for a jump, a doubled line, or a tile seam. Crystal Lake should stay sharp and visible.
- Pan to **Goldshire**. Without moving the map, left-click Stock/HD several times and compare the lettering. The same letter should remain under the same screen point.
- On a partially explored character, compare normal HD with **Reveal unexplored** off and on. Known areas should stay bright. Unknown areas should move between the supplied native backing and Mapperly’s grey-tinted reveal. Recheck after discovering an area. Test pan, wheel zoom, pin hover/click, routes and labels.
- With the road test running, open another zone. Both the preview control and HD artwork should disappear. Return to Elwynn and confirm Stock is selected and normal discovery is restored.
