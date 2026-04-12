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
- **OrcaSlicer's Reported Print Time**: 528 minutes (8h 48m)

### Explanation of Discrepancy

The estimated print time (222 min) is roughly 2.4x lower than OrcaSlicer's reported time (528 min). This is because the simplified formula only captures a fraction of what the printer actually does. The key limitations are:

#### 1. Only perimeter extrusion is estimated
The formula accounts for wall perimeters only. OrcaSlicer's time breakdown shows significant time spent on operations the formula ignores entirely:
- **Internal solid infill**: 1h 34m
- **Top surface**: 28m
- **Bridges**: 33m 14s
- **Overhang walls**: 20m 56s
- **Travel moves**: 51m 13s
- **Brim**: 31s

These ignored operations account for approximately 3h 47m of additional print time.

#### 2. Simplified geometry (ellipse approximation)
The formula approximates each layer's cross-section as a single ellipse derived from the bounding box. The actual shoe model has a complex, non-convex cross-section whose true perimeter differs from an elliptical fit. The perimeter also varies significantly layer-to-layer as the shoe geometry changes in Z.

#### 3. Single wall count
The script uses `wall_count = 1`, but OrcaSlicer's breakdown shows both inner walls (1h 52m) and outer walls (1h 51m), indicating at least 2 perimeters per layer.

#### 4. Uniform print speed assumption
The formula uses a flat 60 mm/s for all extrusion. In practice, OrcaSlicer uses different speeds for different features — outer walls are typically printed slower (30-40 mm/s) for surface quality, while infill may be printed faster.

#### 5. No motion planning
The formula assumes constant-velocity extrusion with no acceleration, deceleration, retraction, or travel moves. OrcaSlicer's motion planner accounts for all of these, with travel moves alone contributing 51 minutes.