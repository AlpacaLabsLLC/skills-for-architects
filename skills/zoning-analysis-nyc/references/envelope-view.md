# 3D envelope view

The optional last step of a [zoning analysis](../SKILL.md). It draws the buildable envelope from a finished analysis as an interactive page: an artifact in Claude, an HTML file elsewhere. It uses Three.js with OrbitControls from a CDN, so the page needs an internet connection; without one it opens, but the 3D scene does not draw.

## Two rules

1. **Draw only the geometry and controls in the analysis.** Never add a setback, height, inset or lot shape the analysis does not state, and never recalculate an older report under current rules. If the analysis lacks something the view needs, name it and stop, or go back and establish it from its source.
2. **Show unverified inputs as unverified.** A value the analysis marks as assumed, unverified or unknown is labeled "unverified" in the drawing and in the parameters panel, with dashed edges and its own line in the legend. Carry the analysis date and source limits into the page. A hypothetical scenario is drawn only when the user asks for one, and is labeled hypothetical.

## Envelope data

The view is drawn from one `## Envelope Data` section in the analysis report: a fenced JSON block with this structure.

```json
{
  "lot_poly": [[0, 0], [90, 0], [90, 70], [0, 70]],
  "unit": "ft",
  "setbacks": { "front": 4, "rear": 6, "lateral1": 2, "lateral2": 2 },
  "volumes": [{ "type": "base", "inset": 6, "h_bottom": 0, "h_top": 36, "label": "synthetic volume" }],
  "height_cap": 36,
  "info": { "title": "Synthetic geometry fixture", "zone": "unverified" },
  "stats": {},
  "scenarios": null,
  "unverified": ["setbacks.rear", "height_cap"]
}
```

This invented geometry illustrates the interface only. Every actual control and dimension must come from the selected report; example values are never defaults. `unverified` lists every input the analysis does not mark as verified; use an empty list only when all are verified. An older report without the field has no such list, so read its text for what it calls assumed, unverified or unknown, and when it does not say, label the whole view "verification not recorded".

## Envelope model

From the parsed JSON, build the internal model:

- `LOT_POLY` — the lot boundary polygon in local units
- `UNIT` — the report's explicit supported unit, applied consistently to geometry, scaling and labels; do not silently replace it with feet
- `VOLUMES` — array of volumes to extrude, each with inset distance, height range, label
- `HEIGHT_CAP` — max height for the amber cap plane
- `INFO` — title, zone, id, area for the overlay panels
- `STATS` — key/value pairs for the parameters panel
- `SCENARIOS` — if present, multi-scenario toggle data
- `UNVERIFIED` — the inputs to draw and label as unverified

**Compute footprints from the report's explicit model.** Use cumulative base/tower insets only when the report specifies them; otherwise preserve explicit supplied footprints or source-defined setback relationships. Do not infer that every tower is uniformly inset from its base. Use a geometry method capable of preserving the supplied topology and per-edge constraints; ambiguous or unsupported models remain unresolved, not approximated as buildable space.

**Compute volumes** by extruding inset polygons between height intervals.

## Build the view

Build one HTML page following the design system below, with the disclosed pinned Three.js CDN dependency. It is not an offline self-contained bundle.

### Design System

| Element | Color | Opacity |
|---------|-------|---------|
| Background | `#f5f3ef` | 1.0 |
| Ground (lot) | `#dcd7cd` | 0.5 |
| Lot boundary | `#2c2c2c` | 1.0 |
| Setback zones | `#c85a50` | 0.2 |
| Base volume faces | `#6ba0c5` | 0.08–0.10 |
| Base volume edges | `#6ba0c5` | 0.30–0.35 |
| Tower/upper volume | `#6ba0c5` | 0.05 |
| Height cap / sky plane | `#e8a849` | 0.10–0.15 |
| Labels | `#333333` | 1.0 (canvas sprites) |
| Unverified geometry or control | `#8a6d3b`, dashed edges | same as its element |
| Grid | `#d0ccc4` | 0.15 |

**Typography:** Helvetica Neue, 11px for overlay panels, canvas sprites for 3D labels.

