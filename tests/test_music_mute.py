"""Real AAC output: playlist silence, retained clip audio, global/selected state and project reload."""
import os,sys,tempfile,subprocess,math,array
from pathlib import Path
from unittest.mock import patch
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Development'))
with tempfile.TemporaryDirectory() as td:
 os.environ['STEREO_SLIDESHOW_HOME']=td
 from PySide6 import QtCore,QtWidgets as Q,QtTest
 from PIL import Image
 import app
 from clip_music import is_music_muted
 from project_bundle import save_project,read_project,new_project_path
 from engine import binary
 qt=Q.QApplication([]);w=app.Window();root=Path(td);ff=binary('ffmpeg')
 photo1=root/'01.jpg';photo2=root/'04.jpg'
 for p in [photo1,photo2]:Image.new('RGB',(160,80),'red').save(p)
 clips=[root/'02.mp4',root/'03.mp4'];music=root/'music.wav'
 for p in clips:subprocess.run([ff,'-v','error','-y','-f','lavfi','-i','color=blue:s=160x80:r=15:d=2','-f','lavfi','-i','sine=frequency=880:duration=2','-c:v','libx264','-pix_fmt','yuv420p','-c:a','aac','-shortest',str(p)],check=True)
 subprocess.run([ff,'-v','error','-y','-f','lavfi','-i','sine=frequency=440:duration=10',str(music)],check=True)
 w.add([str(photo1),str(clips[0]),str(clips[1]),str(photo2)]);w.set_playlist([str(music)])
 w.sec.setValue(2);w.pause.setValue(0);w.closing.setValue(0);w.title.setText('');w.files.item(2).setCheckState(QtCore.Qt.Unchecked)
 for _ in range(1000):
  qt.processEvents();QtTest.QTest.qWait(10)
  if all(w.duration(str(p)) is not None for p in clips+[music]):break
 plan,message=w.preview_for([str(photo1),str(clips[0]),str(clips[1]),str(photo2)],w.playlist(),w.timing_config())
 assert plan,message
 outputs=[]
 with patch.object(app.QtGui.QDesktopServices,'openUrl',lambda url:outputs.append(url.toLocalFile()) or True):
  measurements=[]
  for scenario in ['normal','selected','all']:
   w.files.clearSelection();w.files.item(1).setSelected(True);w.set_selected_music_mute(scenario!='normal');w.mute_music_all.setChecked(scenario=='all')
   w.begin(preview=True)
   for _ in range(10000):
    qt.processEvents();QtTest.QTest.qWait(10)
    if not w.worker.isRunning():qt.processEvents();break
   assert not w.worker.isRunning() and len(outputs)==len(measurements)+1,w.status.text()
   raw=subprocess.check_output([ff,'-v','error','-i',outputs[-1],'-vn','-ac','1','-ar','48000','-f','f32le','-'])
   samples=array.array('f');samples.frombytes(raw)
   def amplitude(start,end,freq):
    segment=samples[round(start*48000):round(end*48000)]
    return 2*math.hypot(sum(v*math.cos(2*math.pi*freq*i/48000) for i,v in enumerate(segment)),sum(v*math.sin(2*math.pi*freq*i/48000) for i,v in enumerate(segment)))/len(segment)
   measurements.append([amplitude(2.4,3.6,440),amplitude(2.4,3.6,880),amplitude(4.4,5.6,440),amplitude(6.4,7.6,440)])
 normal,selected,allclips=measurements
 assert normal[0]>.001 and normal[1]>.01
 assert selected[0]<normal[0]*.02 and selected[1]>normal[1]*.8,(normal,selected)
 assert selected[2]>normal[2]*.8
 assert allclips[0]<normal[0]*.02 and allclips[2]<normal[2]*.02,(normal,allclips)
 assert selected[3]>normal[3]*.8 and allclips[3]>normal[3]*.8
 # Independent state survives clone/reorder and portable save/reload.
 w.mute_music_all.setChecked(False);w.files.clearSelection();w.files.item(1).setSelected(True);w.set_selected_music_mute(True)
 snap=w.project_snapshot();assert snap['media'][1]['mute_music'] and snap['media'][1]['sound'] and not snap['media'][2]['sound']
 path=new_project_path(root,'Muted music');save_project(path,snap);w.restore_project(path,read_project(path))
 assert is_music_muted(w.files.item(1)) and not w.mute_music_all.isChecked() and w.files.item(2).checkState()==QtCore.Qt.Unchecked
 from organizer import Organizer
 organizer=Organizer(w);organizer.apply();assert is_music_muted(w.files.item(1));organizer.reject()
 legacy=read_project(path);legacy['settings'].pop('mute_music_all')
 for entry in legacy['media']:entry.pop('mute_music',None)
 w.restore_project(path,legacy);assert not w.mute_music_all.isChecked() and not any(is_music_muted(w.files.item(i)) for i in range(w.files.count()))
 w.project_dirty=False;w.close();qt.processEvents()
print('Real audio confirms playlist silence during selected/all clips, retained clip audio, unaffected photos/silent unselected clips, and portable/legacy project state.')
