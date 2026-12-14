# Combat pin input and aura taint investigation — 24 November 2026

## Evidence

StutterAlert's 15:57 report on Forever 1.60.1 build 71037 lists 98 blocked
`Button:SetPassThroughButtons()` calls attributed to Mapperly, plus an aura
access warning surfaced through `secureexecuterange` in Blizzard Edit Mode.
The player was questing normally. The report abbreviates the warning stack;
it does not establish where the aura taint originated. Historical hitch totals
cover multiple versions and cannot establish a current performance regression.

The Forever UI source calls `pin:CheckMouseButtonPassthrough("RightButton")`
after **every** `OnAcquired`, including reused pins. The base implementation
clears and reapplies `SetPassThroughButtons`. Mapperly inherited it unchanged,
and refreshes its own pins from addon callbacks. There was no combat guard.

References:

- [AcquirePin](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_MapCanvas/Blizzard_MapCanvas.lua)
- [MapCanvasPinMixin mouse routing](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_MapCanvas/MapCanvas_DataProviderBase.lua)
- [Edit Mode secure iteration](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_EditMode/Shared/EditModeManager.lua)

## Scoped correction

Mapperly's own pin mixin now defers that callback during combat. Pending work
coalesces per pin and runs after combat using the latest pin data. Released or
hidden pins are discarded. Neither Blizzard's shared mixins nor other addons'
pins or protected setters are replaced. Last-applied mouse passthrough remains
in effect during combat; a newly created or repurposed pin can therefore have
different right-click propagation until combat ends. Existing navigation continues.

`python tests/combat_pin_input.py` reproduced the blocked setter before the fix
and passes afterward. This is a replay of the native acquisition contract with
a combat-restricted setter; it is not a reproduction of the engine's taint graph.
It does **not** prove that all 98 calls were Mapperly's own pins, nor that the
separate aura warning is fixed. Native quest/provider pins can have a similar path.

## 1 December follow-up

The 20:49:08 report shows one `GetAuraDataByIndex` warning attributed to
Mapperly. In the copied Forever UI, the reported line 1054 is the
`secureexecuterange` call that dispatches anchor changes to registered Edit Mode
frames. The reported line 206 maps to the `PLAYER_SPECIALIZATION_CHANGED`
branch in the same copied file. The player subsequently confirmed this
warning happens on every level-up.

The installed client was Forever **1.60.1.71139** with public Mapperly
**1.2.10**. Its existing `Logs/General.log` retained two traces for the same
level-up, immediately following base skill cap changes:

- **20:49:08.442**: warning in the Edit Mode anchor-change iteration, matching
  the player-provided stack. On this build the objective tracker anchor-change
  callback calls `ObjectiveTrackerFrame:Update(OBJECTIVE_TRACKER_UPDATE_MOVED)`.
- **20:49:08.495**: error in the actual aura read. The stack runs from the
  objective tracker's queued dirty callback (`MixinUtil.lua:341`) through
  `ObjectiveTrackerFrameMixin:Update` and the tracker container and module
  into `ScenarioObjectiveTrackerMixin:LayoutContents` (line 187). That calls
  `ShouldShowMawBuffs` (line 4), which reads the first `MAW` aura on the player.
  AddonSleuth's saved error history independently retains this inner stack.

The second trace has a deferred tracker callback at its base. The two stacks
show the failing Blizzard code and the timing but do not prove which caller
queued that callback or which write first introduced Mapperly taint.

