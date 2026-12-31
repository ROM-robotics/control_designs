# $\color{#00c853}{\text{controller\_manager (200 Hz) ရဲ့ Children / Controllers နှင့် Frequency Design}}$

> **Note —** မေးခွန်းထဲက "200 MHz" ကို လက်ရှိ config ဖြစ်တဲ့ `controller_manager.update_rate: 200` **Hz** ($T_s = 5\,\text{ms}$) အဖြစ် အနက်ဖွင့်ထားပါတယ်။ 200 MHz ဆိုသည်မှာ 5 ns period ဖြစ်ပြီး ROS 2 / DDS / UART နဲ့ လုံးဝမဖြစ်နိုင်ပါ။
>
> အခြေခံ file များ — `bringup/config/diffbot_controllers.yaml`, `description/ros2_control/diffbot.ros2_control.xacro`, `controllers/gpio_controller.cpp`, `hardware/display.cpp`, `hardware/diffbot_system.cpp`, `hardware/include/.../stm32_comms.hpp`.

---

## $\color{red}{\text{1. လက်ရှိ Config (200 Hz)}}$

| Item | လက်ရှိတန်ဖိုး | ရင်းမြစ် |
| --- | --- | --- |
| `controller_manager.update_rate` | **200 Hz** ($T_s = 5$ ms) | `diffbot_controllers.yaml:3` |
| `joint_state_broadcaster` | Load လုပ်ထား; raw update 200 Hz → local `/joint_state_broadcaster/joint_states`; `topic_tools throttle` က `/joint_states` ကို **50 Hz** | `diffbot_controllers.yaml`, launch |
| `diffbot_base_controller` (`diff_drive_controller`) | Load လုပ်ထား; update 200 Hz | `diffbot_controllers.yaml` |
| `diffbot_base_controller.publish_rate` | **50 Hz** | `diffbot_controllers.yaml:33` |
| `gpio_controller` | Load လုပ်ထား; update 200 Hz; status slow 1 Hz / safety 10 Hz / yaw 100 Hz | `diffbot_controllers.yaml:70-72` |
| `cmd_vel` input | **50 Hz** (publisher/teleop side; doc example `--rate 50`) | `doc/userdoc.rst:85` |
| `cmd_vel_timeout` | 0.5 s | `diffbot_controllers.yaml:42` |
| `use_stamped_vel` | `false` (Twist) | `diffbot_controllers.yaml:44` |
| Hardware `baud_rate` | **460800** | `diffbot.ros2_control.xacro` |
| Hardware `timeout_ms` | **3 ms** (data read, 3–5 ms range) | `diffbot.ros2_control.xacro` |
| Hardware `handshake_timeout_ms` | **1000 ms** (`ROM_ACK` handshake) | `diffbot.ros2_control.xacro` |
| Protocol 2 | `PC_DATA` 32 B, `MCU_DATA` 72 B, 460800 8N1 | `rom_communication.h`, `stm32_comms.hpp` |
| MCU firmware | 200 Hz (README/design အရ) | `hardware/include/.../README.md` |

### $\color{cyan}{\text{သစ်ပင် / Communication ဖွဲ့စည်းပုံ}}$

