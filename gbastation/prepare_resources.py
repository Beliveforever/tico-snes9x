"""Combine the SNES option definitions with the WoPlay host controls and translations."""
import json
import sys
from copy import deepcopy
from pathlib import Path

nes, host, output = map(Path, sys.argv[1:4])
output.mkdir(parents=True, exist_ok=True)

def read(path):
    return json.loads(path.read_text(encoding="utf8"))

def write(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf8")

settings = read(nes/"module/settings.json")
shared = read(host/"module/settings.json")
groups = {section["title"]: section for tab in shared["tabs"] for section in tab["sections"]}
tabs = {tab["name"]: tab for tab in settings["tabs"]}
controls = tabs["settings_snes9x_tab_controls"]["sections"]
player_one = controls[0]
axes = [o for o in player_one["options"] if o["key"] == "analog_dpad"]
player_one["options"] = [o for o in player_one["options"] if o["key"].startswith("map_")]
controls.clear()
for player in range(1, 6):
    section = deepcopy(player_one)
    section["title"] = f"P{player}"
    for option in section["options"]:
        option["type"] = "binding"
        option.pop("choices", None)
        if player > 1:
            option["key"] = f"p{player}_" + option["key"]
    controls.append(section)
controls.append(groups["settings_mgba_section_hotkeys"])
system_input = tabs["settings_snes9x_tab_system"]["sections"][-1]["options"]
system_input.extend(axes)
system_input.append({"key": "snes9x_mouse_port", "label": "wo_mouse_port", "type": "enum",
                     "description":"wo_mouse_help", "default": "off", "restart": True,
                     "choices": [{"label":"—","value":"off"},{"label":"Port 1","value":"1"},{"label":"Port 2","value":"2"}]})
system_input.append({"key": "snes9x_multitap", "label": "Multitap (P2–P5)", "type": "enum",
                     "default": "disabled", "restart": True,
                     "depends_on": {"key":"snes9x_mouse_port", "values":["off","1"]},
                     "choices": [{"label": "2P", "value": "disabled"}, {"label": "5P", "value": "enabled"}]})
for section in tabs["settings_snes9x_tab_display"]["sections"]:
    section["options"] = [o for o in section["options"] if o["key"] != "fast_forward_hotkey"]
system = tabs["settings_snes9x_tab_system"]["sections"]
for name in ("rewind", "rapid_fire"):
    system.append(groups["settings_mgba_section_" + name])
settings["tabs"].append(next(tab for tab in shared["tabs"] if tab["name"] == "settings_mgba_tab_game"))
settings["choice_sets"] = {**shared["choice_sets"], **settings.get("choice_sets", {})}
if sys.argv[4:5] == ["ON"]:
    settings.update(core_id="snes9x2005", config_file="snes9x2005.jsonc")
    for tab in settings["tabs"]:
        for section in tab["sections"]:
            section["options"] = [o for o in section["options"] if not o["key"].startswith("snes9x_")]
        tab["sections"] = [s for s in tab["sections"] if s["options"] and s["title"] not in ("P3","P4","P5")]
    def option(key, label, choices):
        return dict(key="snes9x_2005_" + key, label=label, type="enum", default=choices[0],
                    restart=True, choices=[dict(value=c, label=c) for c in choices])
    tabs["settings_snes9x_tab_system"]["sections"].insert(0, dict(title="Snes9x 2005", options=[
        option("region", "主机区域", ["auto", "NTSC", "PAL"]),
        option("low_pass_filter", "低通滤波", ["disabled", "enabled"]),
        option("reduce_sprite_flicker", "减少精灵闪烁", ["disabled", "enabled"]),
    ]))
write(output/"settings.json", settings)

(output/"lang").mkdir(exist_ok=True)
for lang in (nes/"lang").glob("*.json"):
    source = host/"lang"/lang.name
    locale = {k: v for k, v in read(source).items() if k.startswith("settings_mgba_")} if source.exists() else {}
    locale.update(read(lang))
    if lang.stem == "zh":
        locale.update(wo_mouse_port="超任鼠标接口", wo_mouse_help="移动鼠标或对应机位的左摇杆。也可用该机位的 B / A 代替鼠标左 / 右键。")
    else:
        locale.update(wo_mouse_port="SNES Mouse port", wo_mouse_help="Move the mouse or the port’s left stick. Its B / A buttons also act as left / right click.")
    write(output/"lang"/lang.name, locale)
