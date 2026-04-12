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
- **OrcaSlicer's Reported Print Time**: (value to be noted)

### Explanation of Discrepancy

The estimated print time is based solely on the perimeters of each layer, the wall count, and the print speed. However, OrcaSlicer accounts for additional factors such as:
- Acceleration and deceleration of the print head.
- Retraction and travel moves.
- Layer transitions and nozzle priming.

These factors introduce additional time that is not captured in the simplified formula, leading to a discrepancy between the estimated and reported print times.