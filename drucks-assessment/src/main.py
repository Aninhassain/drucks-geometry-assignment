"""
Drucks Assessment — Unified CLI Entry Point
Runs all analysis tasks (volume, bounding box, layers, print time) against a given STL file.

Usage:
    python main.py <path_to_stl>
    python main.py                  (defaults to ../data/DrucksShoe.stl)
"""

import sys
import os
import math
import struct


# ---------------------------------------------------------------------------
# STL Reader
# ---------------------------------------------------------------------------

def read_stl(file_path):
    """Reads a binary STL file and returns a list of triangles (v1, v2, v3)."""
    with open(file_path, 'rb') as f:
        header = f.read(80)
        num_triangles = struct.unpack('<I', f.read(4))[0]
        triangles = []

        for _ in range(num_triangles):
            normal = struct.unpack('<fff', f.read(12))
            v1 = struct.unpack('<fff', f.read(12))
            v2 = struct.unpack('<fff', f.read(12))
            v3 = struct.unpack('<fff', f.read(12))
            triangles.append((v1, v2, v3))
            f.read(2)  # attribute byte count

        return triangles


# ---------------------------------------------------------------------------
# Task 1: Volume Computation (Signed Tetrahedra Method)
# ---------------------------------------------------------------------------

def compute_signed_volume(v1, v2, v3):
    """Signed volume of the tetrahedron formed by the origin and a triangle."""
    v321 = v3[0] * v2[1] * v1[2]
    v231 = v2[0] * v3[1] * v1[2]
    v312 = v3[0] * v1[1] * v2[2]
    v132 = v1[0] * v3[1] * v2[2]
    v213 = v2[0] * v1[1] * v3[2]
    v123 = v1[0] * v2[1] * v3[2]
    return (1.0 / 6.0) * (-v321 + v231 + v312 - v132 - v213 + v123)


def compute_volume(triangles):
    """Computes the total mesh volume using the signed tetrahedra method."""
    total = 0.0
    for v1, v2, v3 in triangles:
        total += compute_signed_volume(v1, v2, v3)
    return abs(total)


# ---------------------------------------------------------------------------
# Task 2: Bounding Box and Layer Count
# ---------------------------------------------------------------------------

def compute_bounding_box(triangles):
    """Returns (min_x, max_x, min_y, max_y, min_z, max_z) from triangle vertices."""
    all_x, all_y, all_z = [], [], []
    for v1, v2, v3 in triangles:
        for v in (v1, v2, v3):
            all_x.append(v[0])
            all_y.append(v[1])
            all_z.append(v[2])
    return (min(all_x), max(all_x),
            min(all_y), max(all_y),
            min(all_z), max(all_z))


