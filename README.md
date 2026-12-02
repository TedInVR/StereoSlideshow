# Stereo Slideshow

A macOS app, with an **experimental Windows source-installer edition**, for
making stereoscopic photo/video slideshows, with
ordered music tracks, stereo captions, animated photos, titles and fades.
Exports full side-by-side MP4, red/cyan anaglyph MP4, and an optional
YouTube compatibility MKV. Version 0.32.

## Platforms

| Platform | Status | Installation |
| --- | --- | --- |
| macOS | Main edition; tested in use by its creator | Install or Update.command; later updates from Help |
| Windows 10/11, 64-bit | **Experimental — not tested on a Windows computer** | Development/Install-Windows.cmd; Python and FFmpeg required |

### Windows: experimental / untested

[Read the Windows installation guide](Development/WINDOWS_README.md).
Download this repository with **Code → Download ZIP**, extract it, then open
**Development → Install-Windows.cmd**. Install 64-bit Python and FFmpeg first
as described in the guide. The installer creates Desktop/Start menu shortcuts
and installs per user. It is a source installer, **not a standalone EXE/MSI**.

The interface, renderer, preview and project code are shared with the Mac edition.
Windows-specific launcher, credentials, updater/restart and optional ACE-Step
paths are implemented but have **not been verified on Windows**. Community bug
reports are welcome through [Issues](https://github.com/TedInVR/StereoSlideshow/issues).
No developer Google credentials or personal account files are distributed.

## First installation or updating an older copy

1. Quit Stereo Slideshow.
2. Download this repository with **Code → Download ZIP**, then extract it.
3. Double-click **Install or Update.command** inside the extracted folder.
4. Open your permanent Stereo Slideshow app in Applications. Keep its existing
   icon. After confirming it opens, delete the ZIP and extracted download folder.

## Automatic updates (version 0.32 onward)

Install version 0.32 once through the existing Help updater. On its first launch,
the app registers a per-user background updater. It checks GitHub about every
15 minutes while logged in and installs newer versions **only while the app is
closed**, without downloads to manage, prompts or reopening the app. It leaves
open projects, music generation and renders alone. Updates retain settings and
the existing icon; downloads are verified and removed after installation.

The Help menu has **Automatically update while app is closed**, enabled by
default, to turn this off. **Check for Updates…** remains available for immediate
manual checks. macOS uses a user LaunchAgent; the experimental Windows edition
uses an interactive, least-privilege scheduled task. No admin service, password
or remote access from ChatGPT is involved. OS registration needs one launch of
this updated version. Actual background scheduling still needs device testing.
See Logs/automatic_updates.log if automatic updates fail.

Python 3.9–3.14 is required. FFmpeg and ffprobe must also be installed (for example, with Homebrew: `brew install ffmpeg`). The installer sets up the Python runtime and app dependencies; follow any messages it displays. The application is
currently unsigned. If macOS blocks the launcher, use Finder's Open command
or the Open Anyway option in System Settings after reviewing the source.

## Use

Drop photos, SBS video clips and optional music into the main window.
Arrange the visual sequence on the left and the ordered music on the right.
Follow the numbered settings groups, then click Create slideshow.
Help contains the user guide, guided walkthrough and editable shortcuts.
The wheel scrolls the settings pane without altering dropdowns or number fields.

**Zoom and pan** alternates close-up zooms (which crop image edges) with large
side-moving or vertically moving photos. **Subtle zoom and pan** keeps the
whole photo visible with a 2% zoom change and small travel. Pan distance applies
only to the subtle mode. Saved choices from older versions are retained.

## Development

Source is in `Development/`; the permanent macOS launcher and icon are in
`Stereo Slideshow.app/`. Runtime, Settings, Logs and Updates are local-only.
Do not commit personal media, captions, logs or generated videos.
Install dependencies from `Development/requirements.txt`; rendering also uses
FFmpeg/ffprobe. Run `python Development/app.py` for development. On Linux,
Qt UI checks can use `QT_QPA_PLATFORM=offscreen` (not a macOS packaging test).

The bundled guide describes stereo input formats, timing, audio and outputs.
Release notes are in `Development/Release_Notes.txt`. Test scripts are in
`tests/`; run them from the repository root. Rendering tests also require NumPy. Packaging uses
`tools/package_release.py`, which refreshes manifest hashes and creates a ZIP.

## Create a soundtrack locally

In the Music step, choose **Create music to fit this slideshow…**. Select era,
genre and mood, optionally describe instruments or atmosphere, then generate
and preview an instrumental take or vocal song. **Use this music** adds it as the soundtrack.
The request includes full clips, title, opening, closing fade and black tail;
accepting a take uses visual-ending mode and disables photo Auto-Fit.

Requires a separately installed ACE-Step 1.5 engine with its REST API and
working dependencies/models. Choose the folder containing `acestep/api_server.py`
once. Both `python_embeded` and `python_embedded` portable Python folders are supported; dangling copied `.venv` links are skipped. The app can start its local API using that installation's Python;
an already-running API on `http://127.0.0.1:8001` works too. The Gradio browser
UI is a different service. Older installations may need an ACE-Step update.
No Suno account, paid API or cloud music service is used.

Takes are retained under Generated Music. Instrumental music longer than ten minutes uses matching
sections joined with crossfades. Exact timing is prepared with FFmpeg; model
style/quality and musical continuity vary. If the timeline changes, generate a
new take. See the bundled guide for details and cancellation behavior.

Integration tests use a local simulated ACE-Step API and real FFmpeg. Actual
model inference and Apple Silicon startup still need validation on a Mac.

Project source and future updates: https://github.com/TedInVR/StereoSlideshow

## Save a resumable project

Use **File → Save Project** (Command–S). A project folder beside the first visual
source (music fallback) contains a `.stereoslideshow` file and copies of the
imported media. Settings, order, captions and clip sound choices are saved.
**Open Project** (Command–Option–O) resumes from it; move the whole folder to
keep it portable. **Save Project As** (Command–Shift–S) creates a separate bundle.
Media copying uses background progress/cancellation and can require significant
space. Failed/cancelled saves keep the previous saved project file intact.

## Output filenames

`TITLE_StereoSlideshow_Full_SBS_3D_1080p_4min03sec.mp4`

Uses the title (or an eight-digit random prefix), chosen resolution and final
duration, rounded to seconds. Exact minutes use `4min`; under a minute uses
`44sec`. Anaglyph and optional compatibility MKV have distinct format tags.
Existing matching exports get a numbered title suffix instead of being replaced.

## Songs with vocals and saved descriptions

Music mode offers **Instrumental**, **Write a song about a topic**, and
**Use my lyrics**. Select vocal preference and language for songs. Topic mode
requires ACE-Step's language model; it generates words and music together.
Returned lyrics can be reviewed, edited and reused for another take. Supplied
lyrics are passed unchanged. Vocal songs support up to ten minutes in this
version; unusually short vocal results are not looped. Voice, delivery and
adherence to all words are model-dependent.

**Saved descriptions** includes seven user-supplied starter arrangements.
Load, edit, save under a name, update or remove a description. The editor's text
is retained on removal. Personal lists persist under Settings across projects
and app updates. Use **Genre → Use description only** for a detailed description
without adding a broad genre. Descriptions mentioning vocals should be used
with a song mode if singing is wanted. Projects retain the selected text and
song choices; they do not embed the entire personal saved-description list.

## Keep and edit audio takes

The music window lists previous takes and offers **Save Audio As…** (WAV,
FLAC or MP3) and **Import / reload audio…**, including external recordings.
Keep the companion JSON with exported audio to reload its lyrics and style.
Each edit produces a separate take. The source stays fixed until explicitly
replaced with the previewed result.

**What to do** offers selected-passage replacement, ending extension to the
slideshow duration, local trimming, and adding an instrument over the original.
Repaint results are spliced locally to preserve decoded audio outside the
selected region. Extensions retain the song except for a half-second join.
Added instruments use ACE-Step's **acestep-v15-base** Lego task and are mixed
with the original recording; the separate generated stem is also retained.
Base may download on first use. A separately running API must have Base loaded
for instrument generation. AI edits support source/result lengths up to ten
minutes. Model performance and musical fit need auditioning; model inference
for these new edit tasks requires testing on the Mac. See Help → User guide.

## Upload to YouTube

Use **File → Upload finished SBS video to YouTube…**, or the YouTube controls
in Export. Connect your channel using your own Google Desktop OAuth client;
enable YouTube Data API v3 and follow **Help → User guide → YouTube upload**.
Tokens use macOS Keychain. No shared OAuth credentials are included in this
repository. Client JSON, preferences, tokens and personal media must not be
committed. Testing clients may require reconnection after seven days.

Review the title, exact description, reusable template, tags, audience,
synthetic-content disclosure and Private/Unlisted/Public visibility. New uploads
default to Private. Rendering never uploads automatically. Watch the finished video, then use the separate Upload finished video to YouTube button and review the publishing details.
A tagged stereo MKV upload copy is remuxed without re-encoding; ordinary Full-SBS
and anaglyph exports are retained. Interrupted chunks retry within the current
session. Closing/restarting the app does not resume an unfinished upload.

The offline OAuth/protocol and UI tests use simulated Google responses; actual
Mac sign-in, Keychain access and a Private test upload still need validation.
VR180 cinema and immersive footage are the next phase, not part of v0.24.

## Guided YouTube setup

**Help → Guided YouTube Setup…** provides eight resumable steps with Google
page links, exact field instructions, copyable scopes, JSON validation and a
handoff to the existing account connection. The uploader also offers the guide;
Connect opens it when no Desktop client is configured. Already-downloaded JSON
can skip directly to connection. Existing connections are kept.

Google-side actions remain manual. Progress checkboxes record what the user
completed, without claiming API verification. Local progress and credentials
are excluded from releases. A shared verified developer registration for a
simpler public-user Connect flow is not included in this release.

## Clearer audience choices

The YouTube uploader explains who the video targets, with **No — general
audience** and **Yes — content directed at children**, conditional guidance
for general-audience slideshows and **What does this mean?** help beside it.
The creator still chooses explicitly; guidance does not change the API setting.

## Editing in DaVinci Resolve (first-stage export)

Choose **File → Export editable timeline for DaVinci Resolve…**, or the button
in Export and save. Choose a parent folder and export. In Resolve 18.5 or newer,
choose **File → Import → Timeline**, select **Edit in Resolve.otioz**, and allow
Resolve to extract the bundled media into a permanent folder. Check timeline
frame rate and dimensions against the included READ ME.txt, then save a normal
Resolve project. The bundle preserves individual source clips, picture timing,
separate ordered/repeating music and selected video sound. Caption cues are
included as a CSV reference.

This is an editable source timeline, not a native .drp or a finished look match.
Original SBS media is copied unchanged: eye framing must be set up in Resolve,
especially for differing aspect ratios, half-SBS and cross-eye inputs. Titles
are placeholders; animation, layered backgrounds, stereo captions, transitions,
fades and music ducking need to be recreated. A final-frame hold is included.
Keep the app project and finished MP4 for reference. Reapply stereo upload
metadata after exporting from Resolve. Official OTIO SDK checks pass; an actual
Resolve import still needs a Mac test.

## Preview before rendering the final video

Click **Preview slideshow…**, choose SBS or red/cyan anaglyph, and build a
270-high/15-fps temporary draft. It opens in your usual video player and uses
the same sequence, effects, captions and audio as the render engine. The draft
still takes processing time; it has lower detail and less smooth motion.
Long clips still need decoding. Final resolution, saved settings, existing
exports and the default upload file remain unchanged. Previews are temporary.

After the final render, use **Watch finished video**. When satisfied, choose
**Upload finished video to YouTube…**, review the details and click Upload.
There is no upload-after-render option. The existing uploader still prepares a
tagged MKV; MP4 stereo metadata handling is unchanged by this update.

## Publishing updates

Bump project.json, app_paths.VERSION and the app bundle versions; update the guide
and release notes. Run tools/package_release.py to regenerate manifest.json,
validate the checksums/tests, and publish those public files together on GitHub
main. The in-app updater pins that commit and verifies its manifest. A new ZIP
is needed only for first-time/manual installation, not for existing users.
Never commit Settings, Runtime, tokens, client JSON, generated music or media.

### v0.34: clearer steps and focused music controls
Larger headings and subtle alternating red/cyan panels separate the main steps. Music offers five instrument-specific starting styles plus description-only, with optional era reference and music planning enabled by default. Lyrics remain supported. See the User Guide for planner requirements, research and quality limitations.

### v0.35: Apps menu
Open InjectZ, Ted’s Video Tool, StereoMask for Mac and VM ReSizer from Apps. Missing apps offer a GitHub link, a remembered location picker and descriptions. Add or remove your own installed-app shortcuts; removal never deletes an app. See the User Guide.

### v0.36: playlist muting during clips
Fully mute background music during all video clips from Music playlist, or select clips in Step 1 and mute/restore their background music. Clip audio stays independent; choices are preserved in saved projects. See the User Guide.

Full-SBS export includes **Pad 4:3 to 16:9 for XBP**: preserve 4:3 composition with black bars per eye for Xreal Beam Pro, producing one normal MP4.
