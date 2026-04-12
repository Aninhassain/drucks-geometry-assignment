## Task 4: OrcaSlicer Codebase Navigation

### Question

Find where layer height is applied during the slicing process. Describe the call chain from the user-facing setting (in the UI or config) down to where it is used to compute the Z position of each layer.

---

### Answer

Layer height flows through OrcaSlicer in five stages: **Config Definition -> Slicing Parameters -> Layer Height Profile -> Z Position Generation -> Layer Object Creation**. Below is each step with the key files, functions, and line numbers.

---

### 1. Config Definition (User-Facing Setting)

**`src/libslic3r/PrintConfig.hpp:904`**

The `layer_height` setting is declared as a `ConfigOptionFloat` inside the `PrintObjectConfig` class via a macro-based declaration:

```cpp
((ConfigOptionFloat, layer_height))
```

**`src/libslic3r/PrintConfig.cpp:698-704`**

The setting is registered with its UI metadata — label, tooltip, category, and default value:

```cpp
def = this->add("layer_height", coFloat);
def->label = L("Layer height");
def->category = L("Quality");
def->tooltip = L("Slicing height for each layer...");
def->sidetext = L("mm");
def->min = 0;
def->set_default_value(new ConfigOptionFloat(INITIAL_LAYER_HEIGHT));
```

The default is `INITIAL_LAYER_HEIGHT` (0.2 mm), defined in `PrintConfigConstants.hpp`.

---

### 2. Config to SlicingParameters

**`src/libslic3r/PrintObject.cpp:3390-3396`** — `PrintObject::update_slicing_parameters()`

When a `PrintObject` prepares for slicing, it calls `SlicingParameters::create_from_config()`, passing the print config and object config (which holds `layer_height`).

**`src/libslic3r/Slicing.cpp:62-89`** — `SlicingParameters::create_from_config()`

This function reads the user's layer height and stores it in a `SlicingParameters` struct:

```cpp
// Line 81
params.layer_height = object_config.layer_height.value;
```

It also computes the first-layer height (line 69-70), using `layer_height` as fallback if `initial_layer_print_height` is not set:

```cpp
coordf_t initial_layer_print_height = (print_config.initial_layer_print_height.value <= 0) ?
    object_config.layer_height.value : print_config.initial_layer_print_height.value;
```

---

### 3. Building the Layer Height Profile

**`src/libslic3r/Slicing.cpp:169-240`** — `layer_height_profile_from_ranges()`

This function converts per-range layer height overrides (from the UI's height range editor) into a piecewise-constant profile — a flat vector of `[z, height, z, height, ...]` pairs.

For Z regions **without** a user-specified override, it fills in the default `slicing_params.layer_height` (lines 225-226 and 235-236):

```cpp
lh_append(z, slicing_params.layer_height);
lh_append(lo, slicing_params.layer_height);
```

For regions **with** an override, it uses the height from `layer_config_ranges` (line 184):

```cpp
coordf_t height = it_range->second.option("layer_height")->getFloat();
```

---

### 4. Z Position Computation (Core Algorithm)

**`src/libslic3r/Slicing.cpp:742-802`** — `generate_object_layers()`

This is the function that converts the layer height profile into actual Z coordinates. It returns a flat vector of `[z_bottom, z_top, z_bottom, z_top, ...]` pairs.

The core loop (lines 765-797):

```cpp
while (slice_z < slicing_params.object_print_z_height()) {
    // Look up height from the layer_height_profile at the current Z (line 778-779)
    height = layer_height_profile[idx_layer_height_profile + 1];

    // Interpolate between profile entries if between two control points (line 784)
    height = lerp(h1, h2, (slice_z - z1) / (z2 - z1));

    // KEY COMPUTATION — accumulate layer height into Z position (line 793-794)
    out.push_back(print_z);      // bottom of layer
    print_z += height;           // Z advances by one layer height
    out.push_back(print_z);      // top of layer
}
```

**Line 794 (`print_z += height`) is where layer height directly determines the Z position of every layer in the object.**

---

### 5. Layer Object Creation

**`src/libslic3r/PrintObjectSlice.cpp:23-46`** — `new_layers()`

The Z-coordinate pairs from `generate_object_layers()` are converted into `Layer` objects:

```cpp
// Lines 33-37
for (size_t i_layer = 0; i_layer < object_layers.size(); i_layer += 2) {
    coordf_t lo = object_layers[i_layer];           // bottom Z
    coordf_t hi = object_layers[i_layer + 1];       // top Z
    coordf_t slice_z = 0.5 * (lo + hi);             // midpoint for mesh slicing
    Layer *layer = new Layer(id++, print_object, hi - lo, hi + zmin, slice_z);
}
```

Each `Layer` stores (defined in `src/libslic3r/Layer.hpp:131-133`):
- `slice_z` — the Z at which the mesh is intersected (midpoint of the layer)
- `print_z` — the Z the nozzle prints at (top of the layer)
- `height` — the layer thickness (`hi - lo`, which equals the layer height from the profile)

---

### 6. Orchestration — Where It All Comes Together

**`src/libslic3r/PrintObjectSlice.cpp:789-800`** — `PrintObject::slice()`

This is the top-level entry point that chains the entire flow together:

```cpp
// Line 796: Build height profile from config + user overrides
this->update_layer_height_profile(*this->model_object(), m_slicing_params, layer_height_profile);

// Line 800: Generate Z positions, then create Layer objects
m_layers = new_layers(this,
    generate_object_layers(m_slicing_params, layer_height_profile, m_config.precise_z_height.value));
```

---

### Call Chain Summary

```
PrintObjectConfig::layer_height           (PrintConfig.hpp:904, PrintConfig.cpp:698)
        |
        v
PrintObject::update_slicing_parameters()  (PrintObject.cpp:3390)
        |
        v
SlicingParameters::create_from_config()   (Slicing.cpp:62)
  -> params.layer_height = object_config.layer_height.value   (Slicing.cpp:81)
        |
        v
PrintObject::slice()                      (PrintObjectSlice.cpp:789)
        |
        v
layer_height_profile_from_ranges()        (Slicing.cpp:169)
  -> fills profile with slicing_params.layer_height           (Slicing.cpp:225-226, 235-236)
        |
        v
generate_object_layers()                  (Slicing.cpp:742)
  -> print_z += height                    (Slicing.cpp:794)  <-- Z position computed here
        |
        v
new_layers()                              (PrintObjectSlice.cpp:23)
  -> Layer(id, obj, height, print_z, slice_z)                 (Layer.hpp:251)
```

---

### Search Strategy

1. **Started with config**: Searched for `"layer_height"` in `PrintConfig.hpp` and `PrintConfig.cpp` to find the user-facing setting definition and its default value.
2. **Traced into slicing parameters**: Searched for `layer_height` usage in `Slicing.cpp` to find `SlicingParameters::create_from_config()`, which copies the config value into the slicing parameter struct.
3. **Found the height profile builder**: Followed references to `slicing_params.layer_height` in `Slicing.cpp` to find `layer_height_profile_from_ranges()`, which builds the piecewise layer height profile.
4. **Found Z computation**: Searched for `generate_object_layers` in `Slicing.cpp` — this is the function that iterates the height profile and accumulates `print_z += height` to compute each layer's Z position.
5. **Found layer creation**: Searched for where `generate_object_layers` is called in `PrintObjectSlice.cpp`, leading to `new_layers()` which constructs `Layer` objects with the final Z coordinates.
6. **Verified the orchestration**: Read `PrintObject::slice()` to confirm the complete call chain from config through to layer creation.
