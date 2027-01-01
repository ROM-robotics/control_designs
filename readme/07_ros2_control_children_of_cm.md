# $\color{#00c853}{\text{controller\_manager (100 Hz) ရဲ့ Children / Controllers နှင့် Frequency Design}}$

> **Note —** Current configuration သည် `controller_manager.update_rate: 100` **Hz** ($T_s = 10\,\text{ms}$) ဖြစ်ပြီး firmware Version 4 ရဲ့ 100 Hz telemetry နှင့် 1:1 coverage ဖြစ်သည်။
>
> အခြေခံ file များ — `bringup/config/diffbot_controllers.yaml`, `description/ros2_control/diffbot.ros2_control.xacro`, `controllers/gpio_controller.cpp`, `hardware/display.cpp`, `hardware/diffbot_system.cpp`, `hardware/include/.../stm32_comms.hpp`.

---

## $\color{red}{\text{1. လက်ရှိ Config (100 Hz)}}$

| Item | လက်ရှိတန်ဖိုး | ရင်းမြစ် |
| --- | --- | --- |
| `controller_manager.update_rate` | **100 Hz** ($T_s = 10$ ms) | `diffbot_controllers.yaml` |
| `joint_state_broadcaster` | Load လုပ်ထား; raw update 100 Hz → local `/joint_state_broadcaster/joint_states`; `topic_tools throttle` က `/joint_states` ကို **50 Hz** | `diffbot_controllers.yaml`, launch |
| `diffbot_base_controller` (`diff_drive_controller`) | Load လုပ်ထား; update 100 Hz | `diffbot_controllers.yaml` |
| `diffbot_base_controller.publish_rate` | **50 Hz** | `diffbot_controllers.yaml` |
| `gpio_controller` | Load လုပ်ထား; update 100 Hz (inherited); status IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz | `diffbot_controllers.yaml` |
| `cmd_vel` input | **50 Hz** (publisher/teleop side; doc example `--rate 50`) | `doc/userdoc.rst` |
| `cmd_vel_timeout` | 0.5 s | `diffbot_controllers.yaml` |
| `use_stamped_vel` | `false` (Twist) | `diffbot_controllers.yaml` |
| Hardware `device` / `baud_rate` | `/dev/ROBOTCOM` / **460800** | `diffbot.ros2_control.xacro` |
| Hardware `timeout_ms` | **3 ms** (data read) | `diffbot.ros2_control.xacro` |
| Hardware `handshake_timeout_ms` | **1000 ms** (`ROM_ACK` handshake) | `diffbot.ros2_control.xacro` |
| Protocol 2 | `PC_DATA` 32 B, `MCU_DATA` 72 B, 460800 8N1 | `rom_communication.h`, `stm32_comms.hpp` |
| MCU firmware | **100 Hz** (TIM9 scheduler, IMU 100 Hz @ 400 kHz, telemetry 100 Hz) | firmware Version 4 / package README |

### $\color{cyan}{\text{သစ်ပင် / Communication ဖွဲ့စည်းပုံ}}$

```mermaid
flowchart LR
    subgraph CM["ros2_control_node — /controller_manager · 100 Hz"]
        LOOP["Control loop · 10 ms\nread → controllers update → write"]
        JSB["joint_state_broadcaster"]
        DDC["diffbot_base_controller\n(DiffDriveController)"]
        GC["gpio_controller\n(GPIOController)"]
        HW["ROMDynamicsStm32Hardware\n(SystemInterface)"]
        LOOP --> JSB
        LOOP --> DDC
        LOOP --> GC
        LOOP --> HW
    end

    subgraph EXT["သီးခြား nodes / consumers"]
        RSP["robot_state_publisher"]
        TUI["rom_display (TUI)"]
        RVIZ["rviz2"]
        NAV["Nav2 / teleop"]
        SP["spawner (one-shot)"]
    end

    MCU["STM32F4\n100 Hz · Protocol 2\n/dev/ROBOTCOM @ 460800"]

    JSB -->|"/joint_states · 50 Hz (throttled)"| RSP
    JSB -->|"/joint_states · 50 Hz (throttled)"| TUI
    DDC -->|"/diffbot_base_controller/odom · 50 Hz"| TUI
    DDC -->|"/diffbot_base_controller/odom · 50 Hz"| NAV
    DDC -->|"/tf odom→base_footprint · 50 Hz"| NAV
    GC -->|"IO/power 1 Hz · safety 10 Hz · IMU 100 Hz"| TUI
    RSP -->|"/tf · ~50 Hz"| NAV
    NAV -->|"/cmd_vel · 50 Hz"| DDC
    NAV -->|"gpio command · event"| GC
    HW <-->|"UART 460800 · PC 100 Hz / MCU 100 Hz"| MCU
    SP -. "lifecycle services (event)" .-> CM

    style LOOP fill:#C2C3FF,stroke:#2B2579,color:#242220,stroke-width:2px
    style JSB fill:#C8E6C9,stroke:#1B5E20,color:#242220
    style DDC fill:#BBDEFB,stroke:#1565C0,color:#242220
    style GC fill:#FFE0B2,stroke:#E65100,color:#242220
    style HW fill:#F3E5F5,stroke:#6A1B9A,color:#242220
    style MCU fill:#FFCDD2,stroke:#B71C1C,color:#242220
    style RSP fill:#E1F5FE,stroke:#0277BD,color:#242220
    style TUI fill:#FEFEFE,stroke:#94A3B8,color:#242220
    style RVIZ fill:#FEFEFE,stroke:#94A3B8,color:#242220
    style NAV fill:#DDF3D5,stroke:#2E7D32,color:#242220
    style SP fill:#F3E5F5,stroke:#6A1B9A,color:#242220
```

