# RETRO BOX X · 哈基米机

用摇杆闯关，用八颗机械键弹琴。RETRO BOX X 是一台可以自己制板、打印和烧录的 ESP32-P4 桌面街机，装有 2.8 英寸屏幕、喇叭、TF 卡和 Wi-Fi。

本项目的硬件沿用原版哈基米机。相比原版需要另购的零件见 [与原版哈机米相比需额外购买的硬件](#与原版哈机米相比需额外购买的硬件)，另外还要制作一块新的 PCB，Gerber 和嘉立创 EDA 工程在 `02-制板`。

![RETRO BOX X V18 FreeCAD 整机演示图](media/freecad-assembly.png)

*FreeCAD 渲染。*


![灰红外壳、摇杆和八颗机械键的 RETRO BOX X 实机](media/device.jpg)

*当前实机正面，屏幕显示音乐、相册和助眠入口。*

## 能玩什么

### 街机与掌机游戏

支持 **NES、Game Boy、Game Boy Color、Game Boy Advance、Super Famicom、Neo Geo 和 CPS1**。从 TF 卡选择平台和游戏，用左侧摇杆与右侧实体键操作。游戏内可暂停、继续或返回游戏列表。ROM 由使用者自行准备。

[选平台的实机画面](media/emulators.jpg)　·　图中数字为当前 TF 卡扫描结果。

![实机游戏画面](media/game.jpg)

### 跟着灯弹

八颗实体键对应屏幕的发光琴键。可以跟提示练习乐曲、按节奏演奏，或直接进入自由演奏。支持多音同时发声、延音、八度和半音调整，也可切到动物音色；小猫音色随音符切换表情。

创作时可以录制音符和节奏，回放、编辑、保存到 TF 卡，或导出 MIDI。录音文件的保存、读回、编辑和恢复已通过电脑端回归，实机写卡验收待做。

![小猫喵喵音色的自由演奏实拍](media/piano.jpg)

[查看「幻想音色库」实拍](media/instruments.jpg)

### 音乐、全球电台和助眠

- **音乐**播放 TF 卡上的 MP3 和 16 位 PCM WAV，显示同名 LRC 同步歌词和实时频谱。可以切换播放主题、音效和音量。
- **全球电台**通过 Wi-Fi 获取网络台站，可按国家或语言筛选、随机选台。实机已取回台站列表，实际播放仍需补测。
- **助眠**可播放白噪声、粉红噪声或模拟 FM 底噪，支持暂停和定时停止。

![音乐播放器的同步歌词主题实拍](media/music.jpg)

[查看全球电台列表实拍](media/radio.jpg)

### 相册、时钟和桌面工具

- **相册**浏览 TF 卡里的 PNG，支持切图和轮播。锁屏可切换到照片屏保或数字时钟，支持手动锁屏和自动超时。
- **时钟**支持联网校时，也可以在设备设置里手动校准。
- **文件**可在设备上浏览 TF 卡。进入「SD 卡管理」后，同一局域网的电脑可通过浏览器上传、下载、复制、移动、重命名和删除文件。
- **设置与输入测试**可调音量和音效，查看屏幕色条，配置锁屏和 Wi-Fi，检查每颗键、摇杆方向与中心校准。包内也有 Windows 配网和输入测试脚本。

## 验收状态

- **已通过**　发布 ZIP 和镜像校验、解压后源码重编译、Gerber 孔位、FreeCAD 归档、整机 STEP 和 20 个 STL 网格检查。电脑端通过输入逻辑、钢琴复音与延音、录音文件和音频解码、相册回归。实机已确认七个平台均能列出游戏，NES《1943》运行约 60 帧/秒。
- **已知故障**　实机音乐播放曾两次因连续内存不足启动失败。重启后两次均能播放，但故障尚未修复。
- **待验收**　空板首次烧录、NES 以外六个平台实际运行、电台实际播放、TF 卡写入类操作、逐键手感以及新打印件实物装配。本轮实机验收对现用 TF 卡保持只读。

---

## 如何复刻

### 1. 制板和备料

下单使用 `02-制板` 内的 Gerber ZIP，修改设计使用同目录的嘉立创 EDA 工程。板厚 1.6 mm，板框 95.25 × 109.22 mm，四个 Ø2.2 mm 非金属化安装孔，孔距 90.17 × 101.60 mm。

准备 Waveshare ESP32-P4-WIFI6（项目实机为 P4 rev3.2，32 MB Flash / 32 MB PSRAM），WLK2802MIPI-15P V2 屏幕和配套 FFC、八只凯华 BOX 白轴、YA13S 摇杆、约 40 × 40 × 25 mm 四孔喇叭（孔距 33 × 33 mm）、平放 CYD 充放电模块、约 51 × 40.3 × 10 mm 电池、KCD1 开关、薄双面胶及 M2×8 沉头螺丝和螺母各 19 个。电源和板上元件连接按 EDA 原理图核对。

### 2. 烧录和输入

使用纯英文短路径解压。在包根目录打开 PowerShell，将 COM10 换成实际串口。若已有固件，先备份闪存。

```powershell
py -3.10 -m pip install "esptool>=4,<5" pyserial
Set-Location '01-烧录'
py -3.10 -m esptool --chip esp32p4 --port COM10 read_flash 0x0 0x2000000 device-backup.bin
py -3.10 -m esptool --chip esp32p4 --port COM10 write_flash --flash_mode dio --flash_freq 80m --flash_size 32MB 0x2000 bootloader/bootloader.bin 0x8000 partition_table/partition-table.bin 0x10000 hakimi.bin
Set-Location ..
```

核对工具退出码和写入哈希。factory 起点 `0x10000`，大小 `0x7F0000`。沿用开发板配套的 C6 固件。面板第二排从左到右为 X、B、A。SW1～SW8 对应 X/B/A/Y/L/R/Start/Select，GPIO 为 50/49/5/28/29/30/31/26。摇杆 X/Y 为 GPIO21/20，下压为 GPIO4。用带 Tkinter 的 Python 运行 `py -3.10 06-电脑工具/input_test.py` 校验输入，或运行同目录的 `wifi_setup.py` 配置 2.4 GHz Wi-Fi。

### 3. 打印和装配

`03-CAD` 提供一套整机 FreeCAD 和 STEP。先打开 [打印说明](04-打印/打印说明.md)，其中逐件列出了用量、摆放、支撑、选打项和装配位置。100% 比例打印，前壳直立，约 8 mm 底边，内部悬空处局部加支撑。后座底朝下。免胶环同盘有三档，从左到右 30.00 / 30.25 / 30.50 mm。选能压平、不晃、仍可拆的最松档，验证摇杆全行程及回中。

先空壳试合，再装后部开关、喇叭和电源组件。喇叭朝背面出声孔，使用四片 2.8 mm 垫片。固定 PCB 四角并使用沉头适配垫。FFC 从开发板接口侧向松弛引出，试合时检查插头、排线和电池无挤压。最后装屏幕、薄 lens、键帽、R4 和球头。合壳前测试屏幕、全部按键、喇叭、TF 卡和 Wi-Fi。

### 4. 准备 TF 卡

把 `05-TF卡` 内的资源按目录结构复制到卡根目录。两个根目录文件供「跟着灯弹」使用。自备 MP3/WAV 放 `music/`，同名 UTF-8 歌词用 LRC。PNG 放 `photos/`，MIDI 放 `scores/`。游戏放入 `roms/nes`、`gb`、`gbc`、`gba`、`snes`、`neogeo` 或 `cps1` 对应子目录。Neo Geo 另需自备匹配的 BIOS。字体和第三方资源按各自许可使用。

### 5. 源码构建与文件校验

解压 `07-固件源码.tar.xz` 到纯英文路径。Windows 可直接运行 `tar -xf 07-固件源码.tar.xz`。使用 ESP-IDF v5.5.6 的 PowerShell 和 ESP32-P4 工具链。在源码解压目录运行：

```powershell
$env:IDF_COMPONENT_MANAGER = '0'
$env:IDF_TARGET = 'esp32p4'
idf.py -C firmware/hakimi -B out-hakimi build
```

烧录目录提供原实机镜像，源码重编译产物写入 `out-hakimi`。发布包与源码包各附 SHA-256 清单。

## 与原版哈机米相比需额外购买的硬件

![](media/1.jpg)
![](media/2.jpg)
![](media/3.jpg)
![](media/4.jpg)
