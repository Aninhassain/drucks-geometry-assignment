## Task 3: Perimeter-Based Print Time Estimation

### Report

- **Formula**:
  \[
  T = \sum_{i=1}^{n} \frac{P_i \cdot W}{S}
  \]
  Where:
  - \(T\): Total print time (seconds)
  - \(P_i\): Perimeter of layer \(i\) (mm)
  - \(W\): Wall count (number of perimeters per layer)
  - \(S\): Print speed (mm/s)

- **Estimated Print Time**: 221.85 minutes
- **OrcaSlicer Full Print Time**: 468 minutes (7h 48m)
- **OrcaSlicer Hollow Shell (estimated)**: ~318 minutes — subtracting internal solid infill (1h 31m) and internal bridge (59m 20s)
- **Ratio (hollow shell)**: OrcaSlicer is ~1.4x longer than our estimate

### Explanation of Discrepancy

The assessment specifies a hollow shell (0% infill, 1 wall). OrcaSlicer was sliced with default settings (including infill), so we approximate the hollow-shell time by subtracting infill-related line types from the total. Even after this adjustment, OrcaSlicer's estimate (~318 min) exceeds ours (222 min) by ~1.4x. The remaining gap is explained by:

#### 1. Simplified geometry (ellipse approximation)
The formula approximates each layer's cross-section as a single ellipse derived from the bounding box. The actual shoe model has a complex, non-convex cross-section whose true perimeter differs from an elliptical fit. The perimeter also varies significantly layer-to-layer as the shoe geometry changes in Z.

#### 2. Travel moves ignored
The nozzle must travel between perimeter segments without extruding. OrcaSlicer reports ~58 minutes of travel time, which the formula ignores entirely.

#### 3. Top/bottom surfaces and bridges
Even a hollow shell produces top surfaces (49m) and bridges (59m 42s) where the geometry closes over. These are not pure wall perimeters but are still printed.

#### 4. Overhang walls
Overhangs (15m 8s) are printed at reduced speeds for quality, adding time the formula does not capture.

#### 5. No motion planning
The formula assumes constant-velocity extrusion with no acceleration, deceleration, retraction, or layer change moves. Real printers must decelerate at corners, retract filament, and lift the nozzle between segments.