ESP32-S3-Touch-AMOLED-2.06 完整出厂固件
==========================================

文件：ESP32-S3-Touch-AMOLED-2.06_FactoryFull_20261205.bin
大小：16777216 字节（16 MB，整片 flash 合并镜像，含 bootloader + 分区表 + otadata + SR 模型 + app + storage）
SHA256：25F28529081C87B2F23CDD02368E702CC22FE841D786D74C424C14B67106E0C3

来源：waveshareteam/ESP32-S3-Touch-AMOLED-2.06 @ 3de8684
      examples/factory（出厂固件源码，非 03_esp-brookesia 演示）
      ESP-IDF v5.5.6 本地编译，2026-12-05

============================================================
一、为什么之前烧进去功能不全
============================================================
examples/esp-idf/03_esp-brookesia 只是「桌面 UI 框架演示」：
只有一个 Squareline demo 应用，没有计算器 / 相册 / 播放器 / AI 对话。

examples/factory 才是出厂固件：ESP-Brookesia 应用启动器 + 14 个内置应用。

============================================================
二、烧录（推荐：单文件整片写入）
============================================================
板子插 USB 到电脑，确认串口（本例为 COM5，设备名「USB 串行设备」，
VID_303A&PID_1001）。

  python -m pip install esptool
  esptool.py --chip esp32s3 --port COM5 erase_flash
  esptool.py --chip esp32s3 --port COM5 write_flash 0x0 ESP32-S3-Touch-AMOLED-2.06_FactoryFull_20261205.bin

或者把下面路径直接改成你已经装好的 ESP-IDF 环境：

  idf.py -C <repo>/examples/factory -p COM5 erase-flash
  idf.py -C <repo>/examples/factory -p COM5 flash

============================================================
三、烧录成功的判定（串口 2000000 波特率）
============================================================
  I (1334) BrookesiaFirmware: [main.cpp:0225](app_main): Starting ESP32-S3-Touch-AMOLED-2.06 default firmware
  I (1779) ESP32-S3-Touch-AMOLED-2.06: Backlight on
  I (5765..6942) ... Found app / Installed app
  I (7083) BrookesiaFirmware: [main.cpp:0401](app_main): Brookesia firmware is ready

屏幕从 WAVESHARE 启动页 + 进度条 → 进入带状态栏时钟的主界面。
首次开机会提示设置 Wi-Fi（Settings 应用）。

实测日志（本机 COM5）：
  分区：nvsfactory 200K / nvs 840K / otadata 8K / phy_init 4K / model 0xF0000 / factory app 8M / storage spiffs 6M
  storage 分区 total 5775761 B, used 2520542 B
  AXP2101 电池管理在线，QMI8658 六轴在线，PCF85063A RTC 在线，ES8311 + ES7210 音频就绪
  单次上电 45 秒内 0 次重启、0 次 panic

============================================================
四、14 个已装应用（安装顺序即 id）
============================================================
  3  Squareline       （SquareLine Studio 设计的示例界面）
  4  Vibration        （震动马达测试）
  5  RTC              （PCF85063A 实时时钟）
  6  Gravitysphere    （QMI8658 六轴 -> 重力球）
  7  Board I/O        （引脚 / IO 扩展器测试）
  8  Calculator
  9  DrawPanel        （画板）
 10  SpecAnalyzer     （麦克风频谱，esp-dsp FFT）
 11  MusicPlayer      （SD 卡 / SPIFFS MP3）
 12  Gallery          （SD 卡 JPEG 相册，esp_new_jpeg）
 13  VideoPlayer      （AVI 播放，avi_player）
 14  Recorder         （麦克风录音）
 15  Settings         （Wi-Fi / 显示 / 声音 / 存储 / 关于）
 16  AIChats          （小智 AI 语音对话，esp_xiaozhi + WakeNet9「你好小智」）

============================================================
五、源码位置
============================================================
  D:\Downloads\ESP32-S3-Touch-AMOLED-2.06\examples\factory
  构建产物：examples\factory\build\
  重编译：idf.py -C examples/factory build
  （sdkconfig.defaults 里对 PSRAM / flash 的取值是实机调过的，别改）
