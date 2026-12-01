"""Independent playlist muting for video items and sample-accurate audio gating."""
from pathlib import Path
from PySide6 import QtCore
from engine import VIDEO_EXT
MUTE_MUSIC_ROLE=QtCore.Qt.UserRole+1

def mark_clip(item,muted):
    path=item.data(QtCore.Qt.UserRole)
    muted=bool(muted) and Path(path).suffix.lower() in VIDEO_EXT
    item.setData(MUTE_MUSIC_ROLE,muted)
    item.setText(Path(path).name+(' [Background music muted]' if muted else ''))
    item.setToolTip(path+'\nCheckbox: original clip sound.\nBackground music: '+('muted for this clip' if muted else 'normal (unless all-clips mute is enabled)') if Path(path).suffix.lower() in VIDEO_EXT else path)

def is_music_muted(item):return bool(item.data(MUTE_MUSIC_ROLE))

def mute_selected(widget,muted):
    count=0
    for item in widget.selectedItems():
        if Path(item.data(QtCore.Qt.UserRole)).suffix.lower() in VIDEO_EXT:
            mark_clip(item,muted);count+=1
    return count
