"""Installed-app shortcuts matching the InjectZ Apps menu. No app data is shared."""
import json,os,subprocess,sys,uuid
from pathlib import Path
from PySide6 import QtCore,QtGui,QtWidgets as Q
from app_paths import ROOT
from platform_support import quiet_options

BUILTINS=[
 ('InjectZ',['InjectZ.app','Inject Z.app'],'InjectZ',
  'InjectZ turns photographs into stereoscopic 3D images.\n\n• Create side-by-side, cross-eye and red/cyan anaglyph images.\n• Use the available depth engines and adjust the stereo effect.\n• Create animated wigglegrams and work with stereo photo outputs.\n• Some engines need separate setup or model downloads.'),
 ("Ted's Video Tool",['TVT.app',"TVT_Ted's Video Tool.app"],'TVT-Teds_Video_Tool',
  "Ted's Video Tool (TVT) helps you work with videos, including 2D and stereoscopic material.\n\n• Trim, split, join and convert video clips, and upscale video.\n• Work with audio and subtitles, and inspect media information.\n• Import disc backups and download online video. Some functions need additional tools.\n• On Apple Silicon, optional AI restoration needs a separately installed engine."),
 ('StereoMask for Mac',['StereoMask.app'],'StereoMask-Mac',
  'StereoMask helps you frame stereoscopic images and create out-of-frame effects.\n\n• Adjust the stereo window and create or edit frames.\n• Select foreground objects so they can appear in front of the frame.\n• Add text, speech bubbles and shadows; preview and export finished images.\n• Save editable projects and use brushes, lassos, zoom and undo.\n\nStereoMask is a collaboration between Subbiah Rathinagiri and Theodore Whitten.'),
 ('VM ReSizer',['VM Re-Sizer.app','VM ReSizer.app','VMReSizer.app'],'VMReSizer',
  'VM Re-Sizer prepares existing stereo photos for View-Master-style reels.\n\n• Frame, zoom and position both eyes together while maintaining their alignment.\n• Fit the whole image or fill the frame, and swap eyes for crossview sources.\n• Preview the approximate reel frame and export separate left and right images.\n• Choose full-resolution files or the Image3D-ready size, as JPEG or PNG.')]

