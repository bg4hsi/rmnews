# rmnews — reMarkable Paper Pro 新闻阅读器

[中文介绍](#中文介绍) | [English introduction](#english-introduction)

## 中文介绍

为 reMarkable Paper Pro 开发的 AppLoad 新闻阅读器，支持中英文新闻源、离线阅读和彩色配图。阅读英文时可长按查词、翻译短语或句子，并查看逐段中文译文；同时提供手写批注、荧光标记、生词本和 Anki 导出，还能从 OPDS 书库下载电子书到资料库，针对 Gallery 3 彩色墨水屏优化翻页与刷新。

## English introduction

An AppLoad news reader for the reMarkable Paper Pro, with Chinese and English sources, offline reading, and color images. English reading tools include long-press dictionary lookup, phrase and sentence translation, and paragraph-by-paragraph Chinese translations. It also provides handwritten annotations, highlighting, a vocabulary notebook, Anki export, and an OPDS catalog browser that downloads e-books into the library, with paging and refresh behavior tuned for the Gallery 3 color e-ink display.

在 reMarkable Paper Pro 上看新闻的 [AppLoad](https://github.com/asivery/rm-appload) 应用：中英文新闻源、离线阅读、彩色配图，英文文章长按查词翻译。

*A news reader for the reMarkable Paper Pro, built as an AppLoad app. English summary [below](#english).*

## 功能

- **中英文新闻源**
  - English：BBC World / Tech / Business、Guardian、NPR、Al Jazeera
  - 中文：BBC 中文（自动转简体）、德国之声、纽约时报中文网、爱范儿
- **离线优先**：点「更新」把当前语言所有来源的列表、全文和配图一次下载到设备上，之后阅读不联网。第一次打开时自动下载。超过 14 天的缓存自动清理。
- **中转（可选）**：来源连不上时，自动改走你自己的服务器，见 [tools/relay](tools/relay/README.md)
- **长按翻译（英文文章）**
  - 用笔或手指长按单词：离线英汉词典（[ECDICT](https://github.com/skywind3000/ECDICT)，约 11 万词），显示音标、释义、考试标签，变形词同时给出原形（went → go）
  - 长按后拖动：选中短语，在线翻译
  - 「翻译整句」：翻译所在句子
- **中英对照**：英文文章逐段加中文译文，译文会缓存下来离线可看
- **手写笔（Marker）**：文章默认就是钢笔，顶栏可切换「荧光 / 钢笔 / 橡皮」
  - 钢笔：黑色笔迹，跟随所在段落；书写时用快速刷新，手掌压在屏幕上也能实时显示
  - 荧光：划过的文字标黄，高亮锚定在文字上，调字号、开关对照都不会错位
  - 橡皮：擦掉划过的笔迹和高亮（笔尾橡皮在系统层面和笔尖无法区分，所以做成工具）
  - 写字期间不做彩色刷新，翻页时统一刷新；配图在书写时保持彩色
  - 防误触：笔在附近时忽略触摸；手指单击不翻页，翻页用滑动、笔点页面两侧或底部按钮
  - 批注保存在本地，带批注的文章不会被自动清理
- **生词本**：查过的单词和短语自动收录，附带音标、释义、原句和出处，点一下可回到原文。同时生成 `~/.local/share/rmnews/vocab.tsv`，可直接导入 Anki
- **书库（OPDS）**：首页「书库」按钮，浏览 OPDS 电子书目录（内置 Project Gutenberg、Unglue.it，可添加自己的 Calibre 书库，支持用户名密码）
  - 支持分类浏览、搜索、加载下一页；内置屏幕键盘，用来输入搜索词和书库地址
  - 下载的 EPUB / PDF 直接存进 reMarkable 资料库的「OPDS」文件夹，用系统阅读器打开、批注、同步
  - xochitl 只在启动时读取资料库，新书要连按三下电源键（xovi-tripletap）或重启后才会出现
  - 书库列表保存在 `~/.local/share/rmnews/opds.json`，密码以明文保存在设备上
- **为 Gallery 3 彩色墨水屏优化**
  - 整页翻页，没有滚动和动画；点左侧往前翻、点右侧往后翻，也可以左右滑动
  - 正文纯黑、字重加粗一级；彩色只用于配图和来源标识
  - 用 xochitl 自带的刷新模式分区刷新：阅读用 Content（彩色），书写用 Animation，界面用 UI；每翻几页调用系统接口清一次残影

## 安装

**详细步骤（开发者模式、SSH、xovi/AppLoad、自动启动、固件更新后恢复、常见问题）见 [docs/INSTALL.md](docs/INSTALL.md)。**

需要：reMarkable Paper Pro（已在固件 3.29.0.153 和 3.29.1.0 上测试），已开启开发者模式，能 SSH 登录；电脑上有 Python 3。

1. **安装 xovi 和 AppLoad**（AppLoad 0.6.0 起支持 3.29），然后在设备上运行一次 `xovi/rebuild_hashtable` 和 `xovi/start`。
2. **构建并部署**：配置好名为 `remarkable` 的 SSH 主机（或设置 `RM_HOST`）后运行

   ```bash
   ./build.sh deploy
   ```

   第一次运行会下载 ECDICT 并生成离线词典（约 11 MB），然后把应用复制到 `/home/root/xovi/exthome/appload/rmnews/` 并重启 xochitl。
3. 在侧边栏打开 AppLoad →「新闻 News」。

**重启后**：xovi 是临时挂载的，重启后运行 `/home/root/xovi/start`，或安装 [xovi-tripletap](https://github.com/rmitchellscott/xovi-tripletap) 后连按三下电源键。

**固件更新后**：设备连着 USB 时运行 `tools/after-update.sh`，它会重建哈希表、重新启用 tripletap 并启动 xovi。

## 开发

- `app/ui/`：QML 前端，没有后端进程。网络请求和本地文件读写都用 QML 的 `XMLHttpRequest`（xovi 已开启 `QML_XHR_ALLOW_FILE_READ/WRITE`）。
- `tools/mkrcc.py`：纯 Python 的 Qt `.rcc` 打包器，不需要安装 Qt。
- `tools/build_dict.py`：把 ECDICT 的 CSV 切成按前缀加载的 JSON 分片。
- 桌面调试：可以用 PySide6 6.10（与设备相同的 Qt 版本）加载 `app/ui/main.qml`，并给 `net.asivery.ApploadUtils` 提供一个替身模块。
- 桌面运行：`tools/desktop/run.py WORKDIR STEPS_JSON` 用 PySide6 6.10 加载应用并按脚本模拟操作（包括笔事件）和截图。
- `tools/after-update.sh`：固件更新后一键恢复 xovi、AppLoad 和 tripletap。
- 设备调试：在设备上创建 `/home/root/.local/share/rmnews/debug` 后，应用会每 1.5 秒读取同目录下的 `cmd.js` 并执行，结果写入 `out.txt`；`tools/rmjs.sh` 封装了这个流程。**注意不要在应用里调用 `grabToImage`，会让 xochitl 崩溃。**
- 输入：在 xochitl 里，Marker 的事件以非合成鼠标事件（`Qt.MouseEventNotSynthesized`，约 470 Hz）到达应用，手指则是触摸合成的鼠标事件，应用靠这一点区分两者。

## English

rmnews is an [AppLoad](https://github.com/asivery/rm-appload) app for the reMarkable Paper Pro.

- **Sources**: English and Chinese news.
- **Offline first**: "Update" downloads feeds, full articles and pictures, so reading needs no network.
- **Relay (optional)**: sources your network blocks can go through your own server; see [tools/relay](tools/relay/README.md).
- **Pictures**: shown in color.
- **Long-press lookup** in English articles: offline ECDICT dictionary for single words; online translation for phrases and sentences.
- **Bilingual view**: paragraph-by-paragraph Chinese translation.
- **Marker support**: pen (default), highlighter and eraser tools with palm rejection; long-press a word with the pen or a finger to translate; annotations are anchored to paragraphs and saved locally.
- **Vocabulary list**: every lookup is kept with its sentence and source; exported as `vocab.tsv` for Anki.
- **Books (OPDS)**: browse and search OPDS catalogs (Project Gutenberg, Unglue.it, or your own Calibre server, with basic auth) using a built-in on-screen keyboard. EPUB/PDF downloads go straight into an "OPDS" folder of the reMarkable library and open in the system reader; xochitl lists them after its next start (triple-tap the power button or restart).
- **Tuned for the Gallery 3 color e-ink screen**: paging instead of scrolling, pure-black text, per-region refresh modes, periodic ghost removal.

**Install**: install xovi + AppLoad (0.6.0+ for firmware 3.29), then run `./build.sh deploy` against an SSH host called `remarkable`. After a firmware update run `tools/after-update.sh`. Step-by-step guide (in Chinese): [docs/INSTALL.md](docs/INSTALL.md).

## 许可证 / License

MIT。第三方数据和组件见 [THIRD_PARTY.md](THIRD_PARTY.md)。新闻内容的版权归各自的出版方所有。

## 捐赠支持 / Donate

如果本仓库对你有帮助，欢迎通过支付宝自愿捐赠，支持本仓库维护者 **bg4hsi**。

If you find this repository useful, you can optionally support its maintainer, **bg4hsi**, via Alipay.

<p align="center">
  <a href="assets/alipay-donate.jpg">
    <img src="assets/alipay-donate.jpg" alt="支持本仓库维护者 bg4hsi 的支付宝捐赠二维码 / Alipay donation QR code for repository maintainer bg4hsi" width="320">
  </a>
</p>

使用支付宝扫一扫，或点击图片查看原图。感谢你的支持！

Scan with Alipay, or click the image to view the original. Thank you for your support!
