---
source: ../engine.md
source-hash: ad9e872ba803
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [engine.md](../engine.md)

# Engine و مدل‌ها

## خلاصه

فقط image engine از GPU استفاده می‌کند، آن هم فقط وقتی کار هست. یک helper (`scripts/sam3_service.py`، یک login service یا engine container) وقتی job می‌رسد یک ComfyUI نسخهٔ pinned را شروع می‌کند و بعد از 10 دقیقه idle متوقفش می‌کند. همچنین SAM 3 (انتخاب خودکار) و video worker را هم اجرا می‌کند، هر کدام به‌عنوان یک process مجزا که بعد از تمام شدن exit می‌کند تا حافظه آزاد شود. روی Mac، FLUX.2 Klein از طریق MFLUX/MLX روی Apple GPU اجرا می‌شود؛ روی NVIDIA، از طریق ComfyUI-GGUF با low-VRAM offloading. جزئیات: [architecture.md](../../../architecture.md)، [performance.md](../../../performance.md).

## تصمیم‌ها

- **ENG-1 · Engine بنا به نیاز start می‌شود و بعد از 10 دقیقه idle stop می‌شود، هرگز وقتی queue مربوط به ComfyUI کار دارد.** — `unknown`
- **ENG-2 · SAM 3 و video worker به‌عنوان processهای short-lived جداگانه اجرا می‌شوند.** چرا: حافظه‌شان وقتی تمام می‌شوند آزاد می‌شود. — `unknown`
- **ENG-3 · patchهای Mac بعد از encoding، text encoder را و قبل از VAE decoding، transformer را release می‌کنند (1024 × 1024 با 8-bit: 184 s → 76 s، پیکسل‌های یکسان).** — `unknown`
- **ENG-4 · روی NVIDIA، وقتی GPU out of memory شود یک retry.** — `unknown` 2026-10-30
- **ENG-5 · helper و engine فقط روی 127.0.0.1 listen می‌کنند و helper به یک token نیاز دارد که فقط کاربر بتواند آن را بخواند (`runtime/sam3-token.txt`).** — `unknown`
- **ENG-6 · Jobها از restart جان سالم به در می‌برند: هر prompt ID مربوط به ComfyUI قبل از submit ذخیره می‌شود، پس یک restart دوباره وصل می‌شود به‌جای اینکه job را دو بار اجرا کند.** — `unknown`

## حواست باشد

- لایسنس مدل‌ها با اپ فرق دارد: [models-and-licenses.md](../../../models-and-licenses.md).
- `runtime/` شامل tokenها، certificateها و logهاست: هرگز commitش نکن.

## تاریخچه

- 2026-10-30 · بازیابی حافظهٔ CUDA؛ deploy روی Ubuntu CUDA.
- 2026-10-29 · یک helper مربوط به Mac بعد از restart، engineای را که خودش شروع کرده بود پس می‌گیرد.

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
92f6ff214a
7f12c8c687
790afaed25
32490a85df
787f60df9d
72f9bb4f1e
bc4cbb2d85
75b128e282
6f6a5bef31
f3e499225b
d602a47b3e
674e2af8d9
ba2f64a8a9
82084b6149
a331e107f4
d94b09a0fc
-->
