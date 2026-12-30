// ═══════════════════════════════════════════════════════════════════════════
// ROM Dynamics — TUI Monitor (ncurses)
//
// Subscribes to all diffbot_base_controller & gpio_controller publishers
// and displays live data in a colored grid layout.
//
// Usage:
//   ros2 run stm32f4_system_interface_gpio display
//
// Keys:  q / ESC  — Quit
//
// Author: ROM Robotics
// ═══════════════════════════════════════════════════════════════════════════

#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/float32.hpp>
#include <nav_msgs/msg/odometry.hpp>
#include <sensor_msgs/msg/joint_state.hpp>

#include <ncurses.h>
#include <cmath>
#include <cstring>
#include <mutex>
#include <string>
#include <sstream>
#include <iomanip>
#include <atomic>
#include <thread>
#include <chrono>

// ─────────────────────── Color Pair IDs ──────────────────────────────────
enum ColorPairs {
  CP_TITLE       = 1,
  CP_MOTOR       = 2,
  CP_LED         = 3,
  CP_GPIO        = 4,
  CP_ADC         = 5,
  CP_SAFETY      = 6,
  CP_SENSOR      = 7,
  CP_IMU         = 8,
  CP_ODOM        = 9,
  CP_BORDER      = 10,
  CP_STATUS_OK   = 11,
  CP_STATUS_BAD  = 12,
  CP_LABEL       = 13,
};

// ─────────────────────── Shared Data ─────────────────────────────────────

struct DisplayData {
  std::mutex mtx;

  // gpio_controller published topics (20)
  float led1 = 0, led2 = 0, led3 = 0, led4 = 0;
  float gpio1 = 0, gpio2 = 0, gpio3 = 0, gpio4 = 0;
  float adc1 = 0, adc2 = 0;
  float estop = 0, shutdown_status = 0;
  float bump = 0, temperature = 0, volt = 0, ampere = 0;
  float cliff = 0, ir = 0;
  float yaw_velocity = 0, yaw_heading = 0;

  // diffbot_base_controller/odom
  double odom_x = 0, odom_y = 0, odom_yaw = 0;
  double odom_vx = 0, odom_vyaw = 0;

  // joint_states
  double left_pos = 0, left_vel = 0;
  double right_pos = 0, right_vel = 0;

  // status
  int msg_count = 0;
};

// ─────────────────────── Helper: quaternion → yaw ────────────────────────

static double quat_to_yaw(double x, double y, double z, double w)
{
  double siny_cosp = 2.0 * (w * z + x * y);
  double cosy_cosp = 1.0 - 2.0 * (y * y + z * z);
  return std::atan2(siny_cosp, cosy_cosp);
}

// ─────────────────────── Helper: format float ────────────────────────────

static std::string ff(double v, int p = 2)
{
  std::ostringstream o;
  o << std::fixed << std::setprecision(p) << v;
  return o.str();
}

// ─────────────────────── ncurses Helpers ─────────────────────────────────

static void draw_box(int y, int x, int h, int w, int color_pair, const std::string & title)
{
  attron(COLOR_PAIR(color_pair));
  // top border
  mvaddch(y, x, ACS_ULCORNER);
  for (int i = 1; i < w - 1; i++) mvaddch(y, x + i, ACS_HLINE);
  mvaddch(y, x + w - 1, ACS_URCORNER);
  // sides
  for (int i = 1; i < h - 1; i++) {
    mvaddch(y + i, x, ACS_VLINE);
    mvaddch(y + i, x + w - 1, ACS_VLINE);
  }
  // bottom border
  mvaddch(y + h - 1, x, ACS_LLCORNER);
  for (int i = 1; i < w - 1; i++) mvaddch(y + h - 1, x + i, ACS_HLINE);
  mvaddch(y + h - 1, x + w - 1, ACS_LRCORNER);
  // title
  if (!title.empty()) {
    mvprintw(y, x + 2, " %s ", title.c_str());
  }
  attroff(COLOR_PAIR(color_pair));
}

