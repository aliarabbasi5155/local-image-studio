---
source: ../README.md
source-hash: 70c400b59275
translated-with: deepseek:deepseek-chat
translated: 2026-12-19
---

> ترجمه‌ی ماشینی، برای خواندن راحت‌تر. مرجع، نسخه‌ی انگلیسی است: [README.md](../README.md)

# Intent: Local Image Studio باید چه کاری انجام دهد، چه کسی آن را تصمیم گرفته، و چرا

حافظه‌ی پروژه‌ی Local Image Studio در `docs/intent/` است:

| کجا | برای چه کسی | چه چیزی دارد |
| --- | --- | --- |
| The tracker: [Linear project Local Image Studio](https://linear.app/ali-abbasi/project/local-image-studio-1acbc9dfb43f) (team `PRJ`) | اول Ali؛ AI tools | هر task: status، type، area، Scope tagها، **در چه مرحله‌ای است**، **قدم بعدی**، updateها و decisionهایش، یک خلاصه‌ی فارسی؛ فقط از طریق `scripts/intent_tasks.py` تغییر می‌کند (`tracker.toml`، DEV-3) |
| `developer/` (همین‌جا) | AI tools؛ Ali برای جزئیات | این قوانین، decisionها با اینکه چه کسی و چرا، سؤال‌های باز، recommendationها، داده‌ها، history |
| `user/` | end userها | manual کوتاه و غیرفنی برای user، فقط وقتی user-visible behaviour عوض شود update می‌شود |
| `flows/` | هر دو | user journeyها در کل featureها، هر کدام با یک diagram که نشان می‌دهد چه چیزی عوض شده |

`docs/intent/` و هر فولدر (`developer/`، `flows/`، `user/`) یک زیرفولدر `fa/` دارند: نسخه‌ی خواندنی فارسی که یک مدل ارزان می‌سازد (*Reading copies* پایین‌تر). همه‌ی آن را AI tools می‌نویسند؛ Ali tracker و `user/` را می‌خواند، و `developer/` را وقتی جزئیات می‌خواهد. "The user" پایین‌تر یعنی کسی که در این session prompt می‌دهد. قوانین کاری کلی (project mode، silent/tell/ask، سؤال‌ها، reply header، commitها) در `AGENTS.md` سراسری از ریپوی `intent-system` است؛ این فایل قوانین همین docs را اضافه می‌کند. designها و runbookهای بلندتر سر جای خودشان می‌مانند (مثلاً `../../<runbook>.md`)؛ فایل‌های intent به آن‌ها لینک می‌دهند.

## چطور یک entry را بخوانیم

> - **BIL-2 · A failed payment keeps the account usable for 7 days, then moves
>   it to the free plan.** — grace period `user:sara` 2026-05-10; reminder emails
>   `ai:codex` 2026-05-11 (Why: Stripe's default retry days) · needs-review
>
> Read: *ID · decision.* Why (اگر معلوم است). — *label* *date* · *status* · *لینک به code/doc*

| Label | معنی | آیا AI می‌تواند آن را عوض کند؟ |
| --- | --- | --- |
| `user:<name>` | آن شخص درخواستش را کرده (prompt، chat یا doc). | فقط بعد از پرسیدن (ببین *Conflicts*). |
| `approved:<name>` | یک AI پیشنهاد داده و آن شخص صراحتاً با **همین** مورد موافقت کرده. | فقط بعد از پرسیدن. |
| `ai:<tool>/<model>` | یک AI موقع implement کردن选的ش کرده، از جمله مواردی داخل یک plan که یک نفر کل آن را بدون بحث درباره‌شان okay کرده. | بله، با یک خط history. |
| `unknown` | منشأ پیدا نشد (مثلاً کارهای قبل از تاریخچه‌ی ذخیره‌شده‌ی chat). | بله، با یک خط history؛ اگر end user متوجهش می‌شود اول بپرس. |

- `<name>` همان label آن شخص در جدول *People* در [dev-workflow.md](dev-workflow.md) است، که با `git config user.name` پیدا می‌شود. اگر در آن جدول نبود: اسمش را بپرس و یک ردیف اضافه کن. هرگز حدس نزن.
- entryهای `ai` و `unknown` **هیچ‌کس** requirements نیستند، هرچقدر هم قدیمی باشند. خیلی از entryهای `ai` عادی‌اند؛ کسی مجبور نیست همه‌شان را review کند. اگر مدل دقیقت را نمی‌دانی، فقط tool را بنویس (`ai:codex`).
- **Approval فقط صریح است:** "approve LX-3"، یا "ok to all of these" بلافاصله بعد از اینکه یک AI لیست IDها را داد. پرداختن به یک feature دیگر هیچ چیزی را approve نمی‌کند.
- ✳️ بخشی را علامت می‌زند که کسی درخواستش را نکرده (اضافه‌ی یک AI). در task و PR به یک شکل نشان داده می‌شود، تا Ali بتواند بگوید "remove it".
- یک entry می‌تواند بعد از labelش یک **status** داشته باشد:
  - `needs-review`: یک AI از یک نفر می‌خواهد تأییدش کند (یک انتخاب مهم و نامطمئن، یا یک تغییر جزئی در entryی از جنس `user:*`/`approved:*`). همچنین زیر *Open questions* هم لیستش کن.
  - `rejected <date> by <name>: <what they want instead>`: آن شخص نه گفته، و code ممکن است هنوز همان کار را بکند. یک task جایگزین را می‌سازد؛ وقتی ساخته شد، آن را به‌عنوان `user:<name>` ثبت کن و entry ردشده را به *History* ببر.

## بخش‌های یک فایل area

1. **Summary**، و برای featureها یک **User story**.
2. **Decisions**: محصول الان چه کاری می‌کند، و چه کسی تصمیمش را گرفته. decisionهای جایگزین‌شده یا ردشده به **History** پایین می‌روند، هرکدام یک خط.
3. **Data** (جدول‌های DB و fieldهای کلیدی) برای featureهایی که چیزی store می‌کنند.
4. **Notable fixed bugs**: فقط آن‌هایی که ارزش دارد دوباره وارد نشوند.
5. **Open questions**: decisionهایی که هنوز گرفته نشده‌اند، با چیزی که برای گرفتنشان لازم است.
6. **Recommendations**: پیشنهادها، نه تصمیم‌گرفته‌شده. ردشده‌ها به‌صورت یک خط می‌مانند.

کار در tracker است (DEV-3)، هرگز اینجا: یک page به task لینک می‌دهد، statusش را با خود ندارد. شکل page در v5 (یک summary حداکثر 10 خطی، جزئیات جمع‌شده، یک خط History برای هر PR mergeشده) در `references/area-files.md` مربوط به skill `intent` است؛ page وقتی areaاش دفعه‌ی بعد رویش کار می‌شود دوباره شکل می‌گیرد.

یک feature می‌تواند project mode خودش را با `mode: ai-driven` (یا `user-driven`، `combined`) در front matterش تعیین کند؛ وگرنه mode در `AGENTS.md` پروژه اعمال می‌شود.

## فایل‌ها

| فایل | Area | IDها |
| --- | --- | --- |
| [product.md](product.md) | LIS چیست، برای چه کسی، scope | PRD |
| [dev-workflow.md](dev-workflow.md) | کار اینجا چطور انجام می‌شود | DEV |
| [studio.md](studio.md) | وب‌سایت: library، editها، close-up، person swap، video | STU |
| [engine.md](engine.md) | helper، ComfyUI، FLUX.2، SAM 3، LTX video | ENG |
| [install.md](install.md) | Mac، Linux، Windows، Docker، app موبایل | INS |

**بدون revision** (DEV-3): یک کار بزرگ یک parent task با sub-task است، هر کدام روی branch خودش.

## قوانین برای AI tools

### چه زمانی بخوانیم و بنویسیم

1. **Intake:** هر پیام از Ali تبدیل به task می‌شود یا taskها را update می‌کند (`scripts/intent_tasks.py`: request → Todo، idea → Inbox، یک bug در branch ی که merge نشده → همان task، کار بیرونی خودش → Do). قبل از ساختن، search کن؛ در جواب بگو هر آیتم کجا رفت.
2. **قبل از تغییر دادن کد**، task را بخوان (`intent_tasks.py show <id>`)، بخش‌های صفحه‌ی area که `covers:` آن‌ها شامل آن کد است (`intent_check.py --covering <paths>`)، و وقتی محصول درگیر است `product.md`. اگر یک entry با وضعیت `rejected` به task تو مربوط می‌شود، درستش کن یا به آن اشاره کن.
3. **روی** branch خودِ task کار کن (`<type>/<number>-<slug>`) که از یک `main` تازه ساخته شده، هر بار یک task؛ *Where it stands* و *Next* آن را درست نگه دار (`intent_tasks.py edit`). در همان branch، docها را update کن:
   - **Intent (`developer/`):** نیازهای اعلام‌شده‌ی Ali به‌صورت `user:<name>`؛ انتخاب‌های خودت که شرایطش را دارند (*What to record*) به‌صورت `ai:<tool>/<model>` با یک *Why* کوتاه؛ یک خط history وقتی یک تصمیم عوض می‌شود، مثلاً `History: 2026-12-16 ai:codex — was "X"`؛ bugهای قابل‌توجهی که fix شدند؛ سوال‌های باز؛ recommendationها (هر کدام یک task در Inbox با label *proposal*).
   - **User manual (`user/`):** فقط مراحل کوتاه و غیرفنی، آن هم وقتی رفتار قابل‌مشاهده برای کاربر عوض می‌شود.
   - **Flows (`flows/`):** صفحه‌های flow که journey آن‌ها عوض شده (*Flows* در پایین).
4. **Hand-off:** برای هر صفحه‌ای که با کد چک کردی `python3 scripts/intent_check.py --stamp <file>`، بعد `python3 scripts/intent_check.py`؛ برای صفحه‌های تغییرکرده `python3 scripts/intent_translate.py`؛ وقتی docها تغییر می‌کنند `python3 scripts/intent_tasks.py sync-docs`؛ branch را push کن و یک PR باز کن (`.github/pull_request_template.md`)؛ `python3 scripts/intent_tasks.py move <id> "In Review"`.
5. در جواب، header را از `AGENTS.md` سراسری بیاور: چه چیزی عوض شد، چطور test شود، تصمیم‌هایی که ارزش دانستن دارند، defaultهایی که منتظر OK هستند؛ و taskها را در **Tasks:** نام ببر.

### چه چیزی را ثبت کنیم

هدف: هر کسی بتواند بدون خواندن کد جواب بدهد "چرا این کار را می‌کند، و چه کسی تصمیم گرفت؟"، و هیچ‌کس از یک button، field یا flow غافلگیر نشود. ثبت کن، هر کدام در یک خط:

- **تصمیم‌ها** (انتخاب‌ها): چیزی که کاربر گفته؛ و انتخاب‌های AI از نوع "tell" و "ask" در قوانین سراسری:
  - رفتاری که کاربر یا تیم متوجهش می‌شود: یک feature، flow، default، limit، timing، یا wordingی که مهم است؛
  - یک data shape یا API contract؛
  - یک external service، model یا dependency؛
  - cost، privacy، security؛
  - یک env var یا config value که یک نفر تنظیم می‌کند: نام، نقش، کجا تنظیم می‌شود، و مقدارش وقتی secret نیست؛
  - هر چیزی که بین alternativeهای واقعی انتخاب شده (در *Why* نامشان را بیاور)؛
  - هر چیزی که کاربر می‌بیند و کسی درخواستش نکرده (یک button، یک field، یک section، یک admin page)، با علامت ✳️.

تغییرات از نوع silent را ثبت نکن: refactorها، نام‌گذاری داخلی، styling نامرئی، testها. یک تصمیم `ai:*` همیشه یک *Why* کوتاه دارد؛ انتخاب‌های غیرمعمول را در آن با `unusual:` تگ کن.

### Conflictها: قبل از override بپرس

- **تغییر major در یک entry `user:*`/`approved:*`:** بایست و اول بپرس، با نقل ID آن entry و اینکه چه کسی تصمیم گرفته. major یعنی رفتاری که end userها می‌بینند، data/schema، security/privacy، cost، یک external service، یا چیزی که undo کردنش سخت است.
- **تغییر minor در یک entry `user:*`/`approved:*`:** پیاده‌اش کن، entry را با `needs-review by <owner>` علامت بزن، و آخر جوابت بپرس.
- **یک request جدید با یک entry قبلی `user:*`/`approved:*` تناقض دارد:** قبل از پیاده‌سازی اشاره کن و بگو چه کسی تصمیم گرفته. بعد تصمیم جدید را با نام کاربر فعلی ثبت کن و قبلی را به *History* ببر.
- **entryهای `ai`/`unknown`:** آزادانه عوضشان کن، با یک خط history.

### Taskها

taskها در tracker هستند، هیچ‌وقت در این صفحه‌ها (DEV-3). Statusها: Inbox، Backlog، Todo، In Progress، Blocked، In Review، Done، Canceled. Typeها: Feature، Bug، Chore، Spike (تحقیق، verify کردن)، Do (فقط Ali می‌تواند انجامش دهد: یک account، یک key، یک payment، یک setting بیرون از کد؛ دقیقاً بگو چه چیزی و کجا). توضیح یک task با *Where it stands*، *Next* و *Done when* شروع می‌شود، و با *Decisions*، *Code* و یک خلاصه‌ی فارسی تمام می‌شود. taskهایی که از یک board نسخه‌ی v4 منتقل شده‌اند می‌گویند کدام آیتم `T-…` بوده‌اند. تفاوت تصمیم‌ها و taskها: *Decisions* اینجا توصیف می‌کند محصول حالا چه کار می‌کند؛ انتخابی که هنوز ساخته نشده در task خودش زندگی می‌کند.

### فرمت سوال‌های باز

به آدم چیزی را بده که برای تصمیم گرفتن لازم دارد، نه فقط سوال را. یک bullet: سوال به‌صورت bold، بعد کوتاه: optionها و trade-offها (وقتی چندتا هستند یک table کوچک)، روش رایج، اینکه باز گذاشتنش چه چیزی را block می‌کند، و پیشنهاد تو. اینکه چه چیزی بپرسی و چقدر فنی باشی، از mode پروژه پیروی می‌کند (`AGENTS.md` سراسری). در آخر بگو چه کسی مطرح کرد و تاریخ را. وقتی یک task به آن ارجاع می‌دهد یک ID بده (`Q-<AREA>-<n>`). وقتی جواب گرفت، تصمیم را با نام آن شخص ثبت کن و سوال را پاک کن.

### فرمت recommendationها

یک recommendation یک proposal است، و تا کسی نگوید "do R-X" ساخته نمی‌شود. مشکل‌هایی که AI بیرون از task خودش دیده را هم شامل می‌شود. کوتاه نگهش دار:

- **Technical** (architecture، code quality، tooling، performance، security): چیست، فایده‌اش، هزینه‌اش، الان ارزش انجام دادن دارد یا نه.
- **Product یا business**: یک user story (`As a <end user>, I want <goal>, so that <reason>`) برای یک feature؛ چه چیزی اضافه می‌کند، چرا، با چه چیزی ترکیب می‌شود، effort به‌صورت S/M/L.

در آخر label نویسنده، تاریخ، و یک status (`open`، `later`، …). وقتی تصمیم گرفته شد، به taskهایی تبدیل می‌شود با label نام آن شخص، یا یک خط زیر *Rejected* با دلیل.

### هرگز

- هیچ secret، token، password، email شخصی، یا hostname/IP خصوصی در این فایل‌ها نباشد.
- label `user:<name>` نگذار مگر اینکه آن شخص واقعاً گفته باشد. تاریخ را ذکر کن، و وقتی معلوم است tool را هم.
- کپی طولانی از docهای دیگر نگذار. به آن‌ها link بده.

## Tracker

tracker جواب می‌دهد "کجا هستم، و بعدش چیست؟" (DEV-3). `/wherewasi` نشان می‌دهد چه چیزی در حال ساخته شدن است، چه چیزی منتظر check یا جواب Ali است و بعدش چیست؛ `/update` همه‌ی taskهای باز را بر اساس status فهرست می‌کند، جدیدترین update اول، همراه با PRهایی که باید check شوند؛ `/test <task>` repo را روی branch آن task می‌گذارد. حداکثر 5 task در In Review منتظر می‌مانند.

## Flows

`flows/` برای هر user journey بین featureها یک صفحه دارد، با یک Mermaid diagram که edge caseهای مهم user story آن را پوشش می‌دهد، به‌همراه مراحل و نحوه امتحان کردن کل journey به‌صورت دستی. Diagramها وضعیت فعلی را توصیف می‌کنند: بخش‌های تغییرکرده با `:::changed` و بخش‌های جدید با `:::new` علامت‌گذاری می‌شوند (دور بعدی که diagramی را ویرایش می‌کند، اول علامت‌های قدیمی را پاک می‌کند).

## نسخه‌های خواندنی (`fa/`)

وقتی نسخه‌های خواندنی روشن باشند، هر صفحه (`developer/`، `flows/`، `user/`) یک نسخه در پوشه زبان کنار خودش دارد (مثلاً `developer/fa/`)، برای کسانی که آن زبان را راحت‌تر می‌خوانند. **انگلیسی منبع حقیقت است:** هرگز یک نسخه را به‌عنوان منبع نخوانید، هیچ‌وقت آن را دستی ویرایش نکنید، و در جستجو این پوشه‌ها را نادیده بگیرید. صفحه انگلیسی را تغییر دهید و `intent_translate.py` را اجرا کنید؛ این اسکریپت فقط نسخه‌هایی را که صفحه انگلیسی‌شان تغییر کرده تازه می‌کند و نسخه‌هایی را که صفحه‌شان دیگر وجود ندارد حذف می‌کند.

- زبان و model یک بار برای هر machine در `~/.config/intent-system/settings.yml` تنظیم می‌شوند (از repo مربوط به `intent-system`). یک project می‌تواند آن‌ها را در front matter این README override کند (`translate-to: none` نسخه‌ها را خاموش می‌کند). `translate-with` یک لیست است که به ترتیب امتحان می‌شود، مثلاً `deepseek:deepseek-chat, xai:grok-4.7, copilot:auto`.
- نسخه‌ها به زبان فنی هستند: اصطلاحات فنی به انگلیسی می‌مانند.
- نسخه قدیمی یک warning است، هرگز failure نیست؛ نباید جلوی commit را بگیرد.

## تغییرات بزرگ

بدون revision (DEV-3): یک تغییر بزرگ یک parent task است با sub-taskهایی که هر کدام branch و PR خودشان را دارند و هر کدام به‌محض بررسی merge می‌شوند.

## بررسی staleness

هر فایل area و هر صفحه flow یک front matter دارد که آن را به کدی که توصیف می‌کند وصل می‌کند:

```yaml
covers:            # code paths, relative to the repo (or workspace) root
  - src/billing/
verified: 2026-12-16   # last time an AI checked this file against that code
code-hash: 3f2a9c1b7e4d  # fingerprint of the covered code at that moment
```

`python3 scripts/intent_check.py` هر fingerprint را دوباره محاسبه می‌کند. وقتی کد پوشش‌داده‌شده از زمان stamp تغییر کرده باشد (چه commit شده باشد چه نه)، فایل را **STALE** گزارش می‌دهد و commitهای مربوطه را لیست می‌کند. همچنین linkهای گم‌شده، labelهای بی‌نام و IDهای تکراری را علامت می‌زند، نسخه‌های خواندنی‌ای را که نیاز به تازه‌سازی دارند یا orphan شده‌اند لیست می‌کند (فقط یک warning)، و labelها را می‌شمارد. `--brief` فقط مشکل‌ها و شمارش‌ها را نشان می‌دهد؛ `--covering <paths>` فایل‌هایی را که کد تغییرکرده را پوشش می‌دهند لیست می‌کند. برای درست کردن یک فایل stale، تغییرات لیست‌شده را بخوانید، فایل را update کنید، بعد `--stamp` بزنید.

نکته: fingerprint روی هر branchی که در repo checkout شده گرفته می‌شود. اگر یک branch آزمایشی checkout شده باشد، فایل‌ها ممکن است stale نشان داده شوند حتی اگر روی main line چیزی تغییر نکرده باشد.

آن را در شروع یک work session، قبل از release، و هر وقت کسی می‌پرسد «آیا intent به‌روز است؟» اجرا کنید.

## نحوه راه‌اندازی

- 2026-12-19: با intent نسخه v5 (DEV-3) توسط Claude Code (`claude-opus-5-5`) راه‌اندازی شد، بر اساس کد، README، docs و git history؛ labelها جایی که هیچ منبعی نشان نمی‌دهد چه کسی تصمیم گرفته، `unknown` هستند.

<!-- translation blocks: hashes of the English blocks above, so unchanged ones stay unchanged
8c4512e529
6c5d5fbd8e
c93934962c
f1ef3538cf
3445957894
ee6e705a71
b0f649cafb
db2bbcd749
d78c13fabc
b0e8657186
85c4fd2177
15c89cb825
f1ef3538cf
057603827b
763e118952
6ea0877d2b
7ae13e5982
2fad0e4fdb
6c094929d5
8e235eaec4
508393d945
eb26b02d33
82a2592a54
bb8434b528
76407bdad0
f228c9eb52
945522d274
0c3763b2a5
3a30d6f43f
fef6e6496f
be23a103f5
04bfbde6a6
ed5a88bd4b
35366fb144
036c06f360
f1ef3538cf
5b172417ef
b84719497b
7d499fa468
70eabc472c
dca1d5a815
aff0f17e1d
79fb382c60
613bb1676b
74631a7531
355a8b70f0
b7612305fd
268aac9e21
3349fc9399
e8fa156a78
29c28a8866
b8149b64d3
14a731a6dd
d4cc5b72c7
5cd4ef84d9
7af70ad4b2
cc0a97f699
471fdd836b
c6bcc7a0c3
d674fa27eb
2fcd959f4b
47fa393e4f
5df0eec785
3264389135
ecb3db5c3f
a7392a785f
f51a8b084d
1fa64865c3
b309bd2aa4
41ad75b70a
7334369a8b
e90a0bcf5f
6866e06119
be5a3f2c6b
4e724fa9e4
f88cb14b61
d6da90a4ca
495acb10ee
4c436e8693
fb766b8d1b
03ebc213bd
0f938fd2c4
3503fdaf58
a4094d4f29
fc43d858b7
5d84d2fb8b
269a4109db
fea738f36e
d48ad8832d
2006f4ca91
75eeb06704
e5316b9139
35e5817d2b
dfd0dbef70
ca0eae2003
ffe0bc6d39
251e381122
87e6f5e436
fe9ed57071
d601f274cc
-->
