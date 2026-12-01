DYNAMIC UI UPDATE — أبو العبد
افتح index.html في هذا المجلد لتجربة الزيادة والنقصان مباشرة.

تم تعديل:
Assets/UI/HUD/time_progress_bar.png — إطار الوقت فارغ.
Assets/UI/Orders/progress_bar.png — إطار تقدم الطلب فارغ.
Assets/UI/Orders/patience_bar.png — إطار الصبر العمودي فارغ.
Assets/UI/HUD/star_rating.png — لوحة النجوم فارغة.
Assets/UI/Dynamic/fill_green_texture.png — خامة تعبئة خضراء منفصلة.
Assets/Icons/star.png — نجمة مستقلة موجودة أصلًا.

الأرقام تبقى نصوصًا داخل المحرك، لا ترسمها في PNG.
العدادات الأخرى كانت حقولها فارغة أصلًا. الأيقونات الثابتة لا تمنع تعديل الرقم.

Layering:
1. Draw empty track PNG.
2. Place the separate fill texture in the track rectangle.
3. Clip by the rounded track mask AND a variable rectangular mask.
4. Draw runtime text separately.
All coordinates are in layout.json: canvas is the full PNG size;
viewBox excludes unused transparent margins for display;
track is [x,y,width,height] inside the full image.
Round the mask by half the smaller track dimension.
Keep the full texture fixed in place and change the CLIP, not the whole frame size.

Horizontal: visibleWidth = trackWidth * clamp(value / maximum, 0, 1).
Vertical: visibleHeight = trackHeight * value01;
          visibleY = trackY + trackHeight - visibleHeight.
At zero the fill is entirely hidden; at one the track is full.
The empty track remains visible at every value.
Use the same green texture for all three bars, or use a runtime solid-color fill.

The demo implements actual SVG clipping with independent image layers.
API: AbuDynamicUI.createBar(element, 'time' | 'order' | 'patience', '../')
returns { setValue01(number), getValue01(), svg }.
Example: bars.time.setValue01(secondsRemaining / totalSeconds).
No image swapping and no fixed 25/50/75% PNG states.

For engine import, implement a mask/fill component using layout.json.
No particular engine was specified; no Unity/Godot prefab is claimed.
Star images are independent children of the empty rating panel;
show/enable only the number of earned stars.
Buttons +/− in the demo are real HTML controls, not baked graphics.

The former complete scene Preview/landscape_gameplay.png remains a static
composition reference; it is not the dynamic implementation.

Art edits and the new fill texture used the built-in image generation tool.
Exact prompts are in prompts.json. Runtime behavior is in dynamic-ui.js.

