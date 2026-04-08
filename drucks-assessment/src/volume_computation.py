import struct
import numpy as np

def read_stl(file_path):
    """Reads an STL file and returns the vertices of the triangles."""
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
            attr_byte_count = f.read(2)

        return triangles

def compute_signed_volume(v1, v2, v3):
    """Computes the signed volume of a tetrahedron formed by the origin and the triangle."""
    v321 = v3[0] * v2[1] * v1[2]
    v231 = v2[0] * v3[1] * v1[2]
    v312 = v3[0] * v1[1] * v2[2]
    v132 = v1[0] * v3[1] * v2[2]
    v213 = v2[0] * v1[1] * v3[2]
    v123 = v1[0] * v2[1] * v3[2]
    return (1.0 / 6.0) * (-v321 + v231 + v312 - v132 - v213 + v123)

def compute_volume(stl_file):
    """Computes the volume of the mesh in the STL file."""
    triangles = read_stl(stl_file)
    total_volume = 0.0

    for v1, v2, v3 in triangles:
        total_volume += compute_signed_volume(v1, v2, v3)

    return abs(total_volume)

if __name__ == "__main__":
    stl_file = "../data/DrucksShoe.stl"  # Adjust path as needed
    volume = compute_volume(stl_file)
    print(f"Computed Volume: {volume} mm³")