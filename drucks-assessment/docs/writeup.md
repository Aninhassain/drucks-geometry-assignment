# Drucks Assessment — Write-Up

## Overview

This project analyses a 3D shoe model (`DrucksShoe.stl`) by computing its volume, bounding box, layer count, and an estimated print time, then comparing each result against OrcaSlicer's output. A separate codebase navigation task traces how layer height flows through the OrcaSlicer source code.

All source code is in Python and can be run from the command line:

```bash
python src/main.py                       # uses default STL path
python src/main.py path/to/model.stl     # custom STL file
```

---

## Consolidated Results Table

| Metric | Computed | OrcaSlicer | Difference |
|---|---|---|---|
| Volume | 406,550.65 mm³ | 406,547.0 mm³ | 0.0009% |
| Bounding Box X | -6.95 to 282.61 mm | — | — |
| Bounding Box Y | -62.76 to 46.27 mm | — | — |
| Bounding Box Z | -6.38 to 109.87 mm | — | — |
| Model Height | 116.25 mm | 116.20 mm | ~0.04% |
| Layer Count | 581 | 581 | 0 |
| Print Time | 221.85 min | ~318 min (estimated hollow shell) | ~1.4x under |

---

## Task 1: Volume Computation

### Approach
The volume is computed using the **signed tetrahedra method**. Each triangle in the STL mesh forms a tetrahedron with the origin. The signed volume of each tetrahedron is calculated via a 3x3 determinant of the vertex coordinates, and all signed volumes are summed. The absolute value of the sum gives the total enclosed volume.

### Assumptions
- The STL mesh is watertight (closed, manifold) with consistent face winding order.
- The file is in binary STL format.
- Units are millimetres.

### Result
- **Computed**: 406,550.65 mm³
- **OrcaSlicer**: 406,547.0 mm³
- **Difference**: 0.0009% — effectively identical, confirming the implementation is correct.

### Observations
The signed tetrahedra method is numerically robust and requires no mesh pre-processing. The tiny discrepancy (~3.6 mm³ out of 406K) is likely due to floating-point precision differences between our Python implementation and OrcaSlicer's C++ code.

---

## Task 2: Bounding Box and Layer Count

### Approach
The axis-aligned bounding box is found by scanning all vertex coordinates for min/max in each axis. The model height is `max_z - min_z`. The layer count is `floor(model_height / layer_height)` with a layer height of 0.2 mm.

### Assumptions
- Layer height: 0.2 mm (OrcaSlicer default).
- The model is printed in its natural orientation (no rotation).
- The first layer starts at `min_z`.

### Result
- **Bounding Box**: X [-6.95, 282.61], Y [-62.76, 46.27], Z [-6.38, 109.87]
- **Model Height**: 116.25 mm (OrcaSlicer: 116.20 mm)
- **Layer Count**: 581 (matches OrcaSlicer)

### Commentary on Print Orientation

The shoe model is an organic shape and does not sit flat on its own. Its natural print orientation is sole-down, which gives the tallest Z extent (~116 mm) and therefore the maximum layer count (581 layers at 0.2 mm).

If the model were rotated, the layer count would change because the Z extent changes:
- **Sole-down (natural)**: Z extent ~116 mm, 581 layers. Maximises stability on the print bed and minimises overhangs, but produces the most layers.
- **On its side (Y-up)**: Z extent ~109 mm, fewer layers. However, the shoe's curved walls would require extensive support material, and the unsupported overhangs would degrade surface quality.
- **Toe-up (X-up)**: Z extent ~290 mm, ~1450 layers. This orientation would be impractical — the tall, narrow profile is mechanically unstable, and the layer count nearly triples.

In practice, sole-down is the correct orientation because it balances print quality, structural integrity, and minimal support usage — which is what OrcaSlicer defaults to when the model is imported.

### Observations
The slight height discrepancy (~0.05 mm) between our computed value and OrcaSlicer is likely due to OrcaSlicer rounding or applying a small Z offset for the first layer.

---

## Task 3: Perimeter-Based Print Time Estimation

### Approach
Each layer's perimeter is approximated as an ellipse fitted to the bounding box dimensions. The total print time is:

```
T = sum(perimeter * wall_count / print_speed) for each layer
```

With a uniform perimeter across all layers, this simplifies to:

```
T = (perimeter * layer_count * wall_count) / print_speed
```

### Parameters Used
- **Perimeter approximation**: Ellipse from bounding box — `2 * pi * sqrt((length² + width²) / 2)`
- **Wall count**: 1
- **Print speed**: 60 mm/s

### Result
- **Estimated**: 221.85 minutes
- **OrcaSlicer (full print)**: 468 minutes (7h 48m)
- **OrcaSlicer (hollow shell, estimated)**: ~318 minutes — subtracting internal solid infill (1h 31m) and internal bridge (59m 20s) from the full print time
- **Ratio**: OrcaSlicer hollow shell is ~1.4x longer than our estimate

### Why the Discrepancy

Even after removing infill, the estimate is ~1.4x lower than OrcaSlicer's hollow-shell time. The remaining gap is explained by:

1. **Simplified geometry** — the shoe's complex cross-section is approximated as a single ellipse per layer, which underestimates the true perimeter. The actual contour of a shoe varies dramatically across Z heights and is far more complex than an ellipse.
2. **Travel moves** — the nozzle must travel between perimeter segments without extruding. OrcaSlicer reports ~58 minutes of travel time, which the formula ignores entirely.
3. **Top/bottom surfaces and bridges** — even a hollow shell produces some top surfaces (49m) and bridges (59m 42s) where the geometry closes. These are not pure wall perimeters but are still printed.
4. **Overhang walls** — overhangs (15m 8s) are printed at slower speeds for quality, adding time the formula does not capture.
5. **No motion planning** — acceleration, deceleration, retraction, and layer changes are ignored. The formula assumes instant, constant-velocity movement.

### What I Would Improve
- Slice the actual STL mesh at each Z height to get true per-layer perimeters instead of an ellipse approximation.
- Use the correct wall count from the slicer profile (2+ walls).
- Apply different speeds per feature type (outer wall, inner wall, infill).
- Add a travel-time estimate based on the bounding box diagonal per layer.
- Add acceleration/deceleration modelling using trapezoidal velocity profiles.

---

## Task 4: OrcaSlicer Codebase Navigation

See [Task 4 OrcaSlicer Codebase Navigation.md](Task%204%20OrcaSlicer%20Codebase%20Navigation.md) for the full call-chain analysis with file paths and line numbers.

### Summary

Layer height flows through OrcaSlicer in five stages:

1. **Config** — `layer_height` declared as `ConfigOptionFloat` in `PrintConfig.hpp:904`, registered with default 0.2 mm in `PrintConfig.cpp:698`
2. **SlicingParameters** — copied into `params.layer_height` via `SlicingParameters::create_from_config()` at `Slicing.cpp:81`
3. **Height Profile** — `layer_height_profile_from_ranges()` (`Slicing.cpp:169`) builds a Z-to-height profile, using the config value as default
4. **Z Computation** — `generate_object_layers()` (`Slicing.cpp:742`) accumulates `print_z += height` (line 794) to produce layer Z positions
5. **Layer Creation** — `new_layers()` (`PrintObjectSlice.cpp:23`) creates `Layer` objects storing `print_z`, `height`, and `slice_z`

### Search Strategy
Started from the config definition (`layer_height` in PrintConfig), traced into `SlicingParameters`, then followed the data through the layer height profile builder and into `generate_object_layers()` where Z positions are computed. Verified the full chain via `PrintObject::slice()`.
