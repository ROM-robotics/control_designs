# stm32f4_system_interface_gpio — Handshake & Graceful Disconnect

## Handshake Logic (`#define USE_HANDSHAKE`)

PC (ROS 2) နဲ့ STM32 ကြား connection sync ဖြစ်ဖို့ handshake protocol ထည့်ထားပါတယ်။
`USE_HANDSHAKE` define ကို `diffbot_system.cpp` (line 24) မှာ toggle လုပ်ပါ။

### Commands

| Command | Direction | Purpose |
|---------|-----------|---------|
| `ROM_HANDSHAKE\r\n` | PC → STM32 | Streaming စဖို့ request |
| `ROM_ACK\r\n` | STM32 → PC | Handshake success |
| `ROM_STOP\r\n` | PC → STM32 | Streaming ရပ်ဖို့ |

### Sequence

```mermaid
sequenceDiagram
    participant PC as PC (diffbot_system.cpp)
    participant STM32 as STM32F4 (main.c)

    Note over PC,STM32: on_activate()
    PC->>PC: flush serial buffer
    loop Max 10 attempts
        PC->>STM32: ROM_HANDSHAKE
        STM32-->>PC: ROM_ACK
    end

    Note over PC,STM32: Normal Operation
    loop 100Hz
        STM32->>PC: MCU_DATA 72 B (binary + checksum)
        PC->>STM32: PC_DATA 32 B (binary + checksum)
    end

    Note over PC,STM32: on_deactivate()
    PC->>STM32: ROM_STOP
    STM32->>STM32: streaming = 0, RPM = 0
```

### Timeout (PC & STM32 Side)

| Timeout | Value | Purpose |
|---------|-------|---------|
| Data `timeout_ms` | 3–5 ms (current: 3 ms) | `read_values()` / data reads |
| Handshake `handshake_timeout_ms` | 1000 ms | `ROM_HANDSHAKE` → `ROM_ACK` wait |
| ROS `cmd_vel_timeout` | 0.5 s | zero velocity when `/cmd_vel` stops |
| STM32 PC-data timeout | 2 s | auto-disable streaming/RPM |

PC ဆီက 2 sec data မရရင် STM32 က auto-disable:

```mermaid
stateDiagram-v2
    [*] --> IDLE
    IDLE --> STREAMING : ROM_HANDSHAKE → ROM_ACK
    STREAMING --> IDLE : ROM_STOP
    STREAMING --> IDLE : 2 sec timeout
    STREAMING --> STREAMING : data exchange (reset timer)
```

---

## Graceful Disconnect (`#ifdef USE_HANDSHAKE`)

USB/UART cable ဖြုတ်ရင် crash မဖြစ်အောင် I/O error handling ထည့်ထားပါတယ်။

### Cable Disconnect Flow

```mermaid
flowchart TD
    A[Cable ဖြုတ်လိုက်] --> B[ReadLine / Write throws std::exception]
    B --> C[safe_disconnect — port Close]
    C --> D[connected == false]
    D --> E[read/write returns ERROR]
    E --> F[RCLCPP_FATAL log]
    F --> G[controller_manager handles transition]

    style A fill:#f44,color:#fff
    style G fill:#4a4,color:#fff
```

### ပြောင်းလဲထားသော Files

#### `stm32_comms.hpp`

| Method | ပြောင်းလဲချက် |
|--------|---------------|
| `read_values()` | `std::exception` catch → `safe_disconnect()` |
| `set_parameter()` | `try/catch` wrap → `safe_disconnect()` |
| `safe_disconnect()` | **New** — `Close()` + error-safe |
| `flush()` | **New** — `FlushIOBuffers()` wrapper |

#### `diffbot_system.cpp`

| Method | ပြောင်းလဲချက် |
|--------|---------------|
| `on_activate()` | Flush → ROM_HANDSHAKE → wait ROM_ACK (max 10) |
| `on_deactivate()` | Send ROM_STOP |
| `read()` | Disconnect detect → FATAL log → ERROR return |
| `write()` | Disconnect detect → FATAL log → ERROR return |

#### `main.c` (Firmware)

| Section | ပြောင်းလဲချက် |
|---------|---------------|
| Globals | `streaming_enabled`, `pc_data_timeout_counter` |
| `USB_RECEIVE_CALLBACK()` | ROM_HANDSHAKE / ROM_STOP detect |
| `HAL_UART_RxCpltCallback()` | Same handshake for UART3 |
| TIM9 ISR | Gate transmit with `streaming_enabled` + timeout |

---

## UDEV Symlink

`/dev/ttyACMx` port number ပြောင်းတာ ကာကွယ်ဖို့:

```bash
# /etc/udev/rules.d/99-romvcp.rules
SUBSYSTEM=="tty", ATTRS{idVendor}=="05dc", ATTRS{idProduct}=="874d", SYMLINK+="ROMVCP", MODE="0666"
```

```bash
sudo cp 99-romvcp.rules /etc/udev/rules.d/
sudo udevadm control --reload-rules && sudo udevadm trigger
ls -la /dev/ROMVCP  # → /dev/ttyACM0
```

URDF xacro ထဲမှာ `device` parameter ကို `/dev/ROMVCP` ပြောင်းပါ။