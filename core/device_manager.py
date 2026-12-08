from dataclasses import dataclass


@dataclass(frozen=True)
class Device:
    selected: str
    torch_version: str
    cuda_available: bool
    gpu_name: str | None


def select_device(preference="auto", torch_module=None):
    if torch_module is None:
        import torch as torch_module
    try:
        available = torch_module.cuda.is_available()
        name = torch_module.cuda.get_device_name(0) if available else None
    except (RuntimeError, AssertionError, OSError):
        available, name = False, None
    selected = "cuda:0" if available and preference != "cpu" else "cpu"
    return Device(selected, str(torch_module.__version__), available, name)
