#pragma once

#include <Arduino.h>
#include <Preferences.h>
#include <WiFi.h>
#include <atomic>
#include <esp_http_server.h>
#include <esp_random.h>
#include <unistd.h>

namespace TwinWifi {
constexpr uint32_t leaseMs = 1500;
constexpr size_t commandSize = 80;

struct Command {
  uint32_t session;
  uint32_t receivedAt;
  char text[commandSize];
};

struct Reply {
  uint32_t session;
  bool state;
  char text[768];   // 1.6: state lines carry the drive fields too (512 in the Board Twin's copy)
};

inline QueueHandle_t commands = nullptr;
inline httpd_handle_t server = nullptr;
// Single owner shared by both radios. The high bit identifies a BLE session.
constexpr uint32_t bleBit = 0x80000000u;
inline std::atomic<uint32_t> session{0};
inline bool claim(uint32_t id) {
  uint32_t free = 0;
  return session.compare_exchange_strong(free, id);
}
inline void release(uint32_t id) {
  session.compare_exchange_strong(id, 0);
}
inline std::atomic<bool> statePending{false};
inline int socketFd = -1;         // Only the HTTP server task accesses the socket.
inline uint32_t nextSession = 0;
inline char password[9];
inline char ssid[24];

inline void closeSocket(httpd_handle_t, int fd) {
  if (fd == socketFd) {
    socketFd = -1;
    release(nextSession);
  }
  close(fd);
}

inline esp_err_t websocket(httpd_req_t* request) {
  const int fd = httpd_req_to_sockfd(request);
  if (request->method == HTTP_GET) return ESP_OK;
  Command command{};
  httpd_ws_frame_t frame{};
  if (httpd_ws_recv_frame(request, &frame, 0) != ESP_OK ||
      frame.type != HTTPD_WS_TYPE_TEXT || !frame.final || frame.len == 0 ||
      frame.len >= sizeof command.text) return ESP_FAIL;
  frame.payload = reinterpret_cast<uint8_t*>(command.text);
  if (httpd_ws_recv_frame(request, &frame, sizeof command.text - 1) != ESP_OK ||
      memchr(command.text, '\0', frame.len)) return ESP_FAIL;
  if (fd != socketFd) {
    const bool authenticated = strncmp(command.text, "auth ", 5) == 0 &&
                               strcmp(command.text + 5, password) == 0;
    const uint32_t candidate = (nextSession + 1 == bleBit) ? 1 : nextSession + 1;
    const bool accepted = authenticated && socketFd < 0 && claim(candidate);
    const char* reply = !authenticated ? "{\"type\":\"wifi-auth\",\"ok\":false,\"msg\":\"The board rejected the Wi-Fi password.\"}"
        : !accepted ? "{\"type\":\"wifi-auth\",\"ok\":false,\"msg\":\"Another controller session is active.\"}"
        : "{\"type\":\"wifi-auth\",\"ok\":true}";
    httpd_ws_frame_t response{};
    response.type = HTTPD_WS_TYPE_TEXT;
    response.payload = reinterpret_cast<uint8_t*>(const_cast<char*>(reply));
    response.len = strlen(reply);
    if (httpd_ws_send_frame(request, &response) != ESP_OK || !accepted) {
      if (accepted) release(candidate);
      return ESP_FAIL;
    }
    socketFd = fd;
    nextSession = candidate;
    return ESP_OK;
  }
  command.session = nextSession;
  command.receivedAt = millis();
  return xQueueSend(commands, &command, 0) == pdTRUE ? ESP_OK : ESP_FAIL;
}

inline void endSession(uint32_t target) {
  if (target != session.load()) return;
  httpd_queue_work(server, [](void* data) {
    if (reinterpret_cast<uintptr_t>(data) == session.load()) httpd_sess_trigger_close(server, socketFd);
  }, reinterpret_cast<void*>(static_cast<uintptr_t>(target)));
}

// Socket I/O runs in the server task so it cannot stall the output watchdog.
inline void send(uint32_t target, const char* text, bool state = false) {
  if (!target || target != session.load()) return;
  if (state && statePending.exchange(true)) return;
  Reply* work = new (std::nothrow) Reply{target, state, {}};
  if (work) {
    strlcpy(work->text, text, sizeof work->text);
    if (httpd_queue_work(server, [](void* data) {
      auto* item = static_cast<Reply*>(data);
      if (item->session == session.load()) {
        httpd_ws_frame_t frame{};
        frame.type = HTTPD_WS_TYPE_TEXT;
        frame.payload = reinterpret_cast<uint8_t*>(item->text);
        frame.len = strlen(item->text);
        if (httpd_ws_send_frame_async(server, socketFd, &frame) != ESP_OK) {
          httpd_sess_trigger_close(server, socketFd);
        }
      }
      if (item->state) statePending = false;
      delete item;
    }, work) == ESP_OK) return;
    delete work;
  }
  if (state) statePending = false;
}

inline bool begin() {
  Preferences preferences;
  if (!preferences.begin("board-twin", false)) return false;
  if (preferences.getString("wifi-key", password, sizeof password) != sizeof password) {
    snprintf(password, sizeof password, "%08lu",
             (unsigned long)(esp_random() % 100000000UL));
    if (!preferences.putString("wifi-key", password)) return false;
  }
  preferences.end();
  snprintf(ssid, sizeof ssid, "RoboCore-%04lX", (unsigned long)(ESP.getEfuseMac() >> 32) & 0xffff);
  commands = xQueueCreate(12, sizeof(Command));
  if (!commands || !WiFi.mode(WIFI_AP) || !WiFi.softAP(ssid, password, 1, false, 1)) return false;
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.server_port = 81;
  config.recv_wait_timeout = 1;
  config.send_wait_timeout = 1;
  config.close_fn = closeSocket;
  config.core_id = 0;               // 1.13: keep off the core that balances
  if (httpd_start(&server, &config) != ESP_OK) {
    WiFi.softAPdisconnect(true);
    return false;
  }
  httpd_uri_t route{};
  route.uri = "/twin";
  route.method = HTTP_GET;
  route.handler = websocket;
  route.is_websocket = true;
  if (httpd_register_uri_handler(server, &route) == ESP_OK) return true;
  httpd_stop(server);
  server = nullptr;
  WiFi.softAPdisconnect(true);
  return false;
}
}