> **အရေးကြီး —** `joint_state_broadcaster`, `diffbot_base_controller`, `gpio_controller` တို့သည် သီးခြား executable/node များမဟုတ်ဘဲ `controller_manager` က load/activate လုပ်ထားသော **controller plugins** များဖြစ်ပြီး `update()` ကို CM control loop တစ်ခုတည်းထဲမှာ အစဉ်လိုက်ခေါ်သည်။ Topic namespace များက controller အမည် (`~/` → `/gpio_controller/...`, `/diffbot_base_controller/...`) အတိုင်းဖြစ်သည်။

---

## $\color{red}{\text{2. Controller တစ်ခုစီရဲ့ Publish / Subscribe}}$

### $\color{cyan}{\text{2.1 joint\_state\_broadcaster}}$

| အမျိုးအစား | Topic / Interface | Message | Frequency (CM 100 Hz တွင်) | ရင်းမြစ် |
| --- | --- | --- | --- | --- |
| Publish (raw / local) | `/joint_state_broadcaster/joint_states` (`use_local_topics: true`) | `sensor_msgs/msg/JointState` | **100 Hz** (update တိုင်း) | `joint_state_broadcaster` standard |
| Publish (throttled) | `/joint_states` | `sensor_msgs/msg/JointState` | **50 Hz** | `topic_tools throttle messages ... 50.0 /joint_states` |
| State interface | `left_wheel_joint`, `right_wheel_joint` position/velocity | — | 100 Hz read | `diffbot.ros2_control.xacro` |

- Joint အရေအတွက် ၂ ခုသာဖြစ်သဖြင့် message size ငယ်သည်။ Standard JSB မှာ `publish_rate` parameter မရှိသဖြင့် raw publish သည် update တိုင်း 100 Hz ဖြစ်သည်။ `use_local_topics: true` ဖြင့် local topic ကို 100 Hz ထုတ်ပြီး launch ထဲက `topic_tools throttle` က `/joint_states` ကို **50 Hz** သာ ဖြန့်သည်။
- Mobile robot outer motion bandwidth 0.5–2 Hz အတွက် 20–50 Hz သည် သင့်တော်ပြီး 100 Hz raw local load ကို consumer 50 Hz သို့ လျှော့ပေးသည်။

### $\color{cyan}{\text{2.2 diffbot\_base\_controller (DiffDriveController)}}$

| အမျိုးအစား | Topic / Interface | Message | Frequency (CM 100 Hz တွင်) | မှတ်ချက် |
| --- | --- | --- | --- | --- |
| Subscribe | `/cmd_vel` (controller-relative `/diffbot_base_controller/cmd_vel_unstamped`; launch/remap က `/cmd_vel`) | `geometry_msgs/msg/Twist` (`use_stamped_vel: false`) | Event-driven — teleop/Nav2 ပို့သည့်အတိုင်း; **50 Hz** convention | Callback ရောက်တိုင်း နောက်ဆုံး command ကို သိမ်း; hardware ဆီကို နောက် `update()` (≤10 ms) တွင် ရေး |
| Publish | `/diffbot_base_controller/odom` | `nav_msgs/msg/Odometry` | **50 Hz** (`publish_rate: 50.0`) | Odometry integration က `update()` 100 Hz တွင် လုပ်ပြီး publish ကို 50 Hz သာ ထုတ်သည် |
| Publish | `/tf` — `odom` → `base_footprint` | `tf2_msgs/msg/TFMessage` | **50 Hz** (`enable_odom_tf: true`) | `publish_rate` အတိုင်း |
| Command interface | left/right wheel velocity (rad/s) | — | 100 Hz write | Hardware `write()` က RPM သို့ပြောင်းပြီး `PC_DATA` ထဲထည့်သည် |
| State interface | wheel position/velocity | — | 100 Hz read | `MCU_DATA` မှ encoder/RPM |

