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

"""Static checks for the swarm web UI package."""

from pathlib import Path


def root() -> Path:
    return Path(__file__).resolve().parents[1]


def test_ui_has_no_external_runtime_assets():
    html = (root() / 'static' / 'index.html').read_text(encoding='utf-8')
    assert 'https://' not in html
    assert 'http://' not in html
    assert '<script src=' not in html
    assert '<link rel="stylesheet"' not in html


def test_ui_states_unicast_synchronization_boundary():
    html = (root() / 'static' / 'index.html').read_text(encoding='utf-8')
    assert 'not</strong> Crazyradio broadcast' in html
    assert 'do not provide hard synchronization' in html


def test_example_config_is_json():
    import json

    data = json.loads((root() / 'config' / 'fleet.example.json').read_text(encoding='utf-8'))
    assert data['drones']
    assert isinstance(data['groups'], dict)
