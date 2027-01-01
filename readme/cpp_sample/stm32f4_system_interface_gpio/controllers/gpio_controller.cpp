#include "stm32f4_system_interface_gpio/gpio_controller.hpp"

#include <string>

#include "rclcpp_lifecycle/lifecycle_node.hpp"

namespace stm32f4_system_interface_gpio
{
namespace
{
bool is_periodic_publish_due(
  double now_seconds, double rate_hz, double & last_publish_seconds)
{
  if (rate_hz <= 0.0) {
    return false;
  }
  const double period_seconds = 1.0 / rate_hz;
  if (
    last_publish_seconds < 0.0 || now_seconds < last_publish_seconds ||
    now_seconds - last_publish_seconds >= period_seconds - 1e-9)
  {
    last_publish_seconds = now_seconds;
    return true;
  }
  return false;
}

bool load_positive_rate_parameter(
  rclcpp_lifecycle::LifecycleNode & node,
  const std::string & parameter_name,
  double & destination)
{
  destination = node.get_parameter(parameter_name).as_double();
  if (destination > 0.0) {
    return true;
  }
  RCLCPP_ERROR(
    node.get_logger(),
    "Parameter '%s' must be greater than zero; got %.3f",
    parameter_name.c_str(), destination);
  return false;
}
}  // namespace

controller_interface::CallbackReturn GPIOController::on_init()
{ // Edited
  try
  {
    auto_declare<std::vector<std::string>>("inputs", std::vector<std::string>()); // ?
    auto_declare<std::vector<std::string>>("outputs", std::vector<std::string>());
    auto_declare<double>("io_status_publish_rate_hz", 1.0);
    auto_declare<double>("power_status_publish_rate_hz", 1.0);
    auto_declare<double>("safety_status_publish_rate_hz", 10.0);
    auto_declare<double>("imu_status_publish_rate_hz", 100.0);
  }
  catch (const std::exception & e)
  {
    fprintf(stderr, "Exception thrown during init stage with message: %s \n", e.what());
    return controller_interface::CallbackReturn::ERROR;
  }
  return controller_interface::CallbackReturn::SUCCESS;
}



controller_interface::InterfaceConfiguration GPIOController::command_interface_configuration() const
{ // Edited
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  config.names = outputs_;

  return config;
}



controller_interface::InterfaceConfiguration GPIOController::state_interface_configuration() const
{ // Edited
  controller_interface::InterfaceConfiguration config;
  config.type = controller_interface::interface_configuration_type::INDIVIDUAL;
  config.names = inputs_;

  return config;
}



controller_interface::return_type GPIOController::update(
  const rclcpp::Time & time, const rclcpp::Duration & /*period*/)
{ 
  const double now_seconds = time.seconds();
  const bool publish_io_status = is_periodic_publish_due(
    now_seconds, io_status_publish_rate_hz_, io_status_last_publish_seconds_);
  const bool publish_power_status = is_periodic_publish_due(
    now_seconds, power_status_publish_rate_hz_, power_status_last_publish_seconds_);
  const bool publish_safety_status = is_periodic_publish_due(
    now_seconds, safety_status_publish_rate_hz_, safety_status_last_publish_seconds_);
  const bool publish_imu_status = is_periodic_publish_due(
    now_seconds, imu_status_publish_rate_hz_, imu_status_last_publish_seconds_);

  RCLCPP_DEBUG(get_node()->get_logger(), "%s: (%f)", state_interfaces_[0].get_name().c_str(), state_interfaces_[0].get_value());
  

  if (publish_io_status) {
    gpio_msg0_.data = static_cast<float>(state_interfaces_[0].get_value());
    gpio_publisher0_->publish(gpio_msg0_);

    gpio_msg1_.data = static_cast<float>(state_interfaces_[1].get_value());
    gpio_publisher1_->publish(gpio_msg1_);

    gpio_msg2_.data = static_cast<float>(state_interfaces_[2].get_value());
    gpio_publisher2_->publish(gpio_msg2_);

    gpio_msg3_.data = static_cast<float>(state_interfaces_[3].get_value());
    gpio_publisher3_->publish(gpio_msg3_);


  
    gpio_msg4_.data = static_cast<float>(state_interfaces_[4].get_value());
    gpio_publisher4_->publish(gpio_msg4_);

    gpio_msg5_.data = static_cast<float>(state_interfaces_[5].get_value());
    gpio_publisher5_->publish(gpio_msg5_);

    gpio_msg6_.data = static_cast<float>(state_interfaces_[6].get_value());
    gpio_publisher6_->publish(gpio_msg6_);

    gpio_msg7_.data = static_cast<float>(state_interfaces_[7].get_value());
    gpio_publisher7_->publish(gpio_msg7_);



    gpio_msg8_.data = static_cast<float>(state_interfaces_[8].get_value());
    gpio_publisher8_->publish(gpio_msg8_);

    gpio_msg9_.data = static_cast<float>(state_interfaces_[9].get_value());
    gpio_publisher9_->publish(gpio_msg9_);
  }

  if (publish_safety_status) {
    gpio_msg10_.data = static_cast<float>(state_interfaces_[10].get_value());
    gpio_publisher10_->publish(gpio_msg10_);

    gpio_msg11_.data = static_cast<float>(state_interfaces_[11].get_value());
    gpio_publisher11_->publish(gpio_msg11_);


    gpio_msg12_.data = static_cast<float>(state_interfaces_[12].get_value());
    gpio_publisher12_->publish(gpio_msg12_);

    gpio_msg16_.data = static_cast<float>(state_interfaces_[16].get_value());
    gpio_publisher16_->publish(gpio_msg16_);

    gpio_msg17_.data = static_cast<float>(state_interfaces_[17].get_value());
    gpio_publisher17_->publish(gpio_msg17_);
  }

  if (publish_power_status) {
    gpio_msg13_.data = static_cast<float>(state_interfaces_[13].get_value());
    gpio_publisher13_->publish(gpio_msg13_);

    gpio_msg14_.data = static_cast<float>(state_interfaces_[14].get_value());
    gpio_publisher14_->publish(gpio_msg14_);

    gpio_msg15_.data = static_cast<float>(state_interfaces_[15].get_value());
    gpio_publisher15_->publish(gpio_msg15_);
  }

  if (publish_imu_status) {
    gpio_msg18_.data = static_cast<float>(state_interfaces_[18].get_value());
    gpio_publisher18_->publish(gpio_msg18_);

    gpio_msg19_.data = static_cast<float>(state_interfaces_[19].get_value());
    gpio_publisher19_->publish(gpio_msg19_);
  }

  

  if (command_ptr0 != nullptr) {
    command_interfaces_[0].set_value(command_ptr0->data);
  }
  if (command_ptr1 != nullptr) {
    command_interfaces_[1].set_value(command_ptr1->data);
    //RCLCPP_DEBUG(get_node()->get_logger(), "%s: (%f)", command_interfaces_[1].get_name().c_str(), command_interfaces_[1].get_value());
  }
  if (command_ptr2 != nullptr) {
    command_interfaces_[2].set_value(command_ptr2->data);
  }
  if (command_ptr3 != nullptr) {
    command_interfaces_[3].set_value(command_ptr3->data);
  }


  if (command_ptr4 != nullptr) {
    command_interfaces_[4].set_value(command_ptr4->data);
  }
  if (command_ptr5 != nullptr) {
    command_interfaces_[5].set_value(command_ptr5->data);
  }
  if (command_ptr6 != nullptr) {
    command_interfaces_[6].set_value(command_ptr6->data);
  }
  if (command_ptr7 != nullptr) {
    command_interfaces_[7].set_value(command_ptr7->data);
  }


  if (command_ptr8 != nullptr) {
    command_interfaces_[8].set_value(command_ptr8->data);
  }
  if (command_ptr9 != nullptr) {
    command_interfaces_[9].set_value(command_ptr9->data);
  }
  if (command_ptr10 != nullptr) {
    command_interfaces_[10].set_value(command_ptr10->data);
  }
  if (command_ptr11 != nullptr) {
    command_interfaces_[11].set_value(command_ptr11->data);
  }


  return controller_interface::return_type::OK;
}



controller_interface::CallbackReturn GPIOController::on_configure(
  const rclcpp_lifecycle::State & /*previous_state*/)
{ // Edited
  try
  {
    inputs_ = get_node()->get_parameter("inputs").as_string_array();
    outputs_ = get_node()->get_parameter("outputs").as_string_array();
    if (
      !load_positive_rate_parameter(
        *get_node(), "io_status_publish_rate_hz", io_status_publish_rate_hz_) ||
      !load_positive_rate_parameter(
        *get_node(), "power_status_publish_rate_hz", power_status_publish_rate_hz_) ||
      !load_positive_rate_parameter(
        *get_node(), "safety_status_publish_rate_hz", safety_status_publish_rate_hz_) ||
      !load_positive_rate_parameter(
        *get_node(), "imu_status_publish_rate_hz", imu_status_publish_rate_hz_))
    {
      return LifecycleNodeInterface::CallbackReturn::ERROR;
    }
    io_status_last_publish_seconds_ = -1.0;
    power_status_last_publish_seconds_ = -1.0;
    safety_status_last_publish_seconds_ = -1.0;
    imu_status_last_publish_seconds_ = -1.0;

    initMsgs();

    // register publisher
    // Original --> gpio_publisher_ = get_node()->create_publisher<control_msgs::msg::InterfaceValue>(
    //   "~/inputs", rclcpp::SystemDefaultsQoS());

    gpio_publisher0_ = get_node()->create_publisher<romCmdType>(
      "~/led1/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher1_ = get_node()->create_publisher<romCmdType>(
      "~/led2/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher2_ = get_node()->create_publisher<romCmdType>(
      "~/led3/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher3_ = get_node()->create_publisher<romCmdType>(
      "~/led4/status",  rclcpp::SystemDefaultsQoS());

    gpio_publisher4_ = get_node()->create_publisher<romCmdType>(
      "~/gpio1/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher5_ = get_node()->create_publisher<romCmdType>(
      "~/gpio2/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher6_ = get_node()->create_publisher<romCmdType>(
      "~/gpio3/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher7_ = get_node()->create_publisher<romCmdType>(
      "~/gpio4/status",  rclcpp::SystemDefaultsQoS());

    gpio_publisher8_ = get_node()->create_publisher<romCmdType>(
      "~/adc1/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher9_ = get_node()->create_publisher<romCmdType>(
      "~/adc2/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher10_ = get_node()->create_publisher<romCmdType>(
      "~/estop/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher11_ = get_node()->create_publisher<romCmdType>(
      "~/shutdown/status",  rclcpp::SystemDefaultsQoS());


    gpio_publisher12_ = get_node()->create_publisher<romCmdType>(
      "~/bump/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher13_ = get_node()->create_publisher<romCmdType>(
      "~/temperature/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher14_ = get_node()->create_publisher<romCmdType>(
      "~/volt/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher15_ = get_node()->create_publisher<romCmdType>(
      "~/ampere/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher16_ = get_node()->create_publisher<romCmdType>(
      "~/cliff/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher17_ = get_node()->create_publisher<romCmdType>(
      "~/ir/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher18_ = get_node()->create_publisher<romCmdType>(
      "~/yaw_velocity/status",  rclcpp::SystemDefaultsQoS());
    gpio_publisher19_ = get_node()->create_publisher<romCmdType>(
      "~/yaw_heading/status",  rclcpp::SystemDefaultsQoS());


    // register subscriber
    // Original --> subscription_command_ = get_node()->create_subscription<CmdType>(
    //   "~/commands", rclcpp::SystemDefaultsQoS(),
    //   [this](const CmdType::SharedPtr msg) { output_cmd_ptr_ = msg; });
    
    subscription_command0_ = get_node()->create_subscription<romCmdType>(
      "~/led1/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr0 = msg; });
    subscription_command1_ = get_node()->create_subscription<romCmdType>(
      "~/led2/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr1 = msg; });
    subscription_command2_ = get_node()->create_subscription<romCmdType>(
      "~/led3/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr2 = msg; });
    subscription_command3_ = get_node()->create_subscription<romCmdType>(
      "~/led4/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr3 = msg; });

    
    subscription_command4_ = get_node()->create_subscription<romCmdType>(
      "~/gpio1/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr4 = msg; });
    subscription_command5_ = get_node()->create_subscription<romCmdType>(
      "~/gpio2/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr5 = msg; });
    subscription_command6_ = get_node()->create_subscription<romCmdType>(
      "~/gpio3/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr6 = msg; });
    subscription_command7_ = get_node()->create_subscription<romCmdType>(
      "~/gpio4/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr7 = msg; });


    subscription_command8_ = get_node()->create_subscription<romCmdType>(
      "~/adc1/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr8 = msg; });
    subscription_command9_ = get_node()->create_subscription<romCmdType>(
      "~/adc2/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr9 = msg; });
    subscription_command10_ = get_node()->create_subscription<romCmdType>(
      "~/estop/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr10 = msg; });
    subscription_command11_ = get_node()->create_subscription<romCmdType>(
      "~/shutdown/command",  rclcpp::SystemDefaultsQoS(),
      [this](const romCmdType::SharedPtr msg) { command_ptr11 = msg; });
  }
  catch (...)
  {
    return LifecycleNodeInterface::CallbackReturn::ERROR;
  }
  return LifecycleNodeInterface::CallbackReturn::SUCCESS;
}



void GPIOController::initMsgs()
{ // Edited
  //gpio_msg_.interface_names = inputs_;
  //gpio_msg_.values.resize(inputs_.size());
  gpio_msg0_.data = 0; 
  gpio_msg1_.data = 0; 
  gpio_msg2_.data = 0; 
  gpio_msg3_.data = 0; 

  gpio_msg4_.data = 0; 
  gpio_msg5_.data = 0; 
  gpio_msg6_.data = 0; 
  gpio_msg7_.data = 0; 

  gpio_msg8_.data = 0; 
  gpio_msg9_.data = 0; 
  gpio_msg10_.data = 0; 
  gpio_msg11_.data = 0; 

  gpio_msg12_.data = 0; 
  gpio_msg13_.data = 0; 
  gpio_msg14_.data = 0; 
  gpio_msg15_.data = 0; 
  gpio_msg16_.data = 0; 
  gpio_msg17_.data = 0; 
  gpio_msg18_.data = 0; 
  gpio_msg19_.data = 0; 
}



controller_interface::CallbackReturn GPIOController::on_activate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{ // Edited
  io_status_last_publish_seconds_ = -1.0;
  power_status_last_publish_seconds_ = -1.0;
  safety_status_last_publish_seconds_ = -1.0;
  imu_status_last_publish_seconds_ = -1.0;
  return LifecycleNodeInterface::CallbackReturn::SUCCESS;
}



controller_interface::CallbackReturn GPIOController::on_deactivate(
  const rclcpp_lifecycle::State & /*previous_state*/)
{ // Edited
  try
  {
    // reset publisher
    gpio_publisher0_.reset();
    gpio_publisher1_.reset();
    gpio_publisher2_.reset();
    gpio_publisher3_.reset();

    gpio_publisher4_.reset();
    gpio_publisher5_.reset();
    gpio_publisher6_.reset();
    gpio_publisher7_.reset();

    gpio_publisher8_.reset();
    gpio_publisher9_.reset();
    gpio_publisher10_.reset();
    gpio_publisher11_.reset();

    gpio_publisher12_.reset();
    gpio_publisher13_.reset();
    gpio_publisher14_.reset();
    gpio_publisher15_.reset();
    gpio_publisher16_.reset();
    gpio_publisher17_.reset();
    gpio_publisher18_.reset();
    gpio_publisher19_.reset();
  }
  catch (...)
  {
    return LifecycleNodeInterface::CallbackReturn::ERROR;
  }
  return LifecycleNodeInterface::CallbackReturn::SUCCESS;
}

}  // namespace stm32f4_system_interface_gpio



#include "pluginlib/class_list_macros.hpp"

PLUGINLIB_EXPORT_CLASS(
  stm32f4_system_interface_gpio::GPIOController, controller_interface::ControllerInterface)
