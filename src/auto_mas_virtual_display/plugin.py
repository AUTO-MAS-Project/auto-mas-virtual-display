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


class VirtualDisplayPlugin(ExtensionPlugin):
    """Own the guard lifecycle while keeping the host driver contract shared."""

    config_class = VirtualDisplayConfig
    provides_services: ClassVar[Mapping[str, str]] = {
        "task.before_auto_proxy:virtual_display": "ensure_auto_proxy",
    }

    @property
    def _display(self) -> VirtualDisplayConfig.DisplayFields:
        return cast(VirtualDisplayConfig, self.config).Display

    def _settings(self) -> tuple[bool, str]:
        return self._display.IfEnableVirtualDisplay, self._display.VirtualDisplayMode

    async def on_enable(self) -> None:
        legacy = Config.setting.Display
        defaults = type(legacy)()
        migrate = (
            legacy.IfEnableVirtualDisplay != defaults.IfEnableVirtualDisplay
            or legacy.VirtualDisplayMode != defaults.VirtualDisplayMode
        )
        if migrate:
            target = self._display
            target.IfEnableVirtualDisplay = legacy.IfEnableVirtualDisplay
            target.VirtualDisplayMode = legacy.VirtualDisplayMode
            await cast(VirtualDisplayConfig, self.config).commit()
        # 宿主守卫已在运行时直接接管，设置来源换成本插件配置，每轮现读。
        # 必须先接管再清旧设置，否则中间一轮巡检会按「已关闭」拆掉正在用的屏。
        await virtual_display.start(self._settings)
        if migrate:
            legacy.IfEnableVirtualDisplay = defaults.IfEnableVirtualDisplay
            legacy.VirtualDisplayMode = defaults.VirtualDisplayMode
            await Config.setting.commit()

    async def on_disable(self) -> None:
        await virtual_display.stop()

    async def on_teardown(self) -> None:
        await virtual_display.stop()

    async def ensure_auto_proxy(self) -> None:
        await virtual_display.ensure_now()

    @plugin_route("/status", methods=("GET",))
    async def status(self):
        return await virtual_display.probe()

    @plugin_route("/check", methods=("POST",))
    async def check(self):
        return await virtual_display.check(mode=self._display.VirtualDisplayMode)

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