static void label_val(int y, int x, int lbl_cp, const std::string & lbl,
                      int val_cp, const std::string & val)
{
  attron(COLOR_PAIR(lbl_cp) | A_DIM);
  mvprintw(y, x, "%s", lbl.c_str());
  attroff(COLOR_PAIR(lbl_cp) | A_DIM);

  attron(COLOR_PAIR(val_cp) | A_BOLD);
  printw(" %s", val.c_str());
  attroff(COLOR_PAIR(val_cp) | A_BOLD);
}

static void indicator(int y, int x, int cp, const std::string & label, bool on)
{
  attron(COLOR_PAIR(cp));
  if (on) {
    attron(A_BOLD);
    mvprintw(y, x, " [*] %s", label.c_str());
    attroff(A_BOLD);
  } else {
    attron(A_DIM);
    mvprintw(y, x, " [ ] %s", label.c_str());
    attroff(A_DIM);
  }
  attroff(COLOR_PAIR(cp));
}

// ─────────────────────── ROS 2 Node ──────────────────────────────────────

class DisplayNode : public rclcpp::Node
{
public:
  DisplayNode(DisplayData & data) : Node("rom_display"), data_(data)
  {
    auto qos = rclcpp::SystemDefaultsQoS();

    // ── GPIO Controller — LEDs ──
    sub_led1_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/led1/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.led1 = m->data; data_.msg_count++; });
    sub_led2_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/led2/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.led2 = m->data; data_.msg_count++; });
    sub_led3_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/led3/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.led3 = m->data; data_.msg_count++; });
    sub_led4_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/led4/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.led4 = m->data; data_.msg_count++; });

    // ── GPIO Controller — GPIOs ──
    sub_gpio1_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/gpio1/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.gpio1 = m->data; data_.msg_count++; });
    sub_gpio2_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/gpio2/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.gpio2 = m->data; data_.msg_count++; });
    sub_gpio3_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/gpio3/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.gpio3 = m->data; data_.msg_count++; });
    sub_gpio4_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/gpio4/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.gpio4 = m->data; data_.msg_count++; });

    // ── GPIO Controller — ADCs ──
    sub_adc1_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/adc1/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.adc1 = m->data; data_.msg_count++; });
    sub_adc2_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/adc2/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.adc2 = m->data; data_.msg_count++; });

    // ── GPIO Controller — Safety ──
    sub_estop_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/estop/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.estop = m->data; data_.msg_count++; });
    sub_shutdown_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/shutdown/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.shutdown_status = m->data; data_.msg_count++; });

    // ── GPIO Controller — Sensors ──
    sub_bump_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/bump/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.bump = m->data; data_.msg_count++; });
    sub_temp_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/temperature/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.temperature = m->data; data_.msg_count++; });
    sub_volt_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/volt/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.volt = m->data; data_.msg_count++; });
    sub_amp_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/ampere/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.ampere = m->data; data_.msg_count++; });
    sub_cliff_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/cliff/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.cliff = m->data; data_.msg_count++; });
    sub_ir_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/ir/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.ir = m->data; data_.msg_count++; });

    // ── GPIO Controller — IMU ──
    sub_yaw_vel_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/yaw_velocity/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.yaw_velocity = m->data; data_.msg_count++; });
    sub_yaw_hdg_ = create_subscription<std_msgs::msg::Float32>(
      "/gpio_controller/yaw_heading/status", qos,
      [this](std_msgs::msg::Float32::SharedPtr m) { std::lock_guard<std::mutex> l(data_.mtx); data_.yaw_heading = m->data; data_.msg_count++; });

    // ── diffbot_base_controller/odom ──
    sub_odom_ = create_subscription<nav_msgs::msg::Odometry>(
      "/diffbot_base_controller/odom", qos,
      [this](nav_msgs::msg::Odometry::SharedPtr m) {
        std::lock_guard<std::mutex> l(data_.mtx);
        data_.odom_x    = m->pose.pose.position.x;
        data_.odom_y    = m->pose.pose.position.y;
        data_.odom_yaw  = quat_to_yaw(
          m->pose.pose.orientation.x, m->pose.pose.orientation.y,
          m->pose.pose.orientation.z, m->pose.pose.orientation.w);
        data_.odom_vx   = m->twist.twist.linear.x;
        data_.odom_vyaw = m->twist.twist.angular.z;
        data_.msg_count++;
      });

    // ── /joint_states ──
    sub_js_ = create_subscription<sensor_msgs::msg::JointState>(
      "/joint_states", qos,
      [this](sensor_msgs::msg::JointState::SharedPtr m) {
        std::lock_guard<std::mutex> l(data_.mtx);
        for (size_t i = 0; i < m->name.size(); i++) {
          double pos = (i < m->position.size()) ? m->position[i] : 0.0;
          double vel = (i < m->velocity.size()) ? m->velocity[i] : 0.0;
          if (m->name[i] == "left_wheel_joint")  { data_.left_pos  = pos; data_.left_vel  = vel; }
          if (m->name[i] == "right_wheel_joint") { data_.right_pos = pos; data_.right_vel = vel; }
        }
        data_.msg_count++;
      });
  }