The [exact Forever 71139 UI mirror](https://github.com/Gethe/wow-ui-source/commit/d9c22e32cb240afb82bb2ecefbb78ef935333f59)
matches the recorded line numbers. Its scenario tracker queries Maw buffs
before returning for a player outside a scenario. The same failure was
[reported on Forever with another addon](https://github.com/Questie/Questie/issues/8206).
The [Retail 12.1.7 UI source](https://github.com/Gethe/wow-ui-source/blob/ea64ca56ccee872795edd8c70ae0d96e364bf250/Interface/AddOns/Blizzard_MawBuffs/Blizzard_MawBuffs.lua#L3)
uses the purpose-built `C_MawBuffs.HasAnyMawBuffs` check. The installed
Forever build still uses the direct aura read. See the [matching Forever client report](https://github.com/Stanzilla/WoWUIBugs/issues/890).

The public addon registers `PLAYER_LEVEL_UP` only in `QuestNavigationUI.lua`.
That handler marks Mapperly's quest list dirty. Its delayed refresh requires
the navigation window and quest page to be shown. There is no direct public
Mapperly call to the aura API or Edit Mode manager in this path.

The installed client's historical 28 November `taint.log` contains two
Mapperly-attributed reads of `MapperlyCombatMapDismiss` by Blizzard's
`CloseSpecialWindows`: once during world entry and once during player control
loss. It contains no matching aura warning or Edit Mode stack. This confirms
the native code reads Mapperly's registered Escape helper in those situations,
but no evidence connects that read to the level-up warning.

Another Mapperly path to isolate is initial map attachment. `Core.lua` can
attach when the map is hidden, and the initial `ApplyLayout()` can call the
native `WorldMapFrame:Minimize()`. An offline probe reproduced one `Minimize`
call during `AttachMap()` while the map stayed closed. On Forever 71139 that writes the panel
configuration and invokes `UpdateUIPanelPositions` through Blizzard's shared
panel delegate. Changing the map quest pane can reach the same delegate.
This is a concrete shared-state path that can run before the map opens, but
the probe does not emulate native taint and none of the December traces tie
those writes to Edit Mode's tracker. A change
to that path would need comparison against a clean login and level-up, plus
checks for first map open and the combat map controls.

## Diagnostic build and testing

The 27 November report reproduced the aura warning on level-up. The Edit Mode
stack reaches `InvokeOnAnyEditModeSystemAnchorChanged`, where one of the callbacks
refreshes the objective tracker. Mapperly's `PLAYER_LEVEL_UP` handler flags its
own quest view for refresh. The available stack does not identify the write or
call that first carried Mapperly's taint into Blizzard's code.

Build the paired diagnostic ZIPs with
`python tools/package_taint_diagnostic.py dist/Mapperly-1.2.10.zip`. Both use
the public ZIP as their base and add the same collector. The control preserves
normal map layout. The defer-layout build skips Mapperly's initial layout
while the map is closed and applies it on the first eligible open. The report
includes the build name and records whether layout had run at level-up.

1. Exit the game and install the control ZIP's `Mapperly` folder. Create a
   test character with only Mapperly enabled. Leave the world map closed and
   level up under conditions that match the original trigger as closely as
   possible. For a combat test, level up from killing a mob.
2. Once out of combat, run `/mapperly taintreport`. Copy it with Ctrl+C before
   reloading, even if there was no warning. Capture starts automatically. If
   already reloaded, use `/mapperly taintreport previous`.
3. Exit and repeat with the defer-layout ZIP under the same conditions.
   Using another character of the same class at the same starting level keeps
   the level and unlocks comparable. Leave the map closed on both runs.

A control warning that disappears with layout deferred points to the early
layout path as a contributor. A warning in both runs shows that skipping that
layout was insufficient. If the control does not reproduce the warning, a
clean defer-layout run is inconclusive. These builds isolate the initial
layout pass as a whole.

The player copied the control report for a clean new-character test. At
session time 54497.537 it recorded `PLAYER_LEVEL_UP` to level 2 and
`PLAYER_SPECIALIZATION_CHANGED` in combat. The world map was closed and
the startup layout had already run. There were zero recorded blocked actions,
no matching `LUA_WARNING`, and no readable Mapperly errors in the native list.
This shows that early layout and those two events were insufficient to trigger
the warning in that run. The subsequent saved control report also shows a
clean level-up to level 3 in combat with the map closed and startup layout
applied. The player reported no visible warning from the quicker follow-up
checks. The newer `General.log` contains no additional matching warning.
Compare the builds only after the original warning reproduces under the
control, ideally during normal play on the affected character.

Lua error popups are optional for this test. Blizzard's copied
`Blizzard_ScriptErrorsFrame.lua` records errors and warnings before applying
the `scriptErrors` setting to popup display. The diagnostic also listens to
`LUA_WARNING` directly.

The diagnostic collects timestamps and map/combat state at level-up, Edit Mode
layout updates, player specialization changes, and matching aura warnings. It
records Mapperly blocked-action events and reads recent native error messages,
stacks and selected ownership fields. Player name, GUID and realm are redacted.
The captures are stored locally. Current ownership and event delivery give
clues about the origin, but confirming it requires live evidence.

`python tests/taint_diagnostics.py` covers bounded capture, native stack ordering,
taint ownership, redaction, unavailable APIs and slash-command forwarding.

## 6 December follow-up on 1.2.15

The player reported the Edit Mode and Maw aura stacks at quest turn-in.
Whether the XP also caused a level-up is unknown. Mapperly's turn-in handler
marks its own quest list dirty. In 1.2.15, the delayed handler checked
whether the navigation window and quest page were individually shown. If the
page was mounted in the map drawer, both could stay shown while the parent
map was closed. The handler then queried the quest log and rendered results
into the invisible drawer. It now checks effective visibility and keeps the
refresh pending until the player can see the page.

The 1.2.15 map already avoids minimizing a hidden window. Its layout could
still call the native quest pane setter while the world map was closed.
With a differing saved preference, Forever's
[SetQuestLogPanelShown](https://github.com/Gethe/wow-ui-source/blob/d9c22e32cb240afb82bb2ecefbb78ef935333f59/Interface/AddOns/Blizzard_WorldMap/QuestLogOwnerMixin.lua)
writes the panel's extra width and requests a shared panel layout update.
Mapperly now prepares its geometry while closed and only requests a pane
transition when the map is shown, combat permits it, and the state differs.

`python tests/map_toggle.py` failed on closed-map attachment before this
change. It covers a saved preference that differs from the native pane, a
hidden preference change, turn-in events with and without level-up, and
opening and closing the map. The test models the native pane transition.
The drawer regression in `python tests/map_tool_drawers.py` also failed
before the visibility fix. It checks that neither the turn-in nor a
subsequent level-up queries the hidden list, and that reopening refreshes it.
These tests cannot establish which write caused the player's restricted aura read.

## 10 December recurrence on 1.2.16

StutterAlert 1.2.3 copied one warning from the game's session error list at
**17:38:32 UTC**. Its 17:42:33 report lists Mapperly 1.2.16 on Forever
1.60.1 build 71346 (Interface 16001). The player observed the warning at
level-up. The report does not record the level reached or the XP source.

> GetAuraDataByIndex(): Auras cannot be accessed when secret while tainted by 'Mapperly'

The visible stack ends at `secureexecuterange` in Blizzard's
`EditModeManager.lua`, matching the outer warning seen on 1 December.
This confirms the warning recurred after the closed-map and quest-drawer
changes. Today's excerpt has no inner objective-tracker stack or earlier
write that explains how Mapperly taint reached the aura read.

The report also lists 44 blocked `Button:SetPassThroughButtons()` calls
attributed to Mapperly during the session. It gives no timestamps for those
calls or pin identities, so their relationship to the level-up is unknown.

On recheck, General.log ended at 13:31 and EditMode.log at 13:32. The saved
AddonSleuth and StutterAlert files also predated the warning, and taint.log
was last written on 3 December. The session report is the current evidence
for the 17:38:32 occurrence.

### Automatic capture build

Build the installable ZIP with `python tools/package.py --taint-diagnostic`.
On this build, changing the displayed map from a destination pin, the
parent-map button, Locate or the note editor waits for combat to end.
Changing maps can refresh Blizzard quest pins during `SetMapID`. The
combat-map replay reproduced the protected setter through the destination
click. The 17:42 report supplied only a count for this setter, so confirming
which paths produced those 44 blocks requires a client trace.

The collector starts at addon load. It requests client `taintLog` level 1
when the setting is 0, records the readback and restores 0 on normal UI
shutdown if the setting is still 1. Higher logging settings are preserved.
The client's engine trace, when available, is in `_forever_/Logs/taint.log`.

WoW writes `MapperlyTaintDiagnosticsDB` in the account's
`SavedVariables/Mapperly.lua` on ordinary logout or UI reload. Separate
histories retain the eight most recent aura warnings, level-ups and
blocked pin-input incidents of each kind. A burst of identical pin blocks
within five seconds retains the first snapshot, last dispatch stack and
count. The reports include event and session times, map and combat state,
recent quest and level events, taint ownership and readable native errors.
A second read one second later captures deferred tracker errors. Quiet
sessions preserve the incident histories. No report command is required.

## 11 December, level 44 on capture.1

At **19:33:59 UTC**, the client logged 16 blocked `Button:SetPassThroughButtons()`
calls attributed to Mapperly. The saved incident shows combat lockdown, a
closed world map with displayed map ID 1446, and zero Mapperly pin-routing
deferrals in the session. The first block preceded delivery of
`PLAYER_LEVEL_UP` (44) by 31 ms. The one-second follow-up found no readable
Mapperly Lua error and the collector retained no aura warning.

The engine trace at 19:33:59.009 shows Blizzard's quest super-tracking
callback refreshing its quest provider. While acquiring a native quest pin,
`MarkCanvasDirty` read `ScrollContainer.targetScrollY` at line 445 and
execution became tainted by Mapperly. The native acquisition then checked
mouse passthrough. Lines 290 and 300 of `MapCanvas_DataProviderBase.lua`
blocked while clearing and applying it. The trace also contains two reads
of Mapperly-tainted `questID` in POIButton during ForeverQuestTint callbacks.
It does not identify the original writer of either field.

Capture.1 retained two earlier bursts of 30 and 42 pin blocks. Their stacks
include map opening and closing, so the level-44 scroll trace should not be
assumed to explain every burst.

Mapperly's viewport fit explicitly calls `OnFrameSizeChanged` and
`ResetZoom`. In the copied Forever UI both paths reach
`InstantPanAndZoom`, which assigns `targetScrollY`. Selecting a different
map and using Locate can also reach that assignment. Capture.2 records
scroll-field ownership around these operations, shell layout, pin refreshes
and incident delivery. It preserves the first observed Mapperly ownership
and recent transitions in the incident report. These samples can narrow
the interval containing a write, including when ownership already changed
before the first sample.

## 14 December, map timeouts on capture.2

The installed Forever client was 1.60.1.71346, Interface 16001. A saved
capture from the preceding session first saw `targetScrollY` change from
secure to Mapperly during the viewport resize. The 14 December logs show
two distinct timeouts.

- At 01:01:45.940, General.log traced a long-running Mapperly script to
  flight discovery during `FitViewport → Refresh → RefreshPins`.
- At 02:08:15.782, taint.log recorded 18 blocked mouse calls on Blizzard
  area pins during a combat map open. At 02:08:17.612, General.log recorded
  execution limit errors in Mastercraft. At 02:08:18.284 it reported
  Mapperly, HuntersFieldGuide, GatherLite, TheFishingLog and Questie in
  the same native pin suppression pass. This stack identifies the shared
  iterator. It does not identify which work exhausted the time budget.

Capture.3 leaves scaling and positioning of registered pins to MapCanvas.
Opening the map loads Mapperly pins once after native OnShow. The delayed
fit skips settled zoom bounds and centered views. Resizing and zooming
keep the existing pins and flight badges. `python tests/map_pin_refresh.py`
checks the work counts and verifies filter and flight updates still apply.

For the live check, reload, open the map with M, zoom in and out, switch
zones, change the map size and reopen it in combat. Check that the map
fits, markers stay aligned and the warning does not recur. Compare both
logs if it recurs. The offline replay cannot reproduce the client timer
or prove that these changes prevent the multi-addon warning.

## Controller map opening

The reported `ADDON_ACTION_FORBIDDEN` starts at `TOGGLEWORLDMAP`. During
the panel show notification, [FrameControlsManager](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_GamepadSharedUtility/FrameControlsManager.lua#L442)
activates its controller bindings. A change in the active set reaches
[UpdateInteractIcons](https://github.com/Gethe/wow-ui-source/blob/forever/Interface/AddOns/Blizzard_GamepadActionBars/MainActionBarFrame.lua#L373),
where Blizzard calls `SetPreferredGamepadInteractTarget`. The stack shows
where execution was blocked. The originating write and player build are unknown.

The controller preview avoids calling Minimize from Mapperly layout.
Minimize synchronizes the native display state, which can change controller
footer bindings inside the open callback. The preview also leaves panel
opening and closing to Blizzard. This includes the slash command, HD tester
and deferred combat actions. Use the world map binding or Back to close.

MapCanvas calls the hovered pin's leave handler during native OnHide,
before the world map clears its bindings. In controller mode Mapperly
reuses its template on the canvas outside the native pin pools. Mouse
clicks and tooltips remain available. Native controller hover and selection
skip Mapperly markers. Switching input styles refreshes the visible pins.

`python tests/gamepad_map.py` reproduces the nested display synchronization
with a previously maximized map and tests both input styles. The test
cannot model engine taint. After a clean reload with Controller UI active,
open the map, toggle full size, pan over markers, close and reopen the map,
then interact with an NPC. Verify the action bar and interaction still work.