- `publish_rate` သည် CM update rate ထက် မမြန်နိုင်ပါ — publish ကို `update()` ထဲကနေသာ လုပ်သောကြောင့်ဖြစ်သည်။ လက်ရှိ 50 Hz သည် 100 Hz CM ရဲ့ တစ်ဝက်ဖြစ်သည်။

### $\color{cyan}{\text{2.3 gpio\_controller (GPIOController)}}$

**Publish — 20 status topics, group decimation ⇒ 263 messages/s at CM 100 Hz**

| Group | Parameter | Topics | Message | Frequency |
| --- | --- | --- | --- | --- |
| IO | `io_status_publish_rate_hz` | `/gpio_controller/led1..4/status`, `gpio1..4/status`, `adc1..2/status` (10) | `std_msgs/msg/Float32` | **1 Hz** |
| Power | `power_status_publish_rate_hz` | `/gpio_controller/temperature/status`, `volt/status`, `ampere/status` (3) | `std_msgs/msg/Float32` | **1 Hz** |
| Safety | `safety_status_publish_rate_hz` | `/gpio_controller/estop/status`, `shutdown/status`, `bump/status`, `cliff/status`, `ir/status` (5) | `std_msgs/msg/Float32` | **10 Hz** |
| IMU | `imu_status_publish_rate_hz` | `/gpio_controller/yaw_velocity/status`, `yaw_heading/status` (2) | `std_msgs/msg/Float32` | **100 Hz** |

**Subscribe — 12 command topics (event-driven)**

`/gpio_controller/{led1..4, gpio1..4, adc1, adc2, estop, shutdown}/command` — `std_msgs/msg/Float32`။ Callback ရောက်တိုင်း shared pointer ကို update လုပ်ပြီး နောက် `update()` (≤10 ms) တွင် `command_interfaces_` ထဲသို့ ရေးသည်; hardware `write()` က `PC_DATA` ထဲထည့်ပြီး 100 Hz ဖြင့် STM32 ဆီပို့သည်။

> **Decimation ကို `GPIOController::update()` ထဲတွင် ထည့်ထားသည်** — `io_status_publish_rate_hz = 1.0`, `power_status_publish_rate_hz = 1.0`, `safety_status_publish_rate_hz = 10.0`, `imu_status_publish_rate_hz = 100.0` ဖြင့် `is_periodic_publish_due()` က group တစ်ခုချင်းစီကို throttle လုပ်သည်။ Publish သည် `update()` ထဲကသာဖြစ်သဖြင့် configured rate သည် CM update rate ထက် မမြန်နိုင်ပါ (natural cap = CM rate)။ CM 100 Hz တွင် 10 × 1 + 3 × 1 + 5 × 10 + 2 × 100 = **263 msg/s** ဖြစ်သည်။

#### GPIO topic များအတွက် Frequency ခန့်မှန်းချက်

| Topic group | သဘာဝ / လိုအပ်ချက် | Min (theory) | Recommended | Max (CM limit) | လက်ရှိ configured |
| --- | --- | --- | --- | --- | --- |
| LED/GPIO/ADC status (10) | ON/OFF + ADC state; လူကြည့် / logic အသုံး | 1–5 Hz (state change) | **5–20 Hz** | 50 Hz (practical) | **1 Hz** |
| temperature/volt/ampere (3) | နှေးသော sensor; thermal/power monitor | 1–5 Hz | **5–10 Hz** | 50 Hz | **1 Hz** |
| estop/shutdown/bump/cliff/ir (5) | Reactive safety / obstacle; latency ပိုအရေးကြီး | 20 Hz (50 ms latency) | **20–50 Hz** | 100 Hz (CM) | **10 Hz** |
| yaw_velocity/yaw_heading (2) | IMU; display သာ ဆိုရင် 5–10 Hz; navigation/EKF သုံးရင် 50–100 Hz | 20–50 Hz (EKF) | **50–100 Hz** | 100 Hz | **100 Hz** |
| command 12 topics | Event-driven; toggle/command တစ်ခါပို့ | 0 (on-change) | **1–10 Hz** (or event) | 100 Hz (CM) | Event |

