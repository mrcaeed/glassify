## Glassy {ver}

{en}

<div dir="rtl">

{fa}

</div>

### Download
**[Glassify-Setup-{ver}.exe](https://github.com/{repo}/releases/download/v{ver}/Glassify-Setup-{ver}.exe)** (Windows 10 and 11). Already installed? Glassy updates itself: open it and press **Update**.

### Source code
Glassy is free and open source. The exact code this installer was built from: [v{ver}](https://github.com/{repo}/tree/v{ver}). The installer is built and tested by GitHub Actions from that code, not on someone's own PC.

### Check that the file is genuine
SHA-256 of the installer:

```
{sha}
```

In PowerShell, in the folder you downloaded it to:

```powershell
(Get-FileHash .\Glassify-Setup-{ver}.exe -Algorithm SHA256).Hash
```

The result must be the same as the code above (capital or small letters don't matter). If it is different, don't run the file. The same code is in `Glassify-Setup-{ver}.exe.sha256` below.

<div dir="rtl">

### چطور مطمئن بشم فایل سالمه؟
کد بالا (SHA-256) مثل اثر انگشت فایل نصبه. بعد از دانلود، تو پوشه‌ای که فایل هست PowerShell رو باز کن و دستور بالا رو بزن. عددی که میده باید دقیقاً همین کد باشه. اگه فرق داشت، فایل رو اجرا نکن. کد برنامه هم بالاتر، تو بخش Source code، برای همه بازه.

</div>

Windows SmartScreen may say "Windows protected your PC" because the installer is not code-signed yet: click **More info**, then **Run anyway**.
