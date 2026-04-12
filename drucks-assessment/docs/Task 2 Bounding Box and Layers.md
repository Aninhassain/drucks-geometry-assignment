## Task 2: Bounding Box and Layer Count

### Report

- **Bounding Box**: min_x = -6.9531, max_x = 282.6100, min_y = -62.7636, max_y = 46.2665, min_z = -6.3774, max_z = 109.8695
- **Model Height**: 116.2469 mm
- **Layer Count**: 581

### Commentary on Print Orientation

The shoe model is an organic shape and does not sit flat on its own. Its natural print orientation is sole-down, which gives the tallest Z extent (~116 mm) and therefore the maximum layer count (581 layers at 0.2 mm).

If the model were rotated, the layer count would change because the Z extent changes:
- **Sole-down (natural)**: Z extent ~116 mm, 581 layers. Maximises stability on the print bed and minimises overhangs, but produces the most layers.
- **On its side (Y-up)**: Z extent ~109 mm, fewer layers. However, the shoe's curved walls would require extensive support material, and the unsupported overhangs would degrade surface quality.
- **Toe-up (X-up)**: Z extent ~290 mm, ~1450 layers. This orientation would be impractical — the tall, narrow profile is mechanically unstable, and the layer count nearly triples.

In practice, sole-down is the correct orientation because it balances print quality, structural integrity, and minimal support usage.