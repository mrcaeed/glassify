<p align="center"><img src="build/glassify.png" width="120" alt="Glassify logo"></p>

<h1 align="center">Glassify</h1>
<p align="center"><b>Make Windows 11 look like glass, in one click, and put it back in one click.</b></p>

Glassify turns your whole desktop into frosted, coloured glass: every folder, drive and system icon, the icons of
**your own apps**, file types, File Explorer, right-click menus, the taskbar and Start. New apps and new folders
turn to glass by themselves.

## Highlights

- **Icons drawn by code.** About 30 system and folder icons are drawn on your PC in the theme you pick, so no image packs are downloaded.
- **Your apps in glass.** Glassify makes a glass version of each app's own icon, which covers apps that no icon pack lists. You get four styles: *Crystal*, *Tile*, *Bubble* and *Frost*. You can pick a style for each app, or keep an app as it is.
- **Themes.** Five themes come with it (Aurora Ice, Black Gold, Emerald, Rose Quartz and Frost). You can also pick any colour of your own, and the whole icon set is drawn again in that colour.
- **Smart folders.** Folders get a glyph that matches what is inside them, such as film, music, games, code or pictures. Folders you customised before become glass too.
- **Glass windows and menus.** This part is optional. File Explorer, classic windows, context menus, the taskbar and Start get real blur through [Windhawk](https://windhawk.net) and four of its open-source mods. Games and anti-cheat launchers are excluded.
- **Automatic mode.** A small helper glasses new apps within seconds of installing them, and new desktop folders once they have content.
- **Exact restore.** Every registry value, `desktop.ini` file and shortcut is written to a journal before Glassify changes it. You can restore everything or only some parts. Uninstalling also restores everything.
- **Live preview.** The preview shows your own wallpaper with your choices before you apply anything.
- English and Persian (فارسی) interface.

## Install

Download `Glassify-Setup.exe` from [Releases](../../releases) and run it. Glassify needs Windows 11 (22H2 or newer) and asks for administrator rights, because it changes system icons.

## Safety

- Glassify changes only icons and appearance settings, and each change goes into the journal first, so it can be undone.
- Glassify never follows hard links, symlinks or junctions when it writes files. A file planted in a user folder therefore can't turn an elevated write into a change to a system file.
- The installed helper never reads programs or paths from environment variables. Its scripts live in `Program Files`, which only administrators can change.
- Windhawk is installed only when you turn on glass windows. Before that, Glassify creates a system restore point.

## Build from source

```powershell
pip install pillow pywebview pyyaml pyinstaller
./build.ps1
```

`app.py` is the window (HTML UI in `ui/`), `engine/` is the icon renderer, and `scripts/` makes the system changes and restores them.

---

<div dir="rtl">

### فارسی

Glassify کل ویندوز ۱۱ را با یک کلیک شیشه‌ای می‌کند و با یک کلیک هم برمی‌گرداند. پوشه‌ها، درایوها، آیکون برنامه‌های خودت، انواع فایل، File Explorer، منوی راست‌کلیک، تسک‌بار و استارت همه شیشه‌ای می‌شوند.

- پنج تم آماده دارد و هر رنگی هم که بخواهی می‌توانی انتخاب کنی.
- برای آیکون برنامه‌ها چهار طرح دارد، و برای هر برنامه می‌توانی جدا طرح انتخاب کنی.
- برنامه‌ها و پوشه‌های جدید خودکار شیشه‌ای می‌شوند.
- قبل از هر تغییر، حالت قبلی ثبت می‌شود و همه‌چیز دقیقاً به حالت قبل برمی‌گردد.

</div>

## Credits

Glass windows use Windhawk by Ramen Software and the mods *Translucent Windows* (Undisputed00x), *Windows 11 File Explorer Styler*, *Taskbar Styler* and *Start Menu Styler* (m417z and contributors). App icons belong to their owners. Glassify only restyles them on your own PC.

## Developer

Made by [@mrcaeed](https://t.me/mrcaeed) · Powered by [naviruvpn.com](https://naviruvpn.com)

## License

MIT