- ရွေးထားသော **IO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz** သည် DDS/CPU/TUI load ကို 2,000 msg/s (20 × 100 Hz) မှ 263 msg/s သို့ လျှော့ချပြီး CM 100 Hz update rate ကို မထိခိုက်စေပါ။
- Safety (estop/shutdown/bump/cliff/ir) ရဲ့ hard real-time protection ကို STM32 firmware 100 Hz loop နှင့် unified safety cutoff က လုပ်ထားသင့်သည်; ROS topic က monitoring/secondary reaction အတွက်သာ ဖြစ်သည်။

---

## $\color{red}{\text{3. Hardware Interface — Topic မဟုတ်သော် Communication}}$

`ROMDynamicsStm32Hardware` (SystemInterface) ကို CM က control loop တိုင်း ခေါ်သည် —

| Operation | Frequency | Data | Wire time @ 460800 8N1 | မှတ်ချက် |
| --- | --- | --- | --- | --- |
| `read()` (MCU → PC) | **100 Hz** | `MCU_DATA` 72 B | **1.562 ms** | Checksum စစ်၊ frame ရှာ; `rx_buffer_` 4 frames (288 B) |
| Controllers `update()` | **100 Hz** | — | — | JSB, diffbot, gpio အစဉ်လိုက် |
| `write()` (PC → MCU) | **100 Hz** | `PC_DATA` 32 B | **0.694 ms** | Wheel RPM + GPIO/estop command + checksum |
| Sequential wire (MCU+PC) | 100 Hz | 104 B | **2.257 ms** | Period 10 ms ရဲ့ 22.57% |
| Wire + overhead 1 ms | 100 Hz | — | **3.257 ms** | Period ရဲ့ 32.57%; slack 6.743 ms (67.43%) |

- 100 Hz Protocol 2 coverage 100% ရဖို့ default budget (overhead 1 ms, reserve 20%) အရ min baud **148,571.4 bps** → lowest standard **230400 bps** ဖြစ်သည်။ Current config က margin အတွက် **460800 bps** ကို သုံးသည်။ (အသေးစိတ် — `scripts/readme/04_mcu_to_cm_freq.md` / `mcu_to_cm_freq.py`)
- 460800 တွင် theoretical sequential exchange အများဆုံး $1000/2.257 \approx 443$ Hz; သို့သော် overhead/reserve ထည့်တွက်လျှင် reachable CM max ≈ **379.9 Hz** ဖြစ်ပြီး 100 Hz မှာ 32.57% သာသုံးသည်။
- Timeout ကို ခွဲထားပြီးဖြစ်သည် — data read အတွက် `timeout_ms = 3 ms` ကို `read_values()`/`read_msg()` မှာ သုံးပြီး handshake `ROM_ACK` အတွက် `handshake_timeout_ms = 1000 ms` ကို `send_msg()` ၏ `ReadLine()` မှာ သုံးသည်။

---

## $\color{red}{\text{4. controller\_manager Node ကိုယ်တိုင် Publish / Subscribe / Service}}$

`ros2_control_node` ရဲ့ controller_manager ကိုယ်တိုင်သည် sensor/odom topic များကို publish မလုပ်ပါ။ ၎င်းရဲ့ ROS interface များမှာ —

| Interface | သဘာဝ | Frequency | အသေးစိတ် |
| --- | --- | --- | --- |
| Control loop (internal) | Periodic | **100 Hz** | `read()` → all controllers `update()` → `write()` |
| Lifecycle services | Service (event) | 0 Hz periodic | spawner/launch ခေါ်မှသာ |
| Introspection services | Service (event) | 0 Hz periodic | `ros2 control list_controllers` စသည်ဖြင့် ခေါ်မှသာ |
| Hardware state service | Service (event) | 0 Hz periodic | Lifecycle transition အတွက် |
| Parameters (`update_rate`, controller params) | Parameter events | Event | Startup / runtime set လုပ်မှသာ |
| `/robot_description` (topic) | Transient local | 1× / latched | `robot_state_publisher`; CM က parameter/description ဖြင့်လည်း ရယူနိုင်သည် |
| Log throttle (`RCLCPP_*_THROTTLE`, 5000 ms) | Log only | 5 s | Loop rate မဟုတ်ပါ |

