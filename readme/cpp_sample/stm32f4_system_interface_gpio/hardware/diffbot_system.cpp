#include "stm32f4_system_interface_gpio/diffbot_system.hpp"

#include <chrono>
#include <cmath>
#include <exception>
#include <limits>
#include <memory>
#include <vector>

#include "hardware_interface/types/hardware_interface_type_values.hpp"
#include "rclcpp/rclcpp.hpp"
#include "stm32f4_system_interface_gpio/rom_communication.h"
#include <cstring>

PC_DATA transmit_data;
MCU_DATA receive_data;

size_t numbel_of_gpio_peripherals = 20; // 12 input/output GPIOs + 8 state GPIOs
size_t number_of_input_output_gpio_peripherals = 12;
size_t number_of_state_gpio_peripherals = 8;
double rpm_speed_up_ration = 1.000;

// #define ROM_DEBUG
// #define ROM_DEBUG1
// #define ROM_DEBUG2


#define PRODUCTION
#define USE_HANDSHAKE

namespace stm32f4_system_interface_gpio
{

hardware_interface::CallbackReturn 
ROMDynamicsStm32Hardware::on_init(const hardware_interface::HardwareInfo & info)  // DONE
{
  if (
    hardware_interface::SystemInterface::on_init(info) !=
    hardware_interface::CallbackReturn::SUCCESS)
  {
    return hardware_interface::CallbackReturn::ERROR;
  }
  cfg_.left_wheel_name = info_.hardware_parameters["left_wheel_name"];
  cfg_.right_wheel_name = info_.hardware_parameters["right_wheel_name"];
  cfg_.device = info_.hardware_parameters["device"];
  cfg_.baud_rate = std::stoi(info_.hardware_parameters["baud_rate"]);
  cfg_.timeout_ms = std::stoi(info_.hardware_parameters["timeout_ms"]);
  cfg_.handshake_timeout_ms = std::stoi(info_.hardware_parameters["handshake_timeout_ms"]);
  cfg_.enc_counts_per_rev = std::stoi(info_.hardware_parameters["enc_counts_per_rev"]);

  #ifndef PRODUCTION
  RCLCPP_INFO(rclcpp::get_logger(" =================== "), "================================");
  RCLCPP_INFO(rclcpp::get_logger(" \033[1;36mROM DYNAMIC Co.,Ltd \033[1;0m "), " \033[1;36mChecking parameters ... \033[1;0m");
  RCLCPP_INFO(rclcpp::get_logger(" =================== "), "================================");
  #endif
  

  wheel_l_.setup(cfg_.left_wheel_name, cfg_.enc_counts_per_rev);
  wheel_r_.setup(cfg_.right_wheel_name, cfg_.enc_counts_per_rev);

  for (const hardware_interface::ComponentInfo & joint : info_.joints)
  {
    // DiffBotSystem has exactly two states and one command interface on each joint
    if (joint.command_interfaces.size() != 1)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"),"Joint '%s' has %zu command interfaces found. 1 expected.", joint.name.c_str(),joint.command_interfaces.size());
      return hardware_interface::CallbackReturn::ERROR;
    }

    if (joint.command_interfaces[0].name != hardware_interface::HW_IF_VELOCITY)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"),"Joint '%s' have %s command interfaces found. '%s' expected.", joint.name.c_str(),joint.command_interfaces[0].name.c_str(), hardware_interface::HW_IF_VELOCITY);
      return hardware_interface::CallbackReturn::ERROR;
    }

