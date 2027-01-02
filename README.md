# airos.works

The public airOS project website. Static HTML, CSS and small progressive
JavaScript enhancements, hosted by GitHub Pages. No framework, database,
third-party fonts, analytics, or visitor login.

## Run locally

Python 3.12 or newer is sufficient. The committed public GitHub snapshot lets
the website build without network access or credentials.

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8787 --directory dist
```

Refresh source histories and release metadata with a read-only GitHub token
(`GH_TOKEN` / `GITHUB_TOKEN`), or a signed-in `gh` CLI:

```sh
python3 scripts/sync.py
python3 scripts/build.py
python3 scripts/check.py
```

`BASE_PATH=/airos-website` supports a GitHub project URL. `SITE_URL` controls
the canonical URL, sitemap and social metadata. The Pages workflow derives
both from the repository's actual Pages configuration.

## Content and design

- Home: credit Haiku, explain the independent project and AI-assisted approach. The pill above
  the headline announces the newest hardware and links to its entry (Raspberry Pi 5).
- Header and footer: the community subreddit, r/air_os (`REDDIT` in `scripts/build.py`), is a
  Reddit icon to the right of the Downloads button and a link under "Built on Haiku" in the footer.
- Summit links: "Summit" in the header and footer, the home page's Summit card and the Apps tab's
  "More about Summit" go to Summit's own website, https://summitbrowser.works (`SUMMIT_SITE` in
  `scripts/build.py`). Summit's features, compatibility scores and builds are presented there, not
  here; `summit/` is only a redirect to that site for old links. The Apps page keeps Summit's tab.
  Its Linux packages (.deb for Ubuntu and Debian, .rpm for Fedora) are linked, from the Apps tab
  and the downloads page, to that site's download page (`/download/#linux`), which Summit's
  Linux CI keeps current.
- Apps: eight categories as tabs (Office Suite, Media Tools, Developer, Summit Browser,
  Proton, Everyday, Emulation and System), each tab and app row showing the apps' own icons.
  Emulation holds airDroid (Android apps in their own windows), with a "How it works" strip
  (`how` in its tab in `content/apps.json`) drawn from airDroid's `docs/ARCHITECTURE.md`; its
  limits come from `docs/STATUS.md` there.
  Media Tools holds AirTime, Amp and the five Craft media apps (PhotoCraft, LightCraft,
  VectorCraft, EffectCraft and FilmCraft), with a note on their Vulkan rendering and CPU fallback.
  System gathers the reworked Haiku apps and preferences (Media preferences,
  MediaConverter, Bluetooth, Wi-Fi, Screen, Quick Look and network shares in Tracker,
  Mail, Terminal), so no app appears in two tabs. A panel
  opens when its tab is selected; links to a panel or to an app inside one open it.
  Without JavaScript the tabs are jump links and every panel is shown.
