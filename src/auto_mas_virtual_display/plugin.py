"""Virtual display ExtensionPlugin implementation."""

from __future__ import annotations

from collections.abc import Mapping
from typing import ClassVar, Literal, cast

from auto_mas_core import (
    Config,
    ConfigGroup,
    ExtensionPlugin,
    PluginConfig,
    plugin_route,
)
from auto_mas_core.host import virtual_display
from pydantic import Field

DEFAULT_MODE = "1920x1080@60"


class VirtualDisplayConfig(PluginConfig):
    """Plugin-owned replacement for the host Display group."""

    class DisplayFields(ConfigGroup):
        IfEnableVirtualDisplay: bool = Field(
            default=False,
            description="无人值守时是否允许挂载虚拟显示器。",
        )
        VirtualDisplayMode: Literal["1920x1080@60", "1920x1080@30"] = Field(
            default=DEFAULT_MODE,
            description="虚拟显示器模式。",
        )

    Display: DisplayFields = Field(default_factory=DisplayFields)


def _legacy_display() -> object:
    return getattr(Config.setting, "Display", None)


def _legacy_values() -> tuple[bool, str]:
    legacy = _legacy_display()
    return (
        bool(getattr(legacy, "IfEnableVirtualDisplay", False)),
        str(getattr(legacy, "VirtualDisplayMode", DEFAULT_MODE)),
    )


class VirtualDisplayPlugin(ExtensionPlugin):
    """Own the guard lifecycle while keeping the host driver contract shared."""

    config_class = VirtualDisplayConfig
    provides_services: ClassVar[Mapping[str, str]] = {
        "task.before_auto_proxy:virtual_display": "ensure_auto_proxy",
    }

    async def pre_enable(self) -> None:
        if virtual_display.is_running():
            raise RuntimeError("宿主虚拟显示器守卫仍在运行，拒绝重复接管")

    async def on_enable(self) -> None:
        config = cast(VirtualDisplayConfig, self.config)
        enabled, mode = _legacy_values()
        target = config.Display
        if (
            target.IfEnableVirtualDisplay is False
            and target.VirtualDisplayMode == DEFAULT_MODE
            and (enabled or mode != DEFAULT_MODE)
        ):
            target.IfEnableVirtualDisplay = enabled
            target.VirtualDisplayMode = mode
            await config.commit()
        await virtual_display.start(
            enabled=target.IfEnableVirtualDisplay,
            mode=target.VirtualDisplayMode,
        )

    async def on_disable(self) -> None:
        await virtual_display.stop()

    async def on_teardown(self) -> None:
        await virtual_display.stop()

    async def ensure_auto_proxy(self) -> None:
        config = cast(VirtualDisplayConfig, self.config)
        await virtual_display.ensure_now(
            enabled=config.Display.IfEnableVirtualDisplay,
            mode=config.Display.VirtualDisplayMode,
        )

    @plugin_route("/status", methods=("GET",))
    async def status(self):
        return await virtual_display.probe()

    @plugin_route("/check", methods=("POST",))
    async def check(self):
        config = cast(VirtualDisplayConfig, self.config)
        return await virtual_display.check(mode=config.Display.VirtualDisplayMode)

    @plugin_route("/detach", methods=("POST",))
    async def detach(self):
        detached = await virtual_display.detach()
        return {
            "code": 200,
            "status": "ok",
            "detached": detached,
            "message": "已拆除虚拟显示器" if detached else "当前没有挂载虚拟显示器",
        }


PLUGIN = VirtualDisplayPlugin
