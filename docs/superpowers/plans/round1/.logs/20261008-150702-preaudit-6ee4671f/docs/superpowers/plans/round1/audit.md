# Audit - passe de correction 1

## plan2.md
1. **Hardcoded fallback for robot heading**
   - File: app.py:218
   - Issue: `heading = record.get('angle', 0)` uses a hardcoded 0 as a fallback.
   - Why it matters: Violates R0. If the first record is missing an angle, the robot will point in an arbitrary direction without warning.
2. **Happy-path only tests for animation**
   - File: tests/test_app.py:78
   - Issue: `test_start_advances_simulation` only verifies that the index increments and views update.
   - Why it matters: It doesn't verify the failure path where the trajectory might be corrupted or empty, relying on other tests for basic error handling.

The plan was reviewed and no new problems were found.

## plan3.md
The plan was reviewed and no problem was found.

## plan4.md
1. **Hardcoded robot triangle vertices**
   - File: render_map.py:138
   - Issue: The vertices `(size / 2, 0), (-size / 4, size / 2), (-size / 4, -size / 2)` are hardcoded.
   - Why it matters: Violates R0. The robot's visual representation (shape/proportions) should be configurable.
2. **Silent fallback for robot color**
   - File: render_map.py:36
   - Issue: `self.colors.get('robot', 'blue')` uses a hardcoded 'blue' fallback.
   - Why it matters: Violates R3 and R8. A missing configuration value should be an explicit error, not a silent fallback to a hardcoded value.
