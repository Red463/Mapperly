# Optional HD Maps implementation plan

Goal: deliver two local test ZIPs for Forever 1.60.1.70959 / 16001.
Spec: docs/2026-12-04-optional-hd-maps-design.md. Use subagent-driven development in the isolated MapperlyOptionalHD staging directory. Do not install or publish.

- [x] Build the core and art-pack packaging test first. Stage current preview code separately, package the main addon with the normal packager, bind the companion inventory to the approved Surroundings manifests and check all final entries and hashes.
- [x] Test and implement runtime registration and preferences, real Live rendering outside the tester, clean map close/show and native restoration. Cover first install, explicit Standard, pack absent, re-enabled and incompatible, pending texture loads and independent tester state.
- [x] Test and implement synced footer and Display controls, inactive hover and compact layout. Preserve existing controls, layout and tooltips.
- [x] Run provider simulations, core regressions, archive checks and document manual client checks. Deliver both ZIPs and preserved build sources separately.