> **အကျဉ်း —** CM ကိုယ်တိုင်ရဲ့ periodic communication သည် **100 Hz control loop တစ်ခုတည်း** ဖြစ်သည်။ Service/parameter များသည် event-driven ဖြစ်ပြီး periodic frequency မရှိပါ။

---

## $\color{red}{\text{5. CM နှင့် တွဲဖက်ဆက်စပ်‌သော သီးခြား Nodes}}$

| Node / Process | CM ရဲ့ child လား? | Publish | Subscribe | Frequency |
| --- | --- | --- | --- | --- |
| **`robot_state_publisher`** | မဟုတ် (သီးခြား node) | `/tf`, `/tf_static` | `/joint_states` (50 Hz) | `/tf` ≈ **50 Hz**; `/tf_static` 1× |
| **`rom_display`** (`display.cpp`) | မဟုတ် | — | gpio status (263 msg/s) + odom (50 Hz) + `/joint_states` (50 Hz) = **22 subscriptions, ~363 msg/s** | ROS spin poll 5 ms (~200 Hz); ncurses render **10 Hz** |
| **`rviz2`** | မဟုတ် | — | TF, odom, joint states | ကိုယ်ပိုင် render (~10–30 Hz) |
| **`spawner`** | မဟုတ် (one-shot process) | — | service calls to `/controller_manager` | Event / one-shot |
| **Nav2 / teleop / mobile app** | မဟုတ် | `/cmd_vel`, gpio commands | odom, TF, `/joint_states` | cmd_vel **50 Hz** |
| **STM32 firmware** | Hardware | `MCU_DATA` 72 B | `PC_DATA` 32 B | **100 Hz** |

- `robot_state_publisher` သည် `/joint_states` ရောက်တိုင်း URDF link TF များကို republish လုပ်သဖြင့် 50 Hz `/joint_states` ⇒ ~50 Hz `/tf` ဖြစ်သည်။
- `rom_display` က render 10 Hz သာ လုပ်ပြီး subscription load ကို GPIO decimation (263 msg/s) နှင့် JSB throttle (50 Hz) ဖြင့် ~363 msg/s သို့ လျှော့ချထားသည်။

---

## $\color{red}{\text{6. Frequency Theory အရ အနိမ့်ဆုံး / အမြင့်ဆုံး / အကြံပြုတန်ဖိုးများ}}$

### $\color{cyan}{\text{အခြေခံ ပုံသေနည်းများ}}$

1. **Nyquist** — $f_s > 2 f_{max}$ (necessary condition သာ)
2. **Control / sampling guideline** — $f_s \ge (10 \sim 20) f_{BW}$။ 100 Hz CM သည် $f_{BW} \le 5 \sim 10$ Hz; 50 Hz publish သည် $f_{BW} \le 2.5 \sim 5$ Hz
3. **Latency trade-off** — period 10 ms (100 Hz) = max 10 ms; 20 ms (50 Hz) = 20 ms; 100 ms (10 Hz) = 100 ms
4. **Link limit** — 100 Hz CM + Protocol 2 (104 B sequential) အတွက် budget min **148,571.4 bps** → 230400 bps; 460800 မှာ overhead/reserve ဖြင့် reachable CM max ≈ **379.9 Hz** ဖြစ်ပြီး 100 Hz သည် 32.57% သုံးသည်

### $\color{cyan}{\text{Summary Table}}$

