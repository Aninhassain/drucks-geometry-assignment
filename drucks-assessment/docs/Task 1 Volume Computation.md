## Task 1: Volume Computation

### Report

- **Computed Volume**: 406,550.65 mm³
- **OrcaSlicer Volume**: 406,547.0 mm³
- **Percentage Difference**: 0.0009%

### Explanation of the Signed Tetrahedra Method

For each triangle in the mesh, we form a tetrahedron between that triangle and the origin (0, 0, 0). The signed volume of this tetrahedron is:

```
V_signed = (1/6) * det([v1, v2, v3])
```

The determinant is the scalar triple product of the three vertex position vectors, expanded into six terms.

**Why it works:** The sign of each tetrahedron's volume depends on the triangle's winding order relative to the origin. Outward-facing triangles contribute positive volume; inward-facing ones contribute negative volume. Over a closed mesh, the positive and negative contributions cancel everywhere *outside* the surface — the only volume that survives the sum is the volume *enclosed* by the mesh. This is a consequence of the divergence theorem.

The method works regardless of where the origin is, requires no mesh pre-processing, and runs in O(n) time with a single pass over all triangles. We take `abs()` of the final sum to handle meshes with inverted winding order.

### Observations

The 0.0009% discrepancy (~3.6 mm³ out of 406K) is likely due to floating-point precision differences between Python's 64-bit doubles and OrcaSlicer's C++ accumulation order, or minor mesh repairs OrcaSlicer may apply before computing volume.