private:
  DisplayData & data_;

  // 20 gpio_controller subs
  rclcpp::Subscription<std_msgs::msg::Float32>::SharedPtr
    sub_led1_, sub_led2_, sub_led3_, sub_led4_,
    sub_gpio1_, sub_gpio2_, sub_gpio3_, sub_gpio4_,
    sub_adc1_, sub_adc2_,
    sub_estop_, sub_shutdown_,
    sub_bump_, sub_temp_, sub_volt_, sub_amp_,
    sub_cliff_, sub_ir_,
    sub_yaw_vel_, sub_yaw_hdg_;

  // diffbot odom + joint_states
  rclcpp::Subscription<nav_msgs::msg::Odometry>::SharedPtr sub_odom_;
  rclcpp::Subscription<sensor_msgs::msg::JointState>::SharedPtr sub_js_;
};

// ─────────────────────── Draw Full Screen ────────────────────────────────

static void draw_screen(const DisplayData & snap)
{
  erase();

  int max_y, max_x;
  getmaxyx(stdscr, max_y, max_x);
  (void)max_y;

  // === Title ===
  const char * title_text = "R o b o t    C o n t r o l l e r  ,    R o s 2    C o n t r o l l e r    M o n i t o r    b y    R O M    D y n a m i c s";
  int title_len = (int)strlen(title_text);
  int title_x = (max_x - title_len - 4) / 2;  // -4 for "[ " and " ]"
  attron(COLOR_PAIR(CP_TITLE) | A_BOLD);
  // draw decorative line
  move(0, 0);
  for (int i = 0; i < max_x; i++) addch('-');
  mvprintw(0, title_x, "[ %s ]", title_text);
  attroff(COLOR_PAIR(CP_TITLE) | A_BOLD);

  // Layout Constants
  int col1 = 1;            // left column x
  int col2 = max_x / 2;   // right column x
  int panel_w = max_x / 2 - 2;

  // ═══════════════════ ROW 1: Motor + Odom ═════════════════════════

  // ── Motor Panel (left) ──
  int py = 2;
  draw_box(py, col1, 7, panel_w, CP_MOTOR, "Motor / Wheels");
  label_val(py + 1, col1 + 2, CP_LABEL, "L pos:", CP_MOTOR, ff(snap.left_pos, 3) + " rad");
  label_val(py + 2, col1 + 2, CP_LABEL, "L vel:", CP_MOTOR, ff(snap.left_vel, 3) + " rad/s");
  label_val(py + 3, col1 + 2, CP_LABEL, "R pos:", CP_MOTOR, ff(snap.right_pos, 3) + " rad");
  label_val(py + 4, col1 + 2, CP_LABEL, "R vel:", CP_MOTOR, ff(snap.right_vel, 3) + " rad/s");

  // ── Odom Panel (right) ──
  draw_box(py, col2, 7, panel_w, CP_ODOM, "Odometry");
  label_val(py + 1, col2 + 2, CP_LABEL, "X    :", CP_ODOM, ff(snap.odom_x, 3) + " m");
  label_val(py + 2, col2 + 2, CP_LABEL, "Y    :", CP_ODOM, ff(snap.odom_y, 3) + " m");
  label_val(py + 3, col2 + 2, CP_LABEL, "Yaw  :", CP_ODOM, ff(snap.odom_yaw * 180.0 / M_PI, 1) + " deg");
  label_val(py + 4, col2 + 2, CP_LABEL, "V_x  :", CP_ODOM, ff(snap.odom_vx, 3) + " m/s");
  label_val(py + 5, col2 + 2, CP_LABEL, "W_z  :", CP_ODOM, ff(snap.odom_vyaw, 3) + " rad/s");

  // ═══════════════════ ROW 2: LEDs + GPIOs ═════════════════════════

  py = 10;
  // ── LED Panel (left) ──
  draw_box(py, col1, 5, panel_w, CP_LED, "LEDs");
  indicator(py + 1, col1 + 2, CP_LED, "LED1", snap.led1 > 0);
  indicator(py + 1, col1 + 16, CP_LED, "LED2", snap.led2 > 0);
  indicator(py + 2, col1 + 2, CP_LED, "LED3", snap.led3 > 0);
  indicator(py + 2, col1 + 16, CP_LED, "LED4", snap.led4 > 0);

  // ── GPIO Panel (right) ──
  draw_box(py, col2, 5, panel_w, CP_GPIO, "GPIOs");
  indicator(py + 1, col2 + 2, CP_GPIO, "GPIO1", snap.gpio1 > 0);
  indicator(py + 1, col2 + 16, CP_GPIO, "GPIO2", snap.gpio2 > 0);
  indicator(py + 2, col2 + 2, CP_GPIO, "GPIO3", snap.gpio3 > 0);
  indicator(py + 2, col2 + 16, CP_GPIO, "GPIO4", snap.gpio4 > 0);

  // ═══════════════════ ROW 3: ADC + Safety ═════════════════════════

  py = 16;
  // ── ADC Panel (left) ──
  draw_box(py, col1, 5, panel_w, CP_ADC, "ADC");
  label_val(py + 1, col1 + 2, CP_LABEL, "ADC1:", CP_ADC, ff(snap.adc1));
  label_val(py + 2, col1 + 2, CP_LABEL, "ADC2:", CP_ADC, ff(snap.adc2));

  // ── Safety Panel (right) ──
  draw_box(py, col2, 5, panel_w, CP_SAFETY, "Safety");
  indicator(py + 1, col2 + 2, CP_SAFETY, "E-STOP",   snap.estop > 0);
  indicator(py + 2, col2 + 2, CP_SAFETY, "SHUTDOWN", snap.shutdown_status > 0);

  // ═══════════════════ ROW 4: Sensors + IMU  ═══════════════════════

  py = 22;
  // ── Sensors Panel (left) ──
  draw_box(py, col1, 9, panel_w, CP_SENSOR, "Sensors");
  label_val(py + 1, col1 + 2, CP_LABEL, "Temp   :", CP_SENSOR, ff(snap.temperature) + " C");
  label_val(py + 2, col1 + 2, CP_LABEL, "Voltage:", CP_SENSOR, ff(snap.volt) + " V");
  label_val(py + 3, col1 + 2, CP_LABEL, "Current:", CP_SENSOR, ff(snap.ampere) + " A");
  label_val(py + 4, col1 + 2, CP_LABEL, "Cliff  :", CP_SENSOR, ff(snap.cliff));
  label_val(py + 5, col1 + 2, CP_LABEL, "IR     :", CP_SENSOR, ff(snap.ir));
  indicator(py + 6, col1 + 2, CP_SENSOR, "Bump", snap.bump > 0);

  // ── IMU Panel (right) ──
  draw_box(py, col2, 9, panel_w, CP_IMU, "IMU");
  label_val(py + 1, col2 + 2, CP_LABEL, "Yaw Vel    :", CP_IMU, ff(snap.yaw_velocity, 4) + " rad/s");
  label_val(py + 2, col2 + 2, CP_LABEL, "Yaw Heading:", CP_IMU, ff(snap.yaw_heading, 2) + " deg");

  // ═══════════════════ Status Bar ══════════════════════════════════

  int bar_y = max_y - 1;
  attron(COLOR_PAIR(CP_STATUS_OK) | A_BOLD);
  mvprintw(bar_y, 0, " Msgs: %d ", snap.msg_count);
  attroff(COLOR_PAIR(CP_STATUS_OK) | A_BOLD);

  attron(COLOR_PAIR(CP_LABEL) | A_DIM);
  mvprintw(bar_y, 20, "Press 'q' or ESC to quit");
  attroff(COLOR_PAIR(CP_LABEL) | A_DIM);

  refresh();
}