**Layout:**
- Top-left: Title + address/zone
- Top-right: Parameters panel (stats)
- Bottom-left: Color legend
- Bottom-right: Controls hint

All materials: `transparent: true`, `depthWrite: false`, `side: DoubleSide`.

### CDN Import Map

```html
<script type="importmap">
{ "imports": {
    "three": "https://cdn.jsdelivr.net/npm/three@0.170.0/build/three.module.js",
    "three/addons/": "https://cdn.jsdelivr.net/npm/three@0.170.0/examples/jsm/"
} }
</script>
```

### Required Utility Functions

Include these in every generated HTML:

**`signedArea(poly)`** — Returns signed area. Positive = CCW winding.

**`insetPolygon(poly, d)`** — Shrinks polygon inward by distance `d` along edge-normal bisectors. Each vertex moves along the bisector of its two adjacent edge normals, with distance adjusted for the bisector angle. Normal direction depends on the actual ordered coordinates and their axis convention; a CRS name alone does not establish winding. Compare `abs(signedArea(result))` with the original and correct the offset direction if an intended inward offset enlarged it. This area check is necessary but does not prove containment, valid topology or a correct concave-polygon offset. Verify self-intersections, collapsed edges, containment and every supplied hole/component. Use a capable native geometry method or report the unsupported geometry; never silently drop a component or render an invalid offset as buildable space.

**`triangulate(poly)`** — Ear-clipping triangulation for arbitrary simple polygons. Returns index array for `BufferGeometry.setIndex()`.

**`extrudePolygon(poly, hBottom, hTop, color, opacity)`** — Returns a `THREE.Group` containing:
1. `BufferGeometry` with triangulated top/bottom faces + side quads
2. Wireframe edges: top ring, bottom ring, vertical edges at each vertex

**`groundPolygon(poly, color, opacity, yOffset)`** — Triangulated flat polygon at a given Y height.

**`centroid(poly)`** — Returns `[cx, cz]` for camera targeting and label placement.

**`createTextSprite(text, options)`** — Creates a `THREE.Sprite` with canvas-rendered text. Options: `fontSize`, `color`, `bgColor`.

### Scene Setup

```javascript
renderer = WebGLRenderer({ antialias: true })
renderer.setClearColor(0xf5f3ef, 1)
camera = PerspectiveCamera(35, aspect, 1, maxDim * 10)
camera.position = centroid + [maxDim * 1.5, maxDim * 1.0, maxDim * 1.5]
controls = OrbitControls with damping
AmbientLight(0xffffff, 0.75)
DirectionalLight(0xffffff, 0.35) from upper-right
```

Scale camera distance to the lot's maximum dimension so it works for both small townhouse lots (~25 ft) and large assembled sites (170 ft+).

### Geometry Pipeline

For each generated file:

1. **Fix polygon winding** to CCW using `signedArea`
2. **Lot ground plane**: `groundPolygon(lotPoly, ...)` + outline + vertex markers (small spheres)
3. **Edge labels**: On edges > 20 units, place a `createTextSprite` at the edge midpoint, offset outward
4. **Setback zone**: Render lot polygon as red → overlay inset polygon as lot color. Draw inset as dashed line.
5. **Volumes**: For each volume in the model, compute inset if needed, then `extrudePolygon(...)`
6. **Height cap**: `groundPolygon(topPoly, amber, ...)` at max height
7. **Height labels**: Dashed vertical lines + text sprites at key heights
8. **Street label**: At the report-identified street-facing edge; a local coordinate origin alone is not evidence of street frontage
9. **Area label**: At lot centroid
10. **Grid**: `THREE.GridHelper` scaled to lot size, subtle opacity

### Multi-Scenario Support

If `SCENARIOS` is populated (multi-lot analysis with apareadas, unified, etc.):

1. Create a `THREE.Group` per scenario
2. Add toggle buttons in a `#scenario-bar` div (top-left, below title)
3. `showScenario(key)` function:
   - Toggle group visibility
   - Update stats panel content
   - Update legend if needed