    if (joint.state_interfaces.size() != 2)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"),"Joint '%s' has %zu state interface. 2 expected.", joint.name.c_str(),joint.state_interfaces.size());
      return hardware_interface::CallbackReturn::ERROR;
    }

    if (joint.state_interfaces[0].name != hardware_interface::HW_IF_POSITION)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"),"Joint '%s' have '%s' as first state interface. '%s' expected.", joint.name.c_str(),joint.state_interfaces[0].name.c_str(), hardware_interface::HW_IF_POSITION);
      return hardware_interface::CallbackReturn::ERROR;
    }

    if (joint.state_interfaces[1].name != hardware_interface::HW_IF_VELOCITY)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"),"Joint '%s' have '%s' as second state interface. '%s' expected.", joint.name.c_str(),joint.state_interfaces[1].name.c_str(), hardware_interface::HW_IF_VELOCITY);
      return hardware_interface::CallbackReturn::ERROR;
    }
  }

  // ROM ADD
  if (info_.gpios.size() != numbel_of_gpio_peripherals)
  { 
    RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "URDF has '%zu' GPIO components, '%zu' expected.", info_.gpios.size(), numbel_of_gpio_peripherals);
    return hardware_interface::CallbackReturn::ERROR;
  }

  // Initialize structs to zero
  std::memset(&transmit_data, 0, sizeof(PC_DATA));
  std::memset(&receive_data, 0, sizeof(MCU_DATA));

  for (size_t i = 0; i < number_of_input_output_gpio_peripherals; i++)
  { // အဲ့ဒီ gpio တစ်ခုစီမှာ command interface တစ်ခုစီပါရမယ်။
    if (info_.gpios[i].command_interfaces.size() != 1)
    {
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "GPIO component %s has '%ld' command interfaces, '%d' expected.", info_.gpios[i].name.c_str(), info_.gpios[i].command_interfaces.size(), 1);
      return hardware_interface::CallbackReturn::ERROR;
    }

    if (info_.gpios[i].state_interfaces.size() != 1)
    { // အဲ့ဒီ gpio တစ်ခုစီမှာ state interface တစ်ခုစီပါရမယ်။
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "GPIO component %s has '%ld' state interfaces, '%d' expected.", info_.gpios[i].name.c_str(), info_.gpios[i].state_interfaces.size(), 1);
      return hardware_interface::CallbackReturn::ERROR;
    }
  }


  for (size_t i = 12; i < numbel_of_gpio_peripherals; i++)
  { 
    if (info_.gpios[i].state_interfaces.size() != 1)
    { // အဲ့ဒီ gpio တစ်ခုစီမှာ state interface တစ်ခုစီပါရမယ်။
      RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "GPIO component %s has '%zu' state interfaces, '%d' expected.", info_.gpios[i].name.c_str(), info_.gpios[i].state_interfaces.size(), 1);
      return hardware_interface::CallbackReturn::ERROR;
    }
  }

  // ROM END

  return hardware_interface::CallbackReturn::SUCCESS;
}



hardware_interface::CallbackReturn 
ROMDynamicsStm32Hardware::on_configure(const rclcpp_lifecycle::State & /*previous_state*/) // Zero assignment လုပ်ပေးထားတယ်။
{
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Configuring ...please wait...");

  // ROM ADD
  std::fill(hw_gpio_commands.begin(), hw_gpio_commands.end(), 0);
  std::fill(hw_gpio_states.begin()  , hw_gpio_states.end()  , 0);

  // led နဲ့ estop status များကို zero လုပ်ပေးဖို့ လို/ မလို။

  // ROM END
  try
  {
    if (comms_.connected())
    {
      comms_.disconnect();
    }
    comms_.connect(
      cfg_.device, cfg_.baud_rate, cfg_.timeout_ms, cfg_.handshake_timeout_ms);
  }
  catch (const std::exception &e)
  {
    RCLCPP_ERROR(
      rclcpp::get_logger("ROMDynamicsStm32Hardware"),
      "Failed to configure serial connection: %s",
      e.what());
    return hardware_interface::CallbackReturn::ERROR;
  }

  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Successfully configured!");

  return hardware_interface::CallbackReturn::SUCCESS;
}



