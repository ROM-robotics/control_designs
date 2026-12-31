#ifndef stm32f4_system_interface_gpio_COMMS_HPP
#define stm32f4_system_interface_gpio_COMMS_HPP

// #include <cstring>
#include <sstream>
// #include <cstdlib>
#include <libserial/SerialPort.h>
#include <iostream>
#include <cstdint>
#include <vector>

#include "stm32f4_system_interface_gpio/rom_communication.h"

#define USE_HANDSHAKE

LibSerial::BaudRate convert_baud_rate(int baud_rate)
{
  // Just handle some common baud rates
  switch (baud_rate)
  {
    case 1200: return LibSerial::BaudRate::BAUD_1200;
    case 1800: return LibSerial::BaudRate::BAUD_1800;
    case 2400: return LibSerial::BaudRate::BAUD_2400;
    case 4800: return LibSerial::BaudRate::BAUD_4800;
    case 9600: return LibSerial::BaudRate::BAUD_9600;
    case 19200: return LibSerial::BaudRate::BAUD_19200;
    case 38400: return LibSerial::BaudRate::BAUD_38400;
    case 57600: return LibSerial::BaudRate::BAUD_57600;
    case 115200: return LibSerial::BaudRate::BAUD_115200;
    case 230400: return LibSerial::BaudRate::BAUD_230400;
    case 460800: return LibSerial::BaudRate::BAUD_460800;
    case 921600: return LibSerial::BaudRate::BAUD_921600;
    default:
      std::cout << "Error! Baud rate " << baud_rate << " not supported! Default to 115200" << std::endl;
      return LibSerial::BaudRate::BAUD_115200;
  }
}

class STM32Board
{

public:

  STM32Board() = default;

  void connect(
    const std::string &serial_device,
    int32_t baud_rate,
    int32_t data_timeout_ms,
    int32_t handshake_timeout_ms)
  {  
    timeout_ms_ = data_timeout_ms;
    handshake_timeout_ms_ = handshake_timeout_ms;
    serial_conn_.Open(serial_device);
    serial_conn_.SetBaudRate(convert_baud_rate(baud_rate));
  }

  void disconnect() {  serial_conn_.Close();  }

  bool connected() const  {   return serial_conn_.IsOpen();  }

  void flush() { serial_conn_.FlushIOBuffers(); }

  std::string send_msg(const std::string &msg_to_send, bool print_output = false)
  {
    serial_conn_.FlushIOBuffers(); // Just in case
    serial_conn_.Write(msg_to_send);

    std::string response = "";
    try
    {
      // Responses end with \r\n so we will read up to (and including) the \n.
      serial_conn_.ReadLine(response, '\n', handshake_timeout_ms_);
    }
    catch (const LibSerial::ReadTimeout&)
    {
        std::cerr << "The ReadByte() call has timed out." << std::endl ;
    }

    if (print_output)
    {
      std::cout << "Sent: " << msg_to_send << " Recv: " << response << std::endl;
    }

    return response;
  }

  void send_msgs(const std::string &msg_to_send, bool print_output = false)
  {
    (void)print_output; // Suppress unused parameter warning
    serial_conn_.FlushIOBuffers(); // Just in case
    serial_conn_.Write(msg_to_send);  //how to check wrote or not??
  }

  std::string read_msg()
  {
    serial_conn_.FlushIOBuffers(); // Just in case

    std::string response = "";
    try
    {
      // Responses end with \r\n so we will read up to (and including) the \n.
      serial_conn_.ReadLine(response, '\n', timeout_ms_);
    }
    catch (const LibSerial::ReadTimeout&)
    {
        std::cerr << "The ReadByte() call has timed out." << std::endl ;
    }
    return response;
  }


  bool read_values(MCU_DATA *data)
  {
    if (try_parse_frame_from_buffer(data)) {
      return true;
    }

    while (true)
    {
      try
      {
        char raw_byte = 0;
        serial_conn_.ReadByte(raw_byte, timeout_ms_);
        rx_buffer_.push_back(static_cast<uint8_t>(raw_byte));

        if (rx_buffer_.size() > kMaxRxBufferSize) {
          rx_buffer_.erase(rx_buffer_.begin(), rx_buffer_.begin() + (rx_buffer_.size() - kMaxRxBufferSize));
        }

        if (try_parse_frame_from_buffer(data)) {
          return true;
        }
      }
      catch (const LibSerial::ReadTimeout&)
      {
          std::cerr << "The ReadByte() call has timed out." << std::endl;
          return false;
      }
      #ifdef USE_HANDSHAKE
      catch (const std::exception &e)
      {
          // Cable disconnect / device removed -> I/O error
          std::cerr << "[HANDSHAKE] Serial read I/O error: " << e.what() << std::endl;
          safe_disconnect();
          return false;
      }
      #endif
    }

  }
  
  // transmit
  void set_parameter(PC_DATA *my_struct)
  {
    // original version
    //const std::string binary_payload( reinterpret_cast<const char *>(my_struct), sizeof(PC_DATA));

    // replace version
    std::vector<uint8_t> binary_payload(sizeof(PC_DATA));
    std::memcpy(binary_payload.data(), my_struct, sizeof(PC_DATA));

    #ifdef USE_HANDSHAKE
    try 
    {
      serial_conn_.Write(binary_payload);
    } 
    catch (const std::exception &e) 
    {
      std::cerr << "[HANDSHAKE] Serial write I/O error: " << e.what() << std::endl;
      safe_disconnect();
    }

    #else
      serial_conn_.Write(binary_payload);
    #endif
  }

  #ifdef USE_HANDSHAKE
  /**
   * @brief Safe disconnect — cable ဖြုတ်/device ပျောက်ရင် crash မဖြစ်အောင် port ပိတ်
   *        connected() == false ဖြစ်သွားပြီး read()/write() က ERROR return မယ်
   */
  void safe_disconnect()
  {
    try 
    {
      if (serial_conn_.IsOpen()) {
        serial_conn_.Close();
      }
    } catch (...) {
      // Close itself might throw if device is gone — ignore
    }
    rx_buffer_.clear();
    std::cerr << "[HANDSHAKE] Serial port closed due to disconnection." << std::endl;
  }
  #endif

private:
    bool try_parse_frame_from_buffer(MCU_DATA *data)
    {
      while (rx_buffer_.size() >= kMcuFrameSize)
      {
        MCU_DATA candidate;
        std::memcpy(&candidate, rx_buffer_.data(), kMcuFrameSize);

        const int32_t expected_checksum = calculateChecksumForMcuData(&candidate);
        if (candidate.checksum == expected_checksum)
        {
          *data = candidate;
          rx_buffer_.erase(rx_buffer_.begin(), rx_buffer_.begin() + kMcuFrameSize);
          return true;
        }

        // If misaligned, shift by one byte and try again.
        rx_buffer_.erase(rx_buffer_.begin());
      }

      return false;
    }

    static constexpr size_t kMcuFrameSize = sizeof(MCU_DATA);
    static constexpr size_t kMaxRxBufferSize = kMcuFrameSize * 4;

    LibSerial::SerialPort serial_conn_;
    std::vector<uint8_t> rx_buffer_;
    int32_t timeout_ms_ = 0;
    int32_t handshake_timeout_ms_ = 0;
};

#endif // stm32f4_system_interface_gpio_COMMS_HPP