4. Active button gets `.active` class (dark background)
5. Lot dividers show/hide based on whether lots are unified

### Reference Example

No sample HTML ships with the plugin — build each viewer from the utility functions and geometry pipeline above. As a baseline, a representative NYC output (exact tax-lot polygon, contextual base + tower) renders: the lot polygon as the ground plane with vertex markers and edge-length labels, red setback zones between the lot line and the dashed inset polygon, a translucent blue base volume extruded to the street-wall height, a smaller tower volume inset from the base above it, the amber height-cap plane at the maximum height, dashed height reference lines with labels, and the title/stats/legend/controls overlay panels in the four corners.

## Where the view goes

- **Claude, when the session can publish an artifact:** publish the page as an artifact. It goes to claude.ai, private to the user until they share it. Say so in the offer, because the page holds the site address. Load the same pinned Three.js modules. If the artifact page cannot load them, say the 3D view did not draw and offer the HTML file.
- **Everywhere else, or when the user prefers a file:** save one HTML file next to the report, with the same slug: `zoning-analysis-250-hudson-st.md` gives `zoning-envelope-250-hudson-st.html`. With no saved report, ask where to put it. Give the full path, and open it when the host can.

A saved file follows the [native mutation sequence](../../../docs/workspace-model.md#native-mutation-sequence): check the destination, do not overwrite a file the user did not name, and read the result back.

## Notes

- **Drawing only:** this step does no zoning lookups, coordinate conversion or regulation parsing. The analysis does those first.
- **Units:** NYC reports use feet. The `unit` field in the Envelope Data block determines all labels and scaling.
- **Camera:** Position proportional to max lot dimension. `PerspectiveCamera(35)` with OrbitControls.
- **Multi-lot:** When the report includes `scenarios`, generate toggle buttons. Preserve each supplied lot polygon. If a required polygon is missing, retain an explicit unresolved scenario or return to the analysis owner; do not invent simplified rectangles. An expressly requested hypothetical diagram must be labeled separately from regulatory evidence.

## Disclaimer and marker

A zoning envelope is regulatory output. The page carries the canonical disclaimer from [professional-disclaimer](../../../rules/professional-disclaimer.md):

1. Render the text verbatim in the parameters panel footer: "This is an AI-generated analysis for preliminary planning purposes. All findings must be verified by a licensed professional before use in design, permitting, or regulatory submissions."
2. End the HTML with `<!-- architecture-studio:requires-disclaimer -->` on its own last line, exactly once. Check the rendered footer and the final bytes. An artifact host may add markup around the page; then check that the page you sent ends with it.

## Input and actual rendering checks

Parse the selected JSON block without duplicate keys or executable evaluation. Bind its raw source hash, report identity/date and exact controls. Coordinates/heights/insets must be finite numbers, never booleans or silently coerced strings; require at least three distinct noncollinear vertices for a simple ring and ordered height intervals. Preserve supplied topology, holes, multipart geometry, units and scenario identities. Do not convert geographic coordinates here, infer missing controls, substitute zeros, flatten holes, merge distinct lots or make a hypothetical model appear sourced. If the view cannot represent a form, say which input is missing or unsupported.

The simple `lot_poly` example is not a schema for discarding richer supplied geometry. Cumulative base/tower insets apply only where the report actually specifies that model; asymmetric per-edge setbacks or supplied footprint geometry must not be replaced by an invented uniform inset. Validate each footprint and height against the selected model before rendering. Labels/statistics must agree with the report and computed rendering geometry, with uncertainty visible; a displayed area is not a new zoning entitlement calculation.

Load the staged viewer in an actual browser with its declared dependency available. Inspect the lot, all volume faces/wireframes/caps, setbacks, labels and overlay readability; exercise orbit/zoom, responsive viewport and every scenario toggle with corresponding stats/legend/dividers. Check rendered geometry against actual input coordinates and height intervals, not only a screenshot. CDN failure or unavailable WebGL remains an explicit unperformed rendering check, not a successful scene. Reopen the published HTML/access metadata and bind it to the inspected version before completion.
