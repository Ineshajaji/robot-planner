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

## final audit

1. **Silent fallback for robot heading**
   - File: app.py:218
   - Issue: `heading = record.get('angle', 0.0)` uses a hardcoded 0.0 as a fallback when 'angle' is missing.
   - Why it matters: Violates R8 (no silent fallback). If the record is missing the angle, the robot will orient arbitrarily without warning, masking a data integrity issue in the trajectory generation.

2. **Incomplete error message for missing obstacle configuration**
   - File: render_map.py:78
   - Issue: The `else` block in `_draw_obstacle` raises `KeyError("Obstacle configuration missing 'center'/'size' or 'min_col'/'max_col'")`.
   - Why it matters: Violates R3 (missing configuration value is an explicit error naming the key and file). The error message does not specify exactly which key is missing or from which configuration section, making debugging difficult.

3. **Missing validation for `robot` configuration keys**
   - File: render_map.py:184
   - Issue: `set_robot` accesses `self.config['robot']['vertices']` without checking if it exists.
   - Why it matters: Violates R3. If the `robot` section or `vertices` key is missing from the configuration, the application will crash with an unhelpful `KeyError` instead of a descriptive error message.

4. **Missing validation for `display` configuration keys in VelocityView**
   - File: render_velocity.py:28
   - Issue: `self.margin = display['velocity_margin']` is accessed without checking if the key exists.
   - Why it matters: Violates R3. If `velocity_margin` is missing, the application will crash with a generic `KeyError` instead of a descriptive error.

5. **Missing validation for `time` configuration keys in RobotApp**
   - File: app.py:42
   - Issue: `frame_interval_ms = self.config['time']['frame_interval_ms']` is accessed without checking if the key exists.
   - Why it matters: Violates R3. If `frame_interval_ms` is missing, the application will crash with a generic `KeyError`.

6. **Missing validation for `time` configuration keys in RobotApp**
   - File: app.py:88
   - Issue: `default_time = str(self.config['time']['default_final_s'])` is accessed without checking if the key exists.
   - Why it matters: Violates R3. If `default_final_s` is missing, the application will crash with a generic `KeyError`.

7. **Missing validation for `time` configuration keys in RobotApp**
   - File: app.py:262
   - Issue: `resolution = self.config['time']['clock_resolution_s']` is accessed without checking if the key exists.
   - Why it matters: Violates R3. If `clock_resolution_s` is missing, the application will crash with a generic `KeyError`.
