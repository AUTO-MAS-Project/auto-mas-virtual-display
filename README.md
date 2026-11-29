<!-- auto-mas:i18n
{
  "display_name_i18n": {
    "zh_CN": "虚拟显示器",
    "en": "Virtual Display"
  },
  "description_i18n": {
    "zh_CN": "在没有真实显示输出时为 AUTO-MAS 维持一块虚拟显示器。",
    "en": "Keep a virtual display available when no physical output is connected."
  },
  "tags_i18n": {
    "zh_CN": ["显示器", "无人值守"],
    "en": ["display", "headless"]
  }
}
-->

# auto-mas-virtual-display

AUTO-MAS 的虚拟显示器扩展插件。插件通过 `auto_mas_core.host.virtual_display`
使用宿主提供的显示器守卫和驱动检测能力，配置和路由归插件所有。

## 开发

```powershell
uv sync
uv run pytest
uv build
```

插件 ID 是 `virtual_display`，HTTP 路由挂在 `/api/plugin/virtual_display/` 下。