- App pages (`apps/aircal/`, `apps/cloud-storage/`) and the privacy policy (`privacy/`, linked from every
  page's footer; `check.py` enforces that): the home pages and policy that Google's OAuth registrations
  for the two apps name, so their addresses must not move. The policy states what the code does, checked
  on 2 January 2027 against airCal 2aa0d61 (`src/sync/OAuth.cpp`, `src/platform/KeyStoreSecrets.cpp`,
  `src/sync/SettingsSync.h`) and airos-works/haiku ea98cc78b5 (`src/servers/cloud_storage`,
  `docs/airos/CLOUD-STORAGE.md`, `docs/airos/SETTINGS-SYNC.md`). When an app asks for another scope, keeps
  data elsewhere or talks to another service, change the policy and `PRIVACY_DATE` first. When the apps ship
  with a Google client of their own, remove the two "OAuth client" notes in `aircal()` and `cloud_storage()`.
- New hardware: curated capabilities, gaps and links to the lab's test notes.
- Documentation (`docs/`): developer documentation built by `scripts/docs.py`. It does not
  repeat Haiku's API reference; it links to the Haiku Book and the Be Book and documents only
  what air/OS changes. `docs/kits/` lists every public header the fork changes, kit by kit,
  as a diff against the upstream commit air/OS master is based on, plus behaviour changes and
  the private APIs the system's apps use (`content/docs/kits.json`, which records both commits
  and links each change to its airos-works/haiku commits and design notes; design notes link at the
  reviewed commit, or at an entry's own `doc_commit` when it is newer). The Neural Kit is
  covered in full: a guide (`docs/neural/`), a reference of every class, constant and message
  (`docs/neural/reference/`, from `content/docs/neural-api.json`) and examples
  (`docs/neural/examples/`). The examples in `content/docs/examples/` are complete programs. On
  10 November 2026 they were cross-compiled against the air/OS headers and the ROCK 5 ITX's own
  libraries and run on that board (ARM64 release hrev60207+2552, RK3588 NPU); each `.out` file is
  the output they printed. When the kit's API changes, update the JSON and rebuild and re-run
  the examples.
- Virtualization (`docs/virtualization/`): running the x86-64 and ARM64 ISOs in QEMU on Linux,
  in UTM on a Mac and (x86-64) in VMware Workstation and Fusion, and sharing the clipboard and
  files with the host. In the header, Documentation opens a menu on hover or keyboard focus:
  API (`docs/`) and Virtualization (below 1060 pixels the menu is hidden, and the docs overview
  links to the guide). The QEMU command lines were checked on 17 November 2026 with the
  16 November x86-64 and 17 November ARM64 ISOs in QEMU 10.2 on Linux (ARM64 emulated): each
  installed onto the virtual NVMe disk and started from it. air/OS, like Haiku, has no VirtIO
  disk driver on x86-64, so the guide uses NVMe; `bootindex=1` keeps OVMF from trying the
  network before the installed disk. The UTM settings are UTM's own defaults, read from its
  source, with the devices the QEMU runs showed are needed; UTM itself was not run.
  The VMware section (Workstation and Fusion) follows from the devices VMware emulates and
  the drivers in the x86-64 image; VMware was not run, and the page says so. "Clipboard and
  files" covers airos-works/haiku's vm_agent (haiku#241, `docs/airos/VM-AGENT.md` there): its
  QEMU lines were run on 29 November 2026 with QEMU 10.2, spice-gtk 0.42 and phodav 3.0 and
  QEMU's own qemu-vdagent; UTM's channels are its defaults, read from its source.
- Installation (`docs/install/`, under Documentation in the header menu): a platform selector
  (the apps page's tabs) with a guide for each: x86-64 PC, ARM64 with UEFI (ROCK 5 ITX,
  Dragon Q8B), Raspberry Pi 4 and 5, Cubie A7S, Intel Mac and Apple Silicon Mac. Each covers the download (direct
  links from the image snapshot), writing the USB stick or SD card, starting from it and
  installing: the Installer's whole-disk UEFI install, a partition install beside another
  system (DriveSetup, then Tools → Install EFI loader), or First-Boot Setup on the SD images.
  The facts come from airos-works/haiku: `docs/airos/INSTALLER.md` and `src/apps/installer`,
  `docs/rpi4/INSTALLER.md`, the Pi, ROCK 5 ITX and Dragon Q8B notes, and the Cubie's
  `tools/cubie-a7s/build-sd-image.sh`. The Intel Mac guide was tried on the lab's 2017 iMac
  (iMac18,1, Iris Plus 640) with the 21 November 2026 release: its table of what works there
  comes from that machine (airos-works/haiku d8118d62ea, eadea8ae2e, 4be9e78620, 6a10a3b24b,
  d7eefef711, e7d4fcf6c0, b9c5be6d8e; linux-drm's i915_drm). Its table of what to expect on
  other Intel Macs from 2011 on is inferred from the drivers' coverage (broadcomfmac's PCI IDs,
  nvme_disk's class probe, i915_drm from Gen 9, amdgpu_drm from Tonga, nouveau_drm before
  Maxwell, bge, ixgbe) and says so; correct a row when another Mac is tried.
  The Apple Silicon guide (`apple_silicon()` in `scripts/docs.py`, 4-5 December 2026)
  follows airos-works/haiku's `docs/apple-silicon/INSTALL.md` and `MACHINES.md` (which Macs,
  what works on each), with what works on the lab's M1 iMac (iMac21,2) from `STATUS.md`. It
  has two routes: from macOS (the Asahi installer's "UEFI environment only", `diskutil
  addPartition`, `dd`, the loader as `EFI/BOOT/BOOTAA64.EFI`), not yet done on a Mac, and from
  Fedora Asahi Remix (partition, `dd`, a GRUB entry), how the lab iMac was installed. Every
  step carries a "Tested on the M1 iMac" or "Untested" label; keep them in step with
  INSTALL.md's [tested]/[untested] marks. The page says plainly that air/OS is not affiliated
  with Asahi Linux and that questions about air/OS come to us. An Apple Silicon release has
  `airos-apple.img.xz` and `airos-apple-loader.efi` (tags `image-apple-*`, no System Updater
  feed). Until `'apple'` is in the target list in `scripts/sync.py`, the guide says a download
  is coming and no Apple download is shown anywhere. Adding it there is the only change needed
  once a release exists: `build.py` has the downloads card's title (with links to the loader
  and its checksum) and the hardware button's label, the hardware page's M1 entries name
  `"download": "apple"` (no button while the snapshot lacks the target), `site.js` takes
  `airos-<target>.img.xz` or `.iso.xz` and the loader, and the guide's "Get the files" step
  shows both downloads by itself.
- Downloads: actual public `.hpkg` release assets, plus immutable OS images.
- Package repositories (`repo/<arch>/`): HaikuPorts has no arm64 repository, so the site
  serves one at `repo/arm64/` (`repo`, `repo.info`, `repo.sha256`, `packages/*.hpkg`): the
  arm64 images' HaikuPorts entry points there, and HaikuDepot and pkgman install gcc, binutils,
  make and the rest of HaikuPorts' arm64 build packages from it. `scripts/repo.py` (run in the
  Pages workflow after the build) copies it out of the `repo-arm64` release of
  airos-works/haiku, which airos-ci `images/package-repo.py` keeps; it checks every file
  against the release's `index.json` and keeps the last complete set in `.cache/repo` when the
  release is being changed.
- Writing an image (`downloads/write/`): `dd` on Linux and macOS, Rufus in DD mode on
  Windows, checking the download and the written copy. It warns against balenaEtcher:
  2.1.4 silently dropped 2 MB from the x86-64 ISO while writing a USB stick (the same
  file via `dd` booted).
- Report an issue (`report/`): asks where the problem was seen, the general system or one
  of the apps (grouped as on the apps page, with their icons), and links straight to that
  repository's new-issue form, `.github/ISSUE_TEMPLATE/airos-issue.yml`. Every listed
  repository has the form: a description of the problem, the hardware platform and
  details (with the airOS release from `/boot/system/data/airos/release`), and crash
  reports, logs and screenshots. The system's apps open the airos-works/haiku form with
  their name as the start of the title. (`report_repo` in `content/apps.json` can send an app
  whose fork has no issue tracker to another repository's form; none needs it now.) The footer,
  apps page and downloads page link to it.
- Source: the operating system, apps and every branch in the CI fork manifest. Its intro is only the
  small `■ SOURCE CODE` label (the page's one `h1`), with no headline or lead.
- Changelog: the owner's own commits to the forks and apps, monthly archives and global search.

The established air/OS artwork supplies the identity. The home page opens on the
airOS desktop's hills (`data/artwork/airos/airos-desktop.tga` in airos-works/haiku,
cropped above its wordmark, with its own top row of sky extended upward as
`static/assets/hero-hills.jpg`). The layout takes cues from Duna's and T1 Energy's
sites: large light headlines over open sky, a stats row, hairline-divided feature
columns, small monospaced `■ LABEL` markers, two-column statements, pill-shaped
navigation and buttons, soft warm-grey rounded panels for captures and a dark
closing band. Warm white, deep teal, sky blue and amber echo the logo. Fonts are
the visitor's own system fonts (Inter where installed); nothing is loaded from a
font service. Real screenshots appear alongside the features they show, each
linking to its full-size image. Navigation and content work without JavaScript.
With JavaScript, the apps page opens one category at a time and the changelog
searches its full local archive.

App icons in `static/assets/icons/` are each app's own HVIF icon (the `BEOS:ICON`
attribute of the installed app on the X399, or the `.hvif` resource in the app's
source for the Craft apps, Code - OSS, GitHub Desktop and Clipper), rendered to
PNG by Haiku's `BIconUtils` on the X399. The six Craft icons were redesigned on
26 October 2026 as original Haiku-style vector artwork: WordCraft's writing page
and pen, GridCraft's spreadsheet ledger, PDFCraft's pages and annotation pencil,
DeckCraft's presentation screen, PhotoCraft's print and brush, and LightCraft's
photo collection and exposure dial. Their 96-pixel transparent PNGs were rendered
from the exact `BEOS:ICON` bytes recovered after compiling each fork's `.rdef`
resource with Haiku's `rc` and applying it with `resattr`. This checks the same
resource path the packages use. Native renders at 16, 32, 64 and 128 pixels were
also reviewed on light and dark backgrounds. Each fork retains its generator,
HVIF, editable SVG export and MIT OR Apache-2.0 attribution. Immutable source links
and hashes are recorded in [`content/craft-icons.json`](content/craft-icons.json).
VectorCraft (an artboard with a Bézier curve, its handles and a pen nib), EffectCraft (a
composition frame with a light streak and a sparkle) and FilmCraft (a clapperboard with a play
mark) joined them on 7 November 2026, with original vector artwork under the same licence.
Their 96-pixel PNGs were rendered the same way on the X399; the recovered `BEOS:ICON` bytes
match both the source `.hvif` and the icon attribute of the packaged executables.

Clipper, airShot, airTime and Amp received the same native-icon treatment on
26 October 2026: a thin, rounded clipboard with stacked paper, a snapshot camera and pencil,
a closed clapperboard with a play symbol, and a rounded speaker with a flowing blue
music note. These designs were refined after visual review to soften the clipboard,
restore the camera allegory and make the music/movie silhouettes more cohesive. Their original vector
artwork is MIT-licensed. The 96-pixel transparent PNGs were rendered from recovered
`BEOS:ICON` resources on the X399 and reviewed at 16–128 pixels on light and dark
backgrounds. [`content/native-icons.json`](content/native-icons.json) pins their
fork source commits and records the HVIF and PNG hashes.

airCal's and Cloud Storage's 96-pixel icons were rendered from the `BEOS:ICON` attribute of the
installed apps with the airos-icons skill's renderer, compared with Haiku's HVIFTranslator at 64 pixels.
Their captures (2 January 2027) come from the release image in a QEMU VM with made-up accounts: airCal's
`tools/fake-cloud.py` and a local `rclone serve webdav`.

Curated content lives in `content/`. `static/assets/` holds the logo, original
captures, CSS and JavaScript. The build produces `dist/`. Screenshots are real captures, with capture dates, dimensions and provenance in
`content/screenshots.json`. Fresh native window captures were taken on the Framework
13 on 18 October 2026; DeckCraft and PDFCraft use their same-day native validation
captures. The Cubie and Raspberry Pi entries are dated hardware-test
captures. Earlier app images are explicitly labelled as development captures.
No UI is reconstructed or generated. Summit is represented by captures of the
new airOS website (a local preview of this site) in a normal window, in reader
mode and in the Network inspector with a request's headers selected, taken on the
X399 on 24 October 2026; by its install card on a Firefox Add-ons page (X399,
23 October 2026); and by its Extensions window, a bare private window and the
WebGL Aquarium, also from the X399 on 24 October 2026. Those three and Amp's
Albums view were planned for the Framework 13, which was offline. AirTime (Big Buck Bunny, run with
`AIRTIME_NO_DIRECT=1` so the frame is visible to a screen capture) and AirShot
(marking up a capture of a Tracker window) were captured on the X399 on
24 October 2026. The Proton VPN and Proton Mail
Bridge captures are the CI-built packages on the X399 the same day; Proton VPN is
signed in to the repository's stand-in test API (`tools/fake-proton`) and no
connection was made. Clipper, PhotoCraft, LightCraft, Code - OSS, pgAdmin 4 and GitHub Desktop were captured in a QEMU
VM running the 23 October x86-64 image live, with the separate developer packages
installed and sample files written for the captures. Mail was captured on the X399
on 24 October 2026 with a separate `--database` holding sample messages written
for the capture, never the machine's own mailbox. Docker Desktop and AirImager were
captured on the X399 on 30 October 2026. Docker Desktop shows the Engine running a
Compose project and a container from `hello-airos:1.0`, an image imported for the
capture from Haiku's `node` and a small web server script. AirImager shows the
29 October Cubie A7S image from the Downloads folder ready to write to the Verbatim
USB stick; nothing was written. Their icons are each installed app's `BEOS:ICON`,
rendered by `BIconUtils` on the X399 the same day. The airDroid captures (25 November
2026) are QMP screendumps of a QEMU/KVM VM with nested virtualization running the
24 November x86-64 image (hrev60207-2957) live, with the airdroid 0.1.0-199 it includes:
Reddit 2026.46.0 and Duolingo 6.106.7, installed from APKMirror's universal `.apkm`
bundles, each in its own window, and the Deskbar's Applications › Android apps menu.
No account was signed in; Reddit and Twitch show only their sign-in screens without
one, so Duolingo's first lesson (which needs none) carries the in-app content.
airDroid's icon is the installed app's `BEOS:ICON` (byte for byte the repository's
`apps/airdroid-haiku/resources/airDroid.hvif`), rendered at 96 pixels by `BIconUtils`
in the same VM. Third-party content in a capture is credited in its caption. The System tab's Wi-Fi, Quick Look, network shares and
Terminal captures are from the X399 on 24 October 2026. The Bluetooth panel was
captured on the Framework 13 (Ryzen AI 5 340) on 2 November 2026, with its adapter on.
Screen was captured on the Framework 13 on 3 November 2026, running the 2 November
image with two Dell U2723QE monitors beside its panel; its Dark mode check box
reached `master` later that day, so the capture predates it. The only edits to any
capture are pixelation for privacy: the Wi-Fi capture's network names and the Dell
monitor's serial number in the Screen capture.
VectorCraft, EffectCraft and FilmCraft were captured on the X399 (GTX 1070 on NVK) on
7 November 2026, each from its x86-64 package extracted to a test folder and run with its own
settings folder, drawing with Vulkan. VectorCraft and EffectCraft (0.21.0~airos1-2, from that
day's image build) show an SVG drawing of morning hills made for the captures; FilmCraft
(0.17.0~airos1-2) edits three landscape stills and a music bed generated for its capture, and
was captured during playback. The scenes were set up over each app's control channel. The X399's
display ran on the framebuffer driver at 1024 × 768 that day, so these windows fill the screen.
Quick Look previews a 640 × 360 copy of the desktop artwork in a folder made for the
capture. The Wi-Fi, Bluetooth, Screen and Tracker icons are rendered the same way as
the app icons (Screen's on the Framework 13). The favicon uses the
[square airOS mark](https://github.com/airos-works/haiku/blob/master/data/artwork/airos/airos-mark.svg),
with an SVG and 16/32/48-pixel ICO fallbacks rendered from that vector.
The AirTime and MediaConverter captures include Big Buck Bunny, © Blender Foundation,
[CC BY 3.0](https://creativecommons.org/licenses/by/3.0/).

The Cubie graphics and Summit WebGL captures include WebGL Aquarium, © Google Inc. and contributors,
from [WebGL Samples](https://github.com/WebGLSamples/WebGLSamples.github.io/tree/master/aquarium).
Its BSD licence notice is retained in `static/assets/screenshots/webgl-aquarium-LICENSE.txt`.

The Cubie A7S board photo is reproduced unchanged from [Radxa Docs](https://docs.radxa.com/en/cubie/a7s#product-views),
© Radxa Computer (Shenzhen) Co.,Ltd., under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/).
The [source image](https://github.com/radxa-docs/docs/blob/bfb1f40a31d62ee504951a0b93155bb5a481e752/static/img/cubie/a7s/cubie-a7s-view.webp)
is stored locally in `static/assets/hardware/` and credited on the hardware page.

The other hardware photos are stored in the same directory and credited beside
each image. The Wikimedia images use the supplied 1280-pixel thumbnails, with
no cropping or other edits; the ROCK 5 ITX image is reproduced unchanged.

| Photo | Source | Credit and licence |
| --- | --- | --- |
| `rock-5-itx.webp` | [Radxa Docs](https://docs.radxa.com/en/rock5), [source image](https://docs.radxa.com/home/product-pictures/rock5itx.webp) | © Radxa Computer (Shenzhen) Co.,Ltd., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `raspberry-pi-5.jpg` | [Raspberry Pi 5](https://commons.wikimedia.org/wiki/File:Raspberry_Pi_5.jpg) | Simon Waldherr / Wikimedia Commons, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `raspberry-pi-4.jpg` | [Raspberry Pi 4 Model B – Side](https://commons.wikimedia.org/wiki/File:Raspberry_Pi_4_Model_B_-_Side.jpg) | Michael H. (Laserlicht) / Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |
| `dragon-q8b.webp` | [Radxa Docs](https://docs.radxa.com/en/dragon/q8b), [source image](https://github.com/radxa-docs/docs/blob/47c9cf94faa2c221309d24f2eec6c5821475ea06/static/img/dragon/q8b/dragon-q8b-view.webp) | © Radxa Computer (Shenzhen) Co.,Ltd., [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) |
| `framework-13.jpg` | [Framework laptop AMD 13](https://commons.wikimedia.org/wiki/File:Framework_laptop_AMD_13.jpg) | Thcipriani / Wikimedia Commons, [CC BY-SA 4.0](https://creativecommons.org/licenses/by-sa/4.0/) |

The Radxa Dragon Q8B entry describes bring-up on the `dragon-q8b` branch of
airos-works/haiku and links to that branch's history; it is not counted among the
home page's supported ARM64 boards until its status is `Tested on hardware`.

The NVIDIA hardware entry distinguishes the recorded Pascal graphics, 2D engine
(merged 27 October 2026), NVDEC and NVENC H.264 tests (GTX 1070, 10 November 2026). Its sources are the
[workstation test notes](https://github.com/airos-works/haiku/blob/master/docs/x399-workstation/STATUS.md)
and [MediaConverter NVENC notes](https://github.com/airos-works/haiku/blob/master/docs/airos/MEDIACONVERTER.md#nvidia-nvenc).

## Keeping Git history current

The Pages workflow runs on every main-branch push, every six hours, manually,
and on a `source-updated` repository dispatch. It refreshes the site from public
GitHub APIs and deploys only after a complete successful sync and validation.
Failures leave the previous deployment intact.

The sync reads `airos-works/airos-ci` at a fixed commit for each run. Its
`forks/forks.json` and `forks/forks.lock.json` determine dependency branches
and upstream baselines. If a locked branch has been deleted, the sync uses
the lockfile's pinned commit for its history and source links. The refresh
fails if that commit is also unavailable. `content/project.json` records two explicit history
baseline corrections: linux-drm is an imported Linux subset with no upstream
Git ancestor, and libdrm uses the immutable commit behind an upstream tag that
is absent from the public fork. These corrections keep the scheduled refresh
working without silently discarding history on arbitrary API failures. For Haiku the recorded baseline is the common ancestor
of the fork and upstream at initial site creation. The integration branch and
active `rpi4` branch are both tracked (`x399-workstation` was retired into master, and
`airos-release` was retired on 5 November 2026, when every image began building from master). Every API page is fetched; compare counts are checked,
and duplicate commits across branches are displayed once. The changelog then
keeps only the owner's own commits (`changelog_authors` in `content/project.json`,
matched by GitHub login or author email), so upstream history, the history of
imported apps such as the Craft suite, and airOS CI's automated commits are left
out; the cache keeps every commit, so the filter can change without refetching.
The Craft ports have been merged into each fork's `main`, which the source entries
track, so the source links and changelog include the Haiku work.
`hidden_subjects` in `content/project.json` names a retired project that the site
does not mention: commits whose subject matches it are left out of the snapshot, and
`check.py` fails if any built file matches. Nothing else is limited to a recent date window. SHA-keyed cache files accelerate
unchanged histories without hiding force-pushed changes. Private repositories
are never exported. The source page links directly to full upstream history.

The public snapshot in `data/github.json` is a local-development fallback.
Scheduled and manual refreshes save the validated snapshot to main before
deployment. This keeps local builds current and avoids GitHub disabling the
public repository’s schedule after 60 days of inactivity. Snapshot pushes use
the repository’s GITHUB_TOKEN and do not trigger recursive workflow runs.
A concurrent editor push is never overwritten; the next run can save it. Hardware claims and screenshots need human
review when new test evidence arrives; the site does not infer support from
commit messages.

## Downloads

App assets come from each public repository's rolling `latest` prerelease.
Summit lists its browser and required WebKit engine separately. Proton VPN
and Proton Mail Bridge (each x86-64 and ARM64) publish their rolling `latest`
releases from airos-ci's reusable app workflow on every push to their forks. The download
page refreshes rolling app links from the public GitHub API when it opens,
with the dated snapshot and release-page links as fallbacks. It identifies architecture and build date and links to checksums in the
release notes. Any app without a public release is explicitly unavailable and links to its
release index. The live refresh also checks those entries, so their first
rolling `latest` package appears without waiting for the next site deployment.
The nine Craft apps (WordCraft, GridCraft, PDFCraft, DeckCraft, PhotoCraft, LightCraft,
VectorCraft, EffectCraft and FilmCraft) publish x86-64 and ARM64 packages to their rolling
`latest` releases through airos-ci's app workflow; they are also in every system image.
Until an app's first `latest` release is published (VectorCraft, EffectCraft and FilmCraft on
7 November 2026), its card says no public package is published yet and links to its releases. Media preferences and
MediaConverter are included in system builds. Summit also links to its separate
`latest-haiku` browser/engine pair for stock Haiku R1/beta6.

OS images are discovered from public `airos-works/haiku` prereleases named
`image-{x86_64,arm64,rpi4,cubie}-...`. The newest published release for each target
wins. The downloads page also refreshes these image links when opened, so a
build published between scheduled site updates appears immediately. If the
public API is unavailable, the complete static download links remain. `airos-ci/images/publish-github.py` verifies smoke results and compressed
and uncompressed hashes, uploads to a draft, verifies the server's digests,
then publishes. The site includes the image, SHA-256 file and package manifest.
The repository and Pages deployment contain no OS images or application binaries.

GitHub's [Pages limits](https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits)
allow a 1 GB published site. [Release assets](https://docs.github.com/en/repositories/releasing-projects-on-github/about-releases)
are under 2 GiB per file, with no total release storage or bandwidth limit
specified. The current compressed images fit this model.

## Domain

GitHub Pages publishes the site from the Actions workflow, with `airos.works` set
as the custom domain in the repository's Pages settings (no `CNAME` file). DNS at
Namecheap must hold only GitHub's records:

| Host | Type | Value |
|---|---|---|
| `@` | A | `185.199.108.153`, `185.199.109.153`, `185.199.110.153`, `185.199.111.153` |
| `www` | CNAME | `airos-works.github.io.` |
| `_github-pages-challenge-airos-works` | TXT | the value shown in the airos-works organization's Pages settings (verified domains) |

Any other `@` record, such as Namecheap's URL-redirect address `192.64.119.125`,
sends some visitors to Namecheap and stops GitHub from issuing the HTTPS
certificate. Once the certificate exists, turn on **Enforce HTTPS** in the
repository's Pages settings.
