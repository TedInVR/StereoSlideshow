"""Apps menu launch/locate/download flow and non-destructive shortcut storage."""
import os,sys,tempfile
from pathlib import Path
from unittest.mock import patch
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Development'))
with tempfile.TemporaryDirectory() as td:
 os.environ['STEREO_SLIDESHOW_HOME']=td
 from PySide6 import QtWidgets as Q
 import related_apps as r
 import app
 qt=Q.QApplication([]);w=app.Window();m=w.apps_menu
 assert [a.text() for a in w.menu.actions()]==['File','Apps','Help']
 assert [a.text() for a in m.menu.actions() if not a.isSeparator()]==['InjectZ…',"Ted's Video Tool…",'StereoMask for Mac…','VM ReSizer…','Add an App…']
 selected=Path(td)/'A folder with spaces'/'InjectZ.app';selected.mkdir(parents=True)
 with patch.object(r.sys,'platform','darwin'),patch.object(m,'launch',return_value=True) as launch,patch.object(m,'pick_app',return_value=str(selected)):
  m.add_app();m.add_app();assert len(m.read()['custom'])==1
  m.locate(r.BUILTINS[0]);assert not m.read()['custom'];assert m.read()['locations']['InjectZ']==str(selected);launch.assert_called_with(selected)
  m.open_builtin(r.BUILTINS[0]);assert launch.call_count==2
  other=Path(td)/'Other.app';other.mkdir();m.pick_app.return_value=str(other);m.add_app()
  with patch.object(Q.QInputDialog,'getItem',return_value=('Other — '+str(other),True)):m.remove_app()
  assert other.exists() and not m.read()['custom']
  m.pick_app.return_value='';before=m.settings.read_bytes();m.add_app();m.locate(r.BUILTINS[0]);assert m.settings.read_bytes()==before
  with patch.object(m,'candidates',return_value=iter([])),patch.object(m,'missing_choice',side_effect=['about','download']),patch.object(Q.QMessageBox,'information') as about,patch.object(r.QtGui.QDesktopServices,'openUrl',return_value=True) as url:
   m.open_builtin(r.BUILTINS[1]);about.assert_called_once();assert url.call_args.args[0].toString()=='https://github.com/TedInVR/TVT-Teds_Video_Tool'
  with patch.object(m,'report') as report:m.open_custom({'name':'Missing','path':str(Path(td)/'Missing.app')});report.assert_called_once()
  # macOS passes paths as separate arguments, never shell text.
  with patch.object(r.subprocess,'run') as run:r.AppsMenu.launch(m,selected);assert run.call_args.args[0]==['/usr/bin/open',str(selected)]
  m.settings.write_text('broken')
  with patch.object(m,'report') as report:m.add_app();assert m.settings.read_text()=='broken'
 w.close();qt.processEvents()
print('Built-in entries, native launch arguments, descriptions/download, remembered location, duplicate prevention, cancellation and shortcut-only removal passed.')
