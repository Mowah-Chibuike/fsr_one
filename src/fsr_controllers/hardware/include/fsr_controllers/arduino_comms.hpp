#ifndef FSR_CONTROL_ARDUINO_COMMS_HPP
#define FSR_CONTROL_ARDUINO_COMMS_HPP

// #include <cstring>
#include <sstream>
#include <libserial/SerialPort.h>
#include <iostream>
#include <cerrno>
#include <climits>
#include <cstdlib>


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
    default:
      std::cout << "Error! Baud rate " << baud_rate << " not supported! Default to 57600" << std::endl;
      return LibSerial::BaudRate::BAUD_57600;
  }
}

class ArduinoComms
{

public:

  ArduinoComms() = default;

  void connect(const std::string &serial_device, int32_t baud_rate, int32_t timeout_ms)
  {  
    timeout_ms_ = timeout_ms;
    serial_conn_.Open(serial_device);
    serial_conn_.SetBaudRate(convert_baud_rate(baud_rate));
  }

  void disconnect()
  {
    serial_conn_.Close();
  }

  bool connected() const
  {
    return serial_conn_.IsOpen();
  }


  std::string send_msg(const std::string &msg_to_send, bool print_output = false)
  {
    serial_conn_.FlushIOBuffers();
    serial_conn_.Write(msg_to_send);

    std::string response;
    last_send_ok_ = false;
    try
    {
      serial_conn_.ReadLine(response, '\n', timeout_ms_);
      last_send_ok_ = !response.empty() && response.back() == '\n';
    }
    catch (const LibSerial::ReadTimeout&)
    {
      response.clear();   // never let a partial line escape
      std::cerr << "The ReadByte() call has timed out." << std::endl;
    }

    if (print_output)
      std::cout << "Sent: " << msg_to_send << " Recv: " << response << std::endl;

    return response;
  }


  void send_empty_msg()
  {
    std::string response = send_msg("\r");
  }

  bool read_encoder_values(int &val_1, int &val_2)
  {
    std::string response = send_msg("e\r");
    if (!last_send_ok_) return false;

    const char *s = response.c_str();
    char *end1 = nullptr, *end2 = nullptr;

    errno = 0;
    long a = std::strtol(s, &end1, 10);
    if (end1 == s || *end1 != ' ') return false;

    long b = std::strtol(end1 + 1, &end2, 10);
    if (end2 == end1 + 1) return false;
    if (*end2 != '\r' && *end2 != '\n') return false;

    if (errno == ERANGE || a < INT_MIN || a > INT_MAX || b < INT_MIN || b > INT_MAX)
      return false;

    val_1 = static_cast<int>(a);
    val_2 = static_cast<int>(b);
    return true;
  }

  void set_motor_values(int val_1, int val_2)
  {
    std::stringstream ss;
    ss << "m " << val_1 << " " << val_2 << "\r";
    send_msg(ss.str());
  }

  void set_pid_values(int k_p, int k_d, int k_i, int k_o)
  {
    std::stringstream ss;
    ss << "u " << k_p << ":" << k_d << ":" << k_i << ":" << k_o << "\r";
    send_msg(ss.str());
  }

private:
    LibSerial::SerialPort serial_conn_;
    int timeout_ms_;
    bool last_send_ok_ = false;
};

#endif // DIFFDRIVE_ARDUINO_ARDUINO_COMMS_HPP
