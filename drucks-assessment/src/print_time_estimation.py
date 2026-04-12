import math

def estimate_print_time(bounding_box, layer_height, wall_count, print_speed):
    """
    Estimates the print time for a hollow shell model.

    Parameters:
        bounding_box (tuple): A tuple of (min_x, max_x, min_y, max_y, min_z, max_z).
        layer_height (float): Height of each layer in mm.
        wall_count (int): Number of walls (perimeters) per layer.
        print_speed (float): Print speed in mm/s.

    Returns:
        float: Estimated print time in seconds.
    """
    min_x, max_x, min_y, max_y, min_z, max_z = bounding_box

    # Correct dimensions
    length = max_x - min_x
    width = max_y - min_y

    # Better perimeter approximation (ellipse)
    perimeter = 2 * math.pi * math.sqrt((length**2 + width**2) / 2)

    # Layer count
    z_extent = max_z - min_z
    layer_count = int(z_extent // layer_height)

    # Total time
    total_time = (perimeter * layer_count * wall_count) / print_speed

    return total_time

if __name__ == "__main__":
    # Example bounding box and parameters
    bounding_box = (-6.95, 282.61, -62.76, 46.27, -6.38, 109.87)  # Example values
    layer_height = 0.2  # mm
    wall_count = 1  # Single wall
    print_speed = 60  # mm/s

    estimated_time = estimate_print_time(bounding_box, layer_height, wall_count, print_speed)
    estimated_time_minutes = estimated_time / 60  # Convert to minutes

    print(f"Estimated Print Time: {estimated_time_minutes:.2f} minutes")