```mermaid
flowchart LR
    subgraph CM["ros2_control_node — /controller_manager · 200 Hz"]
        LOOP["Control loop · 5 ms\nread → controllers update → write"]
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

    MCU["STM32F4\n200 Hz · Protocol 2"]

    JSB -->|"/joint_states · 50 Hz (throttled)"| RSP
    JSB -->|"/joint_states · 50 Hz (throttled)"| TUI
    DDC -->|"/diffbot_base_controller/odom · 50 Hz"| TUI
    DDC -->|"/diffbot_base_controller/odom · 50 Hz"| NAV
    DDC -->|"/tf odom→base_footprint · 50 Hz"| NAV
    GC -->|"slow 1 Hz / safety 10 Hz / yaw 100 Hz"| TUI
    RSP -->|"/tf · ~50 Hz"| NAV
    NAV -->|"/cmd_vel · 50 Hz"| DDC
    NAV -->|"gpio command · event"| GC
    HW <-->|"UART 460800 · PC 200 Hz / MCU 200 Hz"| MCU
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

> **အရေးကြီး —** `joint_state_broadcaster`, `diffbot_base_controller`, `gpio_controller` တို့သည် သီးခြား executable/node များအဖြစ် မဟုတ်ဘဲ `controller_manager` က load/activate လုပ်ထားသော **controller plugins** များဖြစ်ပြီး `update()` ကို CM control loop တစ်ခုတည်းထဲမှာ အစဉ်လိုက်ခေါ်သည်။ Topic namespace များက controller အမည် (`~/` → `/gpio_controller/...`, `/diffbot_base_controller/...`) အတိုင်းဖြစ်သည်။ `ros2 node list` မှာ controller များ သီးခြား node အဖြစ်မြင်ရမရမှာ ROS 2 distro / ros2_control version ပေါ်မူတည်နိုင်သည်။

---

## $\color{red}{\text{2. Controller တစ်ခုစီရဲ့ Publish / Subscribe}}$

### $\color{cyan}{\text{2.1 joint\_state\_broadcaster}}$

| အမျိုးအစား | Topic / Interface | Message | Frequency (CM 200 Hz တွင်) | ရင်းမြစ် |
| --- | --- | --- | --- | --- |
| Publish (raw / local) | `/joint_state_broadcaster/joint_states` (`use_local_topics: true`) | `sensor_msgs/msg/JointState` | **200 Hz** (update တိုင်း) | `joint_state_broadcaster` standard; `use_local_topics: true` |
| Publish (throttled) | `/joint_states` | `sensor_msgs/msg/JointState` | **50 Hz** | `topic_tools throttle messages ... 50.0 /joint_states` |
| Subscribe | — | — | — | Hardware state interface မှတိုက်ရိုက်ဖတ်သည် |
| State interface | `left_wheel_joint`, `right_wheel_joint` position/velocity | — | 200 Hz read | `diffbot.ros2_control.xacro` |

- Joint အရေအတွက် ၂ ခုသာဖြစ်သဖြင့် message size ငယ်သည်။ Standard JSB မှာ `publish_rate` parameter မရှိသဖြင့် raw publish သည် update တိုင်း 200 Hz ဖြစ်သည်။ `use_local_topics: true` ဖြင့် local topic သို့ ထုတ်ပြီး launch ထဲက `topic_tools throttle` က `/joint_states` ကို **50 Hz** သာ ဖြန့်သည်။
- **Theory —** Mobile robot wheel/odom state ကို visualization/TF/Nav2 အတွက်သုံးလျှင် Nyquist အနိမ့်ဆုံး $2 f_{max}$ ထက် များစွာပိုသော $10 \sim 20 \times f_{BW}$ ကိုယူသည်။ Outer motion bandwidth 0.5–2 Hz ဆိုလျှင် **10–20 Hz (min)**, **20–50 Hz (recommended)**, **200 Hz (CM အများဆုံး)** ဖြစ်သည်။ Consumer များဆီ **50 Hz** သည် လိုအပ်ချက်နှင့် ကိုက်ညီပြီး 200 Hz raw load ကို လျှော့ပေးသည်။

### $\color{cyan}{\text{2.2 diffbot\_base\_controller (DiffDriveController)}}$

| အမျိုးအစား | Topic / Interface | Message | Frequency (CM 200 Hz တွင်) | မှတ်ချက် |
| --- | --- | --- | --- | --- |
| Subscribe | `/cmd_vel` (config အရ controller-relative `/diffbot_base_controller/cmd_vel_unstamped`; launch/remap က `/cmd_vel` ကို ညွှန်းသည်) | `geometry_msgs/msg/Twist` (`use_stamped_vel: false`) | **Event-driven** — teleop/Nav2 ပို့သည့်အတိုင်း; **50 Hz** convention (doc example `--rate 50`) | Callback ရောက်တိုင်း နောက်ဆုံး command ကို သိမ်း; hardware ဆီကို နောက် `update()` (≤5 ms) တွင် ရေး |
| Publish | `/diffbot_base_controller/odom` | `nav_msgs/msg/Odometry` | **50 Hz** (`publish_rate: 50.0`) | Odometry integration က `update()` 200 Hz တွင် လုပ်ပြီး publish ကို 50 Hz သာ ထုတ်သည် |
| Publish | `/tf` — `odom` → `base_footprint` | `tf2_msgs/msg/TFMessage` | **50 Hz** (`publish_rate` အတိုင်း; `enable_odom_tf: true`) | TF broadcaster မှတစ်ဆင့် |
| Command interface | left/right wheel velocity (rad/s) | — | 200 Hz write | Hardware `write()` က RPM သို့ပြောင်းပြီး `PC_DATA` ထဲထည့်သည် |
| State interface | wheel position/velocity | — | 200 Hz read | `MCU_DATA` မှ encoder/RPM |

- `publish_rate` သည် CM update rate ထက် မမြန်နိုင်ပါ — publish ကို `update()` ထဲကနေသာ လုပ်သောကြောင့်ဖြစ်သည်။ လက်ရှိ 50 Hz သည် 200 Hz CM ရဲ့ ¼ ဖြစ်သည်။
- **Theory —** Odometry/TF ကို Nav2/EKF/AMCL က သုံးသည်။ Typical outer localization loop က 10–30 Hz ဖြစ်ပြီး guideline $10 \sim 20 \times f_{BW}$ အရ **min 10–20 Hz**, **recommended 20–50 Hz**, **max 100–200 Hz** (CM အများဆုံး၊ သို့သော် DDS/TF load များ) ဖြစ်သည်။ လက်ရှိ **50 Hz သည် သင့်တော်သည်**။
- **`/cmd_vel` —** `cmd_vel_timeout = 0.5 s` ဖြစ်သဖြင့် အနိမ့်ဆုံး message rate က timeout မဖြစ်ရန် $> 2$ Hz လိုသည် (လက်တွေ့ 5–10 Hz အနိမ့်ဆုံး); ချောမွေ့သော outer control အတွက် **20–50 Hz recommended**, **max 100–200 Hz** (200 Hz ပို့လျှင်လည်း controller က 200 Hz တွင် သုံးနိုင်သော်လည်း မလိုအပ်ပါ — doc example ကို 50 Hz သို့ ပြောင်းထားသည်)။

### $\color{cyan}{\text{2.3 gpio\_controller (GPIOController)}}$

**Publish — 20 status topics, group decimation ⇒ 263 messages/s at CM 200 Hz**

| Group | Topics | Message | Frequency |
| --- | --- | --- | --- |
| LEDs / GPIO | `/gpio_controller/led1..4/status`, `/gpio_controller/gpio1..4/status` (8) | `std_msgs/msg/Float32` | **1 Hz** (slow) |
| ADC / Sensors / Power | `/gpio_controller/adc1..2/status`, `temperature/status`, `volt/status`, `ampere/status` (5) | `std_msgs/msg/Float32` | **1 Hz** (slow) |
| Safety | `/gpio_controller/estop/status`, `shutdown/status`, `bump/status`, `cliff/status`, `ir/status` (5) | `std_msgs/msg/Float32` | **10 Hz** (safety) |
| IMU | `/gpio_controller/yaw_velocity/status`, `yaw_heading/status` (2) | `std_msgs/msg/Float32` | **100 Hz** (yaw) |

**Subscribe — 12 command topics (event-driven)**

`/gpio_controller/{led1..4, gpio1..4, adc1, adc2, estop, shutdown}/command` — `std_msgs/msg/Float32`။ Callback ရောက်တိုင်း shared pointer ကို update လုပ်ပြီး နောက် `update()` (≤5 ms) တွင် `command_interfaces_` ထဲသို့ ရေးသည်; hardware `write()` က `PC_DATA` ထဲထည့်ပြီး 200 Hz ဖြင့် STM32 ဆီပို့သည်။

> **Decimation ကို `GPIOController::update()` ထဲတွင် ထည့်ထားသည်** — `slow_status_publish_rate_hz` = 1.0, `safety_status_publish_rate_hz` = 10.0, `yaw_status_publish_rate_hz` = 100.0 ဖြင့် `is_periodic_publish_due()` က group တစ်ခုချင်းစီကို throttle လုပ်သည်။ Publish သည် `update()` ထဲကသာဖြစ်သဖြင့် configured rate သည် CM update rate ထက် မမြန်နိုင်ပါ (natural cap = CM rate)။ CM 200 Hz တွင် 13 × 1 + 5 × 10 + 2 × 100 = **263 msg/s** ဖြစ်သည်။

#### GPIO topic များအတွက် Theory အရ Frequency ခန့်မှန်းချက်

| Topic group | သဘာဝ / လိုအပ်ချက် | Min (theory) | Recommended | Max (CM limit) | လက်ရှိ configured |
| --- | --- | --- | --- | --- | --- |
| LED/GPIO status (8) | ON/OFF state; လူကြည့် / logic အသုံး | 1–5 Hz (state change) | **5–20 Hz** | 50 Hz (practical) | **1 Hz** |
| ADC, temp, volt, ampere (5) | နှေး sensor; filter/thermal/power monitor | 1–5 Hz | **5–20 Hz** | 50 Hz | **1 Hz** |
| bump, cliff, ir, estop, shutdown (5) | Reactive safety / obstacle; latency ပိုအရေးကြီး | 20 Hz (50 ms latency) | **20–50 Hz** | 100 Hz (practical); 200 Hz CM limit | **10 Hz** |
| yaw_velocity, yaw_heading (2) | IMU; display သာ ဆိုရင် 5–10 Hz; navigation/EKF သုံးရင် 50–100 Hz | 20–50 Hz (EKF) | **50–100 Hz** | 200 Hz | **100 Hz** |
| command 12 topics | Event-driven; toggle/command တစ်ခါပို့ | 0 (on-change) | **1–10 Hz** (or event) | 200 Hz (CM) | Event |

- ရွေးထားသော **slow 1 Hz / safety 10 Hz / yaw 100 Hz** သည် DDS/CPU/TUI load ကို 4,000 msg/s မှ 263 msg/s သို့ လျှော့ချပြီး CM 200 Hz update rate ကို မထိခိုက်စေပါ။ Configured rate များသည် CM rate ထက် မကျော်နိုင်ပါ။
- Safety (bump/cliff/ir) ရဲ့ hard real-time protection ကို STM32 firmware က control loop (200 Hz) မှာ လုပ်ထားသင့်သည်; ROS topic က monitoring/secondary reaction အတွက်သာ ဖြစ်သည်။

---

## $\color{red}{\text{3. Hardware Interface — Topic မဟုတ်သော် Communication}}$

`ROMDynamicsStm32Hardware` (SystemInterface) ကို CM က control loop တိုင်း ခေါ်သည် —

| Operation | Frequency | Data | Wire time @ 460800 8N1 | မှတ်ချက် |
| --- | --- | --- | --- | --- |
| `read()` (MCU → PC) | **200 Hz** | `MCU_DATA` 72 B | **1.562 ms** | Checksum စစ်၊ frame ရှာ; `rx_buffer_` 4 frames (288 B) |
| Controllers `update()` | **200 Hz** | — | — | JSB, diffbot, gpio အစဉ်လိုက် |
| `write()` (PC → MCU) | **200 Hz** | `PC_DATA` 32 B | **0.694 ms** | Wheel RPM + GPIO/estop command + checksum |
| Sequential wire (MCU+PC) | 200 Hz | 104 B | **2.257 ms** | Period 5 ms ရဲ့ 45.1% |
| Wire + overhead 1 ms | 200 Hz | — | **3.257 ms** | Period ရဲ့ 65.1%; slack 1.743 ms (34.9%) |

- 200 Hz Protocol 2 coverage 100% ရဖို့ default budget (overhead 1 ms, reserve 20%) အရ min baud **346,666.7 bps** → standard **460800 bps** လိုအပ်သည်။ (အသေးစိတ် — `scripts/readme/04_mcu_to_cm_freq.md` / `mcu_to_cm_freq.py`)
- 460800 တွင် theoretical sequential exchange အများဆုံး $1000/2.257 \approx 443$ Hz; သို့သော် 20% reserve + 1 ms overhead ထည့်လျှင် CM max က reachable ~287.7 Hz ဖြစ်ပြီး 200 Hz မှာ budget အောက် 65.1% သာသုံးသည်။
- Timeout ကို ခွဲထားပြီးဖြစ်သည် — data read အတွက် `timeout_ms = 3 ms` (3–5 ms range) ကို `read_values()`/`read_msg()` မှာ သုံးပြီး handshake `ROM_ACK` အတွက် `handshake_timeout_ms = 1000 ms` ကို `send_msg()` ၏ `ReadLine()` မှာ သုံးသည်။ `connect(device, baud_rate, data_timeout_ms, handshake_timeout_ms)` ဖြင့် သီးခြား သိမ်းထားသည်။

---

## $\color{red}{\text{4. `controller_manager` Node ကိုယ်တိုင် Publish / Subscribe / Service}}$

`ros2_control_node` ရဲ့ controller_manager ကိုယ်တိုင်သည် sensor/odom topic များကို publish မလုပ်ပါ။ ၎င်းရဲ့ ROS interface များမှာ —

| Interface | သဘာဝ | Frequency | အသေးစိတ် |
| --- | --- | --- | --- |
| Control loop (internal) | Periodic | **200 Hz** | `read()` → all controllers `update()` → `write()` |
| Lifecycle services — `/controller_manager/load_controller`, `configure_controller`, `switch_controller`, `unload_controller` | Service (event) | **0 Hz periodic** — spawner/launch ခေါ်မှသာ | `spawner` node များက startup တွင် တစ်ကြိမ် |
| Introspection services — `/controller_manager/list_controllers`, `list_hardware_interfaces`, `list_hardware_components` | Service (event) | 0 Hz periodic | `ros2 control list_controllers` စသည်ဖြင့် ခေါ်မှသာ |
| Hardware state service — `/controller_manager/set_hardware_component_state` (distro အလိုက်) | Service (event) | 0 Hz periodic | Lifecycle transition အတွက် |
| Parameters (`update_rate`, controller params) | Parameter events | Event | Startup / runtime set လုပ်မှသာ |
| `/robot_description` (topic) | Transient local (publisher — `robot_state_publisher`) | **1× / latched** (တစ်ကြိမ်) | CM က parameter/description ဖြင့်လည်း ရယူနိုင်သည်; `ros2 topic info /robot_description` ဖြင့်စစ်ပါ |
| Log throttle (`RCLCPP_*_THROTTLE`, 5000 ms) | Log only | 5 s | Loop rate မဟုတ်ပါ |

> **အကျဉ်း —** CM ကိုယ်တိုင်ရဲ့ periodic communication သည် **200 Hz control loop တစ်ခုတည်း** ဖြစ်သည်။ ၎င်းရဲ့ service/parameter များသည် event-driven ဖြစ်ပြီး periodic frequency မရှိပါ။

---

## $\color{red}{\text{5. CM နှင့် တွဲဖက်ဆက်စပ်‌သော သီးခြား Nodes}}$

| Node / Process | CM ရဲ့ child လား? | Publish | Subscribe | Frequency | Theory min / recommended / max |
| --- | --- | --- | --- | --- | --- |
| **`robot_state_publisher`** | မဟုတ် (သီးခြား node) | `/tf`, `/tf_static` (URDF link/joint TF) | `/joint_states` (50 Hz) | `/tf` ≈ **50 Hz**; `/tf_static` 1× | min 10–20 Hz; **recommended 20–50 Hz**; max 200 Hz |
| **`rom_display`** (`display.cpp`, node name `rom_display`) | မဟုတ် | — | gpio status (263 msg/s) + `/diffbot_base_controller/odom` (50 Hz) + `/joint_states` (50 Hz) = **22 subscriptions, ~363 msg/s** | ROS spin thread poll 5 ms (~200 Hz); ncurses render **10 Hz** (100 ms) | UI render 5–10 Hz; min 1–2 Hz; **recommended 5–10 Hz**; max 10–20 Hz |
| **`rviz2`** | မဟုတ် | — | TF, odom, joint states | ကိုယ်ပိုင် render (~10–30 Hz) | Visualization only; 10–30 Hz လုံလောက် |
| **`spawner`** (`controller_manager/spawner`) | မဟုတ် (one-shot process) | — | service calls to `/controller_manager` | **Event / one-shot** | Periodic မလို (0 Hz steady) |
| **Nav2 / teleop / mobile app** | မဟုတ် | `/cmd_vel` (Twist), gpio commands | odom, TF, `/joint_states` | **50 Hz** cmd_vel (doc example 50 Hz) | min >2 Hz (0.5 s timeout မဖြစ်ရန်; လက်တွေ့ 5–10+); **recommended 20–50 Hz**; max 100–200 Hz |
| **STM32 firmware** | Hardware | `MCU_DATA` 72 B (serial) | `PC_DATA` 32 B (serial) | **200 Hz** (design) | 100 Hz min (10–20× 5–10 Hz wheel BW); **200 Hz recommended for current design**; max link 460800 ~200–287 Hz |

- `robot_state_publisher` သည် `/joint_states` ရောက်တိုင်း URDF link TF များကို republish လုပ်သဖြင့် 50 Hz `/joint_states` ⇒ ~50 Hz `/tf` ဖြစ်သည်။ Nav2/RViz အတွက် 20–50 Hz လုံလောက်သည်။
- `rom_display` က render 10 Hz သာ လုပ်ပြီး subscription load ကို GPIO decimation (263 msg/s) နှင့် JSB throttle (50 Hz) ဖြင့် ~363 msg/s သို့ လျှော့ချထားသည်။

---

## $\color{red}{\text{6. Frequency Theory အရ အနိမ့်ဆုံး / အမြင့်ဆုံး / အကြံပြုတန်ဖိုးများ}}$

### $\color{cyan}{\text{အခြေခံ ပုံသေနည်းများ}}$

1. **Nyquist (theoretical absolute minimum)** — Signal bandwidth $f_{max}$ ကို မပျောက်စေရန် sampling frequency $f_s > 2 f_{max}$။ ဒါသည် necessary condition သာဖြစ်ပြီး control အတွက် မလုံလောက်ပါ။
2. **Control / sampling guideline** — $f_s \ge (10 \sim 20) f_{BW}$။ ထို့ကြောင့် 200 Hz CM သည် $f_{BW} \le 10 \sim 20$ Hz; 50 Hz publish သည် $f_{BW} \le 2.5 \sim 5$ Hz; 20 Hz သည် $f_{BW} \le 1 \sim 2$ Hz အထိသာ ထိန်းနိုင်သည်။
3. **Latency trade-off** — period 5 ms (200 Hz) = max 5 ms latency; 20 ms (50 Hz) = 20 ms; 50 ms (20 Hz) = 50 ms; 100 ms (10 Hz) = 100 ms။
4. **Link limit** — 200 Hz CM + Protocol 2 (104 B sequential) အတွက် default budget min **346,666.7 bps** → **460800 bps**; 460800 မှာ 20% reserve + 1 ms overhead ဖြင့် reachable CM max ≈ 287.7 Hz ဖြစ်ပြီး 200 Hz သည် 65.1% budget သုံးသည်။

### $\color{cyan}{\text{အားလုံးအတွက် Summary Table}}$

| Item / Topic | လက်ရှိ (CM 200 Hz) | Theory min | Recommended | Max (practical / CM limit) | မှတ်ချက် |
| --- | --- | --- | --- | --- | --- |
| CM control loop (read/update/write) | 200 Hz | 20–50 Hz (mobile outer loop အတွက်) | **50–100 Hz** (outer loop သာ) / **200 Hz** (MCU frame 1:1 coverage လိုလျှင်) | **200 Hz** (current link budget; absolute reachable ~287 Hz) | 200 Hz သည် full Protocol 2 coverage အတွက်; outer motion သီးသန့်ဆိုရင် 50 Hz လုံလောက် |
| `/joint_states` | 50 Hz (throttled; raw local 200 Hz) | 10–20 Hz | **20–50 Hz** | 200 Hz | `use_local_topics: true` + `topic_tools throttle 50.0` |
| `/diffbot_base_controller/odom` | 50 Hz | 10–20 Hz | **20–50 Hz** | 100–200 Hz | လက်ရှိ 50 Hz သင့်တော် |
| `/tf` odom→base_footprint | 50 Hz | 10–20 Hz | **20–50 Hz** | 100–200 Hz | `publish_rate` အတိုင်း |
| `/tf` (robot_state_publisher, joint TF) | ~50 Hz | 10–20 Hz | **20–50 Hz** | 200 Hz | `/joint_states` 50 Hz rate အတိုင်း |
| `/cmd_vel` (subscribe) | 50 Hz | >2 Hz (timeout 0.5 s); လက်တွေ့ 5–10 Hz | **20–50 Hz** | 100–200 Hz | Timeout 0.5 s; callback event-driven |
| gpio status — LED/GPIO/ADC/temp/volt/amp (13) | 1 Hz × 13 | 1–5 Hz | **5–20 Hz** | 50 Hz | Slow group; `slow_status_publish_rate_hz: 1.0` |
| gpio status — bump/cliff/ir/estop/shutdown (5) | 10 Hz × 5 | 20 Hz | **20–50 Hz** | 100 Hz (CM 200) | Safety group; `safety_status_publish_rate_hz: 10.0` |
| gpio status — yaw velocity/heading (2) | 100 Hz × 2 | 20–50 Hz (EKF) / 5–10 Hz (display) | **50–100 Hz** | 200 Hz | `yaw_status_publish_rate_hz: 100.0` |
| gpio command (12 topics) | Event-driven | 0 Hz (on-change) | **1–10 Hz or event** | 200 Hz (CM) | Applied at next 200 Hz `write()` |
| Hardware serial MCU→PC (`MCU_DATA`) | 200 Hz | 100 Hz (mobile inner loop) | **200 Hz** (current design) | 200 Hz @ 460800 budget (one-way max 640 Hz) | 72 B; 1.562 ms |
| Hardware serial PC→MCU (`PC_DATA`) | 200 Hz | 100 Hz | **200 Hz** | 200 Hz (one-way max 1,440 Hz) | 32 B; 0.694 ms |
| `rom_display` render/subscriptions | render 10 Hz; subs ~363 msg/s | 1–2 Hz | **5–10 Hz render; publish 1/10/50/100 Hz** | 10–20 Hz UI | GPIO decimation နှင့် JSB throttle ပြီးနောက် load နည်း |
| CM services / spawner | Event | 0 Hz periodic | Event | — | startup/lifecycle only |
| `/robot_description` | Latched 1× | 1× | 1× | 1× | transient local |

### $\color{cyan}{\text{အကြံပြုသော Configuration (CM 200 Hz ကို ထိန်းထားရင်း)}}$

1. **Control loop 200 Hz ကို ထားပါ** — MCU 200 Hz Protocol 2 frame တစ်ခုစီကို 1:1 ဖတ်ဖို့ 460800 baud နဲ့ လိုအပ်သည်။
2. **`diffbot_base_controller.publish_rate: 50.0` ကို ထားပါ** — 20–50 Hz range အတွင်းဖြစ်ပြီး Nav2/odometry အတွက် လုံလောက်သည်။
3. **`/cmd_vel`: 50 Hz** ပို့ပါ (doc example `--rate 50`) — 200 Hz မလိုပါ; `cmd_vel_timeout: 0.5` ဆက်ထားပါ။
4. **`joint_state_broadcaster` / `/joint_states`:** `use_local_topics: true` ဖြင့် raw local topic ကို 200 Hz ထုတ်ပြီး `topic_tools throttle` က `/joint_states` ကို **50 Hz** သို့ throttle လုပ်ထားသည် (CM control loop 200 Hz ကို မလျှော့ဘဲ consumer publish ကိုသာ လျှော့ခြင်း)။
5. **`gpio_controller` status 20 topics:** group-wise decimation ကို ထည့်ထားပြီး —
   - LED/GPIO/ADC/temp/volt/amp: **1 Hz** (`slow_status_publish_rate_hz`)
   - bump/cliff/ir/estop/shutdown: **10 Hz** (`safety_status_publish_rate_hz`)
   - yaw velocity/heading: **100 Hz** (`yaw_status_publish_rate_hz`)
6. **TUI (`rom_display`)** — render 10 Hz ကို ထားပါ; publisher decimation ကြောင့် subscription load ~363 msg/s သို့ ကျဆင်းထားသည်။
7. **Handshake timeout ခွဲထားပြီး** — data `timeout_ms = 3 ms` (3–5 ms range), handshake `ROM_ACK` အတွက် `handshake_timeout_ms = 1000 ms` သီးခြား။

---

## $\color{red}{\text{References}}$

- [ROS 2 Control Frequency နှင့် Time Extraction](03_ros2_control.md)
- [ROS 2 Control Q&A — Link 200 Hz, diffbot, Protocol 2, Timeout](04_ros2_control_qa.md)
- [STM32 → Controller Manager Frequency Design](../scripts/readme/04_mcu_to_cm_freq.md)
- [`scripts/mcu_to_cm_freq.py`](../scripts/mcu_to_cm_freq.py)
- [`diffbot_controllers.yaml`](cpp_sample/stm32f4_system_interface_gpio/bringup/config/diffbot_controllers.yaml)
- [`diffbot.ros2_control.xacro`](cpp_sample/stm32f4_system_interface_gpio/description/ros2_control/diffbot.ros2_control.xacro)
- [`gpio_controller.cpp`](cpp_sample/stm32f4_system_interface_gpio/controllers/gpio_controller.cpp)
- [`display.cpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/display.cpp)
- [`diffbot_system.cpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/diffbot_system.cpp)
- [`stm32_comms.hpp`](cpp_sample/stm32f4_system_interface_gpio/hardware/include/stm32f4_system_interface_gpio/stm32_comms.hpp)
- [Package README](cpp_sample/stm32f4_system_interface_gpio/README.md)
