from types import SimpleNamespace

import pytest

from core.device_manager import select_device


@pytest.mark.parametrize("available,requested,expected", [
    (False, "auto", "cpu"), (False, "cuda", "cpu"),
    (True, "auto", "cuda:0"), (True, "cpu", "cpu"),
])
def test_device_selection(available, requested, expected):
    cuda = SimpleNamespace(is_available=lambda: available, get_device_name=lambda index: "Test GPU")
    device = select_device(requested, SimpleNamespace(cuda=cuda, __version__="test"))
    assert device.selected == expected
    assert device.cuda_available == available
