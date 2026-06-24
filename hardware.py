import piglow
import config

_available = False


def setup():
    global _available
    try:
        piglow.auto_update = False
        piglow.clear()
        piglow.update()
        _available = True
    except Exception as e:
        print(f"Warning: PiGlow setup failed: {e}")


def set_arm(arm: int, brightness: int) -> None:
    if not _available:
        return
    piglow.arm(arm, brightness)
    piglow.update()


def set_all(brightness: int) -> None:
    if not _available:
        return
    for arm in range(6):
        piglow.arm(arm, brightness)
    piglow.update()


def off() -> None:
    if not _available:
        return
    piglow.clear()
    piglow.update()
