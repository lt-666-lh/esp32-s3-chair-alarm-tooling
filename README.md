# ESP32-S3 起坐报警手表 · 调试工具链

这套脚本用来给 **ESP32-S3-Touch-AMOLED-2.06**（微雪 2.06 寸 AMOLED 圆表）上运行的「起坐报警」固件做开发与验证：抓串口日志、复位板子、把屏幕画面整帧拉回电脑存成 PNG、向手表发模拟报警包、生成 LVGL 图标、以及编译和烧录固件。

配套固件源码在单独仓：<https://github.com/lt-666-lh/esp32-s3-chair-alarm-watch>

---

## 目录

| 文件 | 作用 |
| --- | --- |
| `ser.py` | 定长读串口日志，带超时 |
| `ser_reset.py` | 通过 RTS 复位板子并抓启动日志 |
| `reset_read.py` | 复位 + 读取的简化版 |
| `snap_pull.py` | 从手表 **TCP 32101** 拉整帧快照（推荐） |
| `snap_recv.py` | 收 **UDP 32101** 快照，输出单张 PNG |
| `snap_recv_all.py` | 收 UDP 快照，每帧存一张 |
| `analyze_snap.py` | 分析截图里各元素的包围盒 / 越界 / 文本行 |
| `test_udp_alarm.py` | 向手表发 `CA1` 报警包并读串口回显 |
| `test_alarm_run.py` | 连续报警场景，落日志 |
| `test_selftest.py` | 一键自检：复位 + 抓 45 s 串口 + 后台拉快照 |
| `test_snap.py` / `test_snap2.py` | 抓图试验版本 |
| `gen_icon.py` | 纯 zlib/struct 手搓 PNG → LVGL C 数组 |
| `dump_icon.py` | 从 C 数组取样，验证 BGRA 通道顺序 |
| `build_dev.sh` | 增量 `ninja` 编译（限并行度，防 OOM） |
| `build_factory.sh` / `build_firmware.sh` | 调 `idf.py build` 全量/增量编译 |
| `build_j.sh` | 直接进 build 目录跑 `ninja -j N` |
| `flash_app.sh` | 只烧 `0x200000` 的 app 分区 |
| `README.txt` | 出厂整片固件的说明与烧录步骤 |
| `手表固件改动汇总.md` | 相对上游出厂固件的全部改动记录 |
| `ESP32-S3-Touch-AMOLED-2.06_FactoryFull_20261205.bin` | 16 MB 整片 flash 合并镜像（含 bootloader + 分区表 + otadata + SR 模型 + app + storage） |
| `screenshots/` | 实测界面截图（报警界面 + 自检过程逐帧） |

---

## 环境

- Windows + ESP-IDF **v5.5.6**
- Python 3.11（`esptool`、`Pillow`）
- 板子 USB 串口默认 **COM5**（VID `303A` / PID `1001`），波特率 **2000000**
- 手表连 Wi-Fi 后默认 IP `192.168.0.221`，设备编号 `5662542512`

装依赖：

```bash
python -m pip install esptool pillow
```

---

## 常用操作

### 抓串口日志

```bash
python ser.py COM5 2000000 30 boot.log     # 读 30 秒
python ser_reset.py COM5 2000000 45        # 复位后抓 45 秒启动日志
```

### 把屏幕画面拉回电脑

手表侧有个 `ca_snap` 任务在 **32101** 端口监听，收到 `SNAPREQ` 就把整帧 RGB565 推回来。之所以改成「电脑主动连」而不是「手表主动推 UDP」，是因为 Windows 防火墙对入站 UDP 默认 `Public + BlockInbound`，手表推不过来。

```bash
python snap_pull.py snap 10 192.168.0.221 2   # 每 2 秒抓一张，共 10 秒
```

输出 `snap_000.png`、`snap_001.png`……

UDP 版本（防火墙已放行时可用）：

```bash
python snap_recv.py snap.png 40              # 收一帧
python snap_recv_all.py frame 40             # 每帧一张
```