std::vector<hardware_interface::StateInterface> 
ROMDynamicsStm32Hardware::export_state_interfaces()     // MCU ကနေ ROS ကို သွားမည့်ကောင်တွေဖြစ်တယ်။
{ 
  std::vector<hardware_interface::StateInterface> state_interfaces;

  state_interfaces.emplace_back(hardware_interface::StateInterface(wheel_l_.name, hardware_interface::HW_IF_POSITION, &wheel_l_.pos));
  state_interfaces.emplace_back(hardware_interface::StateInterface(wheel_l_.name, hardware_interface::HW_IF_VELOCITY, &wheel_l_.vel));

  state_interfaces.emplace_back(hardware_interface::StateInterface(wheel_r_.name, hardware_interface::HW_IF_POSITION, &wheel_r_.pos));
  state_interfaces.emplace_back(hardware_interface::StateInterface(wheel_r_.name, hardware_interface::HW_IF_VELOCITY, &wheel_r_.vel));

  // ROM ADD
 
  hw_gpio_states.resize(numbel_of_gpio_peripherals);
  for (size_t i = 0; i < info_.gpios.size(); i++)     // gpio ရှိသလောက်
  {
    for (auto state_if : info_.gpios.at(i).state_interfaces) // gpio တစ်ခုဆီမှာ state interface ရှိသလောက်
    { // gpio ရဲ့ state ကို export လုပ်ရမယ်။
      state_interfaces.emplace_back(hardware_interface::StateInterface(info_.gpios.at(i).name, state_if.name, &hw_gpio_states[i]));
      #ifndef PRODUCTION
      RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Added %s/%s",info_.gpios.at(i).name.c_str(), state_if.name.c_str());
      #endif
    }
  }
  return state_interfaces;
}



std::vector<hardware_interface::CommandInterface> 
ROMDynamicsStm32Hardware::export_command_interfaces()   // MCU ကို သွားမည့်ကောင်တွေဖြစ်တယ်
{ 
  std::vector<hardware_interface::CommandInterface> command_interfaces;

  command_interfaces.emplace_back(hardware_interface::CommandInterface(
    wheel_l_.name, hardware_interface::HW_IF_VELOCITY, &wheel_l_.cmd));

  command_interfaces.emplace_back(hardware_interface::CommandInterface(
    wheel_r_.name, hardware_interface::HW_IF_VELOCITY, &wheel_r_.cmd));

  // ROM ADD
  hw_gpio_commands.resize(number_of_input_output_gpio_peripherals);
  for (size_t i = 0; i < number_of_input_output_gpio_peripherals; i++)
  {
    for (auto command_if : info_.gpios.at(i).command_interfaces)
    {
      command_interfaces.emplace_back(hardware_interface::CommandInterface(info_.gpios.at(i).name, command_if.name, &hw_gpio_commands[i]));
      #ifndef PRODUCTION
      RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Added %s/%s",info_.gpios.at(i).name.c_str(), command_if.name.c_str());
      #endif
    }
  }

  return command_interfaces;
}



hardware_interface::CallbackReturn 
ROMDynamicsStm32Hardware::on_cleanup(const rclcpp_lifecycle::State & /*previous_state*/)   // actual data များ Zero လုပ်ပေးထားတယ်။
{
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Cleaning up ...please wait...");
  if (comms_.connected())
  {
    comms_.disconnect();
  }
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Successfully cleaned up!");

  return hardware_interface::CallbackReturn::SUCCESS;
}