class AppsMenu(QtCore.QObject):
    def __init__(self,menubar,parent,settings=None):
        super().__init__(parent);self.owner=parent;self.settings=Path(settings) if settings else ROOT/'Settings/related_apps.json'
        self.menu=Q.QMenu('Apps',parent);menubar.insertMenu(menubar.actions()[-1] if menubar.actions() else None,self.menu)
        self.refresh()
    def read(self):
        if not self.settings.exists():return {'locations':{},'custom':[]}
        try:
            data=json.loads(self.settings.read_text(encoding='utf-8'))
            if not isinstance(data,dict) or not isinstance(data.get('locations'),dict) or not isinstance(data.get('custom'),list):raise ValueError('Invalid app shortcuts')
            if any(not isinstance(k,str) or not isinstance(v,str) for k,v in data['locations'].items()):raise ValueError('Invalid app locations')
            if any(not isinstance(e,dict) or not isinstance(e.get('name'),str) or not isinstance(e.get('path'),str) for e in data['custom']):raise ValueError('Invalid custom shortcuts')
            return data
        except (OSError,ValueError) as error:raise ValueError('Could not read app shortcuts. The existing file has been kept unchanged.') from error
    def write(self,data):
        self.settings.parent.mkdir(parents=True,exist_ok=True);temporary=self.settings.with_name('.'+uuid.uuid4().hex+'.tmp')
        try:
            temporary.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8');temporary.replace(self.settings)
        finally:temporary.unlink(missing_ok=True)
    def report(self,message):Q.QMessageBox.warning(self.owner,'Apps',message)
    def refresh(self):
        self.menu.clear()
        for app in BUILTINS:self.menu.addAction(app[0]+'…',lambda _=False,a=app:self.open_builtin(a))
        try:custom=self.read()['custom']
        except ValueError as error:self.report(str(error));custom=[]
        if custom:self.menu.addSeparator()
        for entry in custom:self.menu.addAction(entry['name'],lambda _=False,e=entry:self.open_custom(e))
        self.menu.addSeparator();self.menu.addAction('Add an App…',self.add_app)
        if custom:self.menu.addAction('Remove an Added App…',self.remove_app)
    @staticmethod
    def same_path(a,b):return os.path.normcase(str(Path(a).expanduser().resolve()))==os.path.normcase(str(Path(b).expanduser().resolve()))
    @staticmethod
    def valid_app(path):
        p=Path(path)
        if sys.platform=='darwin':return p.is_dir() and p.suffix.lower()=='.app'
        return p.is_file() and (sys.platform!='win32' or p.suffix.lower() in ('.exe','.lnk','.bat','.cmd'))
    def candidates(self,app,data):
        name,names,repo,description=app
        if name in data['locations']:yield Path(data['locations'][name]).expanduser()
        for folder in [Path('/Applications'),Path.home()/'Applications']:
            for filename in names:yield folder/filename
        # Permanent development-folder installations use the same app bundle.
        for folder in [Path('/Applications'),Path.home()/'Applications']:
            for sub in {'InjectZ':['Inject Z','InjectZ'],"Ted's Video Tool":["Ted's Video Tool",'TVT'],'StereoMask for Mac':['StereoMask for Mac','StereoMask'],'VM ReSizer':['VM ReSizer','VM Re-Sizer','VMReSizer']}[name]:
                for filename in names:yield folder/sub/filename
        if name=='InjectZ':yield Path.home()/'InjectZ/InjectZ.app'
    def launch(self,path):
        try:
            if sys.platform=='darwin':subprocess.run(['/usr/bin/open',str(path)],check=True,capture_output=True,timeout=15)
            elif sys.platform=='win32':os.startfile(str(path))
            elif not QtGui.QDesktopServices.openUrl(QtCore.QUrl.fromLocalFile(str(path))):raise OSError('Desktop launch failed')
        except (OSError,subprocess.SubprocessError):self.report('The app could not be opened. Check that it opens on this computer: '+str(path));return False
        return True
    def missing_choice(self,name):
        box=Q.QMessageBox(self.owner);box.setWindowTitle('Apps');box.setText(name+' was not found');box.setInformativeText('Download the app, or locate it if it is already installed. Stereo Slideshow will remember its location.')
        download=box.addButton('Download from GitHub',Q.QMessageBox.ActionRole);locate=box.addButton('Navigate to it',Q.QMessageBox.ActionRole);about=box.addButton('What is '+name+'?',Q.QMessageBox.HelpRole);box.addButton(Q.QMessageBox.Ok);box.exec()
        return 'download' if box.clickedButton()==download else 'locate' if box.clickedButton()==locate else 'about' if box.clickedButton()==about else 'cancel'
    def open_builtin(self,app):
        try:data=self.read()
        except ValueError as error:self.report(str(error));return
        found=next((p for p in self.candidates(app,data) if self.valid_app(p)),None)
        if found:self.launch(found);return
        while True:
            choice=self.missing_choice(app[0])
            if choice=='about':Q.QMessageBox.information(self.owner,'What is '+app[0]+'?',app[3]);continue
            if choice=='download':QtGui.QDesktopServices.openUrl(QtCore.QUrl('https://github.com/TedInVR/'+app[2]))
            if choice=='locate':self.locate(app)
            return
    def pick_app(self,title):
        path,_=Q.QFileDialog.getOpenFileName(self.owner,title,str(Path('/Applications') if sys.platform=='darwin' else Path.home()),'Applications (*.app)' if sys.platform=='darwin' else 'Applications (*.exe *.lnk *.bat *.cmd)' if sys.platform=='win32' else 'All files (*)')
        return path
    def locate(self,app):
        path=self.pick_app('Locate '+app[0])
        if not path:return
        if not self.valid_app(path):self.report('Choose an installed application.');return
        try:
            data=self.read();data['locations'][app[0]]=path;data['custom']=[e for e in data['custom'] if not self.same_path(e['path'],path)];self.write(data)
        except (ValueError,OSError) as error:self.report(str(error));return
        self.refresh();self.launch(Path(path))
    def open_custom(self,entry):
        if not self.valid_app(entry['path']):self.report('This app shortcut points to a missing file. Remove the shortcut or add the app at its new location.');return
        self.launch(Path(entry['path']))
    def add_app(self):
        path=self.pick_app('Choose an installed application')
        if not path:return
        if not self.valid_app(path):self.report('Choose an installed application.');return
        try:
            data=self.read()
            if any(self.same_path(e['path'],path) for e in data['custom']):return
            data['custom'].append({'name':Path(path).stem,'path':path});self.write(data)
        except (ValueError,OSError) as error:self.report(str(error));return
        self.refresh()
    def remove_app(self):
        try:data=self.read()
        except ValueError as error:self.report(str(error));return
        if not data['custom']:return
        labels=[e['name']+' — '+e['path'] for e in data['custom']]
        label,ok=Q.QInputDialog.getItem(self.owner,'Remove an Added App','This removes the shortcut, not the app.',labels,0,False)
        if not ok:return
        del data['custom'][labels.index(label)]
        try:self.write(data)
        except OSError as error:self.report(str(error));return
        self.refresh()
