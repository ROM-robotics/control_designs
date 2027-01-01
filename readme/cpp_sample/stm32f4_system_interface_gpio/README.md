# stm32f4_system_interface_gpio

> ROM Dynamics — STM32F4 ros2_control Hardware Interface + GPIO Controller

---

## ros2_control Architecture

```mermaid
graph TB
    subgraph "Controller Manager (100 Hz)"
        JSB["joint_state_broadcaster\n→ topic_tools throttle 50 Hz"]
        DDC["diffbot_base_controller\npublish_rate 50 Hz"]
        GC["gpio_controller\nIO 1 Hz / power 1 Hz / safety 10 Hz / IMU 100 Hz"]
    end

    subgraph "Hardware Interface"
        HW["ROMDynamicsStm32Hardware\n(SystemInterface)"]
    end

    MCU["STM32F4 MCU\n/dev/ROBOTCOM @ 460800"]

    JSB --- HW
    DDC --- HW
    GC --- HW
    HW <-- "Serial UART" --> MCU

    style JSB fill:#C8E6C9,stroke:#2E7D32,color:#000
    style DDC fill:#BBDEFB,stroke:#1565C0,color:#000
    style GC fill:#FFE0B2,stroke:#E65100,color:#000
    style HW fill:#F3E5F5,stroke:#6A1B9A,color:#000
    style MCU fill:#FFCDD2,stroke:#B71C1C,color:#000
```

---

## Complete Data Flow

```mermaid
graph LR
    MCU["STM32F4\nMCU"]

    subgraph HW["Hardware Interface"]
        READ["read()"]
        WRITE["write()"]
    end

    subgraph Controllers
        JSB["joint_state\n_broadcaster"]
        DDC["diffbot_base\n_controller"]
        GC["gpio\n_controller"]
    end

    subgraph "Published Topics"
        JS["/joint_states\nJointState · 50 Hz"]
        ODOM["/diffbot_base_controller/odom\nOdometry · 50 Hz"]
        TF["/tf\nTFMessage · 50 Hz"]
        LS["/gpio_controller/led*/status\nFloat32 ×4 · 1 Hz"]
        GS["/gpio_controller/gpio*/status\nFloat32 ×4 · 1 Hz"]
        AS["/gpio_controller/adc*/status\nFloat32 ×2 · 1 Hz"]
        SS["/gpio_controller/estop,shutdown/status\nFloat32 ×2 · 10 Hz"]
        SNS["temperature, volt, ampere\nFloat32 ×3 · 1 Hz"]
        SAF["bump, cliff, ir\nFloat32 ×3 · 10 Hz"]
        IS["/gpio_controller/yaw_vel,yaw_hdg/status\nFloat32 ×2 · 100 Hz"]
    end

    subgraph "Subscribed Topics"
        CMD["/diffbot_base_controller\n/cmd_vel_unstamped\nTwist"]
        LC["/gpio_controller/led*/command\nFloat32 ×4"]
        GCC["/gpio_controller/gpio*/command\nFloat32 ×4"]
        AC["/gpio_controller/adc*/command\nFloat32 ×2"]
        SC["/gpio_controller/estop,shutdown/command\nFloat32 ×2"]
    end

    MCU -- "72 B MCU_DATA\n(Protocol 2 binary + checksum)" --> READ
    WRITE -- "32 B PC_DATA\n(Protocol 2 binary + checksum)" --> MCU

    READ --> JSB --> JS
    READ --> DDC
    DDC --> ODOM
    DDC --> TF
    CMD --> DDC --> WRITE

    READ --> GC
    GC --> LS
    GC --> GS
    GC --> AS
    GC --> SS
    GC --> SNS
    GC --> SAF
    GC --> IS

    LC --> GC --> WRITE
    GCC --> GC
    AC --> GC
    SC --> GC

    style MCU fill:#FFCDD2,stroke:#B71C1C,color:#000
    style READ fill:#E1BEE7,stroke:#6A1B9A,color:#000
    style WRITE fill:#E1BEE7,stroke:#6A1B9A,color:#000
    style JSB fill:#C8E6C9,stroke:#2E7D32,color:#000
    style DDC fill:#BBDEFB,stroke:#1565C0,color:#000
    style GC fill:#FFE0B2,stroke:#E65100,color:#000
    style JS fill:#E8F5E9,stroke:#388E3C,color:#000
    style ODOM fill:#E3F2FD,stroke:#1565C0,color:#000
    style TF fill:#E3F2FD,stroke:#1565C0,color:#000
    style CMD fill:#FCE4EC,stroke:#C62828,color:#000
    style LS fill:#FFF9C4,stroke:#F57F17,color:#000
    style GS fill:#FFF9C4,stroke:#F57F17,color:#000
    style AS fill:#FFF9C4,stroke:#F57F17,color:#000
    style SS fill:#FFF9C4,stroke:#F57F17,color:#000
    style SNS fill:#FFF9C4,stroke:#F57F17,color:#000
    style SAF fill:#FFF9C4,stroke:#F57F17,color:#000
    style IS fill:#FFF9C4,stroke:#F57F17,color:#000
    style LC fill:#FFCCBC,stroke:#BF360C,color:#000
    style GCC fill:#FFCCBC,stroke:#BF360C,color:#000
    style AC fill:#FFCCBC,stroke:#BF360C,color:#000
    style SC fill:#FFCCBC,stroke:#BF360C,color:#000
```

