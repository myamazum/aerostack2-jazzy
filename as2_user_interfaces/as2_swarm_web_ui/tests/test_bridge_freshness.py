# Copyright 2026 myamazum
#
# Redistribution and use in source and binary forms, with or without
# modification, are permitted provided that the following conditions are met:
#
#    * Redistributions of source code must retain the above copyright
#      notice, this list of conditions and the following disclaimer.
#
#    * Redistributions in binary form must reproduce the above copyright
#      notice, this list of conditions and the following disclaimer in the
#      documentation and/or other materials provided with the distribution.
#
#    * Neither the name of the the copyright holder nor the names of its
#      contributors may be used to endorse or promote products derived from
#      this software without specific prior written permission.
#
# THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
# AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
# IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
# ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
# LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
# CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
# SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
# INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
# CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
# ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
# POSSIBILITY OF SUCH DAMAGE.

"""
Behavioral tests for independent ROS receive-channel freshness.

Runs without ROS 2 installed: only message imports are stubbed. The real
SwarmBridge callback and snapshot implementations are exercised.
"""

from importlib.util import module_from_spec, spec_from_file_location
import json
from pathlib import Path
import sys
import threading
from types import ModuleType, SimpleNamespace

import pytest


BRIDGE_PATH = Path(__file__).resolve().parents[1] / "as2_swarm_web_ui" / "bridge.py"


@pytest.fixture
def bridge_module(monkeypatch):
    modules = (
        "as2_msgs", "as2_msgs.action", "as2_msgs.msg",
        "geometry_msgs", "geometry_msgs.msg",
        "rclpy", "rclpy.action", "rclpy.node", "rclpy.parameter",
        "rclpy.qos", "std_srvs", "std_srvs.srv",
    )
    for name in modules:
        stub = ModuleType(name)
        if "." not in name:
            stub.__path__ = []
        monkeypatch.setitem(sys.modules, name, stub)

    for name in ("GoToWaypoint", "Land", "Takeoff"):
        setattr(sys.modules["as2_msgs.action"], name, type(name, (), {}))
    for name in ("AlertEvent", "PlatformInfo", "YawMode"):
        setattr(sys.modules["as2_msgs.msg"], name, type(name, (), {}))
    for name in ("PoseStamped", "TwistStamped"):
        setattr(sys.modules["geometry_msgs.msg"], name, type(name, (), {}))

    sys.modules["rclpy.action"].ActionClient = type("ActionClient", (), {})
    sys.modules["rclpy.node"].Node = type("Node", (), {})
    sys.modules["rclpy.parameter"].Parameter = type("Parameter", (), {})
    sys.modules["rclpy.qos"].qos_profile_sensor_data = object()
    sys.modules["rclpy.qos"].qos_profile_system_default = object()
    sys.modules["std_srvs.srv"].SetBool = type("SetBool", (), {})

    spec = spec_from_file_location("_as2_bridge_freshness_test", BRIDGE_PATH)
    assert spec is not None and spec.loader is not None
    module = module_from_spec(spec)
    monkeypatch.setitem(sys.modules, spec.name, module)
    spec.loader.exec_module(module)
    return module


@pytest.fixture
def case(bridge_module, monkeypatch):
    clock = [100.0]
    monkeypatch.setattr(
        bridge_module, "time", SimpleNamespace(monotonic=lambda: clock[0])
    )
    bridge = bridge_module.SwarmBridge.__new__(bridge_module.SwarmBridge)
    bridge._state_lock = threading.Lock()
    bridge._states = {"cf0": bridge_module.DroneState()}
    bridge.stale_after_s = 2.0

    def info():
        bridge._on_info(
            "cf0",
            SimpleNamespace(
                connected=True,
                armed=True,
                offboard=True,
                status=SimpleNamespace(state=3),
                current_control_mode=SimpleNamespace(yaw_mode=1, control_mode=2),
            ),
        )

    def pose():
        bridge._on_pose(
            "cf0",
            SimpleNamespace(
                pose=SimpleNamespace(
                    position=SimpleNamespace(x=1.0, y=2.0, z=3.0)
                )
            ),
        )

    def twist():
        bridge._on_twist(
            "cf0",
            SimpleNamespace(
                twist=SimpleNamespace(
                    linear=SimpleNamespace(x=4.0, y=5.0, z=6.0)
                )
            ),
        )

    def snapshot():
        return bridge.snapshot()["drones"][0]

    return clock, info, pose, twist, snapshot


def test_all_channels_unseen(case):
    clock, info, pose, twist, snapshot = case
    state = snapshot()
    assert state["age_s"] is None
    assert state["info_age_s"] is None
    assert state["pose_age_s"] is None
    assert state["twist_age_s"] is None
    assert state["stale"] is True
    assert state["info_stale"] is True
    assert state["pose_stale"] is True
    assert state["twist_stale"] is True
    assert not state["info_seen"] and not state["pose_seen"] and not state["twist_seen"]


def test_pose_and_twist_without_platform_info_do_not_mark_state_fresh(case):
    clock, info, pose, twist, snapshot = case
    pose()
    twist()
    state = snapshot()
    assert state["stale"] is True
    assert state["info_age_s"] is None
    assert state["pose_stale"] is False
    assert state["twist_stale"] is False
    assert state["position"] == [1.0, 2.0, 3.0]
    assert state["velocity"] == [4.0, 5.0, 6.0]


