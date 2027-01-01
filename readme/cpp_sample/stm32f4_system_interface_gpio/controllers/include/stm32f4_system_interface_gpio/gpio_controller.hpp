#ifndef stm32f4_system_interface_gpio__GPIO_CONTROLLER_HPP_
#define stm32f4_system_interface_gpio__GPIO_CONTROLLER_HPP_

#include <memory>
#include <string>
#include <vector>

#include "control_msgs/msg/interface_value.hpp"
#include "std_msgs/msg/float64_multi_array.hpp"
#include "std_msgs/msg/float32.hpp"
#include "controller_interface/controller_interface.hpp"

namespace stm32f4_system_interface_gpio
{
using CmdType = std_msgs::msg::Float64MultiArray;
using romCmdType = std_msgs::msg::Float32;  // ROM ADD

class GPIOController : public controller_interface::ControllerInterface
{
public:
  RCLCPP_SHARED_PTR_DEFINITIONS(GPIOController);

  controller_interface::InterfaceConfiguration command_interface_configuration() const override;

  controller_interface::InterfaceConfiguration state_interface_configuration() const override;

  controller_interface::return_type update(
    const rclcpp::Time & time, const rclcpp::Duration & period) override;

  CallbackReturn on_configure(const rclcpp_lifecycle::State & previous_state) override;

  CallbackReturn on_activate(const rclcpp_lifecycle::State & previous_state) override;

  CallbackReturn on_deactivate(const rclcpp_lifecycle::State & previous_state) override;

  CallbackReturn on_init() override;

private:
  std::vector<std::string> inputs_;
  std::vector<std::string> outputs_;
  double io_status_publish_rate_hz_ = 1.0;
  double power_status_publish_rate_hz_ = 1.0;
  double safety_status_publish_rate_hz_ = 10.0;
  double imu_status_publish_rate_hz_ = 100.0;
  double io_status_last_publish_seconds_ = -1.0;
  double power_status_last_publish_seconds_ = -1.0;
  double safety_status_last_publish_seconds_ = -1.0;
  double imu_status_last_publish_seconds_ = -1.0;

protected:
  void initMsgs();

  // internal commands
  //Original--> std::shared_ptr<CmdType> output_cmd_ptr_;
  std::shared_ptr<romCmdType> command_ptr0; // ROM ADD
  std::shared_ptr<romCmdType> command_ptr1;
  std::shared_ptr<romCmdType> command_ptr2;
  std::shared_ptr<romCmdType> command_ptr3;

  std::shared_ptr<romCmdType> command_ptr4; 
  std::shared_ptr<romCmdType> command_ptr5;
  std::shared_ptr<romCmdType> command_ptr6;
  std::shared_ptr<romCmdType> command_ptr7;

  std::shared_ptr<romCmdType> command_ptr8; 
  std::shared_ptr<romCmdType> command_ptr9;
  std::shared_ptr<romCmdType> command_ptr10;
  std::shared_ptr<romCmdType> command_ptr11;


  // publisher
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher0_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher1_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher2_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher3_;

  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher4_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher5_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher6_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher7_;

  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher8_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher9_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher10_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher11_;

  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher12_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher13_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher14_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher15_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher16_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher17_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher18_;
  std::shared_ptr<rclcpp::Publisher<std_msgs::msg::Float32>> gpio_publisher19_;

  //Original --> control_msgs::msg::InterfaceValue gpio_msg_;
  std_msgs::msg::Float32 gpio_msg0_; 
  std_msgs::msg::Float32 gpio_msg1_; 
  std_msgs::msg::Float32 gpio_msg2_; 
  std_msgs::msg::Float32 gpio_msg3_; 

  std_msgs::msg::Float32 gpio_msg4_; 
  std_msgs::msg::Float32 gpio_msg5_; 
  std_msgs::msg::Float32 gpio_msg6_; 
  std_msgs::msg::Float32 gpio_msg7_; 

  std_msgs::msg::Float32 gpio_msg8_; 
  std_msgs::msg::Float32 gpio_msg9_; 
  std_msgs::msg::Float32 gpio_msg10_; 
  std_msgs::msg::Float32 gpio_msg11_; 

  std_msgs::msg::Float32 gpio_msg12_; 
  std_msgs::msg::Float32 gpio_msg13_; 
  std_msgs::msg::Float32 gpio_msg14_; 
  std_msgs::msg::Float32 gpio_msg15_; 
  std_msgs::msg::Float32 gpio_msg16_; 
  std_msgs::msg::Float32 gpio_msg17_; 
  std_msgs::msg::Float32 gpio_msg18_; 
  std_msgs::msg::Float32 gpio_msg19_; 

  // subscriber
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command0_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command1_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command2_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command3_;

  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command4_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command5_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command6_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command7_;

  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command8_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command9_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command10_;
  rclcpp::Subscription<romCmdType>::SharedPtr subscription_command11_;
};
}  // namespace stm32f4_system_interface_gpio

#endif  // stm32f4_system_interface_gpio__GPIO_CONTROLLER_HPP_