---

## Read/Write Cycle (100 Hz)

```mermaid
sequenceDiagram
    participant CM as Controller Manager
    participant HW as HW Interface
    participant MCU as STM32F4
    participant DDC as DiffDrive Controller
    participant GC as GPIO Controller

    loop Every 10ms (100 Hz)
        CM->>HW: read() (timeout_ms = 3 ms)
        HW->>MCU: Serial ReadByte frame
        MCU-->>HW: 72 B MCU_DATA (binary + checksum)
        HW->>HW: Verify checksum + update wheel pos/vel + gpio_states[0..19]

        CM->>DDC: update()
        DDC-->>DDC: Publish /odom, /tf @ 50 Hz

        CM->>GC: update()
        GC-->>GC: Publish IO 10 + power 3 @ 1 Hz, safety 5 @ 10 Hz, IMU 2 @ 100 Hz
        GC-->>GC: Read 12× command subscriptions

        CM->>HW: write()
        HW->>HW: rad/s → RPM + gpio_commands → transmit_data + checksum
        HW->>MCU: Serial Write 32 B PC_DATA (binary + checksum)
    end
```

---

## GPIO Interface Map

```mermaid
graph TB
    subgraph "Command + State (12)"
        LED["led1  led2  led3  led4"]
        GPIO["gpio1  gpio2  gpio3  gpio4"]
        ADC["adc1  adc2"]
        SAFE["estop  shutdown"]
    end

    subgraph "State Only (8)"
        BUMP["bump"]
        POWER["temperature  volt  ampere"]
        DETECT["cliff  ir"]
        IMU["yaw_velocity  yaw_heading"]
    end

    HW["HW Interface\nhw_gpio_states 0..19\nhw_gpio_commands 0..11"]

    HW --> LED
    HW --> GPIO
    HW --> ADC
    HW --> SAFE
    HW --> BUMP
    HW --> POWER
    HW --> DETECT
    HW --> IMU

    style LED fill:#C8E6C9,stroke:#2E7D32,color:#000
    style GPIO fill:#BBDEFB,stroke:#1565C0,color:#000
    style ADC fill:#E1BEE7,stroke:#6A1B9A,color:#000
    style SAFE fill:#FFCDD2,stroke:#B71C1C,color:#000
    style BUMP fill:#FFE0B2,stroke:#E65100,color:#000
    style POWER fill:#FFF9C4,stroke:#F57F17,color:#000
    style DETECT fill:#B2EBF2,stroke:#00838F,color:#000
    style IMU fill:#D1C4E9,stroke:#4527A0,color:#000
    style HW fill:#F3E5F5,stroke:#6A1B9A,color:#000
```

---

## Launch Startup Order

```mermaid
graph TD
    A["ros2_control_node\n(Controller Manager)"] --> B["robot_state_publisher"]
    A --> C["joint_state_broadcaster\n(spawner)"]
    C -->|on_exit| D["diffbot_base_controller\n(spawner)"]
    D -->|on_exit| E["gpio_controller\n(spawner)"]

    style A fill:#E8EAF6,stroke:#283593,color:#000
    style B fill:#B2EBF2,stroke:#00838F,color:#000
    style C fill:#C8E6C9,stroke:#2E7D32,color:#000
    style D fill:#BBDEFB,stroke:#1565C0,color:#000
    style E fill:#FFE0B2,stroke:#E65100,color:#000
```

---

## Hardware Lifecycle

