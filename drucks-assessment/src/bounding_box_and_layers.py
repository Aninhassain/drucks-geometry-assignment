import struct

def read_stl(file_path):
    """Reads an STL file and returns the vertices of the triangles."""
    with open(file_path, 'rb') as f:
        header = f.read(80)
        num_triangles = struct.unpack('<I', f.read(4))[0]
        vertices = []

        for _ in range(num_triangles):
            normal = struct.unpack('<fff', f.read(12))
            v1 = struct.unpack('<fff', f.read(12))
            v2 = struct.unpack('<fff', f.read(12))
            v3 = struct.unpack('<fff', f.read(12))
            vertices.extend([v1, v2, v3])
            attr_byte_count = f.read(2)

        return vertices

def compute_bounding_box(vertices):
    """Computes the axis-aligned bounding box from the vertices."""
    min_x = min(v[0] for v in vertices)
    max_x = max(v[0] for v in vertices)
    min_y = min(v[1] for v in vertices)
    max_y = max(v[1] for v in vertices)
    min_z = min(v[2] for v in vertices)
    max_z = max(v[2] for v in vertices)

    return (min_x, max_x, min_y, max_y, min_z, max_z)

def compute_layer_count(z_extent, layer_height=0.2):
    """Computes the number of complete layers given the Z extent and layer height."""
    return int(z_extent // layer_height)

if __name__ == "__main__":
    stl_file = "../data/DrucksShoe.stl"  # Adjust path as needed
    vertices = read_stl(stl_file)

    # Compute bounding box
    bounding_box = compute_bounding_box(vertices)
    print(f"Bounding Box: {bounding_box}")

    # Compute model height and layer count
    model_height = bounding_box[5] - bounding_box[4]  # max_z - min_z
    layer_count = compute_layer_count(model_height)

    print(f"Model Height: {model_height} mm")
    print(f"Layer Count: {layer_count}")