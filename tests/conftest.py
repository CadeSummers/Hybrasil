# SPDX-FileCopyrightText: 2026 Cade Summers
# SPDX-License-Identifier: AGPL-3.0-or-later
"""Suite-wide settings.

Every workbook loader reads the live Google Sheet by default.  The tests must
not depend on a credential or the network, and should see the same data on
every run, so they read the committed snapshot in data/ instead
(hybrasil/data/snapshot.py, SOURCE_ENV).
"""

import os

import pytest

os.environ.setdefault("HYBRASIL_DATA_SOURCE", "snapshot")


@pytest.fixture(scope="module")
def without_special_objects():
    """A view as it is on its own, with no special objects laid over it.

    The special objects (`viz/special_objects.py`) add bodies, lines and switches to every view a
    row names.  A module that pins a view's own bodies and switches asks for this, by
    ``pytestmark = pytest.mark.usefixtures("without_special_objects")``; what the overlay adds is
    pinned in `tests/test_special_objects_view.py`.
    """
    from hybrasil.viz import special_objects
    patch = pytest.MonkeyPatch()
    patch.setattr(special_objects, "attach", lambda *a, **k: None)
    yield
    patch.undo()