| Item / Topic | လက်ရှိ (CM 100 Hz) | Theory min | Recommended | Max (practical / CM limit) | မှတ်ချက် |
| --- | --- | --- | --- | --- | --- |
| CM control loop | **100 Hz** | 20–50 Hz (mobile outer loop) | **50–100 Hz** | 100 Hz (CM config) | Firmware 100 Hz နှင့် 1:1 |
| `/joint_states` | 50 Hz (throttled; raw local 100 Hz) | 10–20 Hz | **20–50 Hz** | 100 Hz | `use_local_topics: true` + throttle 50 |
| `/diffbot_base_controller/odom` | **50 Hz** | 10–20 Hz | **20–50 Hz** | 100 Hz | `publish_rate: 50.0` |
| `/tf` odom→base_footprint | **50 Hz** | 10–20 Hz | **20–50 Hz** | 100 Hz | `enable_odom_tf: true` |
| `/tf` (robot_state_publisher) | ~50 Hz | 10–20 Hz | **20–50 Hz** | 100 Hz | `/joint_states` 50 Hz rate အတိုင်း |
| `/cmd_vel` (subscribe) | 50 Hz | >2 Hz (0.5 s timeout) | **20–50 Hz** | 100 Hz | Event-driven callback |
| GPIO IO status (10) | 1 Hz × 10 | 1–5 Hz | 5–20 Hz | 50 Hz | `io_status_publish_rate_hz: 1.0` |
| GPIO power status (3) | 1 Hz × 3 | 1–5 Hz | 5–10 Hz | 50 Hz | `power_status_publish_rate_hz: 1.0` |
| GPIO safety status (5) | 10 Hz × 5 | 20 Hz | 20–50 Hz | 100 Hz | `safety_status_publish_rate_hz: 10.0` |
| GPIO IMU status (2) | 100 Hz × 2 | 20–50 Hz (EKF) | 50–100 Hz | 100 Hz | `imu_status_publish_rate_hz: 100.0` |
| GPIO command (12) | Event-driven | 0 Hz (on-change) | 1–10 Hz or event | 100 Hz | Applied next write() |
| MCU→PC `MCU_DATA` | **100 Hz** | 100 Hz (firmware loop) | **100 Hz** | 640 Hz one-way @ 460800 | 72 B; 1.562 ms |
| PC→MCU `PC_DATA` | **100 Hz** | 100 Hz | **100 Hz** | 1,440 Hz one-way @ 460800 | 32 B; 0.694 ms |
| `rom_display` | render 10 Hz; subs ~363 msg/s | 1–2 Hz | 5–10 Hz render | 10–20 Hz UI | GPIO decimation + JSB throttle |
| CM services / spawner | Event | 0 Hz periodic | Event | — | startup/lifecycle only |
| `/robot_description` | Latched 1× | 1× | 1× | 1× | transient local |

### $\color{cyan}{\text{အကြံပြုသော Configuration (CM 100 Hz)}}$

1. **Control loop 100 Hz** — firmware Version 4 TIM9 100 Hz နှင့် 1:1 coverage။
2. **`diffbot_base_controller.publish_rate: 50.0`** — odom/TF အတွက် သင့်တော်။
3. **`/cmd_vel`: 50 Hz** — 100 Hz မလိုပါ; `cmd_vel_timeout: 0.5` ဆက်ထားပါ။
4. **`joint_state_broadcaster`:** `use_local_topics: true` + throttle 50 Hz။
5. **`gpio_controller` status 20 topics:** group-wise decimation —
   - IO: **1 Hz** (`io_status_publish_rate_hz`)
   - Power: **1 Hz** (`power_status_publish_rate_hz`)
   - Safety: **10 Hz** (`safety_status_publish_rate_hz`)
   - IMU: **100 Hz** (`imu_status_publish_rate_hz`)
6. **TUI (`rom_display`)** — render 10 Hz; subscription load ~363 msg/s။
7. **Timeout ခွဲထားပြီး** — data `timeout_ms = 3 ms`, handshake `ROM_ACK` အတွက် `handshake_timeout_ms = 1000 ms`။

---

## $\color{red}{\text{References}}$

- [ROS 2 Control Frequency နှင့် Time Extraction](03_ros2_control.md)
- [ROS 2 Control Q&A — 100 Hz, diffbot, Protocol 2, Timeout, Script](04_ros2_control_qa.md)
- [STM32 → Controller Manager Frequency Design](../scripts/readme/04_mcu_to_cm_freq.md)
- [`scripts/mcu_to_cm_freq.py`](../scripts/mcu_to_cm_freq.py)
- [`diffbot_controllers.yaml`](cpp_sample/stm32f4_system_interface_gpio/bringup/config/diffbot_controllers.yaml)
- [`diffbot.ros2_control.xacro`](cpp_sample/stm32f4_system_interface_gpio/description/ros2_control/diffbot.ros2_control.xacro)
- [`gpio_controller.cpp`](cpp_sample/stm32f4_system_interface_gpio/controllers/gpio_controller.cpp)
- [`display.cpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/display.cpp)
- [`diffbot_system.cpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/diffbot_system.cpp)
- [`stm32_comms.hpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp)
- [Package README](cpp_sample/stm32f4_system_interface_gpio/README.md)