def test_platform_info_stops_but_pose_and_twist_continue(case):
    clock, info, pose, twist, snapshot = case
    info()  # t=100: last known armed/connected=True
    clock[0] = 102.1
    pose()
    twist()
    state = snapshot()
    assert state["info_seen"] and state["pose_seen"] and state["twist_seen"]
    assert state["stale"] is True
    assert state["info_stale"] is True
    assert state["age_s"] == 2.1
    assert state["info_age_s"] == 2.1
    assert state["pose_age_s"] == 0.0
    assert state["twist_age_s"] == 0.0
    assert state["pose_stale"] is False
    assert state["twist_stale"] is False
    # Last known values remain available, but must not be presented as current.
    assert state["connected"] is True
    assert state["armed"] is True
    assert state["offboard"] is True


@pytest.mark.parametrize("continued_channel", ["pose", "twist"])
def test_either_nonstate_channel_alone_cannot_refresh_info(case, continued_channel):
    clock, info, pose, twist, snapshot = case
    info()
    clock[0] = 103.0
    {"pose": pose, "twist": twist}[continued_channel]()
    state = snapshot()
    assert state["stale"] is True
    assert state["age_s"] == 3.0
    assert state[f"{continued_channel}_stale"] is False


def test_fresh_info_does_not_refresh_stale_pose_or_twist(case):
    clock, info, pose, twist, snapshot = case
    pose()
    twist()
    clock[0] = 102.5
    info()
    state = snapshot()
    assert state["stale"] is False
    assert state["info_age_s"] == 0.0
    assert state["pose_stale"] is True
    assert state["twist_stale"] is True
    assert state["pose_age_s"] == 2.5
    assert state["twist_age_s"] == 2.5


@pytest.mark.parametrize(
    "channel,age_field,stale_field",
    [
        ("info", "info_age_s", "info_stale"),
        ("pose", "pose_age_s", "pose_stale"),
        ("twist", "twist_age_s", "twist_stale"),
    ],
)
def test_exact_threshold_is_fresh_and_strictly_above_is_stale(
    case, channel, age_field, stale_field
):
    clock, info, pose, twist, snapshot = case
    {"info": info, "pose": pose, "twist": twist}[channel]()
    clock[0] = 102.0
    at_limit = snapshot()
    assert at_limit[age_field] == 2.0
    assert at_limit[stale_field] is False

    clock[0] = 102.000001
    past_limit = snapshot()
    # Staleness compares unrounded age; display rounds to milliseconds.
    assert past_limit[age_field] == 2.0
    assert past_limit[stale_field] is True
    if channel == "info":
        assert at_limit["stale"] is False
        assert past_limit["stale"] is True
        assert at_limit["age_s"] == 2.0


def test_receiving_only_one_channel_resets_only_its_timestamp(case):
    clock, info, pose, twist, snapshot = case
    info()
    pose()
    twist()
    clock[0] = 101.0
    info()
    clock[0] = 102.5
    state = snapshot()
    assert state["info_age_s"] == 1.5
    assert state["pose_age_s"] == 2.5
    assert state["twist_age_s"] == 2.5
    assert state["stale"] is False
    assert state["pose_stale"] is True
    assert state["twist_stale"] is True


def test_snapshot_can_be_serialized_as_json(case):
    clock, info, pose, twist, snapshot = case
    info()
    pose()
    twist()
    encoded = json.dumps(snapshot(), allow_nan=False)
    assert '"info_age_s": 0.0' in encoded


@pytest.mark.parametrize("channel", ["info", "pose", "twist"])
def test_channel_recovers_without_refreshing_other_channels(case, channel):
    clock, info, pose, twist, snapshot = case
    callbacks = {"info": info, "pose": pose, "twist": twist}
    for receive in callbacks.values():
        receive()
    clock[0] = 103.0
    assert all(snapshot()[f"{name}_stale"] for name in callbacks)

    callbacks[channel]()
    state = snapshot()
    for name in callbacks:
        assert state[f"{name}_stale"] is (name != channel)
        assert state[f"{name}_age_s"] == (0.0 if name == channel else 3.0)
    assert state["stale"] == state["info_stale"]
    assert state["age_s"] == state["info_age_s"]


def test_one_aircraft_cannot_refresh_another(bridge_module, monkeypatch):
    monkeypatch.setattr(bridge_module, "time", SimpleNamespace(monotonic=lambda: 100.0))
    bridge = bridge_module.SwarmBridge.__new__(bridge_module.SwarmBridge)
    bridge._state_lock = threading.Lock()
    bridge._states = {
        "cf0": bridge_module.DroneState(last_info_monotonic=97.0, armed=True),
        "cf1": bridge_module.DroneState(),
    }
    bridge.stale_after_s = 2.0
    bridge._on_info(
        "cf1",
        SimpleNamespace(
            connected=True, armed=True, offboard=True,
            status=SimpleNamespace(state=3),
            current_control_mode=SimpleNamespace(yaw_mode=1, control_mode=2),
        ),
    )
    first, second = bridge.snapshot()["drones"]
    assert first["name"] == "cf0" and first["stale"] is True
    assert first["info_age_s"] == 3.0
    assert second["name"] == "cf1" and second["stale"] is False
    assert second["info_age_s"] == 0.0


def test_operator_view_does_not_count_stale_armed_as_current():
    html = (BRIDGE_PATH.parents[1] / "static" / "index.html").read_text(
        encoding="utf-8"
    )
    assert "q.drones.filter(d=>d.armed&&!d.stale)" in html
    assert "d.pose_stale?'—':f(d.position)" in html
    assert "d.twist_stale?'—':f(d.velocity)" in html
