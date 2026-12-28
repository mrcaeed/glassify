// Glassify UI
const T = {
  fa: { 'ab.upd': 'آخرین نسخه', 'ab.check': 'بررسی آخرین نسخه', 'ab.download': 'صفحه‌ی دانلود', 'tb.studio': 'استودیوی طرح: ۳۰۰ طرح', 'tb.studioHint': 'اول یه شکل انتخاب کن، بعد یه رنگ. هر شکلی با هر رنگی میاد.', 'tb.edge': 'جای تسک‌بار', 'tb.eAuto': 'مثل ویندوز', 'tb.eBottom': 'پایین', 'tb.eTop': 'بالا', 'tb.eLeft': 'چپ', 'tb.eRight': 'راست',
    'look.winStrength': 'پررنگی پنجره‌ی پوشه‌ها', 'look.winStrengthHint': 'پنجره‌ی پوشه‌های باز چقدر پررنگ باشه. ۱۰۰٪ یعنی پنجره‌ی معمولی. همون لحظه عوض میشه.', 'look.iconStrength': 'پررنگی آیکون پوشه‌ها', 'look.iconStrengthHint': 'آیکون‌ها با دکمه‌ی «اعمال شیشه» عوض میشن',
    tagline: 'ویندوزت را شیشه‌ای کن', 'nav.look': 'ظاهر و تم', 'nav.icons': 'آیکون‌ها', 'nav.windows': 'پنجره‌ها و منوها', 'nav.auto': 'خودکار',
    'nav.restore': 'پشتیبان و بازگردانی', 'nav.about': 'درباره', 'nav.apps': 'برنامه‌ها',
    'apps.title': 'برنامه‌های تو', 'apps.lead': 'روی هر طرح بزنی همه برنامه‌ها همان لحظه به آن طرح درمی‌آیند. اگر می‌خواهی برنامه‌ای عوض نشود، در لیست پایین روی «دست‌نخورده» بگذارش.',
    'apps.style': 'طرح همهٔ برنامه‌ها', 'apps.all': 'همه', 'apps.glass': 'شیشه‌ای', 'apps.plain': 'هنوز شیشه‌ای نشده', 'apps.search': 'جستجو',
    'apps.apply': 'اعمال روی برنامه‌ها', 'apps.loading': 'در حال پیدا کردن برنامه‌هایت…', 'apps.default': 'طرح کلی', 'apps.off': 'دست‌نخورده',
    'style.crystal': 'کریستال', 'style.bubble': 'حباب آیفونی', 'style.liquid': 'شیشهٔ مایع', 'style.neon': 'نئون', 'style.lens': 'عدسی', 'style.fade': 'بدون شیشه (فقط کم‌رنگ)', 'apps.opacity': 'پررنگی آیکون', 'apps.color': 'رنگ نماد', 'apps.all2': 'اعمال روی همه', 'look.sys': 'پوشه‌ها و آیکون‌های سیستم', 'look.sysHint': 'پوشه‌ها، This PC، سطل زباله، درایوها و انواع فایل، با همون سبک‌های برنامه‌ها.', 'look.folderColor': 'رنگ پوشه', 'custom': 'رنگ دلخواه', 'custom.wait': 'در حال ساخت…',
    'look.title': 'شیشه‌ات را انتخاب کن', 'look.lead': 'یک تم رنگی، همهٔ آیکون‌ها، رنگ اصلی و رنگ شیشه را تعیین می‌کند.',
    'look.accent': 'رنگ اصلی', 'look.accentHint': 'برای استارت، تسک‌بار و نوار عنوان. همراه تم عوض می‌شود مگر خودت انتخاب کنی.',
    'f.theme': 'شفافیت و رنگ‌ها', 'f.themeHint': 'شفافیت ویندوز را روشن می‌کند و استارت و تسک‌بار را به رنگ تم درمی‌آورد.',
    'icons.title': 'آیکون‌های شیشه‌ای', 'icons.lead': 'همهٔ آیکون‌ها با تم انتخابی تو کشیده می‌شوند. آیکون برنامه‌ها از روی خود برنامه‌های تو شیشه‌ای می‌شوند.',
    'f.system': 'سیستم و همهٔ پوشه‌ها', 'f.systemHint': 'This PC، سطل زباله، شبکه، درایوها و آیکون پوشه در همه‌جا؛ حتی پوشه‌هایی که بعداً می‌سازی.',
    'f.folders': 'آیکون هوشمند پوشه‌ها', 'f.foldersHint': 'Desktop، Downloads، Music… و پوشه‌های خودت نماد مناسب می‌گیرند (فیلم، موزیک، بازی، کد…). پوشه‌هایی که قبلاً آیکون داده بودی هم شیشه‌ای می‌شوند.',
    'f.shortcuts': 'آیکون برنامه‌ها', 'f.shortcutsHint': 'برنامه‌های منوی استارت، دسکتاپ و تسک‌بار شیشهٔ رنگی می‌شوند: بدنهٔ نیمه‌شفاف، لبهٔ ضخیم و برق شیشه.',
    'f.filetypes': 'آیکون انواع فایل', 'f.filetypesHint': 'موزیک، ویدیو، عکس، سند، فایل فشرده و کد.',
    'icons.yours': 'برنامه‌های خودت، شیشه‌ای', 'icons.loading': 'در حال ساختن چند تا از برنامه‌هایت…', 'icons.set': 'مجموعه آیکون‌ها',
    'win.title': 'پنجره‌ها و منوهای شیشه‌ای', 'win.lead': 'شیشهٔ مات و تار پشت File Explorer، پنجره‌ها، منوی راست‌کلیک، تسک‌بار و استارت.',
    'f.windows': 'پنجره‌ها و منوهای شیشه‌ای', 'f.windowsHint': 'File Explorer، پنجره‌های معمولی، منوهای راست‌کلیک و کشویی.',
    'win.effect': 'نوع شیشه', 'win.blur': 'تار', 'win.acrylic': 'آکریلیک', 'win.mica': 'میکا',
    'f.taskbar': 'تسک‌بار و استارت شیشه‌ای', 'f.taskbarHint': 'تسک‌بار و منوی استارت شفاف.', 'win.style': 'سبک تسک‌بار',
    'win.how': 'چطور کار می‌کند', 'win.howText': 'ویندوز اجازه نمی‌دهد برنامهٔ دیگری پنجره‌هایش را شفاف کند؛ برای همین Glassy موتور متن‌باز Windhawk را نصب و چهار ماژولش را روشن می‌کند. بازی‌ها و لانچرهای ضدتقلب مستثنا هستند. قبلش یک نقطهٔ بازگشت سیستم ساخته می‌شود و «بازگردانی» Windhawk را هم پاک می‌کند.',
    'auto.title': 'خودکار', 'auto.lead': 'برنامه نصب کن یا پوشه بساز؛ خودش شیشه‌ای می‌شود.',
    'f.auto': 'همه‌چیز همیشه شیشه‌ای', 'f.autoHint': 'یک سرویس کوچک همراه ویندوز اجرا می‌شود و برنامه‌های جدید را در چند ثانیه، پوشه‌های جدید دسکتاپ را بر اساس محتوا و انواع فایل جدید را شیشه‌ای می‌کند.',
    'rs.title': 'پشتیبان و بازگردانی', 'rs.lead': 'هر تغییری که Glassy می‌دهد اول ثبت می‌شود. بازگردانی هر مقدار، آیکون و پوشه را دقیقاً مثل قبل برمی‌گرداند.',
    'rs.status': 'تغییرات Glassy', 'rs.part': 'فقط بعضی بخش‌ها را برگردان', 'rs.partBtn': 'برگرداندن موارد انتخابی',
    'rs.all': 'برگرداندن همه‌چیز', 'rs.allHint': 'ویندوز دقیقاً مثل قبل از Glassy می‌شود.', 'rs.allBtn': 'برگرداندن همه',
    'rs.log': 'گزارش', 'rs.data': 'پوشهٔ داده‌ها', 'stat.reg': 'تنظیم', 'stat.folders': 'پوشه', 'stat.apps': 'برنامه',
    'ab.lead': 'رایگان و متن‌باز. آیکون‌ها با کد کشیده می‌شوند، پس هر تم و هر برنامه شیشهٔ خودش را دارد که روی کامپیوتر خودت ساخته می‌شود.',
    'ab.credits': 'نمادهای برنامه‌ها از Simple Icons (CC0) می‌آیند. آیکون برنامه‌ها متعلق به صاحبانشان است.',
    'pv.title': 'پیش‌نمایش زنده', 'pv.hint': 'والپیپر خودت، انتخاب‌های خودت', 'pv.explorer': 'فایل‌ها',
    'st.ready': 'آماده', 'st.done': 'تمام شد! ویندوزت شیشه‌ای شد.', 'st.restored': 'همه‌چیز برگشت.', 'st.fail': 'یک مشکلی پیش آمد؛ گزارش را ببین.',
    'st.admin': 'برای بخش‌های سیستمی، برنامه را با Run as administrator باز کن.', apply: 'شیشه‌ای کن', applying: 'در حال اعمال…',
    'f.short.theme': 'رنگ‌ها', 'f.short.system': 'آیکون سیستم', 'f.short.folders': 'پوشه‌ها', 'f.short.filetypes': 'نوع فایل', 'f.short.shortcuts': 'برنامه‌ها',
    'f.short.auto': 'حالت خودکار', 'f.short.windows': 'پنجره‌ها', 'f.short.taskbar': 'تسک‌بار', 'f.short.wallpaper': 'والپیپر',
    'look.material': 'نوع شیشه', 'look.materialHint': 'کریستال شفاف پشتش کاملاً دیده می‌شود؛ مات، شیری و نرم است.', 'look.clear': 'کریستال شفاف', 'look.frosted': 'مات',
    'f.wallpaper': 'والپیپر شیشه‌ای', 'f.wallpaperHint': 'یک والپیپر شفق‌گون با تکه‌های شیشهٔ شناور، به رنگ تم تو. والپیپر فعلی‌ات با «بازگردانی» برمی‌گردد.',
    'nav.settings': 'تنظیمات', 'ab.powered': 'قدرت گرفته از', 'ab.dev': 'سازنده', 'tb.title': 'تسک‌بار شیشه‌ای', 'tb.lead': 'تسک‌بار مخصوص Glassy: برنامه‌های پین‌شده و پنجره‌های باز روی شیشهٔ واقعاً شفاف. تا وقتی روشنه تسک‌بار ویندوز مخفی می‌شه و با خاموش کردنش برمی‌گرده.',
    'tb.pick': 'روی هر طرح بزنی همون لحظه روی تسک‌بارت میاد. برای برگشت به تسک‌بار معمولی، «تسک‌بار ویندوز» رو بزن. برای آیکون‌های کنار ساعت ویندوز، روی ساعتِ تسک‌بار Glassy بزن.', 'tb.autohide': 'مخفی‌شدن خودکار (با بردن موس به پایین صفحه برمی‌گرده)', 'tb.compact': 'جمع‌وجور (کوچک‌تر و فشرده‌تر)', 'f.thumbs': 'آیکون شیشه‌ای برای عکس، موزیک و ویدیو', 'f.thumbsHint': 'عکس‌ها، آهنگ‌ها و ویدیوها به‌جای عکس یا کاور خودشان یک آیکون شیشه‌ای نشان می‌دهند تا دسکتاپ مرتب بماند. با «برگرداندن» عکس‌ها برمی‌گردند.', 'f.short.thumbs': 'عکس و موزیک', 'news.open': 'باز کردن', 'um.title': 'نسخه جدید آماده است', 'um.later': 'بعداً', 'um.now': 'به‌روزرسانی', 'um.hint': 'چند ثانیه طول می‌کشد؛ Glassy خودش بسته و دوباره باز می‌شود و همه تنظیماتت می‌ماند.', 'bk.tab': 'پشتیبان از تنظیماتم', 'bk.undoTab': 'برگرداندن تغییرات ویندوز', 'bk.save': 'ذخیره پشتیبان', 'bk.saveHint': 'انتخاب‌هایت در Glassy در یک فایل کوچک ذخیره می‌شود (مثلاً روی یک درایو دیگر یا فلش). تیک بزن چه چیزهایی داخلش باشد.', 'bk.saveBtn': 'ذخیره فایل پشتیبان…', 'bk.load': 'بازگردانی از فایل پشتیبان', 'bk.loadHint': 'یک فایل .glassify انتخاب کن تا همه چیزهای داخلش برگردد. چیزهایی که در این نسخه دیگر وجود ندارند رد می‌شوند و پایین فهرست می‌شوند.', 'bk.loadBtn': 'انتخاب فایل پشتیبان…', 'bk.p.look': 'ظاهر، پوشه‌ها و رنگ‌ها', 'bk.p.apps': 'طرح آیکون برنامه‌ها', 'bk.p.taskbar': 'تسک‌بار', 'bk.p.background': 'بک‌گراند', 'bk.p.app': 'زبان و تنظیمات برنامه', 'bk.saved': 'ذخیره شد: {path}', 'bk.fail': 'ذخیره نشد.', 'bk.notbackup': 'این فایل پشتیبان Glassy نیست یا خراب است.', 'bk.loaded': '{n} تنظیم برگشت.', 'bk.skipped': 'این‌ها اعمال نشدند:', 'bk.why.design': 'طرح تسک‌بار «{v}» در این نسخه نیست؛ طرح فعلی ماند.', 'bk.why.style': 'طرح آیکون «{v}» در این نسخه نیست؛ طرح فعلی ماند.', 'bk.why.file': 'فایل بک‌گراند «{v}» روی این کامپیوتر پیدا نشد؛ بک‌گراند فعلی ماند.', 'bk.why.unknown': 'تنظیم «{v}» در این نسخه وجود ندارد.', 'bk.applyHint': 'تسک‌بار و بک‌گراند همین الان عوض شدند. برای آیکون‌ها و پوشه‌ها یک بار «Apply glass» را بزن.', 'bg.set': 'تنظیم به‌عنوان بک‌گراند', 'bg.live': 'دوربین زنده', 'bg.liveHint': 'دوربین‌های واقعی جاهای مختلف دنیا، همین الان. تمام مدت به اینترنت نیاز دارند؛ اگر اینترنت قطع شود، خودش یک بک‌گراند ساده جایش می‌گذارد.', 'bg.offline2': 'اینترنت نداری؛ دوربین زنده بدون اینترنت کار نمی‌کند.', 'bg.c.animals': 'حیوانات', 'bg.c.volcano': 'آتشفشان', 'bg.videos': 'ویدیوهای آنلاین', 'bg.dlvideo': 'در حال دانلود ویدیو (چند ده مگابایت) و تنظیم…', 'bg.c.forest': 'جنگل', 'bg.c.snow': 'برف', 'bg.c.sunset': 'غروب', 'bg.c.clouds': 'ابر', 'bg.c.waterfall': 'آبشار', 'bg.c.fire': 'آتش', 'bg.setting': 'در حال تنظیم…', 'bg.downloading': 'در حال دانلود عکس 4K و تنظیم…', 'bg.done': 'انجام شد! بک‌گراندت عوض شد.', 'bg.failed': 'نشد. اینترنت را چک کن و دوباره بزن.', 'tb.settings': 'تنظیمات تسک‌بار', 'tb.hide': 'وقتی پنجره‌ای روی تسک‌بار است', 'tb.hSmart': 'مخفی هوشمند', 'tb.hAlways': 'همیشه مخفی', 'tb.hNever': 'جا نگه دار', 'tb.hide': 'وقتی پنجره‌ای روی تسک‌بار است', 'tb.hSmart': 'مخفی هوشمند', 'tb.hAlways': 'همیشه مخفی', 'tb.hNever': 'جا نگه دار', 'st.instant': 'هر انتخابی در این صفحه همان لحظه اعمال می‌شود.', 'dn.btn': 'حمایت مالی', 'dn.title': 'حمایت از Glassy', 'dn.lead': 'Glassy رایگان است. اگر دوستش داری، هر مبلغی کمک است (از ۱ دلار). ارز و شبکه‌ای را که از آن می‌فرستی انتخاب کن.', 'dn.warn': 'فقط {coin} را روی شبکه {net} به این آدرس بفرست. ارز یا شبکه دیگر برای همیشه از دست می‌رود.', 'dn.copy': 'کپی آدرس', 'dn.copied': 'کپی شد ✓', 'nav.bg': 'بک‌گراند', 'bg.title': 'بک‌گراند', 'bg.lead': 'صحنه‌های شیشه‌ای متحرک و عکس‌های فوق‌العاده برای دسکتاپ. روی هر کدام بزنی همان لحظه روی دسکتاپت می‌آید.', 'bg.own': 'عکس یا ویدیوی خودت', 'bg.ownHint': 'هر عکس، گیف یا ویدیویی که دوست داری (بازی، فیلم، عکس خودت). ویدیوها پشت آیکون‌ها پخش می‌شوند و موقع بازی متوقف می‌شوند.', 'bg.ownBtn': 'انتخاب فایل…', 'bg.back': 'والپیپر قبلی‌ام', 'bg.animated': 'متحرک', 'bg.animHint': 'زنده و سبک پشت آیکون‌ها کشیده می‌شوند و وقتی بازی یا ویدیوی تمام‌صفحه باز است خودشان متوقف می‌شوند.', 'bg.photos': 'عکس‌ها', 'bg.more': 'بیشتر', 'bg.credit': 'عکس‌ها: عکس‌های برگزیده Wikimedia Commons با مجوز آزاد. نام عکاس و مجوز با بردن موس روی عکس دیده می‌شود.', 'bg.offline': 'الان به سرور عکس‌ها وصل نشد. اینترنت را چک کن و دوباره امتحان کن.', 'bg.c.nature': 'طبیعت', 'bg.c.mountains': 'کوهستان', 'bg.c.sea': 'دریا', 'bg.c.flowers': 'گل', 'bg.c.plants': 'گیاه', 'bg.c.animals': 'حیوانات', 'bg.c.cities': 'شهرها', 'bg.c.space': 'فضا', 'bg.c.all': 'همه', 'bg.c.night': 'شب', 'bg.c.rain': 'باران', 'bg.dlvideo2': 'در حال دانلود ویدیو {p} ({mb} مگابایت)… می‌تونی با برنامه کار کنی.', 'bg.c.storm': 'طوفان و رعد', 'bg.c.mountains': 'کوهستان', 'bg.c.sunset': 'غروب', 'bg.c.aurora': 'شفق قطبی', 'bg.c.earth': 'زمین از فضا', 'bg.c.animals': 'حیوانات', 'bg.c.birds': 'پرندگان', 'bg.c.flowers': 'گل‌ها', 'bg.c.cars': 'ماشین', 'bg.c.trains': 'قطار', 'bg.fan': 'ستاره‌ها و طرفداری', 'bg.fanHint': 'بازیکن‌ها، باشگاه‌ها، انیمه، بازی و فیلم. هر کدوم توی سایتی که منتشرش می‌کنه باز می‌شه؛ ویدیوی دلخواهت رو اونجا دانلود کن، Glassy همون لحظه پیشنهاد می‌ده بذارتش روی دسکتاپ.', 'bg.fanWait': 'منتظر دانلودت هستم… وقتی ویدیو دانلود شد اینجا نشونش می‌دم.', 'bg.fanGot': 'دانلود شد:', 'bg.f.football': 'فوتبال', 'bg.f.sports': 'بسکتبال و ورزش', 'bg.f.celebs': 'سلبریتی‌ها', 'bg.f.anime': 'انیمه و کارتون', 'bg.f.gaming': 'گیمینگ', 'bg.f.movies': 'فیلم', 'bg.f.cars': 'ماشین و موتور', 'bg.f.cyber': 'سایبرپانک', 'bg.f.fantasy': 'فانتزی', 'bg.c.sea': 'دریا', 'bg.c.underwater': 'زیر دریا', 'bg.c.city': 'شهر', 'bg.c.abstract': 'انتزاعی', 'bg.c.glass': 'شیشه‌ای', 'bg.search': 'جستجو: باران، شب، دریا…', 'bg.none': 'چیزی پیدا نشد.', 'bg.retry': 'دوباره امتحان کن', 'bg.c.beaches': 'ساحل', 'bg.c.waterfalls': 'آبشار', 'look.win': 'File Explorer و منوهای شیشه‌ای', 'look.winHint': 'پنجره‌های File Explorer و منوی راست‌کلیک شفاف می‌شوند. چیزی نصب نمی‌شود و به خود Explorer دست نمی‌زنیم: خاموشش کنی همه پنجره‌ها عادی می‌شوند.', 'look.winExp': 'File Explorer', 'look.winMenu': 'منوی راست‌کلیک', 'look.off': 'خاموش', 'tb.round': 'آیکون‌های دایره‌ای (برای طرح‌های غیر از حباب؛ حباب خودش گرد است)', 'tb.off': 'تسک‌بار ویندوز', 'tb.on': 'استفاده از تسک‌بار Glassy', 'tb.onHint': 'فوراً کار می‌کنه، بدون ری‌استارت و بدون هیچ نرم‌افزار دیگه.', 'tb.design': 'طرح', 'tb.opacity': 'شیشه', 'tb.clear': 'شفاف', 'tb.solid': 'پر', 'tb.size': 'اندازهٔ آیکون', 'tb.blur': 'ظاهر مات (شیشه شیری)', 'set.title': 'تنظیمات', 'set.lead': 'Glassy کنار ساعت می‌نشیند. روی آیکونش راست‌کلیک کن تا باز کنی، حالت خودکار را متوقف کنی، همه‌چیز را برگردانی یا ببندی.',
    'set.autostart': 'اجرا با ویندوز', 'set.autostartHint': 'موقع ورود به ویندوز آرام کنار ساعت باز می‌شود.', 'set.pause': 'توقف حالت خودکار',
    'set.updates': 'آپدیت خودکار', 'set.updatesHint': 'نسخه‌های جدید بی‌صدا در پس‌زمینه دانلود می‌شوند و وقتی آماده شد نوتیفیکیشن می‌گیری.',
    'set.version': 'نسخه', 'set.check': 'بررسی آپدیت', 'set.install': 'به‌روزرسانی', 'upd.latest': 'آخرین نسخه را داری.', 'upd.ready': 'نسخهٔ {v} آماده نصب است.',
    'upd.downloading': 'در حال دانلود نسخهٔ {v}…', 'upd.offline': 'الان نشد آپدیت را چک کنم؛ اینترنت را بررسی کن. خودش بعداً دوباره امتحان می‌کند.', 'upd.installing': 'نسخهٔ {v} در حال نصب است؛ برنامه چند ثانیه بسته و دوباره باز می‌شود…', 'upd.checking': 'در حال بررسی…',
    'set.pauseHint': 'تا وقتی خاموشش نکنی، برنامه‌ها و پوشه‌های جدید دست‌نخورده می‌مانند.', 'set.lang': 'زبان', 'set.skin': 'طرح برنامه', 'set.skinHint': 'ظاهر همین پنجره. همان لحظه عوض می‌شود.', 'st.uac': 'برای اعمال، ویندوز اجازه می‌خواهد؛ «Yes» را بزن.',
  },
  en: { 'ab.upd': 'Latest version', 'ab.check': 'Check for the latest version', 'ab.download': 'Download page', 'tb.studio': 'Design studio: 300 designs', 'tb.studioHint': 'Pick a shape, then a colour. Every shape works in every colour.', 'tb.edge': 'Where the taskbar sits', 'tb.eAuto': 'Like Windows', 'tb.eBottom': 'Bottom', 'tb.eTop': 'Top', 'tb.eLeft': 'Left', 'tb.eRight': 'Right',
    'look.winStrength': 'Folder window strength', 'look.winStrengthHint': 'How solid open folder windows are. 100% is a normal window. Changes right away.', 'look.iconStrength': 'Folder icon strength', 'look.iconStrengthHint': 'Icons change when you press Apply glass',
    'stat.reg': 'settings', 'stat.folders': 'folders', 'stat.apps': 'apps',
    'st.ready': 'Ready', 'st.done': 'Done! Windows is glass now.', 'st.restored': 'Everything is back.', 'st.fail': 'Something went wrong, see the log.',
    'st.admin': 'Run Glassy as administrator for the system parts.', apply: 'Apply glass', applying: 'Applying…',
    'f.short.theme': 'Colours', 'f.short.system': 'System icons', 'f.short.folders': 'Folders', 'f.short.filetypes': 'File types', 'f.short.shortcuts': 'Apps',
    'f.short.auto': 'Automatic', 'f.short.windows': 'Windows', 'f.short.taskbar': 'Taskbar', 'tb.off': 'Windows taskbar', 'news.open': 'Open', 'bk.p.look': 'Look, folders and colours', 'bk.p.apps': 'App icon styles', 'bk.p.taskbar': 'Taskbar', 'bk.p.background': 'Background', 'bk.p.app': 'Language and app settings', 'bk.saved': 'Saved: {path}', 'bk.fail': 'Could not save.', 'bk.notbackup': 'This is not a Glassy backup, or it is damaged.', 'bk.loaded': '{n} settings are back.', 'bk.skipped': 'These were not applied:', 'bk.why.design': 'The taskbar design \u201c{v}\u201d is not in this version; your current one stays.', 'bk.why.style': 'The icon style \u201c{v}\u201d is not in this version; your current one stays.', 'bk.why.file': 'The background file \u201c{v}\u201d is not on this PC; your current background stays.', 'bk.why.unknown': 'The setting \u201c{v}\u201d does not exist in this version.', 'bk.applyHint': 'The taskbar and background changed right away. For icons and folders, press Apply glass once.', 'bg.setting': 'Setting…', 'bg.offline2': 'You are not connected to the internet; live cameras need it.', 'bg.c.animals': 'Animals', 'bg.c.volcano': 'Volcanoes', 'bg.dlvideo': 'Downloading the video (a few dozen MB) and setting it…', 'bg.c.forest': 'Forest', 'bg.c.snow': 'Snow', 'bg.c.sunset': 'Sunset', 'bg.c.clouds': 'Clouds', 'bg.c.waterfall': 'Waterfall', 'bg.c.fire': 'Fire', 'bg.downloading': 'Downloading the 4K photo and setting it…', 'bg.done': 'Done! Your background is set.', 'bg.failed': 'That did not work. Check the internet and try again.', 'st.instant': 'Everything on this page takes effect as soon as you click it.', 'dn.warn': 'Send only {coin} on the {net} network to this address. Other coins or networks will be lost forever.', 'dn.copied': 'Copied ✓', 'bg.offline': 'Could not reach the photo server right now. Check the internet and try again.', 'bg.c.nature': 'Nature', 'bg.c.mountains': 'Mountains', 'bg.c.sea': 'Sea', 'bg.c.flowers': 'Flowers', 'bg.c.plants': 'Plants', 'bg.c.animals': 'Animals', 'bg.c.cities': 'Cities', 'bg.c.space': 'Space', 'bg.c.all': 'All', 'bg.c.night': 'Night', 'bg.c.rain': 'Rain', 'bg.dlvideo2': 'Downloading the video {p} ({mb} MB)… you can keep using Glassy.', 'bg.c.storm': 'Rain & storm', 'bg.c.mountains': 'Mountains', 'bg.c.sunset': 'Sunset', 'bg.c.aurora': 'Northern lights', 'bg.c.earth': 'Earth from space', 'bg.c.animals': 'Animals', 'bg.c.birds': 'Birds', 'bg.c.flowers': 'Flowers', 'bg.c.cars': 'Cars', 'bg.c.trains': 'Trains', 'bg.fan': 'Stars & fandom', 'bg.fanHint': 'Players, clubs, anime, games and films. Each one opens on the site that publishes it: download the video you like there, and Glassy offers to put it on your desktop at once.', 'bg.fanWait': 'Waiting for your download… the video shows up here as soon as it is saved.', 'bg.fanGot': 'Downloaded:', 'bg.f.football': 'Football', 'bg.f.sports': 'Basketball & sports', 'bg.f.celebs': 'Celebrities', 'bg.f.anime': 'Anime & cartoon', 'bg.f.gaming': 'Gaming', 'bg.f.movies': 'Movies', 'bg.f.cars': 'Cars & bikes', 'bg.f.cyber': 'Cyberpunk', 'bg.f.fantasy': 'Fantasy', 'bg.c.underwater': 'Under the sea', 'bg.c.city': 'City', 'bg.c.abstract': 'Abstract', 'bg.c.glass': 'Glass', 'bg.none': 'Nothing found.', 'bg.retry': 'Try again', 'bg.c.beaches': 'Beaches', 'bg.c.waterfalls': 'Waterfalls', 'f.short.thumbs': 'Photos & music',
    'apps.default': 'Default', 'apps.off': 'Keep original', 'style.crystal': 'Crystal', 'style.bubble': 'Bubble', 'style.liquid': 'Liquid', 'style.neon': 'Neon', 'style.lens': 'Lens', 'style.fade': 'Fade (no glass)',
    custom: 'Your colour', 'custom.wait': 'Building…', 'upd.latest': 'You have the latest version.', 'upd.ready': 'Version {v} is ready to install.',
    'upd.downloading': 'Downloading version {v}…', 'upd.offline': 'Could not check for updates right now; check your internet. It will try again by itself.', 'upd.installing': 'Installing version {v}; Glassy closes and reopens in a few seconds…', 'upd.checking': 'Checking…', 'f.short.wallpaper': 'Wallpaper', 'st.uac': 'Windows will ask for permission: choose Yes.',
  },
};
Object.assign(T.en, {"def.btn": "Default", "def.pending": "This part goes back to the Windows default when you press Apply.", "def.undo": "Undo", "page.apply": "Apply", "tb.pick2": "Click a design to see it in the preview, then press Apply to put it on your taskbar. Pick \"Windows taskbar\" to go back to the normal one. Hold an icon on the Glassy taskbar and drag it left or right to move it.", "tb.media": "Music bar: what is playing, on glass, with play/pause", "st.tbDirty": "Press Apply to put it on your taskbar.", "st.tbPick": "Pick a design, then press Apply.", "st.applied": "Done! It is on now.", "bg.c.autumn": "Autumn", "bg.c.deserts": "Deserts", "bg.c.lakes": "Lakes", "bg.c.milkyway": "Milky Way", "bg.c.islands": "Islands", "bg.c.canyons": "Canyons", "bg.c.volcanoes": "Volcanoes", "bg.c.fields": "Fields", "bg.c.castles": "Castles", "bg.c.architecture": "Architecture", "bg.c.bridges": "Bridges", "bg.c.lighthouses": "Lighthouses", "bg.c.insects": "Insects", "bg.c.beach": "Beach", "bg.c.desert": "Desert", "bg.c.fireworks": "Fireworks", "bg.c.jellyfish": "Jellyfish", "bg.c.drone": "Drone views", "bg.c.timelapse": "Time-lapse"});
Object.assign(T.fa, {"def.btn": "پیش‌فرض", "def.pending": "با زدن «اعمال»، این بخش به حالت پیش‌فرض ویندوز برمی‌گرده.", "def.undo": "برگرد", "page.apply": "اعمال", "tb.pick2": "روی هر طرح بزنی توی پیش‌نمایش می‌بینیش؛ بعد «اعمال» رو بزن تا روی تسک‌بارت بیاد. برای برگشت به تسک‌بار معمولی، «تسک‌بار ویندوز» رو انتخاب کن. آیکون‌های تسک‌بار Glassy رو نگه دار و به چپ یا راست بکش تا جاشون عوض بشه.", "tb.media": "موزیک‌بار: آهنگی که داره پخش میشه، روی شیشه، با دکمه پخش و توقف", "st.tbDirty": "برای اینکه روی تسک‌بارت بیاد «اعمال» رو بزن.", "st.tbPick": "یه طرح انتخاب کن، بعد «اعمال» رو بزن.", "st.applied": "انجام شد! الان روشنه.", "bg.c.autumn": "پاییز", "bg.c.deserts": "کویر", "bg.c.lakes": "دریاچه", "bg.c.milkyway": "کهکشان راه شیری", "bg.c.islands": "جزیره", "bg.c.canyons": "دره", "bg.c.volcanoes": "آتشفشان", "bg.c.fields": "دشت و مزرعه", "bg.c.castles": "قلعه", "bg.c.architecture": "معماری", "bg.c.bridges": "پل", "bg.c.lighthouses": "فانوس دریایی", "bg.c.insects": "حشرات", "bg.c.beach": "ساحل", "bg.c.desert": "کویر", "bg.c.fireworks": "آتش‌بازی", "bg.c.jellyfish": "عروس دریایی", "bg.c.drone": "نمای هوایی", "bg.c.timelapse": "تایم‌لپس"});
// [Taskbar Styler theme, name, note, mock shape]
const TB_STYLES = [
  ['LiquidGlass2', 'Liquid Glass', 'floating, crystal clear', 'float clear'],
  ['OS26_Liquid_Glass_variant_ClearMacDock', 'Crystal Dock', 'Mac-style clear dock', 'dock clear'],
  ['OS26_Liquid_Glass_variant_ClearTaskbar', 'Crystal Bar', 'full width, clear', 'full clear'],
  ['FrostedAcrylic', 'Frosted Acrylic', 'soft frosted blur', 'full frost'],
  ['FrostyGlass', 'Frosty Glass', 'frosted, floating', 'float frost'],
  ['TranslucentTaskbar', 'Translucent', 'see-through, classic', 'full trans'],
  ['SimplyTransparent', 'Invisible', 'no bar at all, just icons', 'full none'],
  ['DockLike', 'Dock', 'centred dock', 'dock frost'],
  ['Luminosity_variant_Dock', 'Luminosity', 'glowing dock', 'dock glow'],
  ['FluentGlass', 'Fluent Glass', 'tinted glass', 'full tint'],
  ['TintedGlass', 'Tinted Glass', 'theme-coloured glass', 'float tint'],
  ['WindowGlass', 'Window Glass', 'Aero-inspired', 'full aero'],
  ['WindowGlass_variant_Split', 'Window Glass Split', 'three glass islands', 'split aero'],
  ['Bubbles', 'Bubbles', 'each app in a bubble', 'bubbles'],
  ['Pills', 'Pills', 'rounded pill groups', 'split pill'],
  ['Squircle', 'Squircle', 'soft rounded corners', 'float squircle'],
];
const FOLDER_SET = ['folder', 'documents', 'downloads', 'pictures', 'music', 'videos', 'film', 'games', 'apps', 'code', 'done', 'favorites', 'desktop', 'folder-open'];
const TILE_SET = ['this-pc', 'recycle-empty', 'recycle-full', 'network', 'user', 'control-panel', 'drive', 'drive-system', 'settings',
  'file-audio', 'file-video', 'file-image', 'file-text', 'file-doc', 'file-archive', 'file-code', 'file-app'];