def compute_layer_count(z_extent, layer_height=0.2):
    """Number of complete layers given the Z extent and layer height."""
    return int(z_extent // layer_height)


# ---------------------------------------------------------------------------
# Task 3: Perimeter-Based Print Time Estimation
# ---------------------------------------------------------------------------

def estimate_print_time(bounding_box, layer_height, wall_count, print_speed):
    """
    Estimates print time using an elliptical perimeter approximation.

    This is a simplified estimate — see the write-up for known limitations.
    """
    min_x, max_x, min_y, max_y, min_z, max_z = bounding_box

    length = max_x - min_x
    width = max_y - min_y

    # Elliptical perimeter approximation (Ramanujan)
    perimeter = 2 * math.pi * math.sqrt((length**2 + width**2) / 2)

    z_extent = max_z - min_z
    layer_count = int(z_extent // layer_height)

    total_time_seconds = (perimeter * layer_count * wall_count) / print_speed
    return total_time_seconds


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main():
    # Resolve STL file path
    if len(sys.argv) > 1:
        stl_path = sys.argv[1]
    else:
        stl_path = os.path.join(os.path.dirname(__file__), '..', 'data', 'DrucksShoe.stl')

    stl_path = os.path.abspath(stl_path)

    if not os.path.isfile(stl_path):
        print(f"Error: STL file not found at {stl_path}")
        sys.exit(1)

    print(f"STL File: {stl_path}")
    print("=" * 65)

    # Read STL
    triangles = read_stl(stl_path)
    print(f"Triangles loaded: {len(triangles)}")
    print()

    # --- Task 1: Volume ---
    volume = compute_volume(triangles)
    orca_volume = 406547.0
    pct_diff = abs(volume - orca_volume) / orca_volume * 100

    print("Task 1: Volume Computation")
    print("-" * 40)
    print(f"  Computed Volume:    {volume:.4f} mm³")
    print(f"  OrcaSlicer Volume:  {orca_volume:.1f} mm³")
    print(f"  Difference:         {pct_diff:.4f}%")
    print()

    # --- Task 2: Bounding Box & Layers ---
    bbox = compute_bounding_box(triangles)
    min_x, max_x, min_y, max_y, min_z, max_z = bbox
    model_height = max_z - min_z
    layer_height = 0.2
    layer_count = compute_layer_count(model_height, layer_height)

    print("Task 2: Bounding Box and Layer Count")
    print("-" * 40)
    print(f"  X range: {min_x:.4f}  to  {max_x:.4f}  ({max_x - min_x:.4f} mm)")
    print(f"  Y range: {min_y:.4f}  to  {max_y:.4f}  ({max_y - min_y:.4f} mm)")
    print(f"  Z range: {min_z:.4f}  to  {max_z:.4f}  ({max_z - min_z:.4f} mm)")
    print(f"  Model Height:  {model_height:.4f} mm")
    print(f"  Layer Height:  {layer_height} mm")
    print(f"  Layer Count:   {layer_count}")
    print()

    # --- Task 3: Print Time Estimation ---
    wall_count = 1
    print_speed = 60  # mm/s
    time_seconds = estimate_print_time(bbox, layer_height, wall_count, print_speed)
    time_minutes = time_seconds / 60
    orca_time_full = 468       # 7h 48m (full print with infill)
    orca_time_hollow = 318     # estimated hollow shell (subtract infill + internal bridge)

    print("Task 3: Print Time Estimation")
    print("-" * 40)
    print(f"  Wall count:           {wall_count}")
    print(f"  Print speed:          {print_speed} mm/s")
    print(f"  Estimated Time:       {time_minutes:.2f} minutes")
    print(f"  OrcaSlicer (full):    {orca_time_full} minutes (7h 48m)")
    print(f"  OrcaSlicer (hollow):  ~{orca_time_hollow} minutes (estimated)")
    print(f"  Ratio (hollow/Est):   {orca_time_hollow / time_minutes:.2f}x")
    print()

    # --- Results Table ---
    print("=" * 65)
    print("RESULTS SUMMARY")
    print("=" * 65)
    print(f"{'Metric':<30} {'Computed':<20} {'OrcaSlicer':<15}")
    print("-" * 65)
    print(f"{'Volume (mm³)':<30} {volume:<20.2f} {orca_volume:<15.1f}")
    print(f"{'Bounding Box X (mm)':<30} {f'{min_x:.2f} to {max_x:.2f}':<20}")
    print(f"{'Bounding Box Y (mm)':<30} {f'{min_y:.2f} to {max_y:.2f}':<20}")
    print(f"{'Bounding Box Z (mm)':<30} {f'{min_z:.2f} to {max_z:.2f}':<20}")
    print(f"{'Model Height (mm)':<30} {model_height:<20.4f} {'116.20':<15}")
    print(f"{'Layer Count':<30} {layer_count:<20} {'581':<15}")
    print(f"{'Print Time (min)':<30} {time_minutes:<20.2f} {f'~{orca_time_hollow} (hollow)':<15}")
    print(f"{'Volume Difference':<30} {f'{pct_diff:.4f}%':<20}")


if __name__ == "__main__":
    main()