UDP 协议：`SNAP1 <w> <h> <stride> <total>` 头 + 后续分片（4 字节小端偏移 + 数据）。接收端回 `ACK1 <cont>` 推进滑动窗口，丢片时发 `REQ1 <cont> <n>` 请求重传，窗口 `WIN = 1400*8`。

### 分析截图

```bash
python analyze_snap.py screenshots/alarm_snap.png
```

打印各元素的包围盒、是否越界、文本行分布——改 UI 排版时用它代替肉眼量像素。

### 模拟报警

```bash
python test_udp_alarm.py COM5 2000000 192.168.0.221 5662542512
```

报文格式：

```
CA1,<设备编号>,<事件>,<报警类型>,<级别>,<事件序号>,<离座阈值秒>,<久坐阈值分>
```

### 图标

```bash
python gen_icon.py                  # 手搓 PNG 并转成 LVGL C 数组
python dump_icon.py <src.c>         # 从 C 数组取样，验证 BGRA 顺序
```

`gen_icon.py` 不依赖 Pillow，只用 `zlib` + `struct` 直接写 PNG，再转 LVGL 的 `lv_img_dsc_t`。

---

## 编译与烧录

脚本里的 `IDF_PATH` / `IDF_TOOLS_PATH` / `PROJECT_DIR` 都是在我这台机器上的绝对路径，**换机器要改**：

```bash
export IDF_PATH="D:/ESP-IDF/v5.5.6/esp-idf"
export IDF_TOOLS_PATH="C:/Espressif/tools"
export IDF_PYTHON_ENV_PATH="C:/Espressif/tools/python/v5.5.6/venv"
PROJECT_DIR="D:/Downloads/ESP32-S3-Touch-AMOLED-2.06/examples/factory"
```

编译：

```bash
bash build_firmware.sh            # 增量
bash build_factory.sh full        # 全量，先 fullclean
bash build_dev.sh 4               # 直接 ninja -j 4，最省事
```

烧 app 分区（不动其它分区，日常迭代用这个）：

```bash
PORT=COM5 bash flash_app.sh
```

---

## 烧出厂整片固件

板子插 USB，确认串口（本例 COM5）：

```bash
esptool.py --chip esp32s3 --port COM5 erase_flash
esptool.py --chip esp32s3 --port COM5 write_flash 0x0 ESP32-S3-Touch-AMOLED-2.06_FactoryFull_20261205.bin
```

镜像：`16777216` 字节，SHA256 `25F28529081C87B2F23CDD02368E702CC22FE841D786D74C424C14B67106E0C3`。

烧录成功的判定（串口 2000000）：

```
I (1334) BrookesiaFirmware: [main.cpp:0225](app_main): Starting ESP32-S3-Touch-AMOLED-2.06 default firmware
I (1779) ESP32-S3-Touch-AMOLED-2.06: Backlight on
I (5765..6942) ... Found app / Installed app
I (7083) BrookesiaFirmware: [main.cpp:0401](app_main): Brookesia firmware is ready
```

屏幕依次是 WAVESHARE 启动页 + 进度条 → 带状态栏时钟的主界面，首次开机会提示配 Wi-Fi（Settings 应用）。

分区：`nvs 200K / nvs 840K / otadata 8K / phy_init 4K / model 0xF0000 / factory app 8M / storage spiffs 6M`。

---

## 说明

- 出厂固件来自上游 [`waveshareteam/ESP32-S3-Touch-AMOLED-2.06`](https://github.com/waveshareteam/ESP32-S3-Touch-AMOLED-2.06) @ `3de8684` 的 `examples/factory`（ESP-Brookesia 应用启动器 + 14 个内置应用），用 ESP-IDF v5.5.6 本地编译，**不是** `03_esp-brookesia` 那个只有 Squareline demo 的演示工程。
- `sdkconfig.defaults` 里 PSRAM / flash 的取值是实机调过的，别改。
- 截图是实机 COM5 抓的，串口单次上电 45 秒内 0 次重启、0 次 panic。
