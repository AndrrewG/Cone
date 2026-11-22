# ==============================================================================
# ARSE — Autonomous Road Systems Engineering
# Proprietary & Confidential — Division of Conical Mobility & Traffic Robotics
# ------------------------------------------------------------------------------
# Module:      drivers/wifi_manager.py
# Platform:    ARSE Mk.I Autonomous Traffic Cone (Pimoroni Yukon RP2040)
# Description: Standalone Wi-Fi Access Point manager for RM2 (CYW43439).
#              Hosts the 'TrafficCone' hotspot directly for phone control.
# Copyright (c) 2026 Autonomous Road Systems Engineering (ARSE).
# ==============================================================================
import network
import time


class ConeWiFi:
    def __init__(self, ap_ssid="TrafficCone", ap_password="", connect_timeout_ms=0):
        self.ap_ssid = ap_ssid
        self.ap_password = ap_password
        self.connect_timeout_ms = connect_timeout_ms

        self.mode = "OFF"
        self.ssid = ""
        self.ip = "0.0.0.0"
        self.mac = ""
        self._ap = None
        self._power_save_enabled = False
        self._status = {
            "mode": "OFF",
            "ssid": "",
            "ip": "0.0.0.0",
            "rssi": None,
            "mac": "",
        }

    def connect_or_start_ap(self):
        """Alias for start_ap() — AP-only mode never associates with house Wi-Fi."""
        return self.start_ap()

    def start_ap(self):
        """Starts standalone TrafficCone Wi-Fi Access Point (192.168.4.1)."""
        # Ensure station interface stays off so the cone never joins external routers
        try:
            sta = network.WLAN(network.STA_IF)
            if sta.active():
                try:
                    sta.disconnect()
                except Exception:
                    pass
                sta.active(False)
        except Exception:
            pass

        self._ap = network.WLAN(network.AP_IF)
        if self.ap_password and len(self.ap_password) >= 8:
            self._ap.config(essid=self.ap_ssid, password=self.ap_password)
        else:
            self._ap.config(essid=self.ap_ssid, security=0)
        self._ap.active(True)
        try:
            self._ap.config(pm=getattr(network.WLAN, "PM_NONE", 0xA11140))
        except Exception:
            pass
        if hasattr(time, "sleep_ms"):
            time.sleep_ms(400)
        else:
            time.sleep(0.4)

        self.mode = "AP"
        self.ssid = self.ap_ssid
        self.ip = self._ap.ifconfig()[0]
        try:
            self.mac = ":".join("{:02X}".format(b) for b in self._ap.config("mac"))
        except Exception:
            pass

        print("[Wi-Fi] Hotspot active! SSID='{}' | URL: http://{}/".format(self.ssid, self.ip))
        return self.get_status()

    def set_power_save(self, enabled):
        # Track power-save state for Sentry Mode without sleeping AP RX beacons.
        self._power_save_enabled = bool(enabled)

    def check_link(self):
        """Ensures the standalone AP interface remains active."""
        if self.mode != "AP" or not self._ap:
            return False
        try:
            if self._ap.active():
                self.ip = self._ap.ifconfig()[0]
                return True
        except Exception:
            pass
        self.start_ap()
        return True

    def get_rssi(self):
        return None

    def get_status(self):
        if self.mode == "AP" and self._ap:
            try:
                if self._ap.active():
                    self.ip = self._ap.ifconfig()[0]
            except Exception:
                pass
        st = self._status
        st["mode"] = self.mode
        st["ssid"] = self.ssid
        st["ip"] = self.ip
        st["rssi"] = self.get_rssi()
        st["mac"] = self.mac
        return st
