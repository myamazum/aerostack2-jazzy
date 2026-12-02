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

# SPDX-License-Identifier: BSD-3-Clause
"""Unit tests for bounded service waits in ServiceHandler."""

import unittest
from unittest.mock import MagicMock

from as2_python_api.service_clients.service_handler import ServiceHandler


class FakeFuture:
    """Minimal future used to test timeout behavior without a ROS executor."""

    def __init__(self, result=None, done=True):
        self._result = result
        self._done = done
        self.cancel_called = False

    def done(self):
        return self._done

    def exception(self):
        return None

    def result(self):
        return self._result

    def cancel(self):
        self.cancel_called = True
        self._done = True
        return True


class TestServiceHandlerTimeouts(unittest.TestCase):
    """ServiceHandler must never silently continue after endpoint/response timeout."""

    def setUp(self):
        self.client = MagicMock()
        self.client.srv_name = '/drone0/platform/arm'
        self.client.wait_for_service.return_value = True
        self.client.service_is_ready.return_value = True
        self.logger = MagicMock()

    def test_constructor_raises_when_service_is_unavailable(self):
        self.client.wait_for_service.return_value = False

        with self.assertRaises(ServiceHandler.ServiceNotAvailable):
            ServiceHandler(self.client, self.logger)

    def test_async_response_is_returned(self):
        response = object()
        self.client.call_async.return_value = FakeFuture(result=response)
        handler = ServiceHandler(self.client, self.logger)

        self.assertIs(handler(object()), response)
        self.client.call_async.assert_called_once()

    def test_pending_request_is_removed_on_response_timeout(self):
        future = FakeFuture(done=False)
        self.client.call_async.return_value = future
        handler = ServiceHandler(self.client, self.logger)
        handler.TIMEOUT = 0.01
        handler.POLL_PERIOD = 0.001

        with self.assertRaises(ServiceHandler.ServiceCallTimeout):
            handler(object())

        self.client.remove_pending_request.assert_called_once_with(future)
        self.assertTrue(future.cancel_called)

    def test_call_rechecks_service_availability(self):
        handler = ServiceHandler(self.client, self.logger)
        self.client.service_is_ready.return_value = False
        self.client.wait_for_service.return_value = False
        handler.TIMEOUT = 0.01

        with self.assertRaises(ServiceHandler.ServiceNotAvailable):
            handler(object())


if __name__ == '__main__':
    unittest.main()
