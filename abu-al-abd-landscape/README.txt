ABU AL-ABD: CAFE & SHAWARMA
Landscape 2D art pack — 143 selected PNG assets + composition preview

START HERE
Open index.html locally. The catalogue works offline, supports filename search,
category filtering, white/dark/checker backgrounds, full-size inspection and PNG downloads.
Keep assets-data.js and the Assets folder beside index.html.

CONTENTS
7 background/environment pieces; 58 character poses (10 owner + 8 customers x 6);
25 food/drink sprites; 13 ingredients; 7 kitchen props; 24 UI components;
6 icons; 3 effects.
Preview/landscape_gameplay.png is an additional generated composition reference.
It is not a pixel-exact assembly: customer outfits and small details differ from
the individual sprite files, which are authoritative for implementation.
Metadata/ contains the individual generation prompts.
manifest.json and manifest.csv contain actual native dimensions and SHA-256 hashes.

DESIGN
Landscape only. Logical reference canvas: 1920 x 1080, 16:9.
The PNGs retain native generated resolution; they have NOT been resampled to
1920 x 1080. Background originals are 1672 x 941.
Palette targets: cream #F8EFD9, coffee #35291F, olive #68743B,
turquoise #396E70, burgundy #8B3541, gold #D8A548.
These are direction values, not an indexed-palette guarantee.
Upper-left warm light, dark outlines, painted shading.

LAYER ORDER
1. Back wall / street view (opaque background alternatives).
2. Wall decorations, shelf and lantern.
3. Abu Al-Abd on left; customers in center; rotisserie on left.
4. Serving counter masking customer legs.
5. Foreground preparation counter.
6. Ingredient, food, drink and tool sprites.
7. Order bubbles/icons/patience indicators.
8. Top HUD and bottom selection/upgrade/shop controls.
The back-wall image contains its window view and shelves baked in; it is not a
fully layered source document. Use separate props for customization.

IMPORT
Use alpha blending, sRGB, bilinear filtering and clamp texture wrapping.
Preserve aspect ratios. Do not stretch every source to the same rectangle.
Align character sprites by feet, then adjust each pose's pivot and scale.
Source dimensions and padding vary, including within character sets.
Use bottom-center pivots as a starting point for characters and upright props;
use center pivots for UI and order icons. These are recommendations, not embedded
engine metadata.
For a 1920x1080 layout, begin with top HUD y=0..125, order area y=130..330,
customer heads/shoulders y=310..610, prep counter y=600..930,
and bottom controls y=940..1080. Tune to device safe areas.

STATE MAPPING
Owner: idle, happy, angry, surprised, taking_order, preparing_shawarma,
serving_food, holding_coffee, celebrating, tired.
Each customer: waiting, happy, impatient, angry, eating, leaving.
These are static state poses, not aligned animation frames or walk cycles.
SpriteSheets/README.txt explains atlas packaging status.

LOCALIZATION & UI
Text fields are intentionally blank. Add real Arabic text and numerical values
in the engine with appropriate RTL shaping and alignment.
Progress/patience PNGs are now EMPTY tracks. Their green fill texture is separate.
DynamicUI/index.html demonstrates real runtime clipping, stars and counters.
See DynamicUI/README.txt and layout.json for layering and coordinates.
Completed and urgent indicators include blank panels, rather than isolated badges.
Use add_coins_v2.png as the compact circular plus button.
Use potted_plant_v2.png and sugar_bowl_v2.png as the corrected transparent versions.
Superseded drafts are excluded from this pack.

VALIDATION & LIMITS
Every selected PNG was decoded and its dimensions, pixel format, corner alpha,
file size and SHA-256 recorded. See image-audit.json.
140 sprites have an alpha channel; the two full backgrounds and one fill texture are opaque.
Alpha-channel presence does not guarantee a perfectly cleaned silhouette.
Some assets retain soft colored alpha halos and very low-alpha edge residue;
inspect them against the actual game background and clean those edges before
shipping if visible. The catalogue provides light and dark inspection backgrounds.
Proportions and clothing are visually guided across poses, not pixel-identical.
No PSD/AI source layers, skeletal rigs, normalized sprite atlas, animation clips,
game logic, engine project or device-tested runtime is included.

PROVENANCE
Created using the built-in image generation tool from the supplied visual references
and art direction. No API/CLI fallback was used.
Per-file prompts are provided in Metadata/. Native generated alpha was preserved.

