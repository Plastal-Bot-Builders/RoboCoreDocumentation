#pragma once

// Serves the wheel-leg phone app from the board itself, at http://192.168.4.1 on the board's hotspot.
// A phone on the hotspot has no internet, so the whole app is kept in flash as two gzipped files made by
// tools/build.py: the page (app_page.h) and the robot's 3D model, which the page fetches next (app_model.h).
// The page then talks to the test program over the same WebSocket as the Board Twin
// (ws://192.168.4.1:81/twin in twin_wifi.h). Nothing in the twin protocol changes.

#include <Arduino.h>
#include <esp_http_server.h>
#include "app_page.h"
#include "app_model.h"

namespace AppServer {
inline httpd_handle_t server = nullptr;

// One gzipped file out of flash.
inline esp_err_t send(httpd_req_t* request, const char* type, const char* tag, const uint8_t* bytes, size_t length) {
  // The phone keeps the file and asks whether it changed, so a new firmware shows its new page at once.
  char seen[32];
  if (httpd_req_get_hdr_value_str(request, "If-None-Match", seen, sizeof seen) == ESP_OK && strcmp(seen, tag) == 0) {
    httpd_resp_set_status(request, "304 Not Modified");
    return httpd_resp_send(request, nullptr, 0);
  }
  httpd_resp_set_type(request, type);
  httpd_resp_set_hdr(request, "Content-Encoding", "gzip");
  httpd_resp_set_hdr(request, "Cache-Control", "no-cache");
  httpd_resp_set_hdr(request, "ETag", tag);
  return httpd_resp_send(request, reinterpret_cast<const char*>(bytes), length);
}

inline esp_err_t page(httpd_req_t* request) {
  return send(request, "text/html; charset=utf-8", APP_PAGE_ETAG, APP_PAGE_GZ, APP_PAGE_GZ_LEN);
}

inline esp_err_t model(httpd_req_t* request) {
  return send(request, "application/octet-stream", APP_MODEL_ETAG, APP_MODEL_GZ, APP_MODEL_GZ_LEN);
}

// Start this after TwinWifi::begin(): it needs the hotspot up.
inline bool begin() {
  httpd_config_t config = HTTPD_DEFAULT_CONFIG();
  config.server_port = 80;
  config.ctrl_port = ESP_HTTPD_DEF_CTRL_PORT + 1;   // the twin server on port 81 has the default control port
  config.max_open_sockets = 3;
  config.core_id = 0;                               // 1.13: keep off the core that balances
  config.lru_purge_enable = true;                   // a phone opens spare connections and leaves them
  if (httpd_start(&server, &config) != ESP_OK) {
    server = nullptr;
    return false;
  }
  httpd_uri_t home{}, shape{};
  home.uri = "/";
  home.method = HTTP_GET;
  home.handler = page;
  shape.uri = "/model.bin";
  shape.method = HTTP_GET;
  shape.handler = model;
  if (httpd_register_uri_handler(server, &home) == ESP_OK && httpd_register_uri_handler(server, &shape) == ESP_OK) return true;
  httpd_stop(server);
  server = nullptr;
  return false;
}
}
