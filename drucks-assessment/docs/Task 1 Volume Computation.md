## Task 1: Volume Computation

### Report

- **Computed Volume**: 406550.646147601 mm³
- **Percentage Difference**: To be calculated after comparing with OrcaSlicer's reported value.

### Explanation of the Signed Tetrahedra Method

The signed tetrahedra method calculates the volume of a 3D mesh by decomposing it into tetrahedra formed between the origin and each triangular face of the mesh. The signed volume of each tetrahedron is computed using the determinant of a matrix formed by the triangle's vertices. Summing these signed volumes gives the total volume of the mesh. The method accounts for orientation, ensuring that overlapping or inverted triangles are handled correctly.