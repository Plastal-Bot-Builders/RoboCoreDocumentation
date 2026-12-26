#pragma once

// Arduino-ESP32 3.3.7 (NimBLE). Nothing in the radio callbacks operates
// outputs. Commands join the existing session-tagged queue for wirelessTick.
#include "twin_wifi.h"
#include <BLEDevice.h>
#include <mbedtls/md.h>
extern "C" {
#include <mbedtls/constant_time.h>
}

namespace TwinBle {
constexpr char serviceId[] = "b292d900-7bf1-4d1d-b136-c2e46979b636";
constexpr char authId[]    = "b292d901-7bf1-4d1d-b136-c2e46979b636";
constexpr char commandId[] = "b292d902-7bf1-4d1d-b136-c2e46979b636";
constexpr char replyId[]   = "b292d903-7bf1-4d1d-b136-c2e46979b636";
constexpr unsigned rate = 10;
constexpr uint16_t noPeer = 0xffff;
inline BLEServer* server;
inline BLECharacteristic *auth, *tx;
inline QueueHandle_t replies;
inline std::atomic<uint16_t> peer{noPeer};
inline std::atomic<uint32_t> owner{0}, lastRx{0}, closing{0};
inline std::atomic<bool> pending{false};
inline uint8_t nonce[16];
inline bool attempted = false; // accessed only from NimBLE callbacks
inline uint32_t sequence = 0;

inline void expire(uint32_t id) {
  if (owner.load() == id) closing = id;
}

class Connections final : public BLEServerCallbacks {
  void onConnect(BLEServer* s, ble_gap_conn_desc* conn) override {
    if (peer.load() != noPeer) {
      s->disconnect(conn->conn_handle);
      return;
    }
    attempted = false;
    esp_fill_random(nonce, sizeof nonce);
    auth->setValue(nonce, sizeof nonce);
    lastRx = millis();
    peer = conn->conn_handle;
  }

  void onDisconnect(BLEServer*, ble_gap_conn_desc* conn) override {
    if (conn->conn_handle != peer.load()) return;
    peer = noPeer;
    const auto id = owner.exchange(0);
    if (id) TwinWifi::release(id);
    closing = 0;
  }
};

class Input final : public BLECharacteristicCallbacks {
  void onWrite(BLECharacteristic* field, ble_gap_conn_desc* conn) override {
    if (conn->conn_handle != peer.load()) return;
    const size_t n = field->getLength();
    const auto bytes = field->getData();
    if (field == auth) {
      // One proof per connection. Read back a status byte after the
      // acknowledged write. The hotspot key never crosses the BLE link.
      uint8_t status = 0;
      uint8_t expected[32];
      if (!attempted && n == sizeof expected &&
          mbedtls_md_hmac(mbedtls_md_info_from_type(MBEDTLS_MD_SHA256),
            reinterpret_cast<const uint8_t*>(TwinWifi::password), strlen(TwinWifi::password),
            nonce, sizeof nonce, expected) == 0 &&
          mbedtls_ct_memcmp(expected, bytes, n) == 0) {
        const uint32_t id = TwinWifi::bleBit | (++sequence & 0x7fffffffu);
        if (TwinWifi::claim(id)) {
          lastRx = millis();
          owner = id;
          status = 1;
        } else status = 2;
      }
      attempted = true;
      auth->setValue(&status, 1);
      return;
    }

    const uint32_t id = owner.load();
    if (!id || closing.load() || id != TwinWifi::session.load() ||
        !n || n >= TwinWifi::commandSize) return;
    for (size_t i = 0; i < n; i++) if (bytes[i] < 32 || bytes[i] > 126) return;
    TwinWifi::Command cmd{id, millis(), {}};
    memcpy(cmd.text, bytes, n);
    if (xQueueSend(TwinWifi::commands, &cmd, 0) == pdTRUE) lastRx = cmd.receivedAt;
    else expire(id); // A backed-up link must not keep the drive lease alive.
  }
};

// Replies are never sent from the balancing loop. At most one state is
// pending and all fragments carry a frame and part number to detect loss.
inline void route(uint32_t target, const char* text, bool state = false) {
  if (!(target & TwinWifi::bleBit)) {
    TwinWifi::send(target, text, state);
    return;
  }
  if (!replies || target != owner.load()) return;
  static uint32_t lastState = 0;
  if (state) {
    if (millis() - lastState < 1000 / rate || pending.exchange(true)) return;
    lastState = millis();
  }
  TwinWifi::Reply item{target, state, {}};
  strlcpy(item.text, text, sizeof item.text);
  if (xQueueSend(replies, &item, 0) != pdTRUE && state) pending = false;
}

inline void output(void*) {
  uint8_t serial = 0;
  for (;;) {
    TwinWifi::Reply item;
    const bool got = xQueueReceive(replies, &item, pdMS_TO_TICKS(40)) == pdTRUE;
    if (got && item.state) pending = false;
    const uint16_t handle = peer.load();
    if (handle == noPeer) continue;
    const uint32_t id = owner.load();
    const uint32_t received = lastRx.load();
    const uint32_t sinceRx = millis() - received;
    if ((id && closing.load() == id) || sinceRx > (id ? TwinWifi::leaseMs : 15000u)) {
      server->disconnect(handle);
      vTaskDelay(pdMS_TO_TICKS(25));
      continue;
    }
    if (!got || !id || item.session != id) continue;
    const int mtu = ble_att_mtu(handle);
    if (mtu < 100) continue;
    const size_t capacity = min(240, mtu - 5);
    uint8_t packet[242] = {++serial};
    const size_t length = strlen(item.text);
    for (size_t offset = 0, part = 0; offset < length; offset += capacity, part++) {
      if (id != owner.load() || closing.load()) break;
      const size_t size = min(capacity, length - offset);
      packet[1] = part | (offset + size == length ? 0x80 : 0);
      memcpy(packet + 2, item.text + offset, size);
      auto* mbuf = ble_hs_mbuf_from_flat(packet, size + 2);
      if (!mbuf || ble_gatts_notify_custom(handle, tx->getHandle(), mbuf) != 0) break;
    }
  }
}

inline bool begin() {
  replies = xQueueCreate(6, sizeof(TwinWifi::Reply));
  if (!replies || !BLEDevice::init(TwinWifi::ssid)) return false;
  server = BLEDevice::createServer();
  if (!server) return false;
  static Connections connections;
  static Input input;
  server->setCallbacks(&connections);
  server->advertiseOnDisconnect(true);
  BLEService* service = server->createService(serviceId);
  if (!service) return false;
  auth = service->createCharacteristic(authId, BLECharacteristic::PROPERTY_READ | BLECharacteristic::PROPERTY_WRITE);
  auto* rx = service->createCharacteristic(commandId, BLECharacteristic::PROPERTY_WRITE);
  tx = service->createCharacteristic(replyId, BLECharacteristic::PROPERTY_NOTIFY);
  if (!auth || !rx || !tx) return false;
  auth->setCallbacks(&input);
  rx->setCallbacks(&input);
  service->start();
  if (xTaskCreatePinnedToCore(output, "robotBLE", 4096, nullptr, 2, nullptr, 0) != pdPASS) return false;
  auto* adv = server->getAdvertising();
  adv->addServiceUUID(serviceId);
  adv->setScanResponse(true);
  return adv->start();
}
}
