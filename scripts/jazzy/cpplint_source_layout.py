#!/usr/bin/env python3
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

"""Keep cpplint header-guard roots consistent across checkouts and archives."""

import os
from pathlib import Path
import sys

import ament_cpplint.main as cpplint_main


def _repository_root(filename):
    for directory in Path(filename).absolute().parents:
        if any((directory / marker).exists() for marker in ('.git', '.hg', '.svn')):
            return directory
    return None


def _normalize_groups(groups):
    normalized = {}
    for root, filenames in groups.items():
        for filename in filenames:
            resolved = root
            if root and not os.path.isabs(root):
                repository = _repository_root(filename)
                if repository is not None:
                    resolved = os.path.normpath(repository / root)
            normalized.setdefault(resolved, []).append(filename)
    return normalized


def main(argv=None):
    """Run every standard cpplint check with normalized source roots."""
    original = cpplint_main.get_file_groups

    def source_groups(paths, extensions, exclude_patterns):
        return _normalize_groups(original(paths, extensions, exclude_patterns))

    cpplint_main.get_file_groups = source_groups
    try:
        return cpplint_main.main(sys.argv[1:] if argv is None else argv)
    finally:
        cpplint_main.get_file_groups = original


if __name__ == '__main__':
    sys.exit(main())
