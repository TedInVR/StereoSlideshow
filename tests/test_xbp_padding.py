"""Real full export verifies separate eye padding, square pixels and retained audio."""
import os,sys,tempfile,subprocess,json,threading
from pathlib import Path
os.environ['QT_QPA_PLATFORM']='offscreen'
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'Development'))
from PIL import Image
from engine import render
from xbp_padding import export_filter
assert not export_filter(1440,1080,{'pad_xbp':False,'eye_aspect':'4:3'})
assert not export_filter(1920,1080,{'pad_xbp':True,'eye_aspect':'16:9'})
assert 'pad=1920:1080:240:0' in export_filter(1440,1080,{'pad_xbp':True,'eye_aspect':'4:3'})
with tempfile.TemporaryDirectory() as td:
 root=Path(td);os.environ['STEREO_SLIDESHOW_HOME']=td
 source=root/'eyes.png';image=Image.new('RGB',(640,240),'red');image.paste('blue',(320,0,640,240));image.save(source)
 music=root/'tone.wav';subprocess.run(['ffmpeg','-v','error','-y','-f','lavfi','-i','sine=duration=3',str(music)],check=True)
 cfg=dict(width=640,height=240,fps=10,seconds=2,pause=0,title_seconds=0,title='',background='#000000',text_color='#ffffff',cross=False,sbs=True,anaglyph=False,pad_xbp=True,eye_aspect='4:3',closing_fade=0,depth_layers=False,drift=0)
 paths=render([str(source)],[str(music)],root,cfg,lambda *a:None,threading.Event())
 assert len(paths)==1,paths
 info=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-of','json',paths[0]]))
 video=next(s for s in info['streams'] if s['codec_type']=='video');assert (video['width'],video['height'])==(852,240),video
 assert video['sample_aspect_ratio']=='1:1' and any(s['codec_type']=='audio' for s in info['streams'])
 raw=subprocess.check_output(['ffmpeg','-v','error','-ss','1','-i',paths[0],'-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','-'])
 frame=Image.frombytes('RGB',(852,240),raw)
 for x in [10,415,436,841]:assert max(frame.getpixel((x,120)))<15,(x,frame.getpixel((x,120)))
 assert frame.getpixel((213,120))[0]>200 and frame.getpixel((639,120))[2]>200
 from PySide6 import QtWidgets as Q
 import app
 from project_bundle import save_project,read_project,new_project_path
 qt=Q.QApplication([]);w=app.Window();assert w.pad_xbp.text()=='Pad 4:3 to 16:9 for XBP' and w.pad_xbp.isChecked()
 w.add([str(source)]);snap=w.project_snapshot();path=new_project_path(root,'padding');save_project(path,snap)
 w.pad_xbp.setChecked(False);w.restore_project(path,read_project(path));assert w.pad_xbp.isChecked()
 legacy=read_project(path);legacy['settings'].pop('pad_xbp');w.validate_project_settings(legacy['settings']);w.restore_project(path,legacy);assert not w.pad_xbp.isChecked()
 from walkthrough import Walkthrough
 wizard=Walkthrough(w,None);wizard.controls['pad_xbp'].setChecked(True);wizard.apply();assert w.pad_xbp.isChecked();wizard.cleanup()
 w.project_dirty=False;w.close()
print('XBP: separate eye bars, unchanged eye centers, square pixels, audio, one MP4, project/walkthrough state and legacy defaults passed.')
