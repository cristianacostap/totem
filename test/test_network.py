"""Pruebas del backend Wi-Fi, sin tocar la red real."""
from __future__ import annotations

import unittest
from unittest import mock

from app import network


class CleanSSIDTest(unittest.TestCase):
    def test_hidden_ssid_is_empty(self):
        self.assertEqual(network._clean_ssid("\\x00\\x00\\x00"), "")
        self.assertEqual(network._clean_ssid("\x00\x00"), "")
        self.assertEqual(network._clean_ssid("  "), "")

    def test_normal_ssid_survives(self):
        self.assertEqual(network._clean_ssid("  Casa  "), "Casa")


class ParseTest(unittest.TestCase):
    def test_saved_networks(self):
        out = "network id / ssid / bssid / flags\n0\tCasa\tany\t[CURRENT]\n1\tOtra\tany\t\n"
        with mock.patch.object(network, "_run", return_value=(0, out, "")):
            saved = network._saved()
        self.assertEqual([n["ssid"] for n in saved], ["Casa", "Otra"])
        self.assertTrue(saved[0]["current"])

    def test_scan_parses_and_dedupes(self):
        scan_out = "bssid / frequency / signal level / flags / ssid\n" \
                   "aa\t2412\t-70\t[WPA2-PSK][ESS]\tCasa\naa\t2412\t-50\t[WPA2-PSK][ESS]\tCasa\n" \
                   "bb\t2412\t-60\t[ESS]\tAbierta\ncc\t2412\t-80\t[ESS]\t\\x00\\x00\n"

        def fake_run(args, timeout=12.0):
            if args == ["scan_results"]:
                return 0, scan_out, ""
            return 0, "OK", ""

        network._scan_cache.update({"at": 0.0, "networks": [], "state": "idle"})
        with mock.patch.object(network, "_run", side_effect=fake_run), \
             mock.patch.object(network.time, "sleep", return_value=None):
            nets, state = network._scan(force=True)
        self.assertEqual(state, "ok")
        self.assertEqual([n["ssid"] for n in nets], ["Casa", "Abierta"])
        by_name = {n["ssid"]: n for n in nets}
        self.assertEqual(by_name["Casa"]["signal"], -50)
        self.assertFalse(by_name["Abierta"]["secure"])


class ConnectTest(unittest.TestCase):
    def test_already_connected_is_a_noop(self):
        with mock.patch.object(network, "_status", return_value={"ssid": "Casa", "wpa_state": "COMPLETED"}), \
             mock.patch.object(network, "_online", return_value=True), \
             mock.patch.object(network, "_run") as run:
            got = network.connect("Casa")
        self.assertTrue(got["ok"])
        self.assertTrue(got["online"])
        run.assert_not_called()

    def test_new_secure_network_needs_password(self):
        with mock.patch.object(network, "_status", return_value={"ssid": "Otra", "wpa_state": "COMPLETED"}), \
             mock.patch.object(network, "_saved", return_value=[]):
            got = network.connect("Nueva", password="", secure=True)
        self.assertFalse(got["ok"])
        self.assertIn("contraseña", got["error"])

    def test_forget_current_refused(self):
        with mock.patch.object(network, "_saved", return_value=[{"id": 0, "ssid": "Casa", "current": True}]):
            got = network.forget(0)
        self.assertFalse(got["ok"])
        self.assertIn("conectada", got["error"])

    def test_forget_saved(self):
        with mock.patch.object(network, "_saved", return_value=[{"id": 2, "ssid": "Vieja", "current": False}]), \
             mock.patch.object(network, "_run", return_value=(0, "OK", "")) as run:
            got = network.forget(2)
        self.assertTrue(got["ok"])
        self.assertTrue(any(call.args[0][0] == "remove_network" for call in run.call_args_list))


class SnapshotTest(unittest.TestCase):
    def test_no_scan_on_poll(self):
        with mock.patch.object(network, "_status", return_value={"ssid": "Casa", "wpa_state": "COMPLETED"}), \
             mock.patch.object(network, "_saved", return_value=[]), \
             mock.patch.object(network, "_online", return_value=True), \
             mock.patch.object(network, "_scan") as scan:
            got = network.snapshot(scan=False)
        self.assertTrue(got["online"])
        self.assertEqual(got["ssid"], "Casa")
        scan.assert_not_called()


if __name__ == "__main__":
    unittest.main()
