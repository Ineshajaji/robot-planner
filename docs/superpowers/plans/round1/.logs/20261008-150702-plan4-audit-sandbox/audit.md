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
The plan was reviewed and the previous issues (hardcoded robot vertices and color fallback) were fixed.

1. **Incomplete error path for obstacle configuration**
   - File: render_map.py:78
   - Issue: The `else` block raises a `KeyError` but doesn't specify which keys are missing or where they were expected.
   - Why it matters: Violates R3. A missing configuration value must be an explicit error that names the key and the file.
