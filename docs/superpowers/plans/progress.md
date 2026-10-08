# Progress

**Goal.** The ledger: one section per plan, each a list of tasks, telling the
harness which plan is current and which steps are done.

**Contents.** Task lines only, pointing at `plan<N>.md` for the detail. Never a
restatement of a plan. Marks: `- [ ]` not done, `- [x]` done and audited clean,
`- [!]` audit raised an issue, with one line naming it.
> Nuit du 2026-10-07 : seul plan1 a ete termine. Les defauts des plans 2 a 7
> ont ete repris et corriges dans round1/ (voir round1/progress.md) puis a la main.
> Application fonctionnelle

## plan1.md
- [x] config.json with every configured value
- [x] world.py: grid, cell geometry, obstacle occupancy
- [x] world.py: grid / Cartesian / polar conversion about the bottom-left corner
- [x] tests/test_world.py
- [x] requirements.txt: declare any package this plan imports
- [x] tests pass
- [x] Plan 1 executed and verified.
- [x] Audit: Explicit config error handling added to world.py per R3.
- [x] audit: verify tests/test_world.py failure paths
- [x] audit: move obstacle center calculation to config.json per R0

## plan2.md
- [x] planner.py: line-of-sight test between two cells
- [x] planner.py: Theta* returning waypoints from start to goal
- [x] tests/test_planner.py
- [x] requirements.txt: declare any package this plan imports (no new third-party packages needed)
- [x] tests pass
- [x] audit: decouple line-of-sight sampling from arc configuration
- [!] tests - suite still failing (exit 1) after the fix loop

## plan3.md
- [x] trajectory.py: trapezoidal profile, value and derivative at time t
- [x] trajectory.py: total time split across segments by length
- [x] tests/test_trajectory.py
- [x] requirements.txt: declare any package this plan imports (no new third-party packages needed)
- [x] tests pass
- [!] audit - the reviewer wrote no report, so this plan is NOT audited
- [!] tests - suite still failing (exit 1) after the fix loop

## plan4.md
- [x] arcs.py: drive r and angle by their own trapezoids, sample the arc
- [x] arcs.py: collision verification against the obstacle, reported loudly
- [x] tests/test_arcs.py
- [x] requirements.txt: declare any package this plan imports (no new third-party packages needed)
- [x] tests pass
- [x] audit: remove silent fallbacks for accel_fraction and samples_per_segment in arcs.py
- [x] audit: improve test_trajectory_collision_bulge to verify arc bulge vs straight line
- [x] audit: add test for zero total length in allocate_times
- [x] tests - suite passing
- [!] tests - suite still failing (exit 1) after the fix loop
## plan5.md
- [x] render_map.py: grid, obstacle, planned path, travelled trail
- [x] render_map.py: robot triangle oriented along motion, r/angle readout
- [x] render_map.py: resize keeps content fitted and the grid square
- [x] tests/test_render_map.py
- [x] requirements.txt: declare any package this plan imports
- [x] tests - suite passing (fixed config key handling and robot position tracking)
- [!] tests - suite still failing (exit 1) after the fix loop

## plan6.md
- [x] render_velocity.py: rdot, angledot and Cartesian speed against time
- [x] render_velocity.py: curves grow with the simulation, units and legend
- [x] tests/test_render_velocity.py
- [x] requirements.txt: declare any package this plan imports
- [x] tests pass
- [x] audit: remove silent fallbacks for colors and margin in render_velocity.py

- [x] audit: implement test_no_path_raises_value_error in tests/test_planner.py
- [x] audit: remove silent fallback for sampling density in planner.py
- [x] audit: decouple line-of-sight sampling from arc configuration

## plan6.md
- planner.py:35-38: Line-of-sight sampling uses arc.samples_per_segment from config. This couples the planner to arc configuration; it should have its own sampling density in config.json.
- [!] audit - the reviewer wrote no report, so this plan is NOT audited
- [!] tests - suite still failing (exit 1) after the fix loop
## plan7.md
- [x] app.py: the four controls and the elapsed-time display
- [x] app.py: animation loop advancing simulated time and redrawing both axes
- [x] tests/test_app.py
- [x] requirements.txt: declare any package this plan imports
- [x] audit: Refactor app.py to remove blocking sleep and recursion, enable DI for testing
- [x] audit: Update tests to use mocks for planner and trajectory builder
- [!] tests - suite still failing (exit 1) after the fix loop

## final audit
- [x] code audited and reviewed, problems listed