// ═══════════════════════════════ main ════════════════════════════════════

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);

  DisplayData data;
  auto node = std::make_shared<DisplayNode>(data);

  // ── ROS spin in background ──
  std::atomic<bool> running{true};
  std::thread ros_thread([&]() {
    while (running.load() && rclcpp::ok()) {
      rclcpp::spin_some(node);
      std::this_thread::sleep_for(std::chrono::milliseconds(5));
    }
  });

  // ── ncurses init ──
  initscr();
  cbreak();
  noecho();
  curs_set(0);
  keypad(stdscr, TRUE);
  nodelay(stdscr, TRUE);   // non-blocking getch()
  start_color();
  use_default_colors();

  // Color pairs: foreground on default background
  init_pair(CP_TITLE,      COLOR_CYAN,    -1);
  init_pair(CP_MOTOR,      COLOR_BLUE,    -1);
  init_pair(CP_LED,        COLOR_GREEN,   -1);
  init_pair(CP_GPIO,       COLOR_YELLOW,  -1);
  init_pair(CP_ADC,        COLOR_MAGENTA, -1);
  init_pair(CP_SAFETY,     COLOR_RED,     -1);
  init_pair(CP_SENSOR,     COLOR_CYAN,    -1);
  init_pair(CP_IMU,        COLOR_BLUE,    -1);
  init_pair(CP_ODOM,       COLOR_GREEN,   -1);
  init_pair(CP_BORDER,     COLOR_WHITE,   -1);
  init_pair(CP_STATUS_OK,  COLOR_BLACK,   COLOR_GREEN);
  init_pair(CP_STATUS_BAD, COLOR_WHITE,   COLOR_RED);
  init_pair(CP_LABEL,      COLOR_WHITE,   -1);

  // ── Main render loop @ ~10 Hz ──
  while (running.load() && rclcpp::ok()) {
    int ch = getch();
    if (ch == 'q' || ch == 'Q' || ch == 27 /* ESC */) {
      break;
    }

    // Snapshot data under lock
    DisplayData snap;
    {
      std::lock_guard<std::mutex> lock(data.mtx);
      snap.led1 = data.led1; snap.led2 = data.led2; snap.led3 = data.led3; snap.led4 = data.led4;
      snap.gpio1 = data.gpio1; snap.gpio2 = data.gpio2; snap.gpio3 = data.gpio3; snap.gpio4 = data.gpio4;
      snap.adc1 = data.adc1; snap.adc2 = data.adc2;
      snap.estop = data.estop; snap.shutdown_status = data.shutdown_status;
      snap.bump = data.bump; snap.temperature = data.temperature;
      snap.volt = data.volt; snap.ampere = data.ampere;
      snap.cliff = data.cliff; snap.ir = data.ir;
      snap.yaw_velocity = data.yaw_velocity; snap.yaw_heading = data.yaw_heading;
      snap.odom_x = data.odom_x; snap.odom_y = data.odom_y; snap.odom_yaw = data.odom_yaw;
      snap.odom_vx = data.odom_vx; snap.odom_vyaw = data.odom_vyaw;
      snap.left_pos = data.left_pos; snap.left_vel = data.left_vel;
      snap.right_pos = data.right_pos; snap.right_vel = data.right_vel;
      snap.msg_count = data.msg_count;
    }

    draw_screen(snap);

    std::this_thread::sleep_for(std::chrono::milliseconds(100));  // ~10 Hz
  }

  // ── Cleanup ──
  endwin();

  running.store(false);
  rclcpp::shutdown();
  ros_thread.join();

  printf("ROM Dynamics TUI Monitor — Goodbye!\n");
  return 0;
}