hardware_interface::CallbackReturn 
ROMDynamicsStm32Hardware::on_activate(const rclcpp_lifecycle::State & /*previous_state*/)  // desire, actual are zeros
{
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Activating ...please wait...");
  if (!comms_.connected())
  {
    return hardware_interface::CallbackReturn::ERROR;
  }
  
  // command and state should be equal when starting
  // position command , position state သာဆိုရင် ဒီအဆင့်မှာ equal ထားလို့ရတယ်။
  // command and state should be equal when starting
  wheel_l_.cmd = 0.0;
  wheel_r_.cmd = 0.0;
  for (uint i = 0; i < hw_gpio_commands.size(); i++)
  {
    hw_gpio_commands[i] = 0;
  }
  for (uint i = 0; i < hw_gpio_states.size(); i++)
  {
    hw_gpio_states[i]   = 0;
  }

  #ifdef USE_HANDSHAKE
  // Flush any stale data in the serial buffer before handshake
  comms_.flush();

  // Send handshake request to STM32 and wait for ACK
  const int max_handshake_attempts = 10;
  bool handshake_ok = false;

  for (int attempt = 0; attempt < max_handshake_attempts; attempt++)
  {
    RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Handshake attempt %d/%d ...", attempt + 1, max_handshake_attempts);
    std::string response = comms_.send_msg("ROM_HANDSHAKE\r\n");

    // Check if response contains ACK
    if (response.find("ROM_ACK") != std::string::npos)
    {
      handshake_ok = true;
      RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Handshake successful!");
      break;
    }
    else
    {
      RCLCPP_WARN(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Handshake attempt %d failed, response: '%s'", attempt + 1, response.c_str());
    }
  }

  if (!handshake_ok)
  {
    RCLCPP_ERROR(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Handshake failed after %d attempts!", max_handshake_attempts);
    return hardware_interface::CallbackReturn::ERROR;
  }
  #endif

  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Successfully activated!");

  return hardware_interface::CallbackReturn::SUCCESS;
}



hardware_interface::CallbackReturn 
ROMDynamicsStm32Hardware::on_deactivate(const rclcpp_lifecycle::State & /*previous_state*/) // ဘာမှမလုပ်
{
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Deactivating ...please wait...");

  #ifdef USE_HANDSHAKE
  // Tell STM32 to stop streaming data
  if (comms_.connected())
  {
    try
    {
      comms_.send_msgs("ROM_STOP\r\n");
      RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Sent ROM_STOP to STM32.");
    }
    catch (const std::exception &e)
    {
      RCLCPP_ERROR(
        rclcpp::get_logger("ROMDynamicsStm32Hardware"),
        "Failed to send ROM_STOP during deactivate: %s",
        e.what());
      return hardware_interface::CallbackReturn::ERROR;
    }
  }
  #endif

  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Successfully deactivated!");

  return hardware_interface::CallbackReturn::SUCCESS;
}



hardware_interface::return_type 
ROMDynamicsStm32Hardware::read(const rclcpp::Time & /*time*/, const rclcpp::Duration & period) // mcu က data ကို actual ထဲထည့်ထားတယ်။
{
  // warning hide
  ROM_UNUSED(period);

  if (!comms_.connected())
  {
    RCLCPP_WARN_THROTTLE(rclcpp::get_logger("DiffBotSystemHardware"), steady_clock_, 5000, "comms_.connected() is false.");
    return hardware_interface::return_type::ERROR;
  }
  bool read_status = comms_.read_values(&receive_data);
  if (!read_status)
  {
    RCLCPP_ERROR_THROTTLE(rclcpp::get_logger("DiffBotSystemHardware"), steady_clock_, 5000, "Failed to read values from the MCU.");
    #ifdef USE_HANDSHAKE
    // Cable disconnect ဖြစ်ရင် port ပိတ်သွားပြီ — ERROR return ပြီး controller_manager handle လုပ်ပါစေ
    if (!comms_.connected())
    {
      RCLCPP_FATAL(rclcpp::get_logger("DiffBotSystemHardware"), "Serial port disconnected! Cable may have been unplugged.");
      return hardware_interface::return_type::ERROR;
    }
    #endif
    return hardware_interface::return_type::ERROR;
  }
  else
  {
    int32_t calculated_checksum = calculateChecksumForMcuData(&receive_data);


    if( receive_data.checksum != calculated_checksum ) 
    { 
      RCLCPP_WARN_THROTTLE(rclcpp::get_logger("CHECKSUM"), steady_clock_, 5000, "ROM checksum calculation mismatch error"); 
      return hardware_interface::return_type::ERROR; // comment in Production
    }
    else 
    {
      #ifdef ROM_DEBUG1

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Right RPM        : %hd \033[1;0m",receive_data.right_actual_rpm);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Left RPM         : %hd \033[1;0m",receive_data.left_actual_rpm);
    
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Right Enc        : %d \033[1;0m",receive_data.right_encoder_count);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Left Enc         : %d \033[1;0m",receive_data.left_encoder_count);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m led1             : %hd \033[1;0m",receive_data.led1);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m led2             : %hd \033[1;0m",receive_data.led2);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m led3             : %hd \033[1;0m",receive_data.led3);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m led4             : %hd \033[1;0m",receive_data.led4);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m gpio1            : %hd \033[1;0m",receive_data.gpio1);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m gpio2            : %hd \033[1;0m",receive_data.gpio2);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m gpio3            : %hd \033[1;0m",receive_data.gpio3);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m gpio4            : %hd \033[1;0m",receive_data.gpio4);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m adc1             : %hd \033[1;0m",receive_data.adc1);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m adc2             : %hd \033[1;0m",receive_data.adc2);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m estop            : %hd \033[1;0m",receive_data.estop_status);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m shutdown         : %hd \033[1;0m",receive_data.emergency_shutdown);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m bump sensor      : %hd \033[1;0m",receive_data.bump1);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m temperature      : %.4f \033[1;0m",receive_data.temperature);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Volt             : %.4f \033[1;0m",receive_data.volt);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m Ampere           : %.4f \033[1;0m",receive_data.ampere);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m cliff            : %.4f \033[1;0m",receive_data.cliff);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m ir               : %.4f \033[1;0m",receive_data.ir);
    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m yaw vel          : %.4f \033[1;0m",receive_data.imu_z_velocity);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m yaw heading      : %.4f \033[1;0m",receive_data.imu_z_heading);

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35mRx\033[1;0m"), "\033[1;35m received chksum  : %d \033[1;0m",receive_data.checksum);
    

    RCLCPP_INFO(rclcpp::get_logger("\033[1;35m--\033[1;0m"), "\033[1;35m Calculated chksum: %d \033[1;0m",calculated_checksum);
  #endif
      // to transfer leds and estop state to gpio controller
      hw_gpio_states[0] = receive_data.led1;
      hw_gpio_states[1] = receive_data.led2;
      hw_gpio_states[2] = receive_data.led3;
      hw_gpio_states[3] = receive_data.led4; 

      hw_gpio_states[4] = receive_data.gpio1;
      hw_gpio_states[5] = receive_data.gpio2;
      hw_gpio_states[6] = receive_data.gpio3;
      hw_gpio_states[7] = receive_data.gpio4; 

      hw_gpio_states[8] = receive_data.adc1;
      hw_gpio_states[9] = receive_data.adc2;
      
      // if(receive_data.estop_status)
      // {
      //   hw_gpio_states[10]= 0;
      // }
      // else{
      //   hw_gpio_states[10]= 1;
      // }
      int16_t x = receive_data.estop_status;
      hw_gpio_states[10] = x ^ 1;

      hw_gpio_states[11]= receive_data.emergency_shutdown;

      hw_gpio_states[12]= receive_data.bump1;
      hw_gpio_states[13]= receive_data.temperature;
      hw_gpio_states[14]= receive_data.volt; 
      hw_gpio_states[15]= receive_data.ampere;
      hw_gpio_states[16]= receive_data.cliff;
      hw_gpio_states[17]= receive_data.ir;
      hw_gpio_states[18]= receive_data.imu_z_velocity; 
      hw_gpio_states[19]= receive_data.imu_z_heading;

      #ifdef ROM_DEBUG2
      // RCLCPP_INFO(rclcpp::get_logger("\033[1;35mLED 1\033[1;0m"), "\033[1;35m %f \033[1;0m", hw_gpio_states[0]);
      // RCLCPP_INFO(rclcpp::get_logger("\033[1;35mLED 2\033[1;0m"), "\033[1;35m %f \033[1;0m", hw_gpio_states[1]);
      // RCLCPP_INFO(rclcpp::get_logger("\033[1;35mLED 3\033[1;0m"), "\033[1;35m %f \033[1;0m", hw_gpio_states[2]);
      // RCLCPP_INFO(rclcpp::get_logger("\033[1;35mLED 4\033[1;0m"), "\033[1;35m %f \033[1;0m", hw_gpio_states[3]);
      RCLCPP_INFO(rclcpp::get_logger("\033[1;35mEstop Status\033[1;0m"), "\033[1;35m %f \033[1;0m", hw_gpio_states[10]);
      RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "GPIOs hw_gpio_states[] read!");
      #endif

      // Encoder values to wheel positions ( Author say check encoder overflows )
      // တကယ်လို့ encoder counts နဲ့ သုံးရင် အောက်ပါ codes များ မလိုလောက်ပါ။
      // လိုအပ်ချက်ပေါ်မူတည်ပြီး ပြင်ဆင်ပေးဖို့လိုတယ်။

      wheel_l_.actual_rpm = receive_data.left_actual_rpm;
      wheel_r_.actual_rpm = receive_data.right_actual_rpm;

      // Static variables to store last valid encoder positions when robot was moving
      static int frozen_left_enc = 0;
      static int frozen_right_enc = 0;
      static double frozen_left_pos = 0.0;
      static double frozen_right_pos = 0.0;
      static bool first_read = true;

      // Get current encoder values
      int current_left_enc = receive_data.left_encoder_count;
      int current_right_enc = receive_data.right_encoder_count;

      // Check if robot is moving with RPM threshold to filter noise
      // Consider stopped if both RPMs are below threshold (±1 RPM)
      const int rpm_threshold = 1;
      bool left_moving = (abs(wheel_l_.actual_rpm) > rpm_threshold);
      bool right_moving = (abs(wheel_r_.actual_rpm) > rpm_threshold);
      bool robot_moving = (left_moving || right_moving);

      if (robot_moving || first_read) {
        // Robot is moving - use actual encoder values
        wheel_l_.enc = current_left_enc;
        wheel_r_.enc = current_right_enc;
        wheel_l_.pos = wheel_l_.calc_enc_angle();
        wheel_r_.pos = wheel_r_.calc_enc_angle();
        wheel_l_.vel = wheel_l_.actual_rpm * 0.10471975511965977;
        wheel_r_.vel = wheel_r_.actual_rpm * 0.10471975511965977;
        
        // Save these as frozen values for when robot stops
        frozen_left_enc = wheel_l_.enc;
        frozen_right_enc = wheel_r_.enc;
        frozen_left_pos = wheel_l_.pos;
        frozen_right_pos = wheel_r_.pos;
      } else {
        // Robot is stopped (both RPMs are 0) - freeze position and set velocity to 0
        wheel_l_.enc = frozen_left_enc;
        wheel_r_.enc = frozen_right_enc;
        wheel_l_.pos = frozen_left_pos;
        wheel_r_.pos = frozen_right_pos;
        wheel_l_.vel = 0.0;
        wheel_r_.vel = 0.0;
      }

      first_read = false;

      #ifdef ROM_DEBUG
      //RCLCPP_INFO(rclcpp::get_logger("\033[1;36mIncoming Message\033[1;0m"), "\033[1;36m%d %d %d %d %d\033[1;0m", wheel_r_.actual_rpm, wheel_l_.actual_rpm, wheel_r_.enc, wheel_l_.enc, wheel_r_.bat_status);
      //RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m Right Enc      : %d \033[1;0m",wheel_r_.enc);
      //RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m Left Enc       : %d \033[1;0m",wheel_l_.enc);
      RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m Actual_right      : %d \033[1;0m",wheel_r_.actual_rpm);
      RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m Actual_left       : %d \033[1;0m",wheel_l_.actual_rpm);
      #endif
    }  
  }

  #ifdef ROM_DEBUG1
  RCLCPP_INFO(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "GPIOs successfully read!");
  #endif
  return hardware_interface::return_type::OK;
}



hardware_interface::return_type 
ROMDynamicsStm32Hardware::write(const rclcpp::Time & /*time*/, const rclcpp::Duration & /*period*/) // PC က desire ကို mcu ထဲထည့်။
{
  if (!comms_.connected())
  {
    RCLCPP_WARN_THROTTLE(rclcpp::get_logger("ROMDynamicsStm32Hardware"), steady_clock_, 5000, "comms_.connected() is false.");
    return hardware_interface::return_type::ERROR;
  }
  
  // ဒါက radian per second ကို revolute per minute ပြောင်းဖို့လိုတယ်။
  transmit_data.left_desire_rpm  = (wheel_l_.cmd * 9.54929658551) * rpm_speed_up_ration; // 60/(2*pi)
  transmit_data.right_desire_rpm = (wheel_r_.cmd * 9.54929658551) * rpm_speed_up_ration;
  //transmit_data.left_desire_rpm  = 5;
  //transmit_data.right_desire_rpm = -5;

  // ROM ADD
  hw_gpio_commands[0] > 0  ?  transmit_data.led1  = 1  :  transmit_data.led1 = 0;
  hw_gpio_commands[1] > 0  ?  transmit_data.led2  = 1  :  transmit_data.led2 = 0;
  hw_gpio_commands[2] > 0  ?  transmit_data.led3  = 1  :  transmit_data.led3 = 0;
  hw_gpio_commands[3] > 0  ?  transmit_data.led4  = 1  :  transmit_data.led4 = 0;

  hw_gpio_commands[4] > 0  ?  transmit_data.gpio1 = 1  :  transmit_data.gpio1 = 0;
  hw_gpio_commands[5] > 0  ?  transmit_data.gpio2 = 1  :  transmit_data.gpio2 = 0;
  hw_gpio_commands[6] > 0  ?  transmit_data.gpio3 = 1  :  transmit_data.gpio3 = 0;
  hw_gpio_commands[7] > 0  ?  transmit_data.gpio4 = 1  :  transmit_data.gpio4 = 0;

  hw_gpio_commands[8] > 0  ?  transmit_data.adc1  = 1  :  transmit_data.adc1 = 0;
  hw_gpio_commands[9] > 0  ?  transmit_data.adc2  = 1  :  transmit_data.adc2 = 0;
  hw_gpio_commands[10]> 0  ?  transmit_data.estop_status       = 1  :  transmit_data.estop_status = 0;
  hw_gpio_commands[11]> 0  ?  transmit_data.emergency_shutdown = 1  :  transmit_data.emergency_shutdown = 0;
  
  // ROM END
  int32_t chksum = calculateChecksumForPcData(&transmit_data);
  transmit_data.checksum = chksum;
  comms_.set_parameter(&transmit_data);

  #ifdef USE_HANDSHAKE
  // Cable disconnect ဖြစ်ရင် set_parameter ထဲမှာ safe_disconnect ခေါ်ပြီးပြီ
  if (!comms_.connected())
  {
    RCLCPP_FATAL(rclcpp::get_logger("ROMDynamicsStm32Hardware"), "Serial port disconnected during write!");
    return hardware_interface::return_type::ERROR;
  }
  #endif

  #ifdef ROM_DEBUG2

  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m rcmd     : %.6f \033[1;0m",wheel_r_.cmd);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m lcmd     : %.6f \033[1;0m",wheel_l_.cmd);
  
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m rdr      : %d \033[1;0m",transmit_data.right_desire_rpm);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m ldr      : %d \033[1;0m",transmit_data.left_desire_rpm);

  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m led1     : %d \033[1;0m",transmit_data.led1);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m led2     : %d \033[1;0m",transmit_data.led2);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m led3     : %d \033[1;0m",transmit_data.led3);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m led4     : %d \033[1;0m",transmit_data.led4);

  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m gpio1    : %d \033[1;0m",transmit_data.gpio1);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m gpio2    : %d \033[1;0m",transmit_data.gpio2);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m gpio3    : %d \033[1;0m",transmit_data.gpio3);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m gpio4    : %d \033[1;0m",transmit_data.gpio4);

  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m adc1     : %d \033[1;0m",transmit_data.adc1);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m adc2     : %d \033[1;0m",transmit_data.adc2);

  RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m estop    : %d \033[1;0m",transmit_data.estop_status);
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m shut     : %d \033[1;0m",transmit_data.emergency_shutdown);
  
  // RCLCPP_INFO(rclcpp::get_logger("\033[1;32mTx\033[1;0m"), "\033[1;32m CheckSum : %d \033[1;0m",transmit_data.checksum);
  #endif
  
  return hardware_interface::return_type::OK;
}

}  // namespace stm32f4_system_interface_gpio



#include "pluginlib/class_list_macros.hpp"
PLUGINLIB_EXPORT_CLASS(
  stm32f4_system_interface_gpio::ROMDynamicsStm32Hardware, hardware_interface::SystemInterface)