let S = null, state = null, appImgs = [], baseEn = {};

const $ = (s, r = document) => r.querySelector(s);
const $$ = (s, r = document) => [...r.querySelectorAll(s)];
Object.assign(T.fa, { 'nav.widgets': 'ویجت‌ها', 'wg.title': 'ویجت‌ها', 'wg.lead': 'ویجت‌های شیشه‌ای برای دسکتاپ. روی هر کدوم بزنی روی دسکتاپ میاد، بعد هر جا خواستی بکشش. با کلیک راست روی ویجت، طرحش رو عوض کن یا حذفش کن.',
  'wg.tb': 'روی تسک‌بار', 'wg.tbHint': 'ویجت‌های کوچیک درست روی تسک‌بار Glassy. انتخابشون کن، بعد بگو کجای نوار باشن.', 'wg.where': 'کجای تسک‌بار',
  'wg.atStart': 'اول نوار', 'wg.atEnd': 'بعد از برنامه‌ها', 'wg.atTray': 'کنار ساعت', 'wg.tbOff': 'برای دیدنشون تسک‌بار Glassy رو از صفحه‌ی تسک‌بار روشن کن.', 'wg.news': 'اخبار از',
  'wg.city': 'شهر آب‌وهوا', 'wg.mine': 'روی دسکتاپ:', 'wg.added': 'روی دسکتاپ اومد ✓', 'wg.none': 'هنوز ویجتی نذاشتی', 'wg.glass': 'شیشه‌ای بودن', 'wg.clear': 'شفاف', 'wg.full': 'پررنگ' });