```mermaid
stateDiagram-v2
    [*] --> on_init : URDF params load
    on_init --> on_configure : Serial port open
    on_configure --> on_activate : Zero all states
    on_activate --> Active
    Active --> on_deactivate : Stop
    on_deactivate --> on_cleanup : Serial close
    on_cleanup --> [*]

    state Active {
        [*] --> read
        read --> write
        write --> [*]
    }
```

---

## Serial Protocol (PROTOCOL_2)

```mermaid
graph LR
    subgraph "MCU → PC (MCU_DATA, 72 bytes)"
        direction LR
        R1["right_rpm"] --> R2["left_rpm"]
        R2 --> R3["right_enc"]
        R3 --> R4["left_enc"]
        R4 --> R5["led1..4"]
        R5 --> R6["gpio1..4"]
        R6 --> R7["adc1,adc2"]
        R7 --> R8["estop,shutdown"]
        R8 --> R9["bump"]
        R9 --> R10["temp,volt,amp"]
        R10 --> R11["cliff,ir"]
        R11 --> R12["yaw_vel,yaw_hdg"]
        R12 --> R13["checksum"]
    end

    style R1 fill:#BBDEFB,stroke:#1565C0,color:#000
    style R2 fill:#BBDEFB,stroke:#1565C0,color:#000
    style R3 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style R4 fill:#C8E6C9,stroke:#2E7D32,color:#000
    style R5 fill:#FFF9C4,stroke:#F57F17,color:#000
    style R6 fill:#FFE0B2,stroke:#E65100,color:#000
    style R7 fill:#E1BEE7,stroke:#6A1B9A,color:#000
    style R8 fill:#FFCDD2,stroke:#B71C1C,color:#000
    style R9 fill:#FFCCBC,stroke:#BF360C,color:#000
    style R10 fill:#B2EBF2,stroke:#00838F,color:#000
    style R11 fill:#D1C4E9,stroke:#4527A0,color:#000
    style R12 fill:#DCEDC8,stroke:#558B2F,color:#000
    style R13 fill:#CFD8DC,stroke:#37474F,color:#000
```

```mermaid
graph LR
    subgraph "PC → MCU (PC_DATA, 32 bytes)"
        direction LR
        T1["right_desire_rpm"] --> T2["left_desire_rpm"]
        T2 --> T3["led1..4"]
        T3 --> T4["gpio1..4"]
        T4 --> T5["adc1,adc2"]
        T5 --> T6["estop,shutdown"]
        T6 --> T7["checksum"]
    end

    style T1 fill:#BBDEFB,stroke:#1565C0,color:#000
    style T2 fill:#BBDEFB,stroke:#1565C0,color:#000
    style T3 fill:#FFF9C4,stroke:#F57F17,color:#000
    style T4 fill:#FFE0B2,stroke:#E65100,color:#000
    style T5 fill:#E1BEE7,stroke:#6A1B9A,color:#000
    style T6 fill:#FFCDD2,stroke:#B71C1C,color:#000
    style T7 fill:#CFD8DC,stroke:#37474F,color:#000
```

---

## Consumer Connections

```mermaid
graph TB
    subgraph "Nodes"
        DDC["diffbot_base_controller"]
        GC["gpio_controller"]
        JSB["joint_state_broadcaster"]
    end

    subgraph "Consumers"
        NAV["Nav2"]
        TUI["TUI Display\n(ncurses)"]
        APP["Mobile App\n/ Teleop"]
    end

    DDC -- "/odom · 50 Hz" --> NAV
    DDC -- "/odom · 50 Hz" --> TUI
    DDC -- "/tf · 50 Hz" --> NAV
    JSB -- "/joint_states · 50 Hz" --> TUI
    GC -- "IO/power 1 Hz / safety 10 Hz / IMU 100 Hz" --> TUI
    APP -- "/cmd_vel · 50 Hz" --> DDC
    APP -- "led/gpio\ncommand" --> GC

    style DDC fill:#BBDEFB,stroke:#1565C0,color:#000
    style GC fill:#FFE0B2,stroke:#E65100,color:#000
    style JSB fill:#C8E6C9,stroke:#2E7D32,color:#000
    style NAV fill:#D1C4E9,stroke:#4527A0,color:#000
    style TUI fill:#B2EBF2,stroke:#00838F,color:#000
    style APP fill:#DCEDC8,stroke:#558B2F,color:#000
```

---

*ROM Dynamics Co., Ltd. © 2026*