Object.assign(T.en, { 'nav.widgets': 'Widgets', 'wg.title': 'Widgets', 'wg.lead': 'Glass widgets for your desktop. Click one to put it on the desktop, then drag it wherever you like. Right-click a widget to change its look or remove it.',
  'wg.tb': 'On the taskbar', 'wg.tbHint': "Small widgets right on Glassy's taskbar. Pick them, then choose where on the bar they sit.", 'wg.where': 'Where on the taskbar',
  'wg.atStart': 'Start', 'wg.atEnd': 'After the apps', 'wg.atTray': 'By the clock', 'wg.tbOff': "Turn on Glassy's taskbar (Taskbar page) to see them.", 'wg.news': 'News from',
  'wg.city': 'Weather city', 'wg.mine': 'On the desktop:', 'wg.added': 'Added to the desktop ✓', 'wg.none': 'No widgets yet' , 'wg.glass': 'Glass', 'wg.clear': 'clear', 'wg.full': 'colour' });
const tr = k => (S.lang === 'fa' ? T.fa[k] : S.lang === 'en' ? T.en[k] : (I18N[S.lang] || {})[k]) || T.en[k] || baseEn[k] || k;
let customIcons = {};
const img = (theme, n) => theme.startsWith('custom-') ? (customIcons[n] || '') : `img/${S.material === 'frosted' ? 'themes-frosted' : 'themes'}/${theme}/${n}.png`;

function applyLang() {
  document.documentElement.lang = S.lang;
  document.documentElement.dir = RTL.includes(S.lang) ? 'rtl' : 'ltr';
  $$('[data-i18n]').forEach(el => { el.textContent = tr(el.dataset.i18n); });
  $$('[data-i18n-ph]').forEach(el => { el.placeholder = tr(el.dataset.i18nPh); });
  renderLangPickers();
  renderStats(); renderRestoreChecks();
  // parts drawn by code (lists, chips, buttons) are drawn again in the new language
  const again = [() => renderBgCats(), () => bgTab === 'anim' ? renderAnim() : bgTab === 'live' ? renderLive() : null, () => apps && renderApps(),
    () => $('#bkParts') && ($('#bkParts').innerHTML = BK_PARTS.map(p => `<label class="check"><input type="checkbox" value="${p}" checked><span>${tr('bk.p.' + p)}</span></label>`).join('')),
    () => { if (bgPick && !$('#bgSet').hidden && !$('#bgSetBtn').disabled) $('#bgSetBtn').textContent = tr('bg.set'); },
    () => renderDock(), () => bindWinGlass && $('#winGlassVal') && bindWinGlass()];
  if (typeof bgTab !== 'undefined') again.forEach(f => { try { f(); } catch (e) { } });
}

// language picker with flags (a native <select> cannot show pictures)
function renderLangPickers() {
  const cur = LANGS.find(l => l[0] === S.lang) || LANGS[0];
  $$('.langpick').forEach(box => {
    box.innerHTML = `<button class="lp-cur"><i class="flag">${FLAGS[cur[0]] || ''}</i><span>${cur[1]}</span><b>&#x25BE;</b></button>
      <div class="lp-menu">${LANGS.map(([k, n]) => `<button data-v="${k}" class="${k === S.lang ? 'on' : ''}"><i class="flag">${FLAGS[k] || ''}</i><span>${n}</span></button>`).join('')}</div>`;
    box.querySelector('.lp-cur').onclick = e => { e.stopPropagation(); $$('.langpick').forEach(o => o !== box && o.classList.remove('open')); box.classList.toggle('open'); };
    box.querySelectorAll('.lp-menu button').forEach(b => b.onclick = () => { S.lang = b.dataset.v; box.classList.remove('open'); applyLang(); save(); });
  });
}
document.addEventListener('click', () => $$('.langpick').forEach(o => o.classList.remove('open')));function save() { pywebview.api.save_settings(S); }

function setAccent(hex) {
  document.documentElement.style.setProperty('--accent', hex);
  $('#accent').value = hex; $('#accentHex').textContent = hex.toUpperCase(); $('#accentDot') && ($('#accentDot').style.background = hex);
}

function renderThemes() {
  $('#themes').innerHTML = Object.entries(state.themes).map(([k, t]) => `
    <div class="theme ${k === S.theme ? 'sel' : ''}" data-theme="${k}">
      <div class="ic">${['folder', 'music', 'this-pc', 'recycle-full'].map(n => `<img src="${img(k, n)}">`).join('')}</div>
      <b><i style="background:${t.accent}"></i>${t.name}</b>
    </div>`).join('') + customCard();
  $('#customPick').oninput = e => { $('#customDot').style.background = e.target.value; };
  $('#customPick').onchange = e => pickCustom(e.target.value);
  $$('.theme[data-theme]').forEach(el => el.onclick = () => {
    S.theme = el.dataset.theme; S.accent = state.themes[S.theme].accent;
    setAccent(S.accent); renderThemes(); renderIconSet(); renderPreview(); save();
  });
}

function customCard() {
  const on = S.theme.startsWith('custom-');
  const hex = on ? '#' + S.theme.slice(7) : '#FF4FA3';
  const pics = on && customIcons.folder ? ['folder', 'music', 'this-pc', 'recycle-full'].map(n => `<img src="${customIcons[n]}">`).join('') : '';
  return `<div class="theme custom ${on ? 'sel' : ''}">
      ${pics ? `<div class="ic">${pics}</div>` : `<div class="spin" id="customSpin">🎨</div>`}
      <b><i id="customDot" style="background:${hex}"></i>${tr('custom')}</b>
      <input type="color" id="customPick" value="${hex}"></div>`;
}
async function loadCustom(hex) {
  const r = await pywebview.api.custom_theme(hex);
  customIcons = r.icons; return r.theme;
}
async function pickCustom(hex) {
  const sp = $('#customSpin'); if (sp) sp.textContent = tr('custom.wait');
  S.theme = await loadCustom(hex); S.accent = hex.toUpperCase();
  setAccent(S.accent); renderThemes(); renderIconSet(); renderPreview(); save(); stylesLoaded = false; if (curPage === 'apps') loadStyles();
}

// ---------- apps page
let apps = null, appFilter = 'all', stylesLoaded = false, curPage = 'look';
const ICON_STYLES = ['bubble', 'liquid', 'crystal', 'neon', 'lens', 'fade'];
const GLYPH_COLORS = ['#FFFFFF', '#FF5252', '#4FA8FF', '#FFC85A', '#4ADE80', '#FF7AD9', '#B48CFF', '#111111'];
async function loadStyles() {
  stylesLoaded = true;
  const cur = S.appStyle || 'bubble';
  $('#appStyles').innerHTML = ICON_STYLES.map(st => `<button data-v="${st}" class="${cur === st ? 'on' : ''}"><div class="pics"><i class="muted">…</i></div><span>${tr('style.' + st)}</span></button>`).join('');
  $$('#appStyles button').forEach(b => b.onclick = async () => {
    // picking a style turns EVERY app into it right away; only apps set to "Keep original" stay as they are
    S.appStyle = b.dataset.v; $$('#appStyles button').forEach(x => x.classList.toggle('on', x === b)); syncGlyphRow();
    if (!S.features.shortcuts) { S.features.shortcuts = true; bindFeatures(); }
    await pywebview.api.save_settings(S); await pywebview.api.clear_overrides(true);
    (apps || []).forEach(a => { if (a.override !== 'off') a.override = null; }); renderApps(); refreshPreviewIcons();
    if (await pywebview.api.run('apps')) { busy(true); onProgress(5, state.admin ? tr('applying') : tr('st.uac')); }
  });
  const op = S.iconOpacity ?? 100;
  $('#iconOpacity').value = op; $('#iconOpacityVal').textContent = op + '%';
  $('#iconOpacity').oninput = e => { $('#iconOpacityVal').textContent = e.target.value + '%'; $('#desk').style.setProperty('--appop', e.target.value / (S.iconOpacity ?? 100)); };
  $('#iconOpacity').onchange = async e => { S.iconOpacity = +e.target.value; $('#desk').style.removeProperty('--appop'); await pywebview.api.save_settings(S); refreshSamples(); refreshPreviewIcons(); };
  const gc = (S.glyphColor || '#FFFFFF').toUpperCase();
  $('#glyphColors').innerHTML = GLYPH_COLORS.map(c => `<button data-c="${c}" class="${c === gc ? 'on' : ''}" style="background:${c}"></button>`).join('') + `<input type="color" id="glyphCustom" value="${gc}">`;
  const pick = async c => { S.glyphColor = c.toUpperCase(); $$('#glyphColors button').forEach(x => x.classList.toggle('on', x.dataset.c === S.glyphColor)); await pywebview.api.save_settings(S); refreshSamples(); refreshPreviewIcons(); };
  $$('#glyphColors button').forEach(b => b.onclick = () => pick(b.dataset.c));
  $('#glyphCustom').onchange = e => pick(e.target.value);
  syncGlyphRow();
  refreshSamples();
}
// ---------- folders & system icons (Look page): same styles as apps
const FOLDER_COLORS = ['#6E73FF', '#4FA8FF', '#1FB58A', '#FFC85A', '#FF7A45', '#FF5A8A', '#B48CFF', '#8A9BB8'];
function bindSys() {
  const cur = S.sysStyle || 'bubble';
  $('#sysStyles').innerHTML = ICON_STYLES.map(st => `<button data-v="${st}" class="${cur === st ? 'on' : ''}"><div class="pics"><i class="muted">…</i></div><span>${tr('style.' + st)}</span></button>`).join('');
  $$('#sysStyles button').forEach(b => b.onclick = async () => { S.sysStyle = b.dataset.v; if (!S.features.system && !S.features.folders) { S.features.system = S.features.folders = S.features.filetypes = true; bindFeatures(); } $$('#sysStyles button').forEach(x => x.classList.toggle('on', x === b)); syncSysGlyph(); await pywebview.api.save_settings(S); refreshPreviewIcons(); });
  const op = S.sysOpacity ?? 100;
  $('#sysOpacity').value = op; $('#sysOpacityVal').textContent = op + '%';
  $('#sysOpacity').oninput = e => { $('#sysOpacityVal').textContent = e.target.value + '%'; $('#desk').style.setProperty('--sysop', e.target.value / (S.sysOpacity ?? 100)); };
  $('#sysOpacity').onchange = async e => { S.sysOpacity = +e.target.value; $('#desk').style.removeProperty('--sysop'); await pywebview.api.save_settings(S); refreshPreviewIcons(); };
  const swatch = (id, list, key, def) => {
    const v = (S[key] || def).toUpperCase();
    $(id).innerHTML = list.map(c => `<button data-c="${c}" class="${c === v ? 'on' : ''}" style="background:${c}"></button>`).join('') + `<input type="color" value="${v}">`;
    const pick = async c => { S[key] = c.toUpperCase(); $$(id + ' button').forEach(x => x.classList.toggle('on', x.dataset.c === S[key])); await pywebview.api.save_settings(S); refreshPreviewIcons(); };
    $$(id + ' button').forEach(b => b.onclick = () => pick(b.dataset.c));
    $(id + ' input').onchange = e => pick(e.target.value);
  };
  swatch('#sysGlyphColors', GLYPH_COLORS, 'sysGlyphColor', '#FFFFFF');
  swatch('#folderColors', FOLDER_COLORS, 'folderColor', '#6E73FF');
  syncSysGlyph();
}
function syncSysGlyph() { $('#sysGlyphRow').style.display = (S.sysStyle || 'bubble') === 'bubble' ? '' : 'none'; }

// ---------- live preview icons, drawn by the engine with the current settings
let pv = null, pvBusy = false, pvAgain = false;
async function refreshPreviewIcons() {
  if (pvBusy) { pvAgain = true; return; }
  pvBusy = true; $('#desk').classList.add('loading');
  try { pv = await pywebview.api.preview_icons(); } catch (e) {}
  pvBusy = false; $('#desk').classList.remove('loading');
  renderPreview(); fillSysSamples();
  if (pvAgain) { pvAgain = false; refreshPreviewIcons(); }
}
let sysSamplesKey = '';
async function fillSysSamples() {
  const key = [S.sysOpacity, S.sysGlyphColor, S.folderColor].join('|');
  if (key === sysSamplesKey) return;
  sysSamplesKey = key;
  const sm = await pywebview.api.sys_style_samples();
  $$('#sysStyles button').forEach(b => { b.querySelector('.pics').innerHTML = (sm[b.dataset.v] || []).map(p => `<img src="${p}">`).join(''); });
}

function syncGlyphRow() { $('#glyphRow').style.display = (S.appStyle || 'bubble') === 'bubble' ? '' : 'none'; }
async function refreshSamples() {
  const samples = await pywebview.api.style_samples(S.theme);
  $$('#appStyles button').forEach(b => { const pics = samples[b.dataset.v] || []; b.querySelector('.pics').innerHTML = pics.map(p => `<img src="${p}">`).join(''); });
}async function loadApps() {
  apps = await pywebview.api.list_apps(); renderApps();
}
function renderApps() {
  if (!apps) return;
  const q = ($('#appSearch').value || '').toLowerCase();
  const list = apps.filter(a => (appFilter === 'all' || (appFilter === 'glass') === !!a.glass) && (!q || a.name.toLowerCase().includes(q)));
  const opts = ['', ...ICON_STYLES, 'off'];
  $('#appList').innerHTML = list.map((a, i) => `<div class="appcard ${a.glass ? 'glass' : ''}" data-i="${apps.indexOf(a)}">
      <div class="pics"><img src="${a.before}">${a.after ? `<i>&#xE76C;</i><img class="after" src="${a.after}">` : ''}</div>
      <b title="${a.name}"><span class="dot"></span>${a.name}</b>
      <select>${opts.map(o => `<option value="${o}" ${(a.override || '') === o ? 'selected' : ''}>${o ? (o === 'off' ? tr('apps.off') : tr('style.' + o)) : tr('apps.default') + ' (' + tr('style.' + (S.appStyle || 'bubble')) + ')'}</option>`).join('')}</select>
    </div>`).join('');
  $$('#appList select').forEach(sel => sel.onchange = () => {
    const a = apps[+sel.closest('.appcard').dataset.i]; a.override = sel.value || null;
    pywebview.api.set_app_style(a.paths, sel.value || null);
  });
}

function renderIconSet() {
  $('#iconset').innerHTML = [...FOLDER_SET, ...TILE_SET].map(n => `<img src="${img(S.theme, n)}" title="${n}">`).join('');
}

const DOCK_DESIGNS = [['macpills', 'Mac pills'], ['macpillsdark', 'Mac pills graphite'], ['macpillsglass', 'Mac pills clear'], ['macpillsvivid', 'Mac pills vivid'], ['macpillsmono', 'Mac pills mono'], ['macpillsdusk', 'Mac pills dusk'], ['macpillsaurora', 'Mac pills aurora'], ['macpillsocean', 'Mac pills ocean'], ['macpillsrose', 'Mac pills rose gold'], ['macpillsnight', 'Mac pills night'], ['heartbeat', 'Heartbeat'], ['helix', 'Helix'], ['bounce', 'Bounce'], ['tide', 'Tide'], ['crystal','Crystal'],['frosted','Frosted'],['lamp','Lamp'],['neon','Neon'],['bubbles','Bubbles'],['islands','Islands'],['shelf','3D Shelf'],['orbit','Orbit'],['aurora','Aurora'],['spotlight','Spotlight'],['floating','Floating'],['fullbar','Full bar'],['halo','Halo'],['wave','Wave'],['prism','Prism'],['ice','Ice'],['led','LED lights'],['stage','Stage lights'],['lantern','Lanterns'],['rgb','RGB strip'],['cyber','Cyber neon'],['liquid','Liquid glass'],['pebbles','Pebbles'],['capsule','Capsules'],['sunset','Sunset'],['galaxy','Galaxy'],['underglow','Underglow'],['rings','Rings'],['smoke','Smoke glass'],['pulse','Pulse'],['mirror','Mirror floor'],['aqua','Aqua'],['arc','Arc'],['smile','Smile curve'],['wavy','Wave line'],['vee','V shape'],['peak','Peak'],['stairs','Stairs'],['zigzag','Zigzag'],['ripple','Ripple'],['hill','Hill'],['sway','Sway'],['glow','Glow pools'],['pedestal','Pedestals 3D'],['constellation','Constellation'],['drawer','Drawer'],['tilt3d','3D slab'],['cube','3D cubes'],['coverflow','Coverflow 3D'],['minimal','Minimal'],['island','Island'],['tube','Glass tube'],['split','Split'],['holo','Hologram']];
DOCK_DESIGNS.unshift(['clear','Clear glass'], ['macos','Mac'], ['mac','Mac style'], ['macdark','Mac dark'], ['mac3d','Mac 3D'], ['macglass','Mac liquid glass'], ['macclay','Mac clay 3D'], ['pills','Pills'], ['pillslight','Pills light']);
let CATALOG = { designs: [], css: '' };
async function loadCatalog() {
  try { CATALOG = await pywebview.api.get_catalog(); } catch (e) { return; }
  const have = new Set(DOCK_DESIGNS.map(d => d[0]));
  CATALOG.designs.forEach(d => { if (!have.has(d[0])) DOCK_DESIGNS.push(d); });
  Object.keys(CATALOG.photoCategories || {}).forEach(c => { if (!BG_CATS.includes(c)) BG_CATS.push(c); });
  if (CATALOG.designs.length) renderDock();
}
// the Taskbar page works on a draft (D): designs and settings show in the preview at once, and go on the real
// taskbar only when Apply is pressed. "Default" fills the draft with the Windows taskbar and the default settings.
const DOCK_KEYS = { dockStyle: 'clear', dockOpacity: 35, dockSize: 40, dockHide: 'smart', dockRound: false, dockCompact: false, dockBlur: false, dockMedia: true, dockEdge: 'auto' };
let D = null;
function dockDraftFromSaved() { D = { on: !!state.dock }; Object.keys(DOCK_KEYS).forEach(k => D[k] = S[k] ?? DOCK_KEYS[k]); if (!S.dockHide && S.dockAutoHide) D.dockHide = 'always'; D.reset = false; }
function dockDirty() {
  if (!D) return false;
  const saved = { on: !!state.dock }; Object.keys(DOCK_KEYS).forEach(k => saved[k] = S[k] ?? DOCK_KEYS[k]); if (!S.dockHide && S.dockAutoHide) saved.dockHide = 'always';
  return D.reset || Object.keys(saved).some(k => saved[k] !== D[k]);
}
// Design studio: 10 layouts x 30 colours = 300 more designs ("gen-<layout>-<colour>", drawn by dock.js)
const GEN_L = [['bar', 'Bar', 'نوار'], ['pills', 'Pills', 'قرص‌ها'], ['islands', 'Islands', 'جزیره'], ['floating', 'Floating', 'شناور'], ['mac', 'Mac', 'مک'],
  ['neon', 'Neon', 'نئون'], ['line', 'Glow line', 'خط نورانی'], ['bubbles', 'Bubbles', 'حباب'], ['slab', '3D block', 'بلوک سه‌بعدی'], ['duo', 'Two-tone', 'دو رنگ']];
const GEN_T = { ocean: ['#1e6bd6', '#14b8c4'], sunset: ['#ff7a45', '#c2367a'], forest: ['#1f7a4d', '#7cb342'], grape: ['#6a3de8', '#b13cc8'], rose: ['#e8577c', '#f7a1b5'],
  gold: ['#b8860b', '#f2c94c'], ice: ['#bfe6ff', '#ffffff'], midnight: ['#0b1026', '#25306b'], lava: ['#3a0b0b', '#e2401c'], mint: ['#9ff2d4', '#e8fff6'],
  coffee: ['#4b2e1e', '#a9714b'], steel: ['#3c4654', '#9aa7b6'], candy: ['#ff6ec7', '#7afcff'], aurora: ['#12c2a0', '#6a5cff'], peach: ['#ffb38a', '#ffd6a5'],
  cyber: ['#0a0f1f', '#00f0ff'], toxic: ['#0d1a05', '#a6ff00'], royal: ['#14206b', '#ffd76a'], sakura: ['#ffd1e1', '#ff8fb5'], desert: ['#c2864f', '#ecc48e'],
  arctic: ['#e6f3ff', '#9fc9f2'], ember: ['#2a0e05', '#ff6a2b'], lagoon: ['#006d77', '#83c5be'], berry: ['#5b0e2d', '#ff4d6d'], slate: ['#1f2933', '#9aa5b1'],
  lime: ['#c6f432', '#7ab800'], sky: ['#7ec8ff', '#d4ecff'], ink: ['#05060a', '#ffffff'], pearl: ['#f4f1ec', '#dcd6cc'], rainbow: ['#ff5f6d', '#5f9dff'],
  nebula: ['#2b1055', '#d53369'], jade: ['#00543c', '#3fb68b'], copper: ['#5a2e12', '#c87533'], plasma: ['#3a00ff', '#ff00c8'], dune: ['#e7c9a0', '#f7ead6'], storm: ['#232b3a', '#5d6b85'],
};
const GEN_ALL = () => GEN_L.flatMap(([l]) => Object.keys(GEN_T).map(t => `gen-${l}-${t}`));
function renderStudio() {
  const box = $('#dockStudio'); if (!box) return;
  const m = /^gen-([a-z]+)-([a-z]+)$/.exec(D.on ? D.dockStyle || '' : '');
  const L = m ? m[1] : renderStudio.l || 'pills', T = m ? m[2] : renderStudio.t || 'ocean', fa = S.lang === 'fa';
  box.innerHTML = `<div class="gl">${GEN_L.map(([k, en, f]) => `<button data-l="${k}" class="${m && k === L ? 'on' : ''}">${fa ? f : en}</button>`).join('')}</div>
    <div class="gt">${Object.entries(GEN_T).map(([k, c]) => `<button data-t="${k}" title="${k}" class="${m && k === T ? 'on' : ''}" style="background:linear-gradient(135deg,${c[0]},${c[1]})"></button>`).join('')}
    <button class="rnd" data-r="1" title="${fa ? 'یکی رو شانسی انتخاب کن' : 'Surprise me'}">🎲</button></div>`;
  const pick = (l, t) => { renderStudio.l = l; renderStudio.t = t; D.on = true; D.dockStyle = `gen-${l}-${t}`; D.reset = false;
    $$('#dockDesigns button').forEach(x => x.classList.remove('on')); renderStudio(); dockChanged(); };
  box.querySelectorAll('[data-l]').forEach(b => b.onclick = () => pick(b.dataset.l, T));
  box.querySelectorAll('[data-t]').forEach(b => b.onclick = () => pick(L, b.dataset.t));
  box.querySelector('[data-r]').onclick = () => { const ts = Object.keys(GEN_T); pick(GEN_L[Math.random() * GEN_L.length | 0][0], ts[Math.random() * ts.length | 0]); };
}
// designs added lately: shown first with a "New" badge, and a dot on Taskbar in the menu until the page is opened
const NEW_DOCK = { macpillsaurora: '1.3.4', macpillsocean: '1.3.4', macpillsrose: '1.3.4', macpillsnight: '1.3.4', heartbeat: '1.3.4', helix: '1.3.4', bounce: '1.3.4', tide: '1.3.4', macpills: '1.2.9', macpillsdark: '1.2.9', macpillsglass: '1.2.9', macpillsvivid: '1.2.9', macpillsmono: '1.2.9', macpillsdusk: '1.2.9', pills: '1.2.5', pillslight: '1.2.5' };
function markNewDock() {
  const a = document.querySelector('.nav a[data-page="windows"]'); if (!a) return;
  const latest = Object.values(NEW_DOCK).sort().pop();
  a.classList.toggle('hasnew', localStorage.getItem('seenDockNew') !== latest);
  a.addEventListener('click', () => { localStorage.setItem('seenDockNew', latest); a.classList.remove('hasnew'); }, { once: true });
}
setTimeout(markNewDock, 0);
function renderDock() {
  if (!D) dockDraftFromSaved();
  const cur = D.on ? (D.dockStyle || 'clear') : 'off', a = D.dockOpacity, sz = D.dockSize, c = D.dockCompact ? 1 : 0;
  const off = `<button data-v="off" class="${cur === 'off' ? 'on' : ''}"><div class="frame offframe"><div class="wintb"><i></i><i></i><i></i><i></i><i></i></div></div><b>${tr('tb.off')}</b></button>`;
  const wall = userWall ? `style="background-image:url('${userWall}')"` : '';      // the cards sit on the user's own wallpaper
  const order = DOCK_DESIGNS.filter(d => NEW_DOCK[d[0]]).sort((x, y) => NEW_DOCK[y[0]].localeCompare(NEW_DOCK[x[0]])).concat(DOCK_DESIGNS.filter(d => !NEW_DOCK[d[0]]));
  const newTag = S.lang === 'fa' ? 'جدید' : 'New';
  $('#dockDesigns').innerHTML = off + order.map(([k, n]) => `<button data-v="${k}" class="${cur === k ? 'on' : ''} ${NEW_DOCK[k] ? 'isnew' : ''}">${NEW_DOCK[k] ? `<i class="newtag">${newTag} · ${NEW_DOCK[k]}</i>` : ''}<div class="frame" ${wall}><iframe data-src="dock.html?demo=${k}&a=${a}&s=${sz}&c=${c}&l=${S.lang}&accent=${encodeURIComponent(S.accent || '#6E73FF')}"></iframe></div><b>${n}</b></button>`).join('');
  $$('#dockDesigns button').forEach(b => {
    const fr = b.querySelector('iframe');
    if (fr && CATALOG.css) fr.addEventListener('load', () => fr.contentWindow.postMessage({ css: CATALOG.css }, '*'));
    b.onmouseenter = () => fr && fr.contentWindow && fr.contentWindow.postMessage({ play: true }, '*');
    b.onmouseleave = () => fr && fr.contentWindow && fr.contentWindow.postMessage({ play: false }, '*');
    b.onclick = () => {
      $$('#dockDesigns button').forEach(x => x.classList.toggle('on', x === b));
      if (b.dataset.v === 'off') D.on = false; else { D.on = true; D.dockStyle = b.dataset.v; }
      renderStudio();
      D.reset = false; dockChanged();
    };
  });
  renderStudio(); pvDock(); watchFrames($('#dockDesigns'));
}
// a change on the Taskbar page: show it in the preview and offer Apply
function dockChanged() { pvDock(); syncPageApply(); }
async function applyDock() {
  const btn = $('#pageApply'); btn.disabled = true;
  try {
    if (D.reset) { await pywebview.api.reset_section('taskbar'); const st = await pywebview.api.get_state(); S = st.settings; state.dock = st.dock; }
    else {
      Object.keys(DOCK_KEYS).forEach(k => S[k] = D[k]); S.dockAutoHide = D.dockHide === 'always';
      await pywebview.api.save_settings(S);                    // a running taskbar picks it up within a moment
      state.dock = await pywebview.api.set_dock(D.on);
    }
  } catch (e) { }
  dockDraftFromSaved(); bindDock(); syncPageApply(true);
}
// previews are real pages: only the ones on screen are loaded; the ones far away are unloaded again (keeps memory low)
// (plain rectangle checks on scroll/resize/page change: works everywhere, no observer needed)
const watched = new Set();
function checkFrames() {
  const H = innerHeight;
  watched.forEach(f => {
    if (!f.isConnected) { watched.delete(f); return; }
    const r = f.getBoundingClientRect(), near = r.width > 0 && r.bottom > -300 && r.top < H + 300;
    const src = f.getAttribute('src');
    if (near && src !== f.dataset.src) f.setAttribute('src', f.dataset.src);
    else if (!near && src && src !== 'about:blank') f.setAttribute('src', 'about:blank');
  });
}
let frameTimer = 0;
const queueFrames = () => { clearTimeout(frameTimer); frameTimer = setTimeout(checkFrames, 120); };
addEventListener('scroll', queueFrames, true); addEventListener('resize', queueFrames);
function watchFrames(box) { box.querySelectorAll('iframe[data-src]').forEach(f => watched.add(f)); queueFrames(); }// live preview: the bottom of the preview shows the Glassify taskbar design that is on, over the user's wallpaper
function pvDock() {
  const f = $('#pvDock'), on = D ? D.on : !!state.dock;
  f.hidden = !on; $('#pvTaskbar').style.visibility = on ? 'hidden' : '';
  if (!on) return;
  const want = { style: D.dockStyle || 'clear', opacity: D.dockOpacity, size: D.dockSize, compact: !!D.dockCompact, accent: S.accent || '#6E73FF', lang: S.lang };
  if (!f.getAttribute('src')) f.src = `dock.html?demo=${want.style}&a=${want.opacity}&s=${want.size}&c=${want.compact ? 1 : 0}&l=${want.lang}&play=1`;
  else f.contentWindow && f.contentWindow.postMessage({ cfg: want, play: true }, '*');
}
// ------------------------------------------------------------------ backgrounds page
// [file, name, categories]
const BG_ANIM = [
  ['aurora', 'Aurora', 'night sky nature'], ['galaxy', 'Spiral galaxy', 'space night'], ['starfield', 'Deep space', 'space night'],
  ['meteors', 'Meteor shower', 'space night nature'], ['rain', 'Rain on glass', 'rain night city'], ['storm', 'Thunderstorm', 'rain night nature'],
  ['snow', 'Snowy night', 'night nature winter'], ['fireflies', 'Fireflies', 'nature night forest'], ['sakura', 'Cherry blossom', 'nature flowers spring'],
  ['leaves', 'Autumn leaves', 'nature autumn'], ['ocean', 'Ocean dusk', 'sea nature sunset'], ['moonsea', 'Moonlit sea', 'sea night'],
  ['underwater', 'Under the sea', 'underwater sea'], ['jellyfish', 'Glass jellyfish', 'underwater sea'], ['bubbles', 'Glass bubbles', 'abstract glass underwater'],
  ['liquid', 'Liquid glass', 'abstract glass'], ['prisms', 'Glass prisms', 'abstract glass'], ['waves', 'Silk waves', 'abstract'],
  ['lava', 'Lava lamp', 'abstract'], ['particles', 'Neural light', 'abstract space'], ['neoncity', 'Neon city', 'city night abstract'],
  ['fireworks', 'Fireworks over the lake', 'night city'], ['lanterns', 'Sky lanterns', 'night'], ['desert', 'Desert night', 'night nature space'],
  ['campfire', 'Campfire', 'night nature forest'], ['sunrise', 'Mountain sunrise', 'nature'], ['clouds', 'Above the clouds', 'nature sky'],
  ['butterflies', 'Golden meadow', 'nature flowers'], ['koi', 'Koi pond', 'nature water'], ['blackhole', 'Black hole', 'space'],
  ['synthwave', 'Retro sunset', 'abstract city night'], ['plasma', 'Glass plasma', 'abstract glass'], ['coderain', 'Digital rain', 'abstract night'],
];
const BG_ANIM_CATS = ['all', 'night', 'rain', 'space', 'nature', 'sea', 'underwater', 'city', 'abstract', 'glass'];
const BG_CATS = ['rain', 'night', 'nature', 'mountains', 'sea', 'beaches', 'waterfalls', 'forest', 'snow', 'sunset', 'clouds', 'underwater', 'flowers', 'plants', 'animals', 'cities', 'space',
  'autumn', 'deserts', 'lakes', 'aurora', 'milkyway', 'islands', 'canyons', 'volcanoes', 'fields', 'castles', 'architecture', 'bridges', 'lighthouses', 'birds', 'insects'];
const VID_CATS = ['rain', 'storm', 'sea', 'underwater', 'nature', 'forest', 'mountains', 'waterfall', 'snow', 'clouds', 'sunset', 'aurora', 'night', 'city', 'space', 'earth', 'fire', 'animals', 'birds', 'flowers', 'cars', 'trains', 'abstract',
  'beach', 'lakes', 'desert', 'volcano', 'autumn', 'fireworks', 'jellyfish', 'drone', 'timelapse'];
let vidCat = 'rain';
const PER_PAGE = 20;
let bgTab = 'anim', bgAnimCat = 'all', bgCat = 'nature', bgQuery = '', bgLoaded = false;
let photoList = [], photoCont = '', photoDone = false, photoPage = 1, photoKey = '';
// pick a background, then press "Set as background": the spinner and the bar say what is happening
let bgPick = null;
function bgSelect(el, kind, value, name) {
  bgPick = { el, kind, value };
  $$('.bggrid button').forEach(x => x.classList.toggle('sel', x === el));
  $('#bgSet').hidden = false; $('#bgSetName').textContent = name; $('#bgSetBtn').disabled = false; $('#bgSetBtn').textContent = tr('bg.set'); $('#bgSpin').hidden = true;
}
async function bgApply() {
  if (!bgPick) return;
  const { el, kind, value } = bgPick;
  $('#bgSetBtn').disabled = true; $('#bgSpin').hidden = false; $('#bgSet').classList.add('working'); bgBar(0);
  $('#bgSetName').textContent = tr(kind === 'photo' ? 'bg.downloading' : kind === 'video' ? 'bg.dlvideo' : 'bg.setting'); el.classList.add('busy');
  // a video downloads in the background: the bar at the top shows how far it is, the app stays usable
  if (kind === 'video') {
    let started = false; try { started = await pywebview.api.bg_set_video(value); } catch (e) { }
    if (!started) bgDone(false);
    return;
  }
  let ok = false, offline = false;
  try {
    if (kind === 'live') { const r = await pywebview.api.bg_set_live(value); ok = r.ok; offline = !!r.offline; }
    else ok = kind === 'photo' ? await pywebview.api.bg_set_photo(value) : await pywebview.api.bg_set_animated(value);
  } catch (e) { ok = false; }
  bgDone(ok, offline);
}
function bgBar(p) { const b = $('#bgSetBar'); if (b) { b.classList.toggle('indet', p < 0); b.firstElementChild.style.width = (p < 0 ? 35 : p) + '%'; } }
window.bgProgress = (pct, mb) => {
  bgBar(pct);
  $('#bgSetName').textContent = tr('bg.dlvideo2').replace('{p}', pct >= 0 ? pct + '%' : '').replace('{mb}', mb);
};
window.bgDone = async (ok, offline) => {
  const el = bgPick && bgPick.el;
  el && el.classList.remove('busy'); $('#bgSpin').hidden = true; $('#bgSet').classList.remove('working');
  if (ok) {
    try { S.background = (await pywebview.api.get_state()).settings.background || {}; } catch (e) { } /* what Python saved: a local file, not the web address */
    $$('.bggrid button').forEach(x => x.classList.toggle('on', x === el)); $('#bgSetName').textContent = tr('bg.done'); $('#bgSetBtn').textContent = '✓';
    setTimeout(refreshPreviewBg, 700);
  } else { $('#bgSetName').textContent = tr(offline ? 'bg.offline2' : 'bg.failed'); $('#bgSetBtn').disabled = false; }
};
// the preview on the right shows exactly what the desktop shows: a video, a scene, a live camera or a picture
async function refreshPreviewBg() {
  let r = null; try { r = await pywebview.api.bg_preview(); } catch (e) { return; }
  const desk = $('#desk'); if (!desk || !r) return;
  let f = desk.querySelector('iframe.pvbg');
  if (r.kind === 'page') {
    if (!f) { f = document.createElement('iframe'); f.className = 'pvbg'; f.setAttribute('tabindex', '-1'); f.setAttribute('allow', 'autoplay'); desk.prepend(f); }
    f.src = r.url;
  } else {
    f && f.remove();
    if (r.wall) { userWall = r.wall; updateWall(); }
  }
}
// the glass loading overlay for something that takes a moment (no progress number: a moving bar)
function loadShow(msg) { const L = $('#loading'); if (!L) return; $('#loadMsg').textContent = msg || ''; $('.lbar').classList.add('indet'); L.hidden = false; }
function loadHide() { const L = $('#loading'); if (!L) return; L.hidden = true; $('.lbar').classList.remove('indet'); }
function bindBg() {
  $$('.bgtabs button').forEach(b => b.onclick = () => {
    bgTab = b.dataset.t; $$('.bgtabs button').forEach(x => x.classList.toggle('on', x === b));
    $('#bgAnimCard').hidden = bgTab !== 'anim'; $('#bgLiveCard').hidden = bgTab !== 'live'; $('#bgFanCard').hidden = bgTab !== 'fan'; $('#bgPhotoCard').hidden = bgTab === 'anim' || bgTab === 'live' || bgTab === 'fan';
    $('#bgSearch').value = bgQuery = ''; renderBgCats();
    if (bgTab === 'anim') renderAnim(); else if (bgTab === 'live') renderLive(); else if (bgTab === 'fan') renderFan(); else openPhotos();
  });
  let tm = 0;
  $('#bgSearch').oninput = () => { clearTimeout(tm); tm = setTimeout(() => { bgQuery = $('#bgSearch').value.trim(); bgTab === 'anim' ? renderAnim() : bgTab === 'live' ? renderLive() : bgTab === 'fan' ? renderFan() : openPhotos(); }, bgTab === 'anim' || bgTab === 'live' || bgTab === 'fan' ? 50 : 500); };
  $('#bgSetBtn').onclick = bgApply;
  $('#bgOwn').onclick = async () => { if (await pywebview.api.bg_pick_file()) { $$('.bggrid button').forEach(x => x.classList.remove('on')); setTimeout(refreshPreviewBg, 900); } };
  $('#bgBack').onclick = async () => { await pywebview.api.bg_restore(); S.background = {}; $$('.bggrid button').forEach(x => x.classList.remove('on')); refreshPreviewBg(); };
  renderBgCats(); renderAnim();
}
function renderBgCats() {
  if (bgTab === 'live') return renderLiveCats();
  if (bgTab === 'fan') return renderFanCats();
  const list = bgTab === 'anim' ? BG_ANIM_CATS : bgTab === 'video' ? VID_CATS : BG_CATS, cur = bgTab === 'anim' ? bgAnimCat : bgTab === 'video' ? vidCat : bgCat;
  $('#bgCats').innerHTML = list.map(c => `<button data-v="${c}" class="${c === cur && !bgQuery ? 'on' : ''}">${tr('bg.c.' + c)}</button>`).join('');
  $$('#bgCats button').forEach(b => b.onclick = () => {
    $('#bgSearch').value = bgQuery = ''; $$('#bgCats button').forEach(x => x.classList.toggle('on', x === b));
    if (bgTab === 'anim') { bgAnimCat = b.dataset.v; renderAnim(); } else { if (bgTab === 'video') vidCat = b.dataset.v; else bgCat = b.dataset.v; openPhotos(); }
  });
}
function renderAnim() {
  const q = bgQuery.toLowerCase(), cur = S.background || {};
  const list = BG_ANIM.filter(([k, n, tags]) => q ? (n + ' ' + tags + ' ' + tr('bg.c.' + tags.split(' ')[0])).toLowerCase().includes(q) || tags.split(' ').some(tg => tr('bg.c.' + tg).toLowerCase().includes(q))
                                                 : bgAnimCat === 'all' || tags.split(' ').includes(bgAnimCat));
  $('#bgAnim').innerHTML = list.length ? list.map(([k, n]) => `<button data-v="${k}" class="${cur.kind === 'animated' && cur.value === k ? 'on' : ''}"><div class="frame"><iframe data-src="wall/${k}.html?preview=1" tabindex="-1"></iframe></div><b>${n}</b></button>`).join('')
                                   : `<p class="muted">${tr('bg.none')}</p>`;
  $$('#bgAnim button').forEach(b => {
    const fr = b.querySelector('iframe');
    b.onmouseenter = () => fr.contentWindow && fr.contentWindow.postMessage({ play: true }, '*');
    b.onmouseleave = () => fr.contentWindow && fr.contentWindow.postMessage({ play: false }, '*');
    b.onclick = () => bgSelect(b, 'animated', b.dataset.v, b.querySelector('b').textContent);
    b.ondblclick = bgApply;
  });
  watchFrames($('#bgAnim'));
}
// ------------------------------------------------------------------ live cameras, by country
let CAMS = null, liveCat = 'all';
async function loadCams() {
  if (CAMS) return CAMS;
  try { CAMS = (await (await fetch('livecams.json', { cache: 'no-store' })).json()).cams; } catch (e) { CAMS = []; }
  (CATALOG.cams || []).forEach(c => { if (!CAMS.some(x => x.id === c.id)) CAMS.push(c); });
  return CAMS;
}
const countryName = cc => { try { return new Intl.DisplayNames([S.lang === 'pt' ? 'pt-BR' : S.lang], { type: 'region' }).of(cc.toUpperCase()); } catch (e) { return cc.toUpperCase(); } };
async function renderLiveCats() {
  const cams = await loadCams(), counts = {};
  cams.forEach(c => counts[c.country] = (counts[c.country] || 0) + 1);
  const cc = Object.keys(counts).filter(c => c !== 'other').sort((a, b) => counts[b] - counts[a]);
  const tags = ['animals', 'sea', 'city', 'volcano'];
  $('#bgCats').innerHTML = `<button data-v="all" class="${liveCat === 'all' && !bgQuery ? 'on' : ''}">${tr('bg.c.all')}</button>` +
    cc.map(c => `<button data-v="${c}" class="${liveCat === c ? 'on' : ''}"><i class="flag">${CFLAGS[c] || CFLAGS.other}</i> ${countryName(c)} <small>${counts[c]}</small></button>`).join('') +
    tags.map(tg => `<button data-v="t:${tg}" class="${liveCat === 't:' + tg ? 'on' : ''}">${tr('bg.c.' + tg)}</button>`).join('');
  $$('#bgCats button').forEach(b => b.onclick = () => { $('#bgSearch').value = bgQuery = ''; liveCat = b.dataset.v; $$('#bgCats button').forEach(x => x.classList.toggle('on', x === b)); renderLive(); });
}
async function renderLive() {
  const cams = await loadCams(), q = bgQuery.toLowerCase(), cur = S.background || {};
  const list = cams.filter(c => q ? (c.name + ' ' + countryName(c.country) + ' ' + c.tags.join(' ')).toLowerCase().includes(q)
                                  : liveCat === 'all' || c.country === liveCat || (liveCat.startsWith('t:') && c.tags.includes(liveCat.slice(2))));
  $('#bgLive').innerHTML = list.length ? list.map(c => `<button data-id="${c.id}" class="${cur.kind === 'live' && cur.value === c.id ? 'on' : ''}"><div class="frame"><img src="https://i.ytimg.com/vi/${c.id}/hqdefault.jpg" loading="lazy" onerror="this.style.opacity=0"><span class="livebadge">LIVE</span><i class="flag cflag">${CFLAGS[c.country] || CFLAGS.other}</i></div><b>${c.name}</b></button>`).join('')
                                    : `<p class="muted">${tr('bg.none')}</p>`;
  $$('#bgLive button').forEach(b => { b.onclick = () => bgSelect(b, 'live', b.dataset.id, b.querySelector('b').textContent); b.ondblclick = bgApply;
    hoverPreview(b, () => { const f = document.createElement('iframe'); f.allow = 'autoplay; encrypted-media'; f.src = `https://www.youtube-nocookie.com/embed/${b.dataset.id}?autoplay=1&mute=1&controls=0&playsinline=1&rel=0&modestbranding=1`; return f; }); });
}// hover preview: a moving glimpse of a video or live camera while the mouse is on its card
function hoverPreview(btn, make) {
  let t = 0;
  btn.addEventListener('mouseenter', () => { t = setTimeout(() => {
    if (btn.querySelector('.hov')) return;
    const el = make(); el.className = 'hov'; btn.querySelector('.frame').appendChild(el);
  }, 350); });
  btn.addEventListener('mouseleave', () => { clearTimeout(t); const h = btn.querySelector('.hov'); if (h) h.remove(); });
}// photos: fetched 40 at a time from Wikimedia, shown 20 per page; numbers, and jumps of 5 and 10 pages
function openPhotos() {
  photoKey = bgTab + '|' + (bgQuery ? 'q:' + bgQuery : bgTab === 'video' ? vidCat : bgCat); photoList = []; photoCont = ''; photoDone = false; photoPage = 1;
  showPhotoPage(1);
}
async function ensurePhotos(n) {
  const key = photoKey;
  while (photoList.length < n && !photoDone) {
    const [tab, k] = key.split('|');
    const r = tab === 'video' ? await pywebview.api.bg_videos(k, photoCont) : await pywebview.api.bg_photos(k, photoCont);
    if (key !== photoKey) return false;                      // the user moved on meanwhile
    photoList.push(...r.items); photoCont = r.cont; if (!r.cont) photoDone = true;
    if (r.error && !r.items.length) { photoDone = true; if (!photoList.length) return 'error'; }
  }
  return true;
}
async function showPhotoPage(p) {
  const grid = $('#bgPhotos');
  // keep the old page in place (no jump) under a glass spinner until the new pictures have arrived
  grid.style.minHeight = grid.offsetHeight ? grid.offsetHeight + 'px' : '';
  if (grid.children.length && !grid.querySelector('.loading')) grid.classList.add('gridload'); else grid.innerHTML = '<p class="muted loading">…</p>';
  $('#bgPager').querySelectorAll('button').forEach(b => b.disabled = true);
  const ok = await ensurePhotos(p * PER_PAGE + 1);            // one extra so we know whether a next page exists
  if (ok === false) return;
  if ((ok === 'error' || (!photoList.length && !photoKey.includes('|q:'))) && (showPhotoPage.tries = (showPhotoPage.tries || 0) + 1) <= 2) {
    photoList = []; photoCont = ''; photoDone = false; return showPhotoPage(p);      // try again by itself before giving up
  }
  showPhotoPage.tries = 0;
  if (ok === 'error' || (!photoList.length && !photoKey.includes('|q:'))) { grid.classList.remove('gridload'); grid.style.minHeight = '';
    grid.innerHTML = `<p class="muted">${tr('bg.offline')} <button class="btn ghost sm" id="bgRetry">${tr('bg.retry')}</button></p>`;
    $('#bgRetry').onclick = () => { photoList = []; photoCont = ''; photoDone = false; showPhotoPage(p); }; return; }
  const pages = Math.max(1, Math.ceil(photoList.length / PER_PAGE)); photoPage = Math.min(p, pages);
  const items = photoList.slice((photoPage - 1) * PER_PAGE, photoPage * PER_PAGE);
  const isVid = photoKey.startsWith('video|');
  grid.innerHTML = items.length ? items.map(ph => `<button class="${isVid ? 'vid' : ''}" data-url="${ph.url}" data-preview="${ph.preview || ''}" title="${(ph.title + '\n' + ph.credit).replace(/"/g, '&quot;')}"><div class="frame"><img src="${ph.thumb}" loading="lazy" decoding="async"></div></button>`).join('') : `<p class="muted">${tr('bg.none')}</p>`;
  grid.querySelectorAll('button').forEach(b => { b.onclick = () => bgSelect(b, isVid ? 'video' : 'photo', b.dataset.url, (b.title || '').split('\n')[0]); b.ondblclick = bgApply;
    if (isVid && b.dataset.preview) hoverPreview(b, () => { const v = document.createElement('video'); v.muted = true; v.autoplay = true; v.loop = true; v.playsInline = true; v.src = b.dataset.preview; return v; }); });
  renderPager(pages);
  const imgs = [...grid.querySelectorAll('img')].slice(0, 8);
  await Promise.race([Promise.all(imgs.map(i => i.complete ? 0 : new Promise(r => { i.onload = i.onerror = r; }))), new Promise(r => setTimeout(r, 4000))]);
  grid.classList.remove('gridload'); grid.style.minHeight = '';
}
function renderPager(pages) {
  const p = photoPage, more = !photoDone, last = pages + (more ? 1 : 0);
  const btn = (to, label, cls = '') => `<button data-p="${to}" class="${cls}" ${to < 1 || (to > pages && !more) ? 'disabled' : ''}>${label}</button>`;
  let nums = '';
  const from = Math.max(1, p - 3), to = Math.min(last, p + 3);
  if (from > 1) nums += btn(1, 1) + (from > 2 ? '<span>…</span>' : '');
  for (let i = from; i <= to; i++) nums += btn(i, i, i === p ? 'on' : '');
  if (more) nums += '<span>…</span>';
  $('#bgPager').innerHTML = btn(p - 10, '«10') + btn(p - 5, '‹5') + btn(p - 1, '‹') + nums + btn(p + 1, '›') + btn(p + 5, '5›') + btn(p + 10, '10»');
  $$('#bgPager button').forEach(b => b.onclick = () => { showPhotoPage(Math.max(1, +b.dataset.p)); $('#page-bg').scrollIntoView({ block: 'start' }); });
}// ------------------------------------------------------------------ donate
// addresses checked against Saeed's wallet screenshots and their checksums (EIP-55, base58check, bech32, TON CRC16)
const DONATE = [
  ['USDT', 'TRC20 · Tron', 'TWrVfWKndQ7JhH5R61HiE9v3hjrrVfMRhc', 'trx', 'Tron (TRC20)'],
  ['USDT', 'BEP20 · BNB Smart Chain', '0x924A270e2FE2931cC2328bd19c612f762a926c22', 'bnb', 'BNB Smart Chain (BEP20)'],
  ['USDT', 'ERC20 · Ethereum', '0x924A270e2FE2931cC2328bd19c612f762a926c22', 'eth', 'Ethereum (ERC20)'],
  ['USDT', 'TON', 'UQDC-BbXc3xmb4ZHSBobCKulJ0r2xyMooDUGU2qkYg6_I5qV', 'ton', 'TON'],
  ['USDT', 'Solana', '8Zqm2pp5krBjMpAgZB3H6u6xeHXZkgTRjYdLqPBGHi6D', 'sol', 'Solana'],
  ['TRX', 'Tron', 'TWrVfWKndQ7JhH5R61HiE9v3hjrrVfMRhc', 'trx', 'Tron (TRC20)'],
  ['BNB', 'BNB Smart Chain', '0x924A270e2FE2931cC2328bd19c612f762a926c22', 'bnb', 'BNB Smart Chain (BEP20)'],
  ['ETH', 'Ethereum', '0x924A270e2FE2931cC2328bd19c612f762a926c22', 'eth', 'Ethereum (ERC20)'],
  ['TON', 'TON', 'UQDC-BbXc3xmb4ZHSBobCKulJ0r2xyMooDUGU2qkYg6_I5qV', 'ton', 'TON'],
  ['SOL', 'Solana', '8Zqm2pp5krBjMpAgZB3H6u6xeHXZkgTRjYdLqPBGHi6D', 'sol', 'Solana'],
  ['BTC', 'Bitcoin', 'bc1q30efkjxvtn9ck2ugwurfpgmfywzu7dacqpsugc', 'btc', 'Bitcoin'],
];
function bindDonate() {
  const show = one => { $('#dnList').hidden = one; $('#dnOne').hidden = !one; $('#dnBack').hidden = !one; };
  $('#dnCoins').innerHTML = DONATE.map((d, i) => `<button data-i="${i}"><b>${d[0]}</b><small>${d[1]}</small></button>`).join('');
  $$('#dnCoins button').forEach(b => b.onclick = () => {
    const d = DONATE[+b.dataset.i];
    $('#dnWarn').textContent = tr('dn.warn').replace('{coin}', d[0]).replace('{net}', d[4]);
    $('#dnQr').src = `img/donate/${d[3]}.png`; $('#dnAddr').textContent = d[2];
    $('#dnCopy').textContent = tr('dn.copy');
    $('#dnCopy').onclick = async () => {
      try { await navigator.clipboard.writeText(d[2]); } catch (e) { pywebview.api.copy_text && pywebview.api.copy_text(d[2]); }
      $('#dnCopy').textContent = tr('dn.copied'); setTimeout(() => $('#dnCopy').textContent = tr('dn.copy'), 1800);
    };
    show(true);
  });
  $('#donateBtn').onclick = () => { show(false); $('#donate').hidden = false; };
  $('#dnBack').onclick = () => show(false);
  $('#dnClose').onclick = () => $('#donate').hidden = true;
  $('#donate').onclick = e => { if (e.target.id === 'donate') $('#donate').hidden = true; };
}// ------------------------------------------------------------------ backup my settings / restore from file
const BK_PARTS = ['look', 'apps', 'taskbar', 'background', 'app'];
function bindBackup() {
  $$('.rstabs button').forEach(b => b.onclick = () => {
    $$('.rstabs button').forEach(x => x.classList.toggle('on', x === b));
    $('#rsBackup').hidden = b.dataset.r !== 'backup'; $('#rsUndo').hidden = b.dataset.r !== 'undo';
  });
  $('#bkParts').innerHTML = BK_PARTS.map(p => `<label class="check"><input type="checkbox" value="${p}" checked><span>${tr('bk.p.' + p)}</span></label>`).join('');
  $('#bkSave').onclick = async () => {
    const parts = $$('#bkParts input:checked').map(i => i.value);
    if (!parts.length) return;
    const r = await pywebview.api.backup_export(parts);
    $('#bkSaveMsg').textContent = r.ok ? tr('bk.saved').replace('{path}', r.path) : (r.cancel ? '' : tr('bk.fail'));
  };
  $('#bkLoad').onclick = async () => {
    const known = { designs: DOCK_DESIGNS.map(d => d[0]).concat(GEN_ALL()), styles: ICON_STYLES.concat(['off']) };
    const r = await pywebview.api.backup_import(known);
    const box = $('#bkReport');
    if (r.cancel) return;
    if (!r.ok) { box.innerHTML = `<p class="bad">${tr('bk.notbackup')}</p>`; return; }
    const why = s => tr('bk.why.' + s.why).replace('{v}', s.value || s.key);
    box.innerHTML = `<p class="good">${tr('bk.loaded').replace('{n}', r.applied.length)}</p>` +
      (r.skipped.length ? `<p class="warnline">${tr('bk.skipped')}</p><ul>${r.skipped.map(s => `<li>${why(s)}</li>`).join('')}</ul>` : '') +
      `<p class="muted">${tr('bk.applyHint')}</p>`;
    const st = await pywebview.api.get_state(); S = st.settings || S; state = st;
    applyLang(); renderThemes(); renderDock(); bindDock(); refreshPreviewIcons();
  };
}// accent colour: our own picker (the system colour dialog does not open inside this window)
const ACCENTS = ['#6E73FF', '#4F8BFF', '#3FB6FF', '#2ED3C6', '#34D17A', '#9BD34A', '#FFC94D', '#FF9F43', '#FF6B6B', '#FF5FA2', '#C86BFF', '#8A9BB8', '#D4AF37', '#FFFFFF', '#9AA0A6', '#1E1E28'];
function bindAccent() {
  const pop = $('#accentPop');
  pop.innerHTML = `<div class="cgrid">${ACCENTS.map(c => `<button style="background:${c}" data-c="${c}" title="${c}"></button>`).join('')}</div>
    <div class="crow"><input type="range" id="accentHue" min="0" max="359"><input id="accentTxt" maxlength="7" spellcheck="false"></div>`;
  const pick = hex => { if (!/^#[0-9a-f]{6}$/i.test(hex)) return; S.accent = hex.toUpperCase(); setAccent(S.accent); save(); };
  $('#accentBox').onclick = e => { if (e.target.closest('.cpop')) return; e.stopPropagation(); $('#accentTxt').value = (S.accent || '').toUpperCase(); pop.classList.toggle('open'); };
  pop.querySelectorAll('button').forEach(b => b.onclick = e => { e.stopPropagation(); pick(b.dataset.c); pop.classList.remove('open'); });
  $('#accentHue').oninput = e => { const h = +e.target.value, f = n => { const k = (n + h / 30) % 12, v = .62 - .45 * Math.max(-1, Math.min(k - 3, 9 - k, 1)); return Math.round(v * 255).toString(16).padStart(2, '0'); }; pick('#' + f(0) + f(8) + f(4)); $('#accentTxt').value = S.accent; };
  $('#accentTxt').onchange = e => pick(e.target.value.trim().startsWith('#') ? e.target.value.trim() : '#' + e.target.value.trim());
  document.addEventListener('click', e => { if (!e.target.closest('#accentBox')) pop.classList.remove('open'); });
}// every other colour box (custom theme, symbol and folder colours) uses the same small picker
let cpopFor = null;
document.addEventListener('click', e => {
  const inp = e.target.closest('input[type=color]');
  if (!inp) { if (!e.target.closest('#cpopAny')) $('#cpopAny')?.remove(); return; }
  e.preventDefault(); e.stopPropagation(); $('#cpopAny')?.remove(); cpopFor = inp;
  const pop = document.createElement('div'); pop.id = 'cpopAny'; pop.className = 'cpop open';
  pop.innerHTML = `<div class="cgrid">${ACCENTS.map(c => `<button style="background:${c}" data-c="${c}"></button>`).join('')}</div><div class="crow"><input type="range" min="0" max="359" class="hue"><input class="hex" maxlength="7" spellcheck="false" value="${inp.value.toUpperCase()}"></div>`;
  document.body.appendChild(pop);
  const r = inp.getBoundingClientRect();
  pop.style.position = 'fixed'; pop.style.left = Math.min(innerWidth - 240, r.left) + 'px'; pop.style.top = Math.min(innerHeight - 130, r.bottom + 6) + 'px';
  const set = hex => { if (!/^#[0-9a-f]{6}$/i.test(hex)) return; inp.value = hex.toLowerCase(); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); pop.querySelector('.hex').value = hex.toUpperCase(); };
  pop.querySelectorAll('.cgrid button').forEach(b => b.onclick = ev => { ev.stopPropagation(); set(b.dataset.c); pop.remove(); });
  pop.querySelector('.hue').oninput = ev => { const h = +ev.target.value, f = n => { const k = (n + h / 30) % 12, v = .62 - .45 * Math.max(-1, Math.min(k - 3, 9 - k, 1)); return Math.round(v * 255).toString(16).padStart(2, '0'); }; set('#' + f(0) + f(8) + f(4)); };
  pop.querySelector('.hex').onchange = ev => { const v = ev.target.value.trim(); set(v.startsWith('#') ? v : '#' + v); };
}, true);// "a new version is ready": a proper window, not only a line in Settings
function showUpdModal(v, notes) {
  const m = $('#updModal'); if (!m) return;
  $('#umVer').textContent = 'v' + state.version + '  →  v' + v;
  const n = notes && (notes[S.lang] || notes.en);
  $('#umNotes').innerHTML = n ? '<p>' + String(n).replace(/[<>&]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;' }[c])).replace(/\n/g, '<br>') + '</p>' : '';
  m.hidden = false;
  $('#umLater').onclick = () => m.hidden = true;
  $('#umNow').onclick = () => { $('#umNow').disabled = true; $('#umNow').textContent = tr('upd.installing').replace('{v}', v); pywebview.api.install_update(); };
}// news we publish for everyone (from the online catalog): a banner on top, closed for good with ✕
async function showNews() {
  let list = []; try { list = await pywebview.api.get_messages(); } catch (e) { }
  const box = $('#news'); if (!box) return;
  if (!list.length) { box.hidden = true; return; }
  const m = list[0], pick = d => (d && (d[S.lang] || d.en)) || '';
  const esc = s => String(s).replace(/[<>&]/g, c => ({ '<': '&lt;', '>': '&gt;', '&': '&amp;' }[c]));
  box.innerHTML = `<span class="nicon">&#x1F514;</span><div><b>${esc(pick(m.title))}</b><p>${esc(pick(m.text))}</p></div>${m.link ? `<button class="btn ghost" id="newsGo">${tr('news.open')}</button>` : ''}<button class="x" id="newsX">&#x2715;</button>`;
  box.hidden = false;
  if (m.link) $('#newsGo').onclick = () => pywebview.api.open_link(m.link);
  $('#newsX').onclick = async () => { await pywebview.api.close_message(m.id); showNews(); };
}function bindWinGlass() {
  // the stored value is how solid the window stays (40..99 %); 0 = off (a normal, 100 % window).
  // File Explorer's slider is shown as "strength": 100 % = normal. Applied live, nothing to install.
  const solid = k => { const v = +(S[k] || 0); return v > 0 && v < 100 ? Math.max(40, v) : 100; };
  const show = () => {
    $('#winGlassVal').textContent = solid('winGlass') + '%';
    $('#menuGlassVal').textContent = (S.menuGlass || 0) ? solid('menuGlass') + '%' : tr('look.off');
    pvWinGlass();
  };
  let timer = 0;
  const send = () => { clearTimeout(timer); timer = setTimeout(() => pywebview.api.set_winglass(S.winGlass || 0, S.menuGlass || 0), 80); };
  const w = $('#winGlass');
  w.value = solid('winGlass');
  w.oninput = () => { const v = +w.value; S.winGlass = v >= 100 ? 0 : v; show(); send(); };
  const m = $('#menuGlass');
  m.min = 0; m.max = 99; m.value = S.menuGlass || 0;
  m.oninput = () => { const v = +m.value; S.menuGlass = v === 0 ? 0 : Math.max(40, v); show(); send(); };
  show();
}
// the preview's folder window follows the strength slider
function pvWinGlass() {
  const v = +(S.winGlass || 0), el = $('#pvWindow');
  if (!el) return;
  el.style.opacity = v > 0 && v < 100 ? Math.max(40, v) / 100 : '';
}
function bindDock() {
  if (!D) dockDraftFromSaved();
  $$('#dockEdge button').forEach(b => { b.classList.toggle('on', b.dataset.v === D.dockEdge); b.onclick = () => { D.dockEdge = b.dataset.v; $$('#dockEdge button').forEach(x => x.classList.toggle('on', x === b)); dockChanged(); }; });
  $$('#dockHide button').forEach(b => { b.classList.toggle('on', b.dataset.v === D.dockHide); b.onclick = () => { D.dockHide = b.dataset.v; $$('#dockHide button').forEach(x => x.classList.toggle('on', x === b)); dockChanged(); }; });
  const flag = (id, k, after) => { $(id).checked = !!D[k]; $(id).onchange = e => { D[k] = e.target.checked; dockChanged(); after && after(); }; };
  flag('#dockRound', 'dockRound'); flag('#dockCompact', 'dockCompact', () => renderDock()); flag('#dockBlur', 'dockBlur'); flag('#dockMedia', 'dockMedia');
  const op = $('#dockOpacity'), sz = $('#dockSize');
  op.value = D.dockOpacity; $('#dockOpacityVal').textContent = op.value + '%';
  sz.value = D.dockSize; $('#dockSizeVal').textContent = sz.value + 'px';
  op.oninput = () => { $('#dockOpacityVal').textContent = op.value + '%'; D.dockOpacity = +op.value; dockChanged(); };
  op.onchange = () => renderDock();
  sz.oninput = () => { $('#dockSizeVal').textContent = sz.value + 'px'; D.dockSize = +sz.value; dockChanged(); };
  sz.onchange = () => renderDock();
  renderDock();
}

function renderStyles() { /* the Windhawk taskbar styles are gone: Glassify draws its own taskbar (see renderDock) */ }

let userWall = '', wallCache = {};
async function updateWall() {
  let url = userWall || 'img/wallpaper.jpg';
  if (S.features.wallpaper) { url = wallCache[S.theme] || (wallCache[S.theme] = await pywebview.api.wallpaper_preview(S.theme)); }
  $('#desk').style.backgroundImage = `url(${url})`;
}

function renderPreview() {
  if (pv) return renderPreviewPv();
  if (userWall !== null) updateWall();
  const f = S.features, th = S.theme;
  const sysOn = f.system || f.folders;
  const folderImg = n => sysOn ? img(th, n) : 'img/win/folder.png';
  const desk = [['this-pc', 'This PC'], ['recycle-full', 'Recycle'], ['folder', 'Projects'], ['music', 'Music'], ['film', 'Movies'], ['games', 'Games']];
  $('#deskIcons').innerHTML = desk.map(([n, l]) => {
    const isTile = TILE_SET.includes(n);
    const src = isTile ? (f.system ? img(th, n) : `img/win/${n}.png`) : (n === 'folder' ? folderImg('folder') : (f.folders ? img(th, n) : 'img/win/folder.png'));
    return `<div><img src="${src}"><span>${l}</span></div>`;
  }).join('') + appImgs.slice(0, 4).map(a => `<div><img src="${f.shortcuts ? a.after : a.before}"><span>App</span></div>`).join('');
  const files = ['documents', 'downloads', 'pictures', 'music', 'videos', 'code'];
  $('#pvFiles').innerHTML = files.map(n => `<img src="${f.folders ? img(th, n) : (f.system ? img(th, 'folder') : 'img/win/folder.png')}">`).join('');
  $('#pvWindow').classList.toggle('glass', !!f.windows);
  $('#pvTaskbar').classList.toggle('glass', !!f.taskbar);
  const shape = (TB_STYLES.find(s => s[0] === S.taskbarStyle) || TB_STYLES[0])[3];
  $('#pvTaskbar').className = $('#pvTaskbar').className.replace(/\bshape-\S+/g, '').trim() + (f.taskbar ? ' ' + shape.split(' ').map(x => 'shape-' + x).join(' ') : '');
  $('#pvTaskbar').classList.toggle('tinted', !f.taskbar && !!f.theme);
  const tb = appImgs.length ? appImgs.slice(0, 7).map(a => f.shortcuts ? a.after : a.before) : [];
  $('#tbIcons').innerHTML = [`img/win/start.png`, ...tb].map(s => `<img src="${s}">`).join('');
}

function renderPreviewPv() {
  if (userWall !== null) updateWall();
  const f = S.features, sys = n => (f.system || f.folders) ? pv.sys[n] : 'img/win/' + (n === 'this-pc' || n === 'recycle-full' ? n : 'folder') + '.png';
  const desk = [['this-pc', 'This PC'], ['recycle-full', 'Recycle'], ['folder', 'Projects'], ['music', 'Music'], ['film', 'Movies'], ['games', 'Games']];
  $('#deskIcons').innerHTML = desk.map(([n, l]) => `<div><img class="sysimg" src="${sys(n)}"><span>${l}</span></div>`).join('') +
    pv.apps.slice(0, 4).map(a => `<div><img class="appimg" src="${f.shortcuts ? a.after : a.before}"><span>${a.name.slice(0, 10)}</span></div>`).join('');
  $('#pvFiles').innerHTML = ['documents', 'downloads', 'pictures', 'music', 'film', 'code'].map(n => `<img class="sysimg" src="${sys(n)}">`).join('');
  $('#pvWindow').classList.toggle('glass', !!f.windows);
  $('#tbIcons').innerHTML = ['<img src="img/logo.png">', ...pv.apps.slice(0, 7).map(a => `<img class="appimg" src="${f.shortcuts ? a.after : a.before}">`)].join('');
}

function renderStats() {
  if (!state) return;
  const a = state.applied;
  $('#stats').innerHTML = `<div><b>${a.registry}</b><small>${tr('stat.reg')}</small></div><div><b>${a.folders}</b><small>${tr('stat.folders')}</small></div><div><b>${a.shortcuts}</b><small>${tr('stat.apps')}</small></div>`;
}
function renderRestoreChecks() {
  const keys = ['theme', 'wallpaper', 'system', 'folders', 'filetypes', 'thumbs', 'shortcuts', 'auto', 'windows', 'taskbar'];
  $('#restoreChecks').innerHTML = keys.map(k => `<label><input type="checkbox" value="${k}">${tr('f.short.' + k)}</label>`).join('');
}

function bindFeatures() {
  $$('[data-feature]').forEach(cb => {
    cb.checked = !!S.features[cb.dataset.feature];
    cb.onchange = () => { S.features[cb.dataset.feature] = cb.checked; renderPreview(); save(); };
  });
}

function busy(on) { $('#applyBtn').disabled = on; $('#restoreAll').disabled = on; $('#restorePart').disabled = on; $('#loading').hidden = !on; if (on) $('#loadMsg').textContent = tr('applying'); }
window.onProgress = (pct, msg) => { $('#bar').style.width = pct + '%'; $('#statusText').textContent = msg; if ($('#loadBar')) { $('#loadBar').style.width = pct + '%'; $('#loadMsg').textContent = msg; } };
window.onFinished = async (action, ok) => {
  busy(false);
  $('#bar').style.width = ok ? '100%' : '0';
  $('#statusText').textContent = ok ? tr(action === 'apply' ? 'st.done' : 'st.restored') : tr('st.fail');
  $('#applyBtn span').textContent = tr('apply');
  state = await pywebview.api.get_state(); renderStats();
  if (action !== 'restore' || ok) { apps = null; if (curPage === 'apps') loadApps(); }
};
window.onAppPreviews = items => {
  appImgs = items;
  $('#appPreviews').innerHTML = items.length ? items.map(a => `<div class="ba"><img src="${a.before}"><span>&#xE76C;</span><img src="${a.after}"></div>`).join('') : '';
  renderPreview();
};

async function init() {
  // English source text lives in the HTML
  $$('[data-i18n]').forEach(el => { baseEn[el.dataset.i18n] = el.textContent; });
  $$('[data-i18n-ph]').forEach(el => { baseEn[el.dataset.i18nPh] = el.placeholder; });
  state = await pywebview.api.get_state();
  S = state.settings;
  if (S.theme.startsWith('custom-')) { try { await loadCustom('#' + S.theme.slice(7)); } catch (e) { S.theme = 'aurora'; } }
  setAccent(S.accent || (state.themes[S.theme] || {}).accent || '#6E73FF');
  applyLang(); bindFeatures(); renderThemes(); renderIconSet(); renderStyles(); renderPreview(); bindDock(); bindWinGlass(); bindBg(); bindDonate(); bindBackup(); bindSys(); loadCatalog(); showNews(); refreshPreviewIcons();
  $('#sysInfo').innerHTML = `Windows build ${state.build}<br>${state.admin ? '✓ Administrator' : '⚠ ' + tr('st.admin')}<br>v${state.version}`;
  $('#aboutVer').textContent = 'Version ' + state.version;
  userWall = await pywebview.api.get_wallpaper();
  updateWall(); renderDock(); glassBackdrop(); bindSkins(); refreshPreviewBg(); bindDefaults();
  pywebview.api.app_previews();

  $$('.nav a').forEach(a => a.onclick = () => {
    curPage = a.dataset.page;
    $$('.nav a').forEach(x => x.classList.toggle('active', x === a));
    $$('.page').forEach(p => p.classList.toggle('show', p.id === 'page-' + a.dataset.page)); queueFrames();
    // taskbar settings live in the right column while the Taskbar page is open (always visible, no scrolling)
    const opts = $('#tbOpts'); if (curPage === 'windows') $('aside.preview').appendChild(opts); else $('#dockDesigns').after(opts);
    if (curPage === 'apps') { if (!stylesLoaded) loadStyles(); if (!apps) loadApps(); }
    if (curPage === 'bg' && !bgLoaded) { bgLoaded = true; }
    if (curPage === 'widgets') openWidgets();
    // pages whose choices take effect on click have no "Apply glass" button
    const instant = ['bg', 'windows', 'widgets', 'settings', 'about', 'restore'].includes(curPage);
    $('#applyBtn').hidden = instant;
    if (!$('#applyBtn').disabled) $('#statusText').textContent = instant ? tr('st.instant') : tr('st.ready');
    syncPageApply();
  });
  $$('#appFilter button').forEach(b => b.onclick = () => { appFilter = b.dataset.v; $$('#appFilter button').forEach(x => x.classList.toggle('on', x === b)); renderApps(); });
  $('#appSearch').oninput = renderApps;
  $('#appsAll').onclick = async () => {
    // one style for every app: drop all single-app choices, then apply
    await pywebview.api.clear_overrides(true); (apps || []).forEach(a => { if (a.override !== 'off') a.override = null; }); renderApps();
    await pywebview.api.save_settings(S);
    if (await pywebview.api.run('apps')) { busy(true); onProgress(5, state.admin ? tr('applying') : tr('st.uac')); }
  };
  $('#appsApply').onclick = async () => { await pywebview.api.save_settings(S); if (await pywebview.api.run('apps')) { busy(true); onProgress(5, tr('applying')); } };
  // settings page
  const syncSettings = () => renderLangPickers();

  $('#autostart').checked = !!state.autostart;
  $('#paused').checked = !!state.paused;
  $('#autostart').onchange = async e => { e.target.checked = await pywebview.api.set_autostart(e.target.checked); };
  $('#paused').onchange = e => pywebview.api.set_paused(e.target.checked);
  
  syncSettings();
  // updates
  const showUpd = u => {
    u = u || { state: 'idle' };
    const v = u.version || '';
    const txt = { latest: tr('upd.latest'), ready: tr('upd.ready'), downloading: tr('upd.downloading'), offline: tr('upd.offline'), busy: tr('upd.checking'), installing: tr('upd.installing') }[u.state] || '';
    $('#updStatus').textContent = 'v' + state.version + (txt ? ' — ' + txt.replace('{v}', v) : '');
    $('#installUpd').style.display = u.state === 'ready' ? '' : 'none';
    if ($('#abUpd')) { $('#abUpd').textContent = $('#updStatus').textContent; $('#abInstall').style.display = u.state === 'ready' ? '' : 'none'; }
  };
  window.onUpdateReady = (v, notes) => { showUpd({ state: 'ready', version: v }); showUpdModal(v, notes); };
  $('#autoUpdate').checked = state.autoUpdate !== false;
  $('#autoUpdate').onchange = e => pywebview.api.set_auto_update(e.target.checked);
  $('#checkUpd').onclick = async () => {
    showUpd({ state: 'busy' }); const u = await pywebview.api.check_update(); showUpd(u);
    if (u.state === 'ready') showUpdModal(u.version, u.notes);
  };
  $('#installUpd').onclick = () => pywebview.api.install_update();
  if ($('#abCheck')) { $('#abCheck').onclick = () => $('#checkUpd').click(); $('#abInstall').onclick = () => pywebview.api.install_update(); }
  showUpd(state.update);
  // kind of glass
  const syncMaterial = () => $$('#materialSeg button').forEach(b => b.classList.toggle('on', b.dataset.v === (S.material || 'clear')));
  $$('#materialSeg button').forEach(b => b.onclick = async () => {
    S.material = b.dataset.v; syncMaterial(); await pywebview.api.save_settings(S);
    if (S.theme.startsWith('custom-')) await loadCustom('#' + S.theme.slice(7));
    renderThemes(); renderIconSet(); renderPreview(); stylesLoaded = false; if (curPage === 'apps') loadStyles();
  });
  syncMaterial();
  bindAccent();
  $('#applyBtn').onclick = async () => {
    const pend = ['look', 'icons', 'apps'].filter(p => pendingDefault[p]);
    if (pend.length) {                                         // "Default" was pressed: that part goes back to Windows' own
      let parts = [];
      for (const p of pend) { try { parts = parts.concat((await pywebview.api.reset_section(p)).restore || []); } catch (e) { } }
      pend.forEach(p => { pendingDefault[p] = false; }); syncDefaults();
      const st = await pywebview.api.get_state(); S = st.settings; state = st;
      setAccent(S.accent || '#6E73FF'); bindFeatures(); renderThemes(); bindSys(); bindWinGlass(); renderPreview(); refreshPreviewIcons(); stylesLoaded = false; apps = null;
      parts = [...new Set(parts)];
      if (parts.length && await pywebview.api.run('restore', parts)) { busy(true); onProgress(2, '…'); }
      else $('#statusText').textContent = tr('st.restored');
      return;
    }
    await pywebview.api.save_settings(S);
    if (await pywebview.api.run('apply')) { busy(true); $('#applyBtn span').textContent = tr('applying'); onProgress(2, state.admin ? tr('applying') : tr('st.uac')); }
  };
  $('#restoreAll').onclick = async () => { if (await pywebview.api.run('restore')) { busy(true); onProgress(2, '…'); } };
  $('#restorePart').onclick = async () => {
    const only = $$('#restoreChecks input:checked').map(i => i.value);
    if (only.length && await pywebview.api.run('restore', only)) { busy(true); onProgress(2, '…'); }
  };
}
// ------------------------------------------------------------------ "Default" on each page, then Apply
const pendingDefault = {};
function syncDefaults() {
  $$('.defbar').forEach(b => b.hidden = !pendingDefault[b.dataset.def]);
  $$('.defbtn').forEach(b => b.classList.toggle('on', !!pendingDefault[b.dataset.def]));
}
function bindDefaults() {
  $$('.defbtn').forEach(b => b.onclick = () => {
    const p = b.dataset.def;
    if (p === 'taskbar') { D = Object.assign({}, DOCK_KEYS, { on: false, reset: true }); bindDock(); }   // Windows taskbar, default settings
    pendingDefault[p] = true; syncDefaults(); syncPageApply();
    // Default works at once: that part of Windows goes back to its own look right now
    if (['look', 'icons', 'apps'].includes(p)) $('#applyBtn').onclick();
    else $('#pageApply').onclick();
  });
  $$('.defbar button').forEach(b => b.onclick = () => {
    const p = b.closest('.defbar').dataset.def; pendingDefault[p] = false;
    if (p === 'taskbar') { dockDraftFromSaved(); bindDock(); }
    syncDefaults(); syncPageApply();
  });
  $('#pageApply').onclick = async () => {
    if (curPage === 'windows') { pendingDefault.taskbar = false; syncDefaults(); return applyDock(); }
    if (curPage === 'bg' && pendingDefault.bg) {
      pendingDefault.bg = false; syncDefaults(); $('#pageApply').disabled = true;
      try { await pywebview.api.reset_section('bg'); } catch (e) { }
      S.background = {}; $$('.bggrid button').forEach(x => x.classList.remove('on')); refreshPreviewBg(); syncPageApply(true);
    }
  };
}
// the Apply button of pages whose choices used to take effect at once (Taskbar; Backgrounds after Default)
function syncPageApply(done) {
  const btn = $('#pageApply'); if (!btn) return;
  const tb = curPage === 'windows', bg = curPage === 'bg' && !!pendingDefault.bg;
  btn.hidden = !(tb || bg);
  const dirty = tb ? dockDirty() : bg;
  btn.disabled = !dirty;
  if (tb || bg) $('#statusText').textContent = done ? tr('st.applied') : dirty ? tr(tb ? 'st.tbDirty' : 'def.pending') : tr(tb ? 'st.tbPick' : 'st.instant');
}
let started = false;
async function start() {
  if (started || !(window.pywebview && pywebview.api && pywebview.api.get_state)) return;
  started = true;
  try { pywebview.api.ui_ready && pywebview.api.ui_ready(); } catch (_) {}   // tells the app the window works
  try { await init(); } catch (e) { started = false; const s = document.getElementById('statusText'); if (s) s.textContent = 'UI error: ' + e; try { pywebview.api.log(String(e && e.stack || e)); } catch (_) {} }
}
window.addEventListener('pywebviewready', start);
const poll = setInterval(() => { if (started) clearInterval(poll); else start(); }, 300);

// Glass window: the desktop picture, blurred and darkened, lined up with where the window sits on the screen.
// It looks like real frosted glass, stays clear when another window is in front, and costs almost nothing.
function glassBackdrop() {
  if (!userWall) return;
  let g = document.getElementById('glassbg');
  if (!g) { g = document.createElement('div'); g.id = 'glassbg'; document.body.prepend(g); }
  g.style.backgroundImage = `url("${userWall}")`;
  g.style.width = screen.width + 'px'; g.style.height = screen.height + 'px';
  let lx = null, ly = null;
  const place = () => {
    const x = window.screenX - (screen.availLeft || 0), y = window.screenY - (screen.availTop || 0);
    if (x !== lx || y !== ly) { lx = x; ly = y; g.style.transform = `translate(${-x}px, ${-y}px)`; }
  };
  place(); clearInterval(glassBackdrop.t); glassBackdrop.t = setInterval(place, 60);
}
// app designs (Settings > App design): only colours, fonts and shapes change; every page stays the same
function setSkin(s) {
  document.body.classList.remove('skin-prism', 'skin-aurora', 'skin-noir', 'skin-liquid', 'skin-neon');
  document.body.classList.add('skin-' + (s || 'prism'));
  $$('#skins button').forEach(b => b.classList.toggle('on', b.dataset.s === (s || 'prism')));
}
function bindSkins() {
  setSkin(S.skin);
  $$('#skins button').forEach(b => b.onclick = () => { S.skin = b.dataset.s; setSkin(S.skin); pywebview.api.save_settings({ skin: S.skin }); });
}
// ---------------------------------------------------------------- Stars & fandom
// Players, clubs, anime, games and films belong to their owners, so Glassy does not ship them: each card opens the
// sites that publish such live wallpapers, and when the user downloads one there, Glassy offers to set it at once.
const FAN = {
  football: ['Cristiano Ronaldo', 'Lionel Messi', 'Neymar', 'Kylian Mbappe', 'Erling Haaland', 'Vinicius Jr', 'Mohamed Salah', 'Real Madrid', 'Barcelona', 'Manchester United', 'Manchester City', 'Liverpool', 'Chelsea', 'Arsenal', 'Bayern Munich', 'PSG', 'Juventus', 'AC Milan', 'Inter Milan', 'Champions League', 'World Cup'],
  sports: ['NBA', 'LeBron James', 'Stephen Curry', 'Michael Jordan', 'Formula 1', 'UFC', 'Boxing', 'Tennis', 'MotoGP'],
  celebs: ['Celebrity', 'Singer', 'Actor', 'Rapper', 'K-pop', 'BTS', 'Blackpink'],
  anime: ['Naruto', 'One Piece', 'Dragon Ball', 'Demon Slayer', 'Attack on Titan', 'Jujutsu Kaisen', 'Solo Leveling', 'Bleach', 'Studio Ghibli', 'Anime girl', 'Anime city', 'Cartoon'],
  gaming: ['GTA', 'Call of Duty', 'Fortnite', 'Minecraft', 'Valorant', 'League of Legends', 'PUBG', 'Elden Ring', 'God of War', 'Cyberpunk 2077', 'Genshin Impact', 'Assassins Creed', 'Spider-Man', 'Batman'],
  movies: ['Marvel', 'Star Wars', 'Avengers', 'Joker', 'John Wick', 'Harry Potter', 'Lord of the Rings', 'Dune', 'Interstellar', 'Avatar', 'Transformers'],
  cars: ['BMW', 'Mercedes', 'Porsche', 'Ferrari', 'Lamborghini', 'Bugatti', 'Nissan GTR', 'Toyota Supra', 'Mustang', 'Motorcycle'],
  cyber: ['Cyberpunk', 'Neon city', 'Synthwave', 'Retrowave', 'Hacker', 'Robot'],
  fantasy: ['Fantasy', 'Dragon', 'Castle', 'Samurai', 'Wolf', 'Lofi'],
};
const FAN_SITES = [['MotionBGs', q => 'https://motionbgs.com/search?q=' + encodeURIComponent(q)],
                   ['MoeWalls', q => 'https://moewalls.com/?s=' + encodeURIComponent(q)],
                   ['DesktopHut', q => 'https://www.desktophut.com/search/' + encodeURIComponent(q)]];
const FAN_ICON = { football: '⚽', sports: '🏀', celebs: '⭐', anime: '🌸', gaming: '🎮', movies: '🎬', cars: '🏎', cyber: '🌆', fantasy: '🐉' };
let fanCat = 'football', fanSince = 0, fanTimer = 0, fanSeen = '';
function renderFanCats() {
  $('#bgCats').innerHTML = Object.keys(FAN).map(c => `<button data-v="${c}" class="${c === fanCat && !bgQuery ? 'on' : ''}">${FAN_ICON[c]} ${tr('bg.f.' + c)}</button>`).join('');
  $$('#bgCats button').forEach(b => b.onclick = () => { $('#bgSearch').value = bgQuery = ''; fanCat = b.dataset.v; renderFanCats(); renderFan(); });
}
function renderFan() {
  const q = bgQuery.trim();
  const list = q ? [q] : FAN[fanCat];
  const hue = s => [...s].reduce((a, c) => (a * 31 + c.charCodeAt(0)) % 360, 7);
  $('#bgFan').innerHTML = list.map(n => `<div class="fan" style="--h:${hue(n)}"><b>${n.replace(/</g, '')}</b><div>${FAN_SITES.map(([s], i) => `<button data-i="${i}">${s} ↗</button>`).join('')}</div></div>`).join('');
  $$('#bgFan .fan').forEach(c => c.querySelectorAll('button').forEach(b => b.onclick = () => {
    pywebview.api.open_link(FAN_SITES[+b.dataset.i][1](c.querySelector('b').textContent));
    fanWatch();
  }));
}
// after a site was opened: watch the Downloads folder for a new video for a while
function fanWatch() {
  if (!fanSince) fanSince = Date.now() / 1000 - 5;
  $('#fanWatch').hidden = false; $('#fanWatchTxt').textContent = tr('bg.fanWait');
  clearInterval(fanTimer); const until = Date.now() + 20 * 60 * 1000;
  fanTimer = setInterval(async () => {
    if (Date.now() > until) { clearInterval(fanTimer); $('#fanWatch').hidden = true; fanSince = 0; return; }
    let r = null; try { r = await pywebview.api.bg_recent_download(fanSince); } catch (e) { }
    if (!r || !r.path || r.path === fanSeen) return;
    fanSeen = r.path;
    $('#fanWatchTxt').innerHTML = `${tr('bg.fanGot')} <b>${r.name.replace(/</g, '')}</b> <button class="btn primary sm" id="fanSet">${tr('bg.set')}</button>`;
    $('#fanSet').onclick = () => { bgSelect($('#fanSet'), 'animated', r.path, r.name); bgApply(); };
  }, 2000);
}
// ---------------------------------------------------------------- desktop widgets
const WG_NAMES = { clock: ['ساعت', 'Clock'], analog: ['عقربه‌ای', 'Analog'], flip: ['ورقی', 'Flip'], date: ['تاریخ', 'Date'], calendar: ['تقویم', 'Calendar'],
  weather: ['آب‌وهوا', 'Weather'], music: ['موزیک', 'Music'], system: ['سیستم', 'System'], battery: ['باتری', 'Battery'], notes: ['یادداشت', 'Notes'],
  countdown: ['تا نوروز', 'Countdown'], world: ['ساعت دنیا', 'World'], quote: ['جمله', 'Quote'], orbit: ['مداری', 'Orbit'], binary: ['باینری', 'Binary'],
  cpugraph: ['نمودار', 'CPU graph'], terminal: ['ترمینال', 'Terminal'], reactor: ['هسته', 'Core'], rates: ['ارز و سکه', 'Currency'], news: ['اخبار', 'News'] };
const TB_MINIS = [['weather', '🌤️ آب‌وهوا', '🌤️ Weather'], ['usd', '💵 دلار', '💵 Dollar'], ['eur', '💶 یورو', '💶 Euro'], ['coin', '🪙 سکه', '🪙 Coin'],
  ['cpu', '⚙️ پردازنده', '⚙️ CPU'], ['ram', '🧠 رم', '🧠 Memory'], ['battery', '🔋 باتری', '🔋 Battery'], ['date', '📅 تاریخ شمسی', '📅 Persian date']];
async function renderTbMinis() {
  const st = await pywebview.api.dock_widgets().catch(() => null); if (!st || !st.keys) return;
  const fa = S.lang === 'fa', box = $('#wgTbKeys');
  box.innerHTML = TB_MINIS.map(([k, f, e]) => `<button data-k="${k}" class="${st.keys.includes(k) ? 'on' : ''}">${fa ? f : e}</button>`).join('');
  box.querySelectorAll('button').forEach(b => b.onclick = async () => { b.classList.toggle('on');
    await pywebview.api.dock_widgets([...box.querySelectorAll('button.on')].map(x => x.dataset.k), null); });
  $$('#wgTbAt button').forEach(b => { b.classList.toggle('on', b.dataset.v === st.at);
    b.onclick = async () => { $$('#wgTbAt button').forEach(x => x.classList.toggle('on', x === b)); await pywebview.api.dock_widgets(null, b.dataset.v); }; });
  $('#wgTbOff').hidden = !!st.dock;
}
async function renderMyWidgets() {
  const ws = await pywebview.api.widgets_list().catch(() => []), box = $('#wgMine');
  box.innerHTML = `<b>${tr('wg.mine')}</b> ` + (ws.length ? ws.map(w => `<span class="wgchip">${(WG_NAMES[w.kind] || [w.kind, w.kind])[S.lang === 'fa' ? 0 : 1]}<i data-id="${w.id}" title="✕">✕</i></span>`).join('') : `<span class="muted">${tr('wg.none')}</span>`);
  box.querySelectorAll('i[data-id]').forEach(i => i.onclick = async () => { await pywebview.api.widget_remove(i.dataset.id); renderMyWidgets(); });
}
// the looks, shown one at a time above the gallery (every widget comes in every look)
const WG_SKINS = [['glass', 'شیشه‌ای', 'Glass', 'rgba(255,255,255,.55)'], ['smoke', 'دودی', 'Smoke', '#23252f'], ['neon', 'نئون', 'Neon', '#00f0ff'],
  ['aurora', 'شفق', 'Aurora', 'linear-gradient(135deg,#12c2a0,#6a5cff,#ff5fa0)'], ['sunset', 'غروب', 'Sunset', 'linear-gradient(#ff7a45,#c2367a)'],
  ['ocean', 'اقیانوس', 'Ocean', '#0e5aaa'], ['paper', 'کاغذی', 'Paper', '#f4efe6'], ['mono', 'خطی', 'Outline', 'transparent'],
  ['hud', 'HUD', 'HUD', '#06283d'], ['holo', 'هولوگرام', 'Hologram', 'linear-gradient(135deg,#a8fff8,#ffb3f5,#b9a8ff)'], ['matrix', 'ماتریکس', 'Matrix', '#03300c'],
  ['cyber', 'سایبرپانک', 'Cyberpunk', 'linear-gradient(135deg,#fcee0a,#ff2a6d)'], ['carbon', 'کربن', 'Carbon', 'repeating-linear-gradient(45deg,#1b1b1d 0 3px,#2a2a2e 3px 6px)'],
  ['chrome', 'کروم', 'Chrome', 'linear-gradient(#fff,#8a929c)'], ['circuit', 'مدار', 'Circuit', '#0b4a48'],
  ['plasma', 'پلاسما', 'Plasma', 'linear-gradient(135deg,#ff3cac,#784ba0,#2b86c5)'], ['stealth', 'رادارگریز', 'Stealth', 'linear-gradient(#111 55%,#ff7a00)']];
let wgSkin = 'glass', wgShape = 'round', wgGlassV = 100;
const WG_SHAPES = [['round', 'گرد', 'Rounded'], ['square', 'مربعی', 'Square'], ['circle', 'دایره', 'Circle'], ['squircle', 'نرم', 'Squircle'], ['leaf', 'برگی', 'Leaf'], ['hexagon', 'شش‌ضلعی', 'Hexagon'], ['diamond', 'لوزی', 'Diamond'], ['triangle', 'مثلث', 'Triangle']];
function wgGalleryLoad() { $('#wgGallery').src = `widgets.html?gallery=1&pick=1&skins=${wgSkin}&shape=${wgShape}&glass=${wgGlassV}&lang=` + (S.lang === 'fa' ? 'fa' : 'en'); }
let wgWall = null;   // the preview shows the widgets on your own desktop picture, as they will look there
function wgSendWall() { const f = $('#wgGallery'); if (wgWall && f.contentWindow) f.contentWindow.postMessage({ wall: wgWall }, '*'); }
function openWidgets() {
  const f = $('#wgGallery'), fa = S.lang === 'fa';
  const sk = $('#wgSkins');
  sk.innerHTML = WG_SKINS.map(([k, f1, e, c]) => `<button data-k="${k}" class="${k === wgSkin ? 'on' : ''}"><i style="background:${c}"></i>${fa ? f1 : e}</button>`).join('');
  sk.querySelectorAll('button').forEach(b => b.onclick = () => { wgSkin = b.dataset.k; sk.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); wgGalleryLoad(); });
  const sp = $('#wgShapes');
  sp.innerHTML = WG_SHAPES.map(([k, f1, e]) => `<button data-k="${k}" class="${k === wgShape ? 'on' : ''}"><i class="wsh wsh-${k}"></i>${fa ? f1 : e}</button>`).join('');
  sp.querySelectorAll('button').forEach(b => b.onclick = () => { wgShape = b.dataset.k; sp.querySelectorAll('button').forEach(x => x.classList.toggle('on', x === b)); wgGalleryLoad(); });
  const gl = $('#wgGlass'), glv = $('#wgGlassVal'); let glT;
  pywebview.api.widget_glass().then(v => { if (typeof v === 'number') { wgGlassV = v; gl.value = v; glv.textContent = v + '%'; } });
  gl.oninput = () => { wgGlassV = +gl.value; glv.textContent = gl.value + '%'; f.contentWindow && f.contentWindow.postMessage({ glass: wgGlassV }, '*');
    clearTimeout(glT); glT = setTimeout(() => pywebview.api.widget_glass(wgGlassV), 250); };
  f.onload = wgSendWall;
  if (wgWall === null) { wgWall = ''; pywebview.api.get_wallpaper().then(u => { wgWall = u || ''; wgSendWall(); }); }
  if (!f.src) wgGalleryLoad();
  pywebview.api.widget_city().then(c => { $('#wgCity').value = typeof c === 'string' ? c : ''; });
  $('#wgCity').onchange = () => pywebview.api.widget_city($('#wgCity').value.trim());
  renderMyWidgets(); renderTbMinis();
  pywebview.api.widget_news().then(n => { if (!n || !n.all) return; const sel = $('#wgNews');
    sel.innerHTML = n.all.map(([k, t]) => `<option value="${k}"${k === n.key ? ' selected' : ''}>${t}</option>`).join('');
    sel.onchange = () => pywebview.api.widget_news(sel.value); });
}
addEventListener('message', async e => {
  const a = e.data && e.data.addWidget; if (!a) return;
  await pywebview.api.widget_add(a[0], a[1], a[2] || 'round');
  $('#statusText').textContent = tr('wg.added'); renderMyWidgets();
});
