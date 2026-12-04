"""Developer documentation: how air/OS's APIs differ from Haiku's, kit by kit,
and the Neural Kit in full (guide, reference, examples).

Content lives in content/docs/: kits.json (the differences), neural-api.json
(the Neural Kit reference) and examples/ (programs and the output they gave
on hardware). build.py calls build() with its page helpers."""
from html import escape as e
import json
import re

# Haiku's own reference; these pages only document what air/OS changes.
HAIKU_BOOK = 'https://www.haiku-os.org/docs/api/'
BE_BOOK = 'https://www.haiku-os.org/legacy-docs/bebook/'
HAIKU_DEV = 'https://www.haiku-os.org/development/'

SECTIONS = [
    ('docs/', 'Overview'),
    ('docs/kits/', 'Kit differences'),
    ('docs/neural/', 'Neural Kit'),
    ('docs/neural/reference/', 'Neural Kit reference'),
    ('docs/neural/examples/', 'Neural Kit examples'),
]


class Site:
    def __init__(self, page, url, link, intro, root, github):
        self.page, self.url, self.link, self.intro = page, url, link, intro
        self.root, self.github = root, github
        self.kits = json.loads((root / 'content/docs/kits.json').read_text())
        self.api = json.loads((root / 'content/docs/neural-api.json').read_text())
        self.commit = self.kits['source']['commit']

    # Links into the airos-works/haiku repository, pinned to the reviewed commit.
    def source(self, path, label=None):
        return self.link(f'{self.github}/haiku/blob/{self.commit}/{path}', label or e(path) + ' ↗')

    def design(self, name, commit=None):
        # an entry newer than the reviewed commit pins its own (doc_commit)
        path = 'docs/airos/' + name
        label = 'Design notes: ' + e(name) + ' ↗'
        if commit:
            return self.link(f'{self.github}/haiku/blob/{commit}/{path}', label)
        return self.source(path, label)

    def commit_link(self, sha):
        return f'<a class="sha" href="{self.github}/haiku/commit/{sha}">{sha[:10]}</a>'

    def inline(self, text):
        """Escapes text, then turns `code`, **bold** and [label](href) into HTML."""
        out = e(text, quote=False)
        out = re.sub(r'`([^`]+)`', r'<code>\1</code>', out)
        out = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', out)
        def repl(m):
            href = m.group(2)
            if href.startswith('docs/'):
                href = self.url(href)
            return f'<a href="{e(href, quote=True)}">{m.group(1)}</a>'
        return re.sub(r'\[([^\]]+)\]\(([^)\s]+)\)', repl, out)


def pre(code, cls=''):
    return f'<pre{" class=" + chr(34) + cls + chr(34) if cls else ""}><code>{e(code.strip(chr(10)))}</code></pre>'


def diff(text):
    lines = []
    for line in text.split('\n'):
        kind = {'+': 'add', '-': 'del'}.get(line[:1])
        # Tab stops as in the headers, counted after the two-column marker.
        body = e(line[:2] + line[2:].expandtabs(4))
        lines.append(f'<span class="{kind}">{body}</span>' if kind else body)
    return '<pre class="diff"><code>' + '\n'.join(lines) + '</code></pre>'


def table(head, rows):
    th = ''.join(f'<th scope="col">{h}</th>' for h in head)
    body = ''.join('<tr>' + ''.join(f'<td>{c}</td>' for c in row) + '</tr>' for row in rows)
    return f'<div class="table-wrap"><table class="doc-table"><thead><tr>{th}</tr></thead><tbody>{body}</tbody></table></div>'


def slug(text):
    return re.sub(r'[^a-z0-9]+', '-', text.lower()).strip('-')


def doc_page(s, path, title, description, kicker, heading, lead, toc, body, tabs=True):
    # The API pages share a row of tabs; guides such as Virtualization have none.
    links = ''.join(s.link(s.url(p), label, 'active' if p == path else '') for p, label in SECTIONS)
    nav = f'<nav class="doc-tabs" aria-label="Documentation">{links}</nav>' if tabs else ''
    side = ''
    if toc:
        items = ''.join(f'<li><a href="#{anchor}">{label}</a></li>' for anchor, label in toc)
        side = f'<nav class="doc-toc" aria-label="On this page"><p class="eyebrow">On this page</p><ul>{items}</ul></nav>'
    html = s.intro(kicker, heading, lead, wide=True) + nav
    html += f'<div class="doc-layout{" no-toc" if not toc else ""}">{side}<div class="doc-body">{body}</div></div>'
    s.page(path, title, description, html)


# ---------------------------------------------------------------- overview

def overview(s):
    k = s.kits
    counts = lambda kit, kind: sum(1 for c in kit['changes'] if c['kind'] == kind)
    body = '<section id="start"><h2>Start with Haiku’s reference</h2>'
    body += '<p>air/OS is built on Haiku, and Haiku’s documentation describes almost all of its API. These pages do not repeat it. They cover what the fork adds or changes, kit by kit, and document in full the one kit that is new: the Neural Kit.</p>'
    body += '<div class="doc-cards">'
    body += f'<a class="doc-card" href="{HAIKU_BOOK}"><span class="tag">Haiku</span><strong>The Haiku Book ↗</strong><span>Haiku’s API reference, kit by kit. The reference for everything not listed here.</span></a>'
    body += f'<a class="doc-card" href="{BE_BOOK}"><span class="tag">Haiku</span><strong>The Be Book ↗</strong><span>The original BeOS documentation, still the best introduction to many classes.</span></a>'
    body += f'<a class="doc-card" href="{HAIKU_DEV}"><span class="tag">Haiku</span><strong>Developing for Haiku ↗</strong><span>Tools, tutorials and the developer community.</span></a>'
    body += '</div></section>'

    body += '<section id="new"><h2>What air/OS adds</h2><div class="doc-cards two">'
    body += f'<a class="doc-card feature" href="{s.url("docs/neural/")}"><span class="tag">New kit</span><strong>Neural Kit</strong><span>Run neural networks on NPUs, graphics processors and the CPU through one API, and turn speech into text on the machine itself.</span><em>Guide, reference and examples →</em></a>'
    total = sum(len(kit['changes']) for kit in k['kits'])
    body += f'<a class="doc-card feature" href="{s.url("docs/kits/")}"><span class="tag">{total} changes</span><strong>Kit differences</strong><span>Every public API the fork adds or changes, shown as a diff against Haiku, plus behaviour changes and the private APIs system apps use.</span><em>Kit by kit →</em></a>'
    body += '</div>'
    body += f'<p>To install air/OS on a PC, an ARM64 board, a Raspberry Pi, a Cubie A7S or an Intel Mac, see the {s.link(s.url("docs/install/"), "installation guides →")} To try your app, or air/OS itself, without a spare computer, run it in a virtual machine: {s.link(s.url("docs/virtualization/"), "QEMU, UTM and VMware set-up →")}</p></section>'

    body += '<section id="kits"><h2>Kit by kit</h2>'
    rows = []
    for kit in k['kits']:
        marks = ' '.join(f'<span class="kind kind-{kind}">{counts(kit, kind)} {label.lower()}</span>'
                         for kind, (label, _) in k['kinds'].items() if counts(kit, kind))
        rows.append([s.link(s.url('docs/kits/#' + kit['id']), e(kit['name'])), e(kit['summary']), marks])
    rows.append([s.link(s.url('docs/neural/'), 'Neural Kit'), 'New in air/OS: inference on NPUs, GPUs and the CPU, and speech recognition.', '<span class="kind kind-new">new kit</span>'])
    body += table(['Kit', 'What changed', 'Changes'], rows)
    unchanged = ', '.join(s.link(href, e(name)) for name, href in k['unchanged'])
    body += f'<p class="meta">No API changes: {unchanged}.</p></section>'

    body += '<section id="compatibility"><h2>Compatibility</h2>'
    body += '<ul class="checks">'
    body += '<li><strong>Apps built for Haiku run on air/OS unchanged.</strong> No class gained a virtual function or changed size; new structure fields use reserved space.</li>'
    body += '<li><strong>Apps that use these additions need air/OS.</strong> air/OS defines no compiler macro of its own. A kit that is new can be detected with <code>__has_include(&lt;NeuralKit.h&gt;)</code>; additions to existing classes cannot, so build such apps for air/OS, as Summit ships separate builds for air/OS and stock Haiku.</li>'
    body += '<li><strong>Private headers may change.</strong> APIs marked Private are what the system’s own apps use. They are listed so you know they exist; there is no promise they stay as they are.</li>'
    body += '<li><strong>Headers and libraries</strong> come with the system’s development package, as on Haiku: the headers in <code>/boot/system/develop/headers</code>, the libraries to link with in <code>/boot/system/develop/lib</code>.</li>'
    body += '</ul></section>'

    b = k['baseline']
    body += f'<p class="meta">Compared with Haiku at {s.commit_link(b["commit"])} ({e(b["hrev"])}, {e(b["date"])}), the upstream commit air/OS master is based on, and air/OS master at {s.commit_link(s.commit)} ({e(k["source"]["date"])}). Reviewed {e(k["reviewed"])}.</p>'
    toc = [('start', 'Haiku’s reference'), ('new', 'What air/OS adds'), ('kits', 'Kit by kit'), ('compatibility', 'Compatibility')]
    doc_page(s, 'docs/', 'Documentation', 'Developer documentation for air/OS: where its APIs differ from Haiku’s, kit by kit, and the new Neural Kit for NPUs.',
             'Documentation', 'Haiku’s API, and what air/OS adds.',
             'Write native apps for air/OS with Haiku’s API. These pages show where the fork differs from Haiku, kit by kit, with links back to Haiku’s own reference. The new Neural Kit is covered in full.', toc, body)


# ---------------------------------------------------------------- kit differences

def kit_differences(s):
    k = s.kits
    legend = ''.join(f'<li><span class="kind kind-{kind}">{label}</span> {e(text)}</li>' for kind, (label, text) in k['kinds'].items())
    b = k['baseline']
    body = f'<aside class="note"><strong>How to read this page.</strong> Each change shows its header and, for declarations, a diff against Haiku: lines marked + are new in air/OS, lines marked − are Haiku’s. Unmarked lines are unchanged context. The base is Haiku {s.commit_link(b["commit"])} ({e(b["hrev"])}). Every entry links to the commits that made it.<ul class="legend">{legend}</ul></aside>'
    for kit in k['kits']:
        refs = ''.join(s.link(href, e(label) + ' ↗', 'text-link') for label, href in kit['haiku'])
        body += f'<section class="kit" id="{kit["id"]}"><div class="kit-head"><h2>{e(kit["name"])}</h2><span>{e(kit["library"])}</span></div>'
        body += f'<p class="section-lead">{e(kit["summary"])}</p><div class="device-links">{refs}</div>'
        for change in kit['changes']:
            label = k['kinds'][change['kind']][0]
            anchor = kit['id'] + '-' + slug(change['title'])
            body += f'<article class="api-change" id="{anchor}"><div class="api-change-head"><span class="kind kind-{change["kind"]}">{label}</span><h3>{s.inline(change["title"])}</h3></div>'
            meta = f'<code>{e(change["header"])}</code>'
            if change.get('ref'):
                meta += s.link(change['ref'], 'Haiku reference ↗')
            body += f'<p class="api-meta">{meta}</p>'
            if change.get('diff'):
                body += diff(change['diff'])
            body += f'<p>{s.inline(change["text"])}</p><p class="api-links">'
            for key in ('doc', 'doc2'):
                if change.get(key):
                    body += s.design(change[key], change.get('doc_commit'))
            body += '<span>' + ' '.join(s.commit_link(c) for c in change['commits']) + '</span></p></article>'
        body += '</section>'
    body += '<section class="kit" id="neural"><div class="kit-head"><h2>Neural Kit</h2><span>libneural.so</span></div>'
    body += f'<p class="section-lead">New in air/OS. See the {s.link(s.url("docs/neural/"), "Neural Kit guide")}, its {s.link(s.url("docs/neural/reference/"), "reference")} and {s.link(s.url("docs/neural/examples/"), "examples")}.</p></section>'
    unchanged = ', '.join(s.link(href, e(name)) for name, href in k['unchanged'])
    body += f'<section class="kit" id="unchanged"><div class="kit-head"><h2>Unchanged</h2></div><p class="section-lead">No API changes in the {unchanged}. Use Haiku’s documentation as it is.</p></section>'
    body += f'<p class="meta">Reviewed {e(k["reviewed"])} against air/OS master {s.commit_link(s.commit)}. Public headers were compared in full; behaviour changes and private APIs were selected for what an app developer can notice. Small internal fixes are left out and are in the {s.link(s.url("changelog/"), "changelog")}.</p>'
    toc = [(kit['id'], e(kit['name'])) for kit in k['kits']] + [('neural', 'Neural Kit'), ('unchanged', 'Unchanged kits')]
    doc_page(s, 'docs/kits/', 'Kit differences', 'How each kit of the air/OS API differs from Haiku’s: new and changed declarations as diffs, behaviour changes, and private APIs.',
             'Documentation · Kit differences', 'What changed, kit by kit.',
             'Every public header air/OS changes, shown as a diff against Haiku, with what it is for and the commits behind it. Behaviour changes in unchanged APIs, and the private APIs the system’s apps use, are listed alongside.', toc, body)


# ---------------------------------------------------------------- Neural Kit guide

def neural_guide(s):
    ref = lambda name, label=None: s.link(s.url('docs/neural/reference/#' + name), label or f'<code>{e(name)}</code>')
    ex = lambda anchor, label: s.link(s.url('docs/neural/examples/#' + anchor), label)
    body = '<section id="overview"><h2>Overview</h2>'
    body += '<p>The Neural Kit runs neural networks on the processors a machine has for them: neural processing units (NPUs), graphics processors and the CPU. A program hands the kit a model file and gets answers. Which processor computed them is the kit’s business, and the answers are the same on all of them: whatever a device cannot do, the CPU does.</p>'
    body += '<p>It is a kit like Haiku’s others: a library, <code>libneural.so</code>; public headers, <code>&lt;NeuralKit.h&gt;</code>; back-end add-ons for each kind of hardware in <code>add-ons/neural</code>; and kernel drivers that publish the processors under <code>/dev/npu</code>.</p>'
    body += pre('''#include <NeuralKit.h>

BNeuralModel model("/boot/home/models/mobilenet_v1_1.0_224_quant.tflite");
BNeuralSession session(model);              // loads it onto the best device
if (session.InitCheck() != B_OK)
	return session.InitCheck();

BNeuralUtils::SetTensorFromBitmap(session.InputAt(0), bitmap);
if (session.Run() == B_OK)
	int64 best = session.OutputAt(0)->IndexOfMaximum();''')
    body += '<p>Link with <code>-lneural -lbe</code>. The kit ships in air/OS releases from 9 November 2026 on (the first was the ARM64 release hrev60207+2552), together with the <code>neural</code> command and the Lookout demo.</p>'
    body += '<div class="doc-cards three">'
    body += f'<a class="doc-card" href="{s.url("docs/neural/examples/")}"><strong>Examples</strong><span>Seven complete programs, run on a ROCK 5 ITX, with their output.</span></a>'
    body += f'<a class="doc-card" href="{s.url("docs/neural/reference/")}"><strong>Reference</strong><span>Every class, function, constant and message of the kit.</span></a>'
    body += f'<a class="doc-card" href="#backends"><strong>Writing a back end</strong><span>Make new hardware available to every program that uses the kit.</span></a>'
    body += '</div></section>'

    body += '<section id="devices"><h2>What runs where</h2>'
    body += table(['Machine', 'Device', 'Back end', 'Runs'], [
        ['Every machine', '<code>cpu</code>', 'built into the kit', 'every operator the kit knows, float and quantized; the reference the others are checked against'],
        ['ROCK 5 ITX and other RK3588 boards', '<code>rk3588_npu/0</code>', '<code>rk3588_npu.neural</code>, driver <code>/dev/npu/rk3588/0</code>', '8-bit quantized convolutions; the rest of the network on the CPU'],
        ['Machines with a Vulkan driver (NVK on NVIDIA, RADV on AMD)', '<code>vulkan/0</code>', '<code>vulkan.neural</code>, the graphics driver', 'float32 networks, in compute shaders'],
        ['Framework 13 with Ryzen AI 300 (AMD XDNA NPUs)', '<code>amdxdna/0</code>', '<code>amdxdna.neural</code>, driver <code>/dev/npu/amdxdna/0</code>', 'compiled NPU designs (“design bundles”) for parts of a network'],
    ])
    body += f'<p>See <a href="#status">Hardware status</a> for what was measured on each.</p></section>'

    body += '<section id="architecture"><h2>How it fits together</h2>'
    body += '''<div class="stack" role="img" aria-label="Layers of the Neural Kit: the application uses models, sessions and tensors in libneural.so, which splits the network between its CPU interpreter and back-end add-ons, which talk to kernel drivers.">
<div class="layer app"><span class="layer-name">Application</span><div class="chips"><span>BNeuralModel</span><span>BNeuralSession</span><span>BTensor</span><span>BSpeechRecognizer</span></div></div>
<div class="layer kit"><span class="layer-name">libneural.so</span><div class="chips"><span>TensorFlow Lite loader</span><span>partitioner</span><span>CPU interpreter (“cpu”)</span><span>BNeuralRoster</span></div></div>
<div class="layer addon"><span class="layer-name">add-ons/neural</span><div class="chips"><span>rk3588_npu.neural</span><span>vulkan.neural</span><span>amdxdna.neural</span><span>your back end</span></div></div>
<div class="layer kernel"><span class="layer-name">Kernel</span><div class="chips"><span>/dev/npu/rk3588/0</span><span>graphics driver</span><span>/dev/npu/amdxdna/0</span></div></div>
</div>'''
    body += '<ul class="checks">'
    body += f'<li><strong>A model</strong> ({ref("BNeuralModel")}) is a network read into the kit’s own form: tensors, operators and weights. The file is mapped, not read, so weights are paged in on demand and shared between teams. Models cannot be changed, and copies share the network.</li>'
    body += f'<li><strong>A session</strong> ({ref("BNeuralSession")}) is a model made ready on one device. The kit asks the device’s back end which operators it can run, cuts the network into stretches of those and stretches of the rest, has the back end make a program for each of its stretches, and prepares the CPU interpreter for everything else. A run the device fails is done by the CPU, and a device that goes away, or fails three runs in a row, loses its stretches to the CPU for good. A session always works and gives the same answers: bit for bit for quantized networks on the CPU, and within measured tolerances on devices.</li>'
    body += f'<li><strong>The roster</strong> ({ref("BNeuralRoster")}) knows the devices. It loads the back ends the first time it is asked something. A back end whose hardware is not there reports no devices and costs nothing more.</li>'
    body += '<li><strong>Back ends</strong> are add-ons, found like translators: in <code>add-ons/neural</code> of the user’s non-packaged directory, the user’s packages, the system’s non-packaged directory and the system package, in that order. The first file of a name wins, so a back end under development shadows the packaged one.</li>'
    body += '<li><strong>Kernel drivers</strong> only give access to a processor: memory it can reach, power, a queue of jobs. They know nothing of networks. Listing <code>/dev/npu</code> loads them, so a machine that never runs a network never loads them.</li>'
    body += '</ul></section>'

    body += '<section id="tensors"><h2>Tensors</h2>'
    body += f'<p>A {ref("BTensorInfo")} describes a tensor: element type (<code>B_NEURAL_FLOAT32</code>, <code>B_NEURAL_UINT8</code>, <code>B_NEURAL_INT8</code> and others), shape (up to eight dimensions; pictures are batch, height, width, channels) and, for quantized tensors, the scale and zero point that map stored integers to real values: <code>real = scale × (stored − zero point)</code>.</p>'
    body += f'<p>A {ref("BTensor")} is a description plus the numbers. It owns its memory or uses the caller’s. <code>Data()</code> is the raw storage; <code>ValueAt()</code>, <code>GetValues()</code>, <code>SetValueAt()</code> and <code>SetValues()</code> read and write real values whatever the storage, so the same code handles a float model and its quantized sibling. A tensor is a <code>BArchivable</code>: archived into a <code>BMessage</code> with its numbers, it can be sent to another team or kept in a file or attribute.</p></section>'

    body += '<section id="models"><h2>Models</h2>'
    body += pre('''BNeuralModel model;
status_t status = model.SetTo(&ref);        // or a path, a BDataIO, a buffer
if (status != B_OK)
	fprintf(stderr, "%s: %s\\n", neural_error_string(status), model.ErrorDetails());

for (int32 i = 0; i < model.CountInputs(); i++) {
	BTensorInfo info;
	model.GetInputInfo(i, &info);
	puts(info.ToString());     // input uint8 [1, 224, 224, 3] scale 0.0078125 zero 128
}''')
    body += '<p>The kit reads TensorFlow Lite files (<code>.tflite</code>, schema version 3) itself, with a reader that checks every offset, since a model file may come from anywhere. <code>BNeuralModel::IsModel()</code> tells whether a file is a model without reading all of it, and <code>GetInfo()</code> returns the name, description, format, kinds of operator and bytes of weights.</p>'
    body += '<p>Shapes are fixed when a model is made: there are no dynamic shapes and no control flow. A model keeps nothing between runs: one that works in steps, like the decoder of a speech model, gets what its earlier steps computed as inputs. A model with an operator the kit does not know fails to load with <code>B_NEURAL_UNSUPPORTED_OPERATOR</code>, and <code>ErrorDetails()</code> names the operator.</p>'
    body += f'<p>{ref("BNeuralModelBuilder")} makes a model in memory, operator by operator, for programs that compute their network and for tests. See {ex("builder", "the builder example")}.</p></section>'

    body += '<section id="choosing"><h2>Devices and choosing one</h2>'
    body += f'<p>A {ref("BNeuralDevice")} names a device. Its <code>ID()</code> (<code>"cpu"</code>, <code>"rk3588_npu/0"</code>, <code>"vulkan/0"</code>) is stable across restarts: keep it in your settings. <code>CountSupportedOperators(model)</code> says how much of a model a device would run without loading anything.</p>'
    body += f'<p>When a program does not choose, <code>BNeuralRoster::GetDefaultDevice()</code> does: an NPU, else a graphics processor, else the CPU, among the devices that run at least part of the model. Flags change the choice:</p>'
    body += table(['Flag', 'Effect'], [
        ['<code>B_NEURAL_PREFER_SPEED</code> (0)', 'the fastest kind of device: NPU, GPU, CPU (the default)'],
        ['<code>B_NEURAL_PREFER_LOW_POWER</code>', 'NPU, else CPU, else GPU'],
        ['<code>B_NEURAL_NO_FALLBACK</code>', 'only devices that run the whole model; a session fails with <code>B_NEURAL_NOT_ACCELERATED</code> rather than use the CPU for part of it'],
        ['<code>B_NEURAL_CPU_ONLY</code>', 'the CPU, whatever else there is'],
        ['<code>B_NEURAL_PROFILE</code>', 'sessions keep per-operator times'],
    ])
    body += '<p>The user’s choice comes first when it can do the job. It is set in <code>~/config/settings/neural</code> (driver settings syntax) or in the environment:</p>'
    body += pre('''preferred_device rk3588_npu/0      # or NEURAL_DEVICE=rk3588_npu/0
disable_backend vulkan             # or NEURAL_DISABLE_BACKENDS="vulkan" ("all": the CPU only)''')
    body += '<p><code>NEURAL_THREADS=n</code> sets how many threads the CPU device uses (default: one per CPU, at most 16).</p>'
    body += f'<p><code>BNeuralRoster::StartWatching()</code> sends <code>B_NEURAL_DEVICE_ADDED</code> and <code>B_NEURAL_DEVICE_REMOVED</code> as devices come and go. A session whose device went away keeps working on the CPU; set it up again to move it back. See {ex("devices", "the devices example")}.</p></section>'

    body += '<section id="sessions"><h2>Sessions and runs</h2>'
    body += pre('''BNeuralSession session;
status_t status = session.SetTo(model);            // the default device
// or: session.SetTo(model, device, B_NEURAL_NO_FALLBACK);

BTensor* input = session.InputAt(0);               // owned by the session
// fill input->Data(), or use BNeuralUtils
status = session.Run();                            // returns when done
const BTensor* output = session.OutputAt(0);''')
    body += '<p>Setting a session up is the slow part; running is fast and can be repeated as often as needed. Inputs and outputs belong to the session and keep their memory between runs. A session runs one thing at a time (<code>B_BUSY</code> otherwise); several sessions, including sessions of the same model, run at once and share a device.</p>'
    body += '<p>A window must not block on a network. <code>RunAsync()</code> returns at once and sends a message when the run is over:</p>'
    body += pre('''session.RunAsync(BMessenger(this));              // B_NEURAL_RUN_COMPLETED when done

void MyWindow::MessageReceived(BMessage* message)
{
	if (message->what == B_NEURAL_RUN_COMPLETED
		&& message->GetInt32("neural:status", B_ERROR) == B_OK) {
		// session.OutputAt() is ready; "neural:duration" says how long it took
	}
}''')
    body += f'<p>A message of your own can replace <code>B_NEURAL_RUN_COMPLETED</code>; the <code>neural:</code> fields are added to it, including a token and a pointer to the session. Leave the inputs alone and do not read the outputs until the message arrives. Deleting a session waits for its run to end: a run cannot be cancelled yet. <code>GetRunInfo()</code> tells how the model was split and how long runs take; <code>GetOperatorInfo()</code> tells where each operator runs and, with <code>B_NEURAL_PROFILE</code>, how long it took. See {ex("async", "the asynchronous example")}.</p></section>'

    body += '<section id="pictures"><h2>Pictures, labels and results</h2>'
    body += f'<p>{ref("BNeuralUtils")} ties tensors to the Interface Kit. <code>SetTensorFromBitmap()</code> scales a bitmap of any size and of the usual colour spaces into an image tensor (uint8, int8 or float; one or three channels), stretched, cropped or letterboxed, and records a {ref("neural_image_mapping")} to map results back. <code>GetLabels()</code> reads the label files models come with, <code>GetTopValues()</code> picks a classifier’s best classes, and <code>IsDetector()</code> and <code>GetDetections()</code> read what a detection model found:</p>'
    body += pre('''neural_image_mapping mapping;
BNeuralUtils::SetTensorFromBitmap(session.InputAt(0), bitmap, NULL, NULL, &mapping);
session.Run();

neural_detection found[32];
int32 count = BNeuralUtils::GetDetections(session, found, 32);
for (int32 i = 0; i < count; i++) {
	BRect box = mapping.ToBitmap(found[i].left, found[i].top,
		found[i].right, found[i].bottom);
	// labels.StringAt(found[i].class_index + 1), found[i].score
}''')
    body += f'<p>See {ex("classify", "classifying")} and {ex("detect", "detecting")} pictures.</p></section>'

    body += '<section id="speech"><h2>Speech recognition</h2>'
    body += f'<p>{ref("BSpeechRecognizer")} turns speech into text on the machine itself, with a Whisper model the kit runs. Nothing leaves the machine. Audio goes in as it is recorded, in any raw format of the Media Kit; text comes out as messages, and nothing the caller does waits for the model.</p>'
    body += pre('''BSpeechRecognizer recognizer;
status_t status = recognizer.SetTo();           // the first model installed
recognizer.SetTarget(BMessenger(this));
recognizer.SetInterimInterval(2000000);         // also read unfinished audio

recognizer.Start(&format);                      // a media_raw_audio_format
// for every buffer the recording gives, from whatever thread has it:
recognizer.Feed(buffer, size);
// when the recording is over:
recognizer.Finish();

void MyWindow::MessageReceived(BMessage* message)
{
	switch (message->what) {
		case B_SPEECH_RESULT:
		{
			const char* text = message->GetString("speech:text", "");
			if (message->GetBool("speech:final", false))
				fTranscript << text << " ";     // a phrase that stands
			else
				fPending = text;                // replaces the one before
			break;
		}
		case B_SPEECH_FINISHED:
			// "speech:status": the recording is done with
			break;
	}
}''')
    body += '<p>For a complete recording, <code>Transcribe()</code> returns the text directly, and <code>CountSegments()</code> and <code>GetSegment()</code> give each phrase with its start and end time.</p>'
    body += '<p><strong>How it works.</strong> Whisper takes 30 seconds of audio at a time. The recognizer’s thread makes a log-mel spectrogram of each window, runs the encoder once, and runs the decoder once per token, choosing the likeliest token each time. The model writes timestamps between phrases: a phrase is <em>final</em> once the model has seen its end, and the next window starts where the last whole phrase ended. A recording shorter than a window therefore gives its final phrases only at <code>Finish()</code>; with <code>SetInterimInterval()</code> you also get non-final readings while it is spoken. Audio of any rate, sample format and up to eight channels is brought to 16 kHz mono as it is fed.</p>'
    body += '<p><strong>Models.</strong> A speech model is a directory with a <code>speech.conf</code>, the encoder and decoder networks, the vocabulary and the mel filters, under <code>neural/models</code> of a data directory (for example <code>~/config/non-packaged/data/neural/models/whisper-tiny.en</code>). No model ships in the images yet. <code>tools/airos/neural/fetch-models.sh &lt;directory&gt; speech</code> in the haiku repository downloads OpenAI’s Whisper tiny.en checkpoint by checksum and converts it on a Linux host (Python with numpy, flatbuffers and ai-edge-litert); <code>speech-multilingual</code> fetches Whisper tiny, which knows 99 languages.</p>'
    body += '<p><strong>Limits.</strong> Decoding is greedy, with no beam search and no second tries, so a hard stretch of audio can give repeated or wrong text. Nothing detects the end of speech: the caller says when a recording is over. All of the work runs on the CPU. Each recording costs about 425 MB of memory while it is recognized, the 150 MB of mapped model files included. On a ROCK 5 ITX a 30-second window full of speech takes 2.2 to 2.3 s, and 11 seconds of speech take 1.5 to 1.6 s.</p>'
    body += f'<p>Summit’s <code>webkitSpeechRecognition</code> is built on this class. See {ex("transcribe", "the transcription example")} and {ex("summit", "Summit’s speech recognition")}.</p></section>'

    body += '<section id="operators"><h2>Operators</h2>'
    body += '<p>The kit’s operators follow TensorFlow Lite’s, whose quantized arithmetic is specified to the bit. The CPU kernels reproduce it, which makes the CPU device the reference every back end is checked against.</p>'
    body += table(['Group', 'Operators'], [
        ['Convolution', '<code>CONV_2D</code>, <code>DEPTHWISE_CONV_2D</code>, <code>TRANSPOSE_CONV</code>, <code>FULLY_CONNECTED</code>'],
        ['Pooling', '<code>AVERAGE_POOL_2D</code>, <code>MAX_POOL_2D</code>, <code>MEAN</code>'],
        ['Arithmetic', '<code>ADD</code>, <code>SUB</code>, <code>MUL</code>, <code>DIV</code>, <code>MAXIMUM</code>, <code>MINIMUM</code> (broadcasting)'],
        ['Activation', '<code>RELU</code>, <code>RELU6</code>, <code>LEAKY_RELU</code>, <code>PRELU</code>, <code>LOGISTIC</code>, <code>TANH</code>, <code>HARD_SWISH</code>, <code>SOFTMAX</code>'],
        ['Shape', '<code>RESHAPE</code>, <code>SQUEEZE</code>, <code>CONCATENATION</code>, <code>PAD</code>, <code>TRANSPOSE</code>, <code>STRIDED_SLICE</code>, <code>RESIZE_BILINEAR</code>, <code>RESIZE_NEAREST</code>'],
        ['Types', '<code>QUANTIZE</code>, <code>DEQUANTIZE</code>'],
        ['Transformers', '<code>BATCH_MATMUL</code>, <code>GELU</code>, <code>GATHER</code>, <code>SQUARED_DIFFERENCE</code>, <code>RSQRT</code> (float32)'],
        ['Detection', '<code>DETECTION_POSTPROCESS</code> (boxes, classes, scores and count from a single-shot detector)'],
    ])
    body += f'<p>That covers the MobileNet family (V1 and V2, classification and SSD detection), EfficientNet-Lite, DeepLab V3, BlazeFace and the encoder and decoder of Whisper. Weights stored as 8-bit integers with floating-point activations (“dynamic range” quantization) are not supported yet. Parameters are in the {s.link(s.url("docs/neural/reference/#operators"), "reference")}.</p></section>'

    body += '<section id="errors"><h2>Errors</h2>'
    body += '<p>Besides the usual ones (<code>B_NO_INIT</code>, <code>B_BAD_VALUE</code>, <code>B_NO_MEMORY</code>, <code>B_BUSY</code>, file errors), the kit has its own. <code>neural_error_string()</code> describes any of them.</p>'
    body += table(['Error', 'When'], [
        ['<code>B_NEURAL_BAD_MODEL</code>', 'the file is not a model, or is damaged'],
        ['<code>B_NEURAL_UNKNOWN_FORMAT</code>', 'no loader knows the format or version'],
        ['<code>B_NEURAL_UNSUPPORTED_OPERATOR</code>', 'the model has an operator the kit has no kernel for'],
        ['<code>B_NEURAL_TYPE_MISMATCH</code>, <code>B_NEURAL_SHAPE_MISMATCH</code>', 'a tensor does not fit'],
        ['<code>B_NEURAL_NO_DEVICE</code>', 'no such device'],
        ['<code>B_NEURAL_DEVICE_LOST</code>', 'the device went away and the CPU could not take over (<code>B_NEURAL_NO_FALLBACK</code>)'],
        ['<code>B_NEURAL_NOT_ACCELERATED</code>', '<code>B_NEURAL_NO_FALLBACK</code> was given and the device cannot run the whole model'],
    ])
    body += '</section>'

    body += '<section id="command"><h2>The neural command</h2>'
    body += pre('''neural devices                        the devices, and what their back ends say about them
neural info model.tflite              inputs, outputs, operators, and what each device runs of it
neural run model.tflite -i cat.png -l labels.txt
                                      the best classes or the detections for a picture;
                                      -d <device>, --cpu, --no-fallback, -n <runs>,
                                      -p (where each operator ran and how long), -o <file>
neural compare model.tflite -d rk3588_npu/0
                                      a device against the CPU on the same input;
                                      --tolerance <steps>, --float-tolerance <fraction>
neural bench model.tflite             times the model on every device
neural transcribe speech.wav          what is said in a recording, phrase by phrase;
                                      --model <name or directory>, -d <device>, --cpu,
                                      --language <code>, --no-timestamps, --interim <seconds>''')
    body += '<p>Without <code>-i</code>, the input is noise that is the same on every run.</p></section>'

    body += '<section id="backends"><h2>Writing a back end</h2>'
    body += f'<p>A back end makes a kind of hardware available to every program that uses the kit. It is one class in an add-on named <code>&lt;name&gt;.neural</code>, implementing {ref("BNeuralBackend")}:</p>'
    body += '<ul class="checks">'
    body += '<li><code>CountDevices()</code> looks for hardware, usually by opening the driver’s nodes under <code>/dev/npu</code>; <code>GetDeviceInfo()</code> describes each device.</li>'
    body += f'<li><code>GetSupportedOperators()</code> must be exact and quick: it sees the network as a {ref("BNeuralGraph")} (types, shapes, quantization, parameters) and says yes only to what the device computes correctly. The kit asks it before anything is loaded, and also just to choose a device.</li>'
    body += '<li><code>CreateProgram()</code> gets a partition: operators that follow one another, the tensors they need from outside and the tensors they make that are needed outside. It converts and uploads the weights and returns a <code>BNeuralProgram</code>. An error means “run this stretch on the CPU”.</li>'
    body += '<li><code>BNeuralProgram::Run()</code> gets the memory of the partition’s inputs and outputs in the graph’s types and NHWC layout, computes, and returns when the outputs are written. On an error the kit computes the stretch on the CPU for that run and tries the device again next time; three failures in a row, or <code>B_NEURAL_DEVICE_LOST</code>, hand the stretch to the CPU for good.</li>'
    body += '<li>Programs of different sessions run at the same time, so a back end must be thread safe.</li>'
    body += '</ul>'
    body += f'<p>Check a back end with <code>neural compare &lt;model&gt; -d &lt;device&gt;</code>, which runs the device and the CPU on the same input and shows the differences, and with single-operator models made by <code>BNeuralModelBuilder</code>. {ex("backend", "The example back end")} is a complete add-on to start from.</p>'
    body += '<p>Kernel drivers live in <code>add-ons/kernel/drivers/npu</code> and publish <code>/dev/npu/&lt;driver&gt;/&lt;n&gt;</code>. They give access to memory the processor can reach, power and a job queue, and should touch no hardware until the device is opened. The RK3588 driver also isolates clients: each open has its own IOMMU address space, and a job that reaches outside its buffers fails with <code>B_BAD_ADDRESS</code>.</p></section>'

    body += '<section id="status"><h2>Hardware status</h2>'
    body += '<p>Measured on 9 and 10 November 2026. “Agrees” means <code>neural compare</code> against the CPU device on the same input.</p>'
    body += table(['Device', 'Model', 'On the device', 'Against the CPU', 'CPU', 'Device'], [
        ['RK3588 NPU (ROCK 5 ITX)', 'MobileNet V1 quantized', '28 of 31 operators', 'equal', '21.8 ms', '8.5 ms'],
        ['', 'MobileNet V2 quantized', '63 of 65', 'within 3 quantized steps; same top five', '19.0 ms', '10.0 ms'],
        ['', 'SSD MobileNet V1 quantized', '47 of 64', 'same detections; scores within 0.008', '34.3 ms', '14.7 ms'],
        ['Vulkan, GTX 1070 (NVK)', 'MobileNet V2 float', '66 of 66', 'relative difference 2e-6', '29.5 ms', '3.9 ms'],
        ['Vulkan, Radeon 840M (RADV)', 'MobileNet V2 float', '66 of 66', 'relative difference 2e-6', '15.1 ms', '8.9 ms'],
        ['AMD XDNA NPU (Ryzen AI 5 340)', '1×1 int8 convolution (one design bundle)', 'all', 'equal in all 65536 outputs', '0.35 ms', '0.11 ms'],
    ])
    body += '<ul class="checks">'
    body += '<li><strong>CPU.</strong> 726 generated single-operator models and 9 real models agree with TensorFlow Lite’s reference kernels on every tensor (integers equal, floats within 1e-4). 3737 deliberately damaged model files are refused or run without a crash, also under the address and undefined-behaviour sanitizers. x86-64 uses SSE2 only so far.</li>'
    body += '<li><strong>RK3588 NPU.</strong> Quantized <code>CONV_2D</code> and <code>DEPTHWISE_CONV_2D</code> (uint8 or int8, kernels up to 7, strides 1 and 2), with a fused <code>ADD</code>; one of the three cores, at 198 MHz.</li>'
    body += '<li><strong>Vulkan.</strong> float32 only: convolutions, fully connected, pooling, arithmetic, activations, softmax, reshapes, concatenation, <code>MEAN</code>, <code>PAD</code>, <code>RESIZE_BILINEAR</code>. Not yet tried on Turnip, V3DV or PowerVR.</li>'
    body += '<li><strong>AMD XDNA.</strong> The NPU runs designs compiled on a Linux host with mlir-aie and Peano, found as design bundles by a key computed from a stretch of a network. Only one bundle exists. There is no AMD IOMMU driver, so the device can only be opened by root; for everyone else the CPU runs the model.</li>'
    body += '<li><strong>Speech.</strong> CPU only; the same text and times as Whisper’s reference on three test recordings, on ARM64 and x86-64.</li>'
    body += '</ul>'
    body += f'<p>The full measurements, test methods and open points are in {s.source("docs/airos/NEURAL-KIT.md", "the Neural Kit design notes ↗")}.</p></section>'

    body += '<section id="limits"><h2>Not yet</h2><ul class="checks">'
    body += '<li>Model formats other than TensorFlow Lite (ONNX would be a second loader).</li>'
    body += '<li>Cancelling a run, and sharing device memory between sessions and the program’s tensors (tensors are copied across).</li>'
    body += '<li>Speech on a GPU or NPU, voice activity detection, quantized speech models, and recognition as a media node.</li>'
    body += '<li>The RK3588’s other two NPU cores; designs for real networks on AMD XDNA.</li>'
    body += '<li>The Dragon Q8B’s Hexagon NPU, which has no open compiler or runtime (its Adreno GPU would work through the Vulkan back end, untried).</li>'
    body += '<li>Models in the system images: fetch them with <code>fetch-models.sh</code> for now.</li>'
    body += '</ul></section>'

    toc = [('overview', 'Overview'), ('devices', 'What runs where'), ('architecture', 'How it fits together'), ('tensors', 'Tensors'),
           ('models', 'Models'), ('choosing', 'Devices'), ('sessions', 'Sessions and runs'), ('pictures', 'Pictures and results'),
           ('speech', 'Speech recognition'), ('operators', 'Operators'), ('errors', 'Errors'), ('command', 'The neural command'),
           ('backends', 'Writing a back end'), ('status', 'Hardware status'), ('limits', 'Not yet')]
    doc_page(s, 'docs/neural/', 'Neural Kit', 'The air/OS Neural Kit: neural-network inference on NPUs, graphics processors and the CPU through one API, and on-device speech recognition.',
             'Documentation · Neural Kit', 'Neural networks, on every processor.',
             'The Neural Kit runs models on NPUs, graphics processors and the CPU through one API, splitting each network between the device and the CPU so it always gives the same answers. It also turns speech into text on the machine itself.', toc, body)


# ---------------------------------------------------------------- Neural Kit reference

def neural_reference(s):
    body = f'<aside class="note">The kit’s headers are in <code>/boot/system/develop/headers/os/neural/</code>; <code>#include &lt;NeuralKit.h&gt;</code> includes them all. Link with <code>-lneural</code>. For concepts and a tour, read the {s.link(s.url("docs/neural/"), "Neural Kit guide")}.</aside>'
    toc = []
    seen = set()
    for header in s.api['headers']:
        toc.append((header['id'], e(header['title'])))
        body += f'<section class="api-header" id="{header["id"]}"><div class="kit-head"><h2>{e(header["title"])}</h2><span>{e(header["header"])}</span></div>'
        body += f'<p class="section-lead">{s.inline(header["text"])}</p>'
        body += s.source('headers/os/' + header['header'], 'Header source ↗')
        for item in header['items']:
            anchor = item['name'] if re.fullmatch(r'[A-Za-z_]\w*', item['name']) else header['id'] + '-' + slug(item['name'])
            assert anchor not in seen, anchor
            seen.add(anchor)
            title = f'<code>{e(item["name"])}</code>' if anchor == item['name'] else e(item['name'])
            base = f' <span class="api-base">: public {e(item["base"])}</span>' if item.get('base') else ''
            body += f'<article class="api-item" id="{anchor}"><div class="api-change-head"><span class="kind kind-ref">{e(item["kind"])}</span><h3>{title}{base}</h3></div>'
            if item.get('text'):
                body += f'<p>{s.inline(item["text"])}</p>'
            if item.get('sig'):
                body += pre(item['sig'], 'sig')
            if item.get('members'):
                body += '<dl class="api-members">' + ''.join(f'<dt>{pre(m["sig"], "sig")}</dt><dd>{s.inline(m["text"])}</dd>' for m in item['members']) + '</dl>'
            if item.get('values'):
                body += table(['Name', 'Meaning'], [[f'<code>{e(n)}</code>', s.inline(t)] for n, t in item['values']])
            body += '</article>'
        body += '</section>'
    doc_page(s, 'docs/neural/reference/', 'Neural Kit reference', 'Reference for the air/OS Neural Kit: BNeuralModel, BNeuralSession, BNeuralRoster, BTensor, BNeuralUtils, BSpeechRecognizer, operators and the back-end API.',
             'Documentation · Neural Kit reference', 'Neural Kit reference.',
             'Every class, function, constant and message of the kit, header by header, from <code>NeuralDefs.h</code> to the back-end API.', toc, body)


# ---------------------------------------------------------------- Neural Kit examples

EXAMPLES = [
    ('classify', 'Classify a picture', 'classify.cpp', 'The smallest useful program: load a model, set up a session on the best device, put a picture into the input tensor, run it, and print the five best classes with their labels. On the ROCK 5 the kit puts 28 of the 31 operators on the NPU by itself.'),
    ('detect', 'Find objects in a picture', 'detect.cpp', 'A detection model returns boxes as fractions of its input. The <code>neural_image_mapping</code> filled in by <code>SetTensorFromBitmap()</code> takes them back to the picture’s pixels. Detection label files begin with a line for “nothing”, so the label of class <i>n</i> is at <i>n</i> + 1.'),
    ('devices', 'List devices and choose one', 'devices.cpp', 'What the roster knows: each device, how much of a model it would run (asked without loading anything), what its back end reports, and which device the kit would choose under each preference. A float model would show the NPU running none of it, and the kit choosing the CPU.'),
    ('async', 'Run without blocking', 'async.cpp', 'The pattern Lookout uses to keep up with a camera. A looper owns the session and starts runs with <code>RunAsync()</code>; frames that arrive during a run replace each other, and the newest is taken when the run is over. Three frames went in while the first was being processed, so the second was dropped: two results.'),
    ('builder', 'Build a network in code', 'builder.cpp', 'A network made with <code>BNeuralModelBuilder</code>, run on the CPU as the reference and on the device the kit chooses, then compared. This is also how a back end is tested, one operator at a time. Binary operators take <code>neural_binary_params</code>, and an activation can be fused into them. On the ROCK 5 the kit chose the CPU, because the NPU runs only quantized networks.'),
    ('transcribe', 'Transcribe a recording', 'transcribe.cpp', 'Speech to text, fed as a live recording would be: a file decoded by the Media Kit, handed to <code>BSpeechRecognizer</code> buffer by buffer in whatever format the decoder gives, with the phrases arriving as messages to a looper. Feeding from a microphone works the same way, from the thread that records.'),
    ('backend', 'A back end for new hardware', 'backend.cpp', 'A complete back-end add-on. It claims float32 <code>RELU</code> operators and runs stretches of them in its own program, standing in for a device. Swap the body of <code>Run()</code> for a job submitted to your driver and the rest of the kit (loading, partitioning, CPU fallback, comparison) comes for free. Installed in <code>~/config/non-packaged/add-ons/neural</code>, it appeared in <code>neural devices</code> and ran its two operators of a test network correctly.'),
]


def neural_examples(s):
    folder = s.root / 'content/docs/examples'
    body = '<section id="setup"><h2>Before you start</h2>'
    body += '<p>Each example is a complete program. They were compiled against air/OS’s headers and libraries and run on a ROCK 5 ITX (RK3588, air/OS ARM64 release hrev60207+2552) on 10 November 2026; the output shown is what they printed there. That board’s image has no JPEG translator, so the pictures are PNG.</p>'
    body += '<p>The public test models come from TensorFlow’s model zoo. The script in the haiku repository downloads them by checksum into a data directory, where Lookout also finds them:</p>'
    body += pre('''# in a checkout of airos-works/haiku
# MobileNet V1 and V2, SSD MobileNet V1 and their labels:
tools/airos/neural/fetch-models.sh ~/config/non-packaged/data
# Whisper tiny.en, converted on a Linux host:
tools/airos/neural/fetch-models.sh ~/config/non-packaged/data speech''')
    body += f'<p>{s.source("tools/airos/neural/fetch-models.sh", "fetch-models.sh ↗")} lists the files, their sources and licences.</p></section>'
    toc = [('setup', 'Before you start')]
    for anchor, title, file, text in EXAMPLES:
        toc.append((anchor, e(title)))
        code = (folder / file).read_text()
        out = folder / (file.rsplit('.', 1)[0] + '.out')
        body += f'<section class="example" id="{anchor}"><div class="kit-head"><h2>{e(title)}</h2><span>{e(file)}</span></div><p>{text}</p>'
        body += pre(code, 'example-code')
        if out.exists():
            body += '<p class="output-label">Output on the ROCK 5 ITX</p>' + pre(out.read_text(), 'output')
        body += '</section>'

    toc.append(('summit', 'Speech in a web page'))
    body += '<section class="example" id="summit"><div class="kit-head"><h2>Speech in a web page</h2><span>Summit</span></div>'
    body += '<p>Summit’s <code>webkitSpeechRecognition</code> is a <code>BSpeechRecognizer</code> fed from the microphone. A page uses the standard Web Speech API; nothing leaves the machine. The interface exists only where the system has the recognizer, so <code>\'webkitSpeechRecognition\' in window</code> is false on stock Haiku.</p>'
    body += pre('''const recognition = new webkitSpeechRecognition();
recognition.lang = 'en-US';
recognition.interimResults = true;      // SetInterimInterval()
recognition.onresult = event => {
	const result = event.results[event.results.length - 1];
	console.log(result[0].transcript, result.isFinal);   // "speech:final"
};
recognition.start();                    // Start(), then Feed() from the microphone''')
    body += f'<p>The first <code>start()</code> asks for the microphone. With a model installed, it was checked on a Framework 13 with a Logitech C920’s microphone. Summit’s {s.link(GITHUB_SUMMIT_DOC, "speech recognition notes ↗")} cover events, errors and what the machine needs.</p></section>'

    toc.append(('lookout', 'Lookout'))
    body += '<section class="example" id="lookout"><div class="kit-head"><h2>Lookout: the kit in an application</h2><span>Demos menu</span></div>'
    body += '<p>Lookout, in the Demos menu, shows what a detection or classification model finds in a picture or in a camera’s video, on the device of your choice. It is the kit used the way an application should use it:</p><ul class="checks">'
    body += '<li>An engine looper owns the model and the session, so setting a session up (seconds on a GPU) never holds up the window.</li>'
    body += '<li>Runs use <code>RunAsync()</code> with the engine as target; camera frames replace each other in a slot while a run is going on.</li>'
    body += '<li>It watches the roster: when a device is added or removed, the session is set up again, and the user’s choice is kept by device ID.</li>'
    body += '<li>After each run, <code>GetRunInfo()</code> shows how many operators ran on the device and on the CPU, and whether the device failed runs.</li>'
    body += '<li>Pictures are fitted with <code>SetTensorFromBitmap()</code>, and detection boxes taken back with the mapping.</li></ul>'
    body += f'<p>On a Framework 13 it ran SSD MobileNet V1 on the CPU at the camera’s 30 frames per second, 13 to 15 ms a run, and MobileNet V2 on the Radeon GPU through Vulkan at 15 to 17 ms. {s.source("src/apps/lookout/Engine.cpp", "Engine.cpp ↗")} is the place to start reading; {s.source("src/apps/lookout", "the whole app ↗")}.</p></section>'

    toc.append(('more', 'More code'))
    body += '<section class="example" id="more"><div class="kit-head"><h2>More code to read</h2></div><ul class="checks">'
    body += f'<li>{s.source("src/bin/neural/neural.cpp", "src/bin/neural/neural.cpp ↗")}: the <code>neural</code> command: info, run, compare, bench and transcribe.</li>'
    body += f'<li>{s.source("src/tests/kits/neural/neural_kit_test.cpp", "neural_kit_test.cpp ↗")}: the kit’s classes, with a back end inside the test; run in every image build’s smoke test.</li>'
    body += f'<li>{s.source("src/tests/kits/neural/speech_test.cpp", "speech_test.cpp ↗")}: the speech front end, model directories, and <code>BSpeechRecognizer</code> messages, interim results, <code>Cancel()</code> and deletion mid-work.</li>'
    body += f'<li>{s.source("src/tests/kits/neural/vulkan_backend_test.cpp", "vulkan_backend_test.cpp ↗")} and {s.source("src/tests/kits/neural/rk3588_npu_backend_test.cpp", "rk3588_npu_backend_test.cpp ↗")}: single operators on a device against the CPU.</li>'
    body += f'<li>{s.source("src/add-ons/neural", "src/add-ons/neural ↗")}: the three real back ends.</li>'
    body += '</ul></section>'

    doc_page(s, 'docs/neural/examples/', 'Neural Kit examples', 'Complete Neural Kit example programs for air/OS: classification, detection, devices, asynchronous runs, building networks, speech transcription and a back end, with output from a ROCK 5 ITX NPU.',
             'Documentation · Neural Kit examples', 'Neural Kit examples.',
             'Complete programs, each compiled against air/OS and run on a ROCK 5 ITX with its NPU, with the output they printed. Copy one and change it.', toc, body)


# ---------------------------------------------------------------- virtualization

def virtualization(s):
    """Running air/OS in a virtual machine: QEMU on Linux, UTM on a Mac.

    Checked on 17 November 2026 with the published 16 November x86-64 and
    17 November ARM64 ISOs in QEMU 10.2 on Linux, using these command lines
    (ARM64 emulated with -cpu cortex-a72, as no ARM64 Linux host was at hand):
    each installed onto the virtual NVMe disk and started from it, and the
    x86-64 system reached the internet. A VirtIO disk is not seen on x86-64;
    without bootindex, OVMF kept the boot order saved while starting the ISO and
    never reached the installed disk. The UTM settings are UTM's own defaults,
    read from its source (Configuration/*.swift, main, 17 November 2026); the
    Intel Mac defaults (q35, virtio-vga, e1000, IDE/SATA) were booted in QEMU and
    the Installer offered the SATA disk. UTM itself was not run.

    Clipboard and files (29 November 2026, airos-works/haiku haiku#241,
    vm_agent and virtio_console, docs/airos/VM-AGENT.md there): the QEMU
    lines below were run with QEMU 10.2 and the x86-64 image with that
    branch: the Python host side, spice-gtk 0.42 with phodav 3.0 (Ubuntu's,
    the client virt-viewer and virt-manager use) and qemu-vdagent through
    QEMU's VNC server; Tracker's Paste of host files on the Desktop. UTM's
    channels are its QEMU defaults for q35 and virt machines, read from its
    source (UTMQemuConfigurationSharing.swift: clipboard sharing and WebDAV
    directory sharing on; UTMQemuConfiguration+Arguments.swift: the
    com.redhat.spice.0 and org.spice-space.webdav.0 ports).

    VMware was not available to run: its settings come from the devices
    VMware documents and the drivers in the x86-64 image (ahci, nvme_disk,
    ipro1000, vmxnet, hda, xhci; no driver for its SCSI controllers, its
    ES1371 sound card or its SVGA adapter, so the EFI loader's frame buffer,
    which takes the largest GOP mode unless one is chosen in the boot menu,
    opened with Space). The clipboard follows open-vm-tools' legacy copy and
    paste (copyPasteCompat.c, pointer.cpp)."""
    dl = s.url('downloads/#system')
    body = '<aside class="note"><strong>What to expect.</strong> A virtual machine is the quickest way to try air/OS, but it isn’t the hardware air/OS is tuned for. The desktop is drawn by the processor, without graphics acceleration, and the GPU, video and NPU features on the ' + s.link(s.url('hardware/'), 'hardware page') + ' don’t apply. The desktop, the apps and the network work as they do on a PC.</aside>'

    body += '<section class="guide" id="image"><h2>Pick the image</h2>'
    body += table(['Your computer', 'Image', 'Runs as'], [
        ['Linux PC with an Intel or AMD processor; Intel Mac', s.link(dl, 'x86-64 ISO'), 'Virtualized: close to native speed'],
        ['Mac with Apple silicon (M1 and later); ARM64 Linux machine', s.link(dl, 'ARM64 ISO'), 'Virtualized: close to native speed'],
        ['Any other combination', 'Either', 'Emulated: works, but several times slower'],
    ])
    body += '<p>Download the image and its SHA-256 file from the ' + s.link(dl, 'downloads page') + ', check it, and unpack it. The Raspberry Pi and Cubie images are for those boards and don’t start in a virtual machine.</p>'
    body += pre("""# Linux
sha256sum -c airos-x86_64.iso.xz.sha256
xz -dk airos-x86_64.iso.xz

# macOS (brew install xz first)
shasum -a 256 -c airos-arm64.iso.xz.sha256
xz -dk airos-arm64.iso.xz""")
    body += '<p>On a Mac without Homebrew, unpack the <code>.xz</code> file with Keka or The Unarchiver instead. Give the virtual machine at least <strong>4 GB of memory</strong>, <strong>2 to 4 processor cores</strong> and a <strong>32 GB disk</strong>.</p></section>'

    body += '<section class="guide" id="qemu"><h2>QEMU on Linux</h2>'
    body += '<p>Install QEMU and its UEFI firmware. On Debian and Ubuntu:</p>'
    body += pre('sudo apt install qemu-system-x86 qemu-system-arm qemu-utils ovmf qemu-efi-aarch64')
    body += '<p>Fedora calls the firmware packages <code>edk2-ovmf</code> and <code>edk2-aarch64</code>; Arch Linux calls them <code>edk2-ovmf</code> and <code>edk2-aarch64</code> as well, with QEMU in <code>qemu-full</code>. The firmware file paths below are Debian’s and Ubuntu’s; elsewhere, look under <code>/usr/share/edk2/</code>. To use KVM, add yourself to the <code>kvm</code> group, then log out and in again.</p>'
    body += '<h3 id="qemu-x86">x86-64</h3>'
    body += '<p>Make a disk and a copy of the firmware’s settings, then start the installer:</p>'
    body += pre("""qemu-img create -f qcow2 airos.qcow2 32G
cp /usr/share/OVMF/OVMF_VARS_4M.fd airos-vars.fd

qemu-system-x86_64 -machine q35 -accel kvm -cpu host -m 4G -smp 4 \\
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/OVMF/OVMF_CODE_4M.fd \\
  -drive if=pflash,format=raw,file=airos-vars.fd \\
  -drive if=none,id=disk,file=airos.qcow2 -device nvme,drive=disk,serial=airos,bootindex=1 \\
  -cdrom airos-x86_64.iso \\
  -device qemu-xhci -device usb-tablet \\
  -nic user,model=virtio-net-pci \\
  -audio pa,model=hda \\
  -vga std""")
    body += '<h3 id="qemu-arm64">ARM64</h3>'
    body += '<p>The ARM64 machine has no CD drive, so the ISO goes on a virtual USB stick. The firmware files must be 64 MB, which Debian’s are:</p>'
    body += pre("""qemu-img create -f qcow2 airos.qcow2 32G
cp /usr/share/AAVMF/AAVMF_VARS.fd airos-vars.fd

qemu-system-aarch64 -machine virt -accel kvm -cpu host -m 4G -smp 4 \\
  -drive if=pflash,format=raw,readonly=on,file=/usr/share/AAVMF/AAVMF_CODE.fd \\
  -drive if=pflash,format=raw,file=airos-vars.fd \\
  -drive if=none,id=disk,file=airos.qcow2 -device nvme,drive=disk,serial=airos,bootindex=1 \\
  -device qemu-xhci -device usb-kbd -device usb-tablet \\
  -drive if=none,id=iso,format=raw,readonly=on,file=airos-arm64.iso \\
  -device usb-storage,drive=iso \\
  -nic user,model=virtio-net-pci \\
  -device ramfb""")
    body += '<p>To run the ARM64 image on an Intel or AMD PC, replace <code>-accel kvm -cpu host</code> with <code>-cpu cortex-a72</code>. QEMU then emulates the processor: it works, but starting takes a few minutes.</p>'
    body += '<h3 id="qemu-install">Install and start from the disk</h3><ol class="steps">'
    body += '<li>air/OS starts from the ISO and asks for your language and keymap. Choose <strong>Install air/OS</strong> (or <strong>Try air/OS</strong> to look around first).</li>'
    body += '<li>In the Installer, choose the 32 GB <strong>QEMU NVMe Ctrl</strong> disk under <strong>Erase a whole disk and set it up for UEFI</strong> in the <strong>Onto</strong> menu, click <strong>Begin</strong>, then <strong>Erase disk and install</strong>. The Installer partitions the disk, sets it up for UEFI and copies the system.</li>'
    body += '<li>When it finishes, click <strong>Restart</strong>. <code>bootindex=1</code> makes the firmware try the NVMe disk first, so air/OS now starts from it even with the ISO still attached. (While the disk is empty, the firmware skips it and starts the ISO.) Drop the ISO from the command whenever you like: <code>-cdrom airos-x86_64.iso</code>, or the two lines naming <code>airos-arm64.iso</code>.</li></ol>'
    body += '<p>Click inside the window to use the mouse; <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>G</kbd> releases it. <kbd>Ctrl</kbd>+<kbd>Alt</kbd>+<kbd>F</kbd> toggles full screen. The network uses QEMU’s built-in address translation: air/OS reaches the internet, but other computers can’t reach it.</p></section>'

    body += '<section class="guide" id="utm"><h2>UTM on a Mac</h2>'
    body += '<p>' + s.link('https://mac.getutm.app/', 'UTM ↗') + ' is a free virtual machine app for macOS built on QEMU. Use the ARM64 ISO on a Mac with Apple silicon and the x86-64 ISO on an Intel Mac.</p>'
    body += '<h3 id="utm-create">Create the virtual machine</h3><ol class="steps">'
    body += '<li>Open UTM, click <strong>+</strong> (<strong>Create a New Virtual Machine</strong>) and choose <strong>Virtualize</strong>, then <strong>Other</strong>.</li>'
    body += '<li>Under <strong>Boot ISO Image</strong>, click <strong>Browse</strong> and choose the unpacked <code>airos-arm64.iso</code> (or <code>airos-x86_64.iso</code> on an Intel Mac). Continue.</li>'
    body += '<li>Set <strong>Memory</strong> to 4096 MB and <strong>CPU Cores</strong> to 4. Leave hardware OpenGL acceleration off. Continue.</li>'
    body += '<li>Set the disk to 32 GB. Continue, and skip <strong>Shared Directory</strong>.</li>'
    body += '<li>On the summary, name the machine “air/OS”, tick <strong>Open VM Settings</strong> and click <strong>Save</strong>.</li></ol>'
    body += '<h3 id="utm-settings">Check the settings</h3>'
    body += '<p>On a Mac with Apple silicon, UTM’s defaults for Other need two changes before the first start; on an Intel Mac, the defaults work as they are.</p>'
    body += table(['Setting', 'Apple silicon (ARM64)', 'Intel Mac (x86-64)'], [
        ['<strong>Display</strong> → Emulated Display Card', 'Change to <strong>ram framebuffer standalone device (ramfb)</strong>', '<code>virtio-vga</code> (the default)'],
        ['The 32 GB drive (under <strong>Drives</strong>) → Interface', 'Change from VirtIO to <strong>NVMe</strong>', 'IDE (the default; air/OS sees it as a SATA disk)'],
        ['<strong>Network</strong> → Emulated Network Card', '<code>virtio-net-pci</code> (the default)', '<code>Intel Gigabit Ethernet (e1000)</code> (the default)'],
        ['<strong>QEMU</strong> → UEFI Boot', 'On (the default)', 'On (the default)'],
    ])
    body += '<p>Click <strong>Save</strong>, then start the machine with ▶︎. It starts from the ISO: install as in <a href="#qemu-install">Install and start from the disk</a>, choosing the 32 GB disk (<strong>QEMU NVMe Ctrl</strong> on Apple silicon, <strong>QEMU HARDDISK</strong> on an Intel Mac). When the Installer has finished, don’t click Restart: shut air/OS down from the Deskbar menu (<strong>Shutdown…</strong> → <strong>Power off</strong>), then in UTM’s window select the CD/DVD drive and choose <strong>Clear</strong>: UTM starts the drives in the order they are listed, so with the ISO still attached it would start the installer again.</p>'
    body += '<p>UTM captures the mouse when you click in the window; press <kbd>Control</kbd>+<kbd>Option</kbd> to release it.</p></section>'

    body += '<section class="guide" id="vmware"><h2>VMware Workstation and Fusion</h2>'
    body += '<p>' + s.link('https://www.vmware.com/products/desktop-hypervisor/workstation-and-fusion', 'VMware Workstation Pro ↗') + ' (Windows and Linux) and VMware Fusion (Mac) run the x86-64 ISO, on an Intel or AMD processor. air/OS has drivers for VMware’s SATA and NVMe disks, its Intel and VMXNET3 network cards, its HD Audio and its USB controllers, but not for its SCSI controllers, its Ensoniq sound card or its graphics adapter: the desktop is drawn into the picture the firmware sets up, without graphics acceleration.</p>'
    body += '<aside class="note"><strong>Not tried yet.</strong> These settings follow from the devices VMware emulates and the drivers air/OS has; air/OS has not been run in VMware for this guide. If something here doesn’t work, ' + s.link(s.url('report/'), 'report it') + '.</aside>'
    body += '<h3 id="vmware-create">Create the virtual machine</h3><ol class="steps">'
    body += '<li>Workstation: <strong>File</strong> ▸ <strong>New Virtual Machine…</strong>, choose <strong>Custom (advanced)</strong>. Fusion: <strong>File</strong> ▸ <strong>New…</strong>, then <strong>Create a custom virtual machine</strong>.</li>'
    body += '<li>Choose the unpacked <code>airos-x86_64.iso</code> as the installer disc image. VMware doesn’t know air/OS: as the operating system, choose <strong>Other</strong> ▸ <strong>Other 64-bit</strong>.</li>'
    body += '<li>Set the firmware to <strong>UEFI</strong>, with Secure Boot off (Workstation asks in the wizard; in Fusion it is under <strong>Settings</strong> ▸ <strong>Advanced</strong>).</li>'
    body += '<li>Give it <strong>4 GB</strong> of memory and <strong>2 to 4</strong> processor cores, <strong>NAT</strong> networking, and a new <strong>32 GB</strong> disk of type <strong>NVMe</strong> or <strong>SATA</strong>, not SCSI.</li>'
    body += '<li>Finish, but don’t start it yet.</li></ol>'
    body += '<h3 id="vmware-settings">Check the settings</h3>'
    body += table(['Device', 'Choose', 'Why'], [
        ['Hard disk and CD/DVD drive', 'NVMe or SATA', 'air/OS has no driver for VMware’s SCSI controllers (LSI Logic, LSI Logic SAS, PVSCSI)'],
        ['Network adapter', '<code>e1000e</code> (or <code>e1000</code>, or <code>vmxnet3</code>)', 'All three have air/OS drivers'],
        ['Sound card', 'HD Audio', 'VMware’s other sound card, the Ensoniq ES1371, has no air/OS driver'],
        ['USB controller', 'USB 3.1', 'air/OS’s xHCI driver'],
        ['Display', '<strong>Accelerate 3D graphics</strong> off', 'air/OS draws in software in a virtual machine'],
    ])
    body += '<p>Some of these are only in the virtual machine’s <code>.vmx</code> file (in its folder; edit it while VMware is closed). These lines give HD Audio, the e1000e card, and a USB pointer that follows the host’s, so the pointer moves in and out of the window without being captured:</p>'
    body += pre("""firmware = "efi"
sound.virtualDev = "hdaudio"
ethernet0.virtualDev = "e1000e"
usb_xhci.present = "TRUE"
mouse.vusb.enable = "TRUE"
mouse.vusb.useBasicMouse = "FALSE"
""")
    body += '<p>Start the machine. It starts from the ISO: install as in <a href="#qemu-install">Install and start from the disk</a>, choosing the 32 GB disk under <strong>Erase a whole disk and set it up for UEFI</strong>. After the Installer has finished, shut air/OS down, disconnect the CD/DVD drive (or remove the ISO from it) and start the machine again.</p>'
    body += '<p>The screen’s size is the one VMware’s firmware offers that is largest. To pick another, press the space bar while air/OS starts; in the boot menu, choose <strong>Select video mode</strong>, then <strong>Continue booting</strong>. Without the USB pointer above, VMware captures the mouse when you click in the window: <kbd>Ctrl</kbd>+<kbd>Alt</kbd> releases it in Workstation, <kbd>Control</kbd>+<kbd>Command</kbd> in Fusion.</p>'
    body += '<p>VMware Fusion on a Mac with Apple silicon runs ARM64 systems only; there, use ' + s.link('#utm', 'UTM') + ' with the ARM64 ISO.</p></section>'

    body += '<section class="guide" id="sharing"><h2>Clipboard and files</h2>'
    body += '<p>In a virtual machine, air/OS shares the clipboard with the host: copy on one side, paste on the other. What it shares depends on the host:</p>'
    body += table(['Host', 'Text', 'Pictures', 'Files to air/OS'], [
        ['virt-manager, virt-viewer and other SPICE viewers', 'Both ways', 'Both ways', 'Copy on the host, <strong>Paste</strong> in an air/OS folder or on the Desktop; or drop files onto the window (they land on the Desktop)'],
        ['UTM', 'Both ways', 'Both ways', 'As far as UTM’s viewer passes them on'],
        ['QEMU’s own window or VNC server', 'Both ways', '—', '—'],
        ['VMware', 'Both ways, when the pointer crosses the window’s edge', '—', '—'],
    ])
    body += '<p>Files don’t go the other way: SPICE has no way to send them to the host. Nothing needs to be installed in air/OS; it works with images from 29 November 2026 on.</p>'
    body += '<h3 id="sharing-qemu">QEMU</h3>'
    body += '<p>The clipboard goes through a VirtIO serial port named <code>com.redhat.spice.0</code>. With QEMU’s own window (<code>-display gtk</code>) or its VNC server, add to the command line:</p>'
    body += pre("""-device virtio-serial-pci \\
-chardev qemu-vdagent,id=vdagent,clipboard=on \\
-device virtserialport,chardev=vdagent,name=com.redhat.spice.0""")
    body += '<p>A VNC viewer shares the clipboard only if it has VNC’s extended clipboard, as TigerVNC does. For pictures and files, use SPICE: these lines give QEMU a SPICE server, the agent’s port and the port copied files travel over, and <code>remote-viewer spice://127.0.0.1:5930</code> (from virt-viewer) shows the machine:</p>'
    body += pre("""-spice port=5930,addr=127.0.0.1,disable-ticketing=on \\
-device virtio-serial-pci \\
-chardev spicevmc,id=vdagent,name=vdagent \\
-device virtserialport,chardev=vdagent,name=com.redhat.spice.0 \\
-chardev spiceport,id=webdav,name=org.spice-space.webdav.0 \\
-device virtserialport,chardev=webdav,name=org.spice-space.webdav.0""")
    body += '<p>In virt-manager, a machine with a SPICE display usually has the agent’s channel already; if not, add it with <strong>Add Hardware</strong> ▸ <strong>Channel</strong> ▸ <code>com.redhat.spice.0</code> (spicevmc). Add <code>org.spice-space.webdav.0</code> (spiceport) the same way for copied files.</p>'
    body += '<h3 id="sharing-utm">UTM</h3>'
    body += '<p>Nothing to set up: <strong>Clipboard Sharing</strong> and the SPICE WebDAV directory share are on by default (the machine’s <strong>Sharing</strong> settings), and they give air/OS both ports.</p>'
    body += '<h3 id="sharing-vmware">VMware</h3>'
    body += '<p>Text is passed when the pointer moves into the window (the host’s text) and out of it (air/OS’s), as VMware’s tools do for systems without its newer copy and paste. Copy and paste must be allowed in the machine’s <strong>Guest Isolation</strong> settings; files can’t be copied this way, so use a network share for them.</p></section>'

    body += '<section class="guide" id="trouble"><h2>If something goes wrong</h2><ul class="checks">'
    body += '<li><strong>The Installer doesn’t list the disk.</strong> The virtual disk probably uses the VirtIO interface: air/OS, like Haiku, has no VirtIO disk driver on x86-64. Use NVMe as above (SATA works too).</li>'
    body += '<li><strong>A black screen on a Mac with Apple silicon.</strong> Check that the display card is <code>ramfb</code>, the display these instructions were checked with. Display cards with their own video memory, such as VGA, generally don’t work in ARM64 virtual machines on Apple silicon.</li>'
    body += '<li><strong>The firmware tries the network (“Start PXE over IPv4”) or opens a UEFI shell.</strong> It didn’t find a disk to start. Before installing, check that the ISO is attached. After installing in QEMU, check that the disk has <code>bootindex=1</code>: without it, the firmware can keep the boot order it saved while starting the ISO and never reach the disk.</li>'
    body += '<li><strong>It started, then stopped in the kernel debugger.</strong> ' + s.link(s.url('report/'), 'Report an issue') + ' with the virtual machine’s settings and, if you can, the serial output (QEMU: add <code>-serial file:serial.log</code>).</li>'
    body += '</ul></section>'

    toc = [('image', 'Pick the image'), ('qemu', 'QEMU on Linux'), ('qemu-install', 'Install and start'), ('utm', 'UTM on a Mac'), ('utm-settings', 'UTM settings'), ('vmware', 'VMware'), ('vmware-settings', 'VMware settings'), ('sharing', 'Clipboard and files'), ('trouble', 'If something goes wrong')]
    doc_page(s, 'docs/virtualization/', 'Virtualization', 'Run air/OS in a virtual machine: QEMU on Linux, UTM on a Mac, and VMware Workstation and Fusion, with the clipboard and files shared with the host.',
             'Documentation · Virtualization', 'air/OS in a virtual machine.',
             'Try air/OS without a spare computer. The x86-64 and ARM64 ISOs start in QEMU on Linux and in UTM on a Mac, the x86-64 ISO in VMware, and install onto a virtual disk. Copy and paste works between air/OS and the host.', toc, body, tabs=False)


# ---------------------------------------------------------------- installation

def installation(s):
    """Installing air/OS, platform by platform: a selector of six guides.

    Sources, all in airos-works/haiku: the Installer (src/apps/installer and
    docs/airos/INSTALLER.md: whole-disk UEFI installs, partition installs,
    Tools menu), First-Boot Setup (docs/rpi4/INSTALLER.md), the Pi boot notes
    (docs/rpi4/BOOT.md, docs/rpi5/BOOT.md and STATUS.md), the ROCK 5 ITX
    firmware notes (docs/rock5-itx/RECOVERY.md: EDK2 v1.1 in SPI, device tree
    only), the Dragon Q8B notes (docs/dragon-q8b/STATUS.md) and the Cubie SD
    image (tools/cubie-a7s/build-sd-image.sh). The EFI loader opens its menu
    on Space or Esc (platform/efi/console.cpp). The Intel Mac guide was
    tried on a 2017 iMac (iMac18,1) with the 21 November 2026 release; its
    expectations for other Macs follow from the drivers' coverage. The Apple
    Silicon guide is apple_silicon() below."""
    images = {im['target']: im for im in json.loads((s.root / 'data/github.json').read_text())['images']}
    downloads = s.url('downloads/#system')
    write = s.url('downloads/write/')

    def image_name(target):
        im = images.get(target) or {'assets': []}
        asset = next((a for a in im['assets'] if a['name'].endswith(('.iso.xz', '.img.xz'))), None)
        return asset, im

    def download(target, label):
        asset, im = image_name(target)
        if not asset:
            return f'<div class="install-download">{s.link(downloads, "Get the " + label + " from the downloads page →", "button primary")}</div>'
        extras = ''.join(s.link(a['browser_download_url'], 'Build manifest' if a['name'] == 'manifest.json' else 'Loader SHA-256' if a['name'].endswith('-loader.efi.sha256') else 'SHA-256')
                         for a in sorted(im['assets'], key=lambda a: a['name'] == 'manifest.json')
                         if a['name'].endswith('.sha256') or a['name'] == 'manifest.json')
        return (f'<div class="install-download">{s.link(asset["browser_download_url"], "Download the " + label + " ↓", "button primary")}'
                f'<p class="meta"><code>{e(asset["name"])}</code> · {asset['size'] / 1e9:.1f} GB compressed · built {im["published"][:10]}</p>'
                f'<p class="install-extras">{extras}{s.link(downloads, "All downloads")}</p></div>')

    def name(target, fallback):
        asset, _ = image_name(target)
        return asset['name'] if asset else fallback

    def step(id, n, title, body):
        return f'<section class="guide" id="{id}"><h3><span class="step-number">{n}</span>{title}</h3>{body}</section>'

    def write_commands(file, medium, mac_only=False):
        mac = f"""# macOS: find the {medium} by its size, then use its disk number N
diskutil list external
shasum -a 256 -c {file}.sha256
diskutil unmountDisk /dev/diskN
xz -dc {file} | sudo dd of=/dev/rdiskN bs=4m
diskutil eject /dev/diskN"""
        linux = f"""# Linux: find the {medium} by its size and model, then use its whole device
lsblk -o NAME,SIZE,MODEL,TRAN
sha256sum -c {file}.sha256
sudo umount /dev/sdX?*
xz -dc {file} | sudo dd of=/dev/sdX bs=4M conv=fsync oflag=direct status=progress
sync"""
        html = '<p>Put the image and its SHA-256 file in one folder, check the download, and write the image to the <strong>whole</strong> ' + medium + '. Writing erases everything on it.</p>'
        if mac_only:
            html += pre(mac)
            html += '<p>macOS has no <code>xz</code>: install it with Homebrew (<code>brew install xz</code>), or unpack the image with Keka or The Unarchiver and write it with <code>sudo dd if=airos-x86_64.iso of=/dev/rdiskN bs=4m</code>. Press <kbd>Ctrl</kbd>+<kbd>T</kbd> to see progress. If macOS then says the disk isn’t readable, choose <strong>Ignore</strong> or <strong>Eject</strong>, never <strong>Initialize</strong>.</p>'
        else:
            html += pre(linux + '\n\n' + mac)
            html += '<p><strong>Windows:</strong> unpack the <code>.xz</code> file with 7-Zip, open the unpacked image in Rufus and, when Rufus asks, choose <strong>Write in DD Image mode</strong>.</p>'
        html += f'<p>Double-check the device: <code>dd</code> overwrites whatever disk you name. Don’t use balenaEtcher, which has silently damaged an air/OS image. {s.link(write, "The full guide to writing an image")}, with Windows step by step and how to check the copy →</p>'
        return html

    first_start = '<p>air/OS starts and asks for your language and keymap. Choose <strong>Try air/OS</strong> to look around first (the Installer is on the Desktop and in Deskbar’s Applications menu), or <strong>Install air/OS</strong>.</p>'

    def whole_disk(loader, disk_hint):
        return ('<ol>'
                '<li>The Installer opens with a short notice. Click <strong>Continue</strong>.</li>'
                f'<li>Open the <strong>Onto</strong> menu. Under <strong>Erase a whole disk and set it up for UEFI</strong>, each disk is listed with its model, size, path and the volumes on it. {disk_hint} Disks it can’t use, such as the one air/OS is running from, are listed but greyed out, with the reason.</li>'
                '<li>Click <strong>Begin</strong>. The Installer names the disk and its volumes once more: click <strong>Erase disk and install</strong>. (<strong>Cancel</strong> is the default, so pressing <kbd>Enter</kbd> erases nothing.)</li>'
                f'<li>The Installer writes a new GUID partition map with a 512 MiB EFI system partition and a Be File System partition named <code>airOS</code> over the rest, copies the system, and puts its UEFI loader at <code>EFI/BOOT/{loader}</code>, the path firmware starts from a disk without needing a boot entry.</li>'
                '<li>When it says the installation is complete, click <strong>Restart</strong> and remove the USB stick as the screen goes dark.</li></ol>')

    partition_steps = ('<li>Start air/OS from the USB stick and open the Installer. Choose <strong>Tools → Set up partitions…</strong> to open DriveSetup.</li>'
                       '<li>Select the empty space (or the partition you made for air/OS, after checking its size, and choose <strong>Partition → Delete</strong>). Choose <strong>Partition → Create…</strong>, set the type to <strong>Be File System</strong>, name it <code>airOS</code>, and click <strong>Create</strong>. Then choose <strong>Partition → Format → Be File System</strong> and confirm. Close DriveSetup.</li>'
                       '<li>In the Installer’s <strong>Onto</strong> menu, choose the new partition under <strong>Install onto an existing partition</strong> and click <strong>Begin</strong>.</li>')

    # ---- x86-64 PC
    x86 = name('x86_64', 'airos-x86_64.iso.xz')
    pc = '<div class="section-heading"><h2>An Intel or AMD PC.</h2><span>x86-64 ISO · USB stick</span></div>'
    pc += '<p class="section-lead">The x86-64 ISO starts from a USB stick on UEFI and older BIOS PCs. The Installer then erases a disk and sets it up to start with UEFI, or installs onto a partition you prepared.</p>'
    pc += step('pc-need', 1, 'What you need', '<ul class="checks">'
               '<li>A 64-bit Intel or AMD PC with at least 4 GB of memory. There is no 32-bit image.</li>'
               '<li>A USB stick of 8 GB or more.</li>'
               '<li>A disk for air/OS of 32 GB or more: an NVMe or SATA drive, or an external USB disk. Installing onto a whole disk erases it.</li>'
               '<li>A wired keyboard and mouse, at least for the first start: Bluetooth ones work only once paired in air/OS.</li>'
               f'<li>A look at the {s.link(s.url("hardware/"), "hardware notes")}. Graphics acceleration is for the tested AMD and NVIDIA cards and Intel graphics from the 6th-generation Core (Skylake) on; elsewhere the desktop uses the frame buffer the firmware set up.</li></ul>')
    pc += step('pc-write', 2, 'Download the ISO and write the USB stick', download('x86_64', 'x86-64 ISO') + write_commands(x86, 'USB stick'))
    pc += step('pc-start', 3, 'Start from the stick', '<ol>'
               '<li>Open the firmware settings (usually <kbd>F2</kbd> or <kbd>Del</kbd> as the PC starts) and turn off <strong>Secure Boot</strong>: the air/OS loader isn’t signed. If the SATA mode is RAID or Intel RST, set it to <strong>AHCI</strong> so air/OS sees the drive (Windows on that drive may need its own preparation first).</li>'
               '<li>Insert the stick, restart and open the boot menu: commonly <kbd>F12</kbd> (Dell, Lenovo, Framework, Gigabyte), <kbd>F11</kbd> (MSI, ASRock), <kbd>F8</kbd> (ASUS) or <kbd>F9</kbd> (HP). Choose the stick, its <strong>UEFI:</strong> entry if it has two.</li></ol>' + first_start)
    pc += step('pc-install', 4, 'Install onto a whole disk', whole_disk('BOOTX64.EFI', 'Pick the disk for air/OS by its model and size.') +
               '<p>If the PC goes back to another system, choose the disk in the boot menu, or move it to the top of the boot order in the firmware settings.</p>')
    pc += step('pc-alongside', 5, 'Or install alongside another system', '<p>To keep Windows or Linux on the same disk, give air/OS a partition of its own. Back up first.</p><ol>'
               '<li>Make at least 32 GB of free space: in Windows, Disk Management → right-click the volume → <strong>Shrink Volume</strong>; in Linux, GParted. Leave the space unallocated.</li>'
               + partition_steps +
               '<li>Then choose <strong>Tools → Install EFI loader</strong> and pick the disk’s existing EFI system partition. The loader goes to <code>EFI/BOOT/BOOTX64.EFI</code>; if one is already there (Windows keeps a copy), the Installer offers to rename it. Windows still starts from its own boot entry.</li>'
               '<li>Restart and choose the disk in the firmware’s boot menu, often listed as <strong>UEFI OS</strong> or by the disk’s name. If it lists only Windows Boot Manager, add an entry for <code>\\EFI\\BOOT\\BOOTX64.EFI</code> in the firmware settings.</li></ol>'
               '<p><strong>A PC without UEFI</strong> (most made before 2012) starts the ISO in BIOS mode but can’t start a disk set up for UEFI. In DriveSetup, choose the disk and <strong>Disk → Initialize → Intel Partition Map</strong> (this erases it), create a Be File System partition and install onto it as above. The Installer writes the partition’s boot sector; then use <strong>Tools → Set up boot menu…</strong> to write a boot menu to the disk. This is Haiku’s own BIOS method; it hasn’t been retested on air/OS.</p>')
    pc += step('pc-trouble', 6, 'If something goes wrong', '<ul class="checks">'
               '<li><strong>The stick isn’t in the boot menu, or the PC ignores it.</strong> Check that Secure Boot is off, try another USB port, and write the stick again with <code>dd</code> or Rufus in DD mode.</li>'
               '<li><strong>“No boot volume found”.</strong> The copy is damaged: check it and write it again.</li>'
               '<li><strong>A black screen after the boot logo.</strong> Restart and press <kbd>Space</kbd> as air/OS starts to open its boot menu, choose <strong>Select safe mode options</strong> → <strong>Use fail-safe graphics driver</strong>, then <strong>Continue booting</strong>.</li>'
               '<li><strong>The Installer doesn’t list the drive.</strong> Set the SATA mode to AHCI, as above. A drive behind a RAID controller isn’t supported.</li></ul>')

    # ---- ARM64 with UEFI
    arm = name('arm64', 'airos-arm64.iso.xz')
    a64 = '<div class="section-heading"><h2>An ARM64 machine with UEFI.</h2><span>ARM64 ISO · USB stick</span></div>'
    a64 += '<p class="section-lead">The ARM64 ISO starts on ARM64 boards and computers with UEFI firmware. It is installed and tested on the Radxa ROCK 5 ITX and the Radxa Dragon Q8B. It doesn’t start the Raspberry Pi or the Cubie A7S, which have SD card images of their own, or a Mac with Apple silicon, which has its own guide.</p>'
    a64 += step('arm64-need', 1, 'What you need', '<ul class="checks">'
                '<li>The board, with UEFI firmware (step 2).</li>'
                '<li>A USB stick of 8 GB or more.</li>'
                '<li>A disk for air/OS of 32 GB or more: an NVMe SSD on both boards, or an SD card on the Dragon Q8B. The ROCK 5 ITX’s eMMC is listed too.</li>'
                '<li>An HDMI monitor, a USB keyboard and mouse, and an Ethernet cable for the first start.</li></ul>')
    a64 += step('arm64-firmware', 2, 'Check the firmware', table(['Board', 'Firmware', 'Settings'], [
        ['<strong>ROCK 5 ITX</strong>', 'EDK2 UEFI for the RK3588 (' + s.link('https://github.com/edk2-porting/edk2-rk3588', 'edk2-rk3588 ↗') + ') in the board’s SPI flash; release v1.1 is the one tested. Its README explains how to write it to the flash.',
         'In the firmware setup (<kbd>Esc</kbd> at the splash): <strong>Device Manager → Rockchip Platform Configuration → ACPI / Device Tree</strong>, set the configuration table mode to <strong>Device Tree</strong> and the device tree compatibility to <strong>Mainline</strong>, the settings air/OS was tested with.'],
        ['<strong>Dragon Q8B</strong>', 'Radxa’s UEFI firmware, as the board comes.', 'None. It tries USB, then the SD card, then the NVMe.'],
        ['Other ARM64 UEFI machines', 'UEFI with a device tree or ACPI tables.', 'Untested: they may start, with fewer drivers.'],
    ]) + '<p>On the ROCK 5 ITX, installing Radxa’s Debian through ROOBI replaces EDK2 in the SPI flash with U-Boot, and writing EDK2 again resets its settings: set them again afterwards.</p>')
    a64 += step('arm64-write', 3, 'Download the ISO and write the USB stick', download('arm64', 'ARM64 ISO') + write_commands(arm, 'USB stick'))
    a64 += step('arm64-start', 4, 'Start from the stick', '<p>Insert the stick into a USB port and switch the board on. The Dragon Q8B starts from USB by itself. On the ROCK 5 ITX, press <kbd>Esc</kbd> at the splash, choose <strong>Boot Manager</strong> and then the stick (<strong>UEFI</strong> followed by its name).</p>' + first_start)
    a64 += step('arm64-install', 5, 'Install onto the NVMe or SD card', whole_disk('BOOTAA64.EFI', 'Pick the NVMe SSD (or, on the Dragon Q8B, the SD card) by its size.') +
                '<p>The Dragon Q8B starts the new disk as soon as no bootable USB stick is attached. On the ROCK 5 ITX, if EDK2 starts an older system instead (a boot entry made for an earlier installation stops matching once the disk is erased), open <strong>Boot Maintenance Manager → Boot Options → Change Boot Order</strong> and move the drive (<strong>UEFI</strong> followed by the SSD’s model) to the top.</p>')
    a64 += step('arm64-trouble', 6, 'If something goes wrong', '<ul class="checks">'
                '<li><strong>The ROCK 5 ITX stops right after the loader.</strong> Check the device tree settings in step 2: EDK2’s defaults return whenever the firmware is written again.</li>'
                '<li><strong>The firmware menus don’t react to the keyboard.</strong> Plug it into another USB port, directly rather than through a hub or KVM: some firmware can’t use composite USB devices.</li>'
                '<li><strong>It started, then stopped in the kernel debugger.</strong> ' + s.link(s.url('report/'), 'Report an issue') + ' with the board and the firmware version.</li></ul>')

    # ---- Raspberry Pi
    rpi = name('rpi4', 'airos-rpi4.img.xz')
    pi = '<div class="section-heading"><h2>Raspberry Pi 4 and Pi 5.</h2><span>Raspberry Pi image · SD card</span></div>'
    pi += '<p class="section-lead">One SD card image starts both the Pi 4 and the Pi 5. The card is the installation: write it, start the Pi from it, and First-Boot Setup gives air/OS the rest of the card.</p>'
    pi += step('pi-need', 1, 'What you need', '<ul class="checks">'
               '<li>A Raspberry Pi 4 Model B or Raspberry Pi 5. Both were tested with 4 GB of memory; the Pi 400, Pi 500 and Compute Modules haven’t been tried.</li>'
               '<li>A microSD card of 16 GB or more; 32 GB or more, rated A1 or A2, is better.</li>'
               '<li>The official power supply: 5.1 V, 3 A USB-C for the Pi 4; 27 W (5 A) USB-C for the Pi 5.</li>'
               '<li>A micro-HDMI cable and a monitor, a USB keyboard and mouse, and Ethernet or Wi-Fi. A heatsink or fan helps under load: air/OS doesn’t control the Pi 5’s fan yet.</li></ul>')
    pi += step('pi-write', 2, 'Download the image and write the SD card', download('rpi4', 'Raspberry Pi image') + write_commands(rpi, 'SD card'))
    pi += step('pi-start', 3, 'Start the Pi', '<ol>'
               '<li>Insert the card. Connect the monitor <strong>before</strong> switching on: on the Pi 4 use <strong>HDMI0</strong>, the micro-HDMI port next to the USB-C power port; on the Pi 5 either port works. A monitor connected later stays dark until a restart.</li>'
               '<li>Plug in the keyboard and mouse (on the Pi 5, the blue USB 3 ports are fastest) and the power. The first start takes about a minute.</li></ol>')
    pi += step('pi-setup', 4, 'First-Boot Setup', '<p>On the first start, First-Boot Setup opens on the desktop.</p><ol>'
               '<li><strong>Step 1, storage:</strong> it shows the card’s current and available size. Choose to use the entire card and confirm; the partition table is changed and checked, and air/OS grows into the space at the next start. Or keep the current size.</li>'
               '<li><strong>Step 2, time zone:</strong> choose yours. The Pi has no clock that keeps time while it’s off (the Pi 5’s isn’t supported yet), so air/OS sets the time from the network.</li>'
               '<li>Click <strong>Restart now</strong>. Setup doesn’t appear again; to change your choice later, open <strong>Applications → First-Boot Setup</strong>.</li></ol>')
    pi += step('pi-usb', 5, 'Pi 5: start from a USB disk instead', '<p>The Pi 5 also starts the same image from a USB SSD or stick: write it as above, plug it into a blue USB 3 port and remove the SD card. With a supply that isn’t the 5 A one, the Pi 5 refuses to start from USB unless <code>config.txt</code> has <code>usb_max_current_enable=1</code> in its <code>[pi5]</code> section. That file is on the disk’s first partition, which Windows, macOS and Linux can open.</p>')
    pi += step('pi-trouble', 6, 'If something goes wrong', '<ul class="checks">'
               '<li><strong>No picture.</strong> On the Pi 4, use HDMI0, connect the monitor before switching on, and restart.</li>'
               '<li><strong>The Pi doesn’t start, or stops with a lightning bolt.</strong> Use the official supply: an undersized one makes the board throttle or reset, especially with USB disks attached.</li>'
               f'<li><strong>Not yet supported:</strong> NVMe HATs on the Pi 5’s PCIe connector, sound HATs, the power button and choosing a resolution in Screen preferences. The {s.link(s.url("hardware/#rpi5"), "hardware notes")} list the rest.</li></ul>')

    # ---- Cubie A7S
    cub = name('cubie', 'airos-cubie.img.xz')
    cubie = '<div class="section-heading"><h2>Radxa Cubie A7S.</h2><span>Cubie image · SD card</span></div>'
    cubie += '<p class="section-lead">The Cubie A7S starts air/OS from a microSD card that carries Radxa’s boot chain. As on the Raspberry Pi, the card is the installation; the generic ARM64 ISO doesn’t start this board.</p>'
    cubie += step('cubie-need', 1, 'What you need', '<ul class="checks">'
                  '<li>A Radxa Cubie A7S.</li>'
                  '<li>A microSD card of 16 GB or more; 32 GB or more, rated A1 or A2, is better.</li>'
                  '<li>A USB-C power supply that meets Radxa’s recommendation for the board, a monitor, and a USB keyboard and mouse (a small USB hub helps).</li>'
                  '<li>A heatsink: cooling matters under sustained load. The onboard Wi-Fi joins 5 GHz WPA2 networks.</li></ul>')
    cubie += step('cubie-write', 2, 'Download the image and write the SD card', download('cubie', 'Cubie A7S image') + write_commands(cub, 'SD card'))
    cubie += step('cubie-start', 3, 'Start the board', '<p>Insert the card, connect the monitor, keyboard and mouse, then the power. The board starts Radxa’s boot loader from the card, which starts air/OS’s own U-Boot, which starts air/OS.</p>')
    cubie += step('cubie-setup', 4, 'First-Boot Setup', '<p>First-Boot Setup opens on the desktop, as on the Raspberry Pi: <strong>Step 1</strong> offers to use the entire card (the card’s boot chain and EFI partition are left as they are), <strong>Step 2</strong> sets the time zone, then <strong>Restart now</strong>. It is in <strong>Applications → First-Boot Setup</strong> afterwards. Keep the card in the board: it is where air/OS is installed.</p>')
    cubie += step('cubie-trouble', 5, 'If something goes wrong', '<ul class="checks">'
                  '<li><strong>Nothing on the screen.</strong> Check the copy and write the card again with <code>dd</code> or Rufus in DD mode: the boot chain sits in the first 16 MB of the card, and a tool that copies files instead of the raw image leaves it out.</li>'
                  '<li><strong>The system slows down under load.</strong> Check the cooling.</li>'
                  f'<li><strong>A Bluetooth device that was paired before won’t connect</strong>, after the card was written again: the device still holds the old pairing. Put it into pairing mode (a speaker usually by holding its Bluetooth button) and pair it again in the Bluetooth preferences. Keyboards, mice and speakers have been paired on the Cubie; see the {s.link(s.url("hardware/#cubie"), "hardware notes")}.</li></ul>')

    # ---- Intel Mac
    # What was tested comes from the 2017 iMac (iMac18,1) in the lab, on the
    # 21 November 2026 releases (airos-works/haiku d8118d62ea, eadea8ae2e,
    # 4be9e78620, 6a10a3b24b, d7eefef711, e7d4fcf6c0, b9c5be6d8e, 542e09df45;
    # linux-drm's i915_drm). The other rows follow from the drivers' coverage:
    # broadcomfmac's PCI table, nvme_disk's class probe, i915_drm (Gen 9 on),
    # amdgpu_drm (Tonga on), nouveau_drm (before Maxwell), bge and ixgbe.
    mac = ('<aside class="note caution"><strong>Tested on one Mac so far.</strong> air/OS installs and runs on a 21.5-inch iMac from 2017: '
           'what works on it is listed below. Other Intel Macs haven’t been tried yet. Step 1 says what to expect from the parts in them. Please '
           + s.link(s.url('report/'), 'report what you find') + ', including what worked.</aside>')
    mac += '<div class="section-heading"><h2>A Mac with an Intel processor.</h2><span>x86-64 ISO · USB stick</span></div>'
    mac += ('<p class="section-lead">Intel Macs have UEFI firmware, so the x86-64 ISO starts on them as it does on a PC. Use an image from 21 November 2026 or later: '
            'older images don’t start on a Mac, or can’t install onto an SSD with 4 KiB sectors such as the iMac’s. The safest first installation goes onto an external disk, which leaves macOS untouched.</p>')
    mac += ('<section class="guide" id="mac-tested"><h3>Tested: iMac (21.5-inch, 2017)</h3>'
            '<p>The lab’s iMac18,1 has a dual-core Core i5-7360U, 8 GB of memory, Intel Iris Plus Graphics 640 and a 256 GB SSD. It runs the 21 November 2026 release, installed from the USB stick onto the whole internal SSD, and every driver comes from the image: nothing was added by hand. ' + s.link(s.url('hardware/#imac'), 'The iMac on the hardware page →') + '</p>'
            + table(['Part', 'On the 2017 iMac'], [
                ['Starting up', 'Startup Manager (<kbd>Option</kbd> at power-on) shows the USB stick and the installed SSD with the air/OS icon. The boot menu (<kbd>Space</kbd>) and the start-up messages (<kbd>Esc</kbd>) show on screen.'],
                ['Installing', 'A whole-disk install onto the internal SSD (an Apple SSD SM0256L, with 4 KiB sectors), which then starts on its own. It replaced macOS.'],
                ['Graphics', 'Iris Plus Graphics 640 through Linux’s i915 driver: the built-in 1920 × 1080 screen with a hardware cursor, OpenGL 4.6 (GLTeapot at about 2,000 frames per second), Vulkan 1.4, and hardware H.264, HEVC and VP9 decoding and encoding.'],
                ['Wi-Fi', 'Broadcom BCM43602: scanning, joining a WPA2 network, about 300 Mbit/s down and 100 Mbit/s up, and joining it again at start-up.'],
                ['Ethernet', 'Broadcom BCM57766 at 1 Gbit/s.'],
                ['Sound', 'Cirrus Logic CS8409: the built-in speakers and the built-in microphone.'],
                ['Bluetooth', 'The built-in Broadcom radio finds nearby devices; an Apple Wireless Keyboard pairs and types.'],
                ['Also working', 'USB keyboards, mice and disks on the USB-A ports; Windows (SMB) network shares; restarting, including the automatic restart after a crash.'],
                ['Not tried yet', 'The headphone jack, the FaceTime HD camera (it is listed as a video source), the SD card slot, the Thunderbolt 3 ports, an external display, screen brightness and sleep.'],
            ]) + '</section>')
    mac += step('mac-which', 1, 'Check your Mac', '<p>What air/OS can drive depends on the chips inside, which changed every few years. This is what to expect, from the drivers air/OS has and from the parts each Mac shares with the tested iMac. Only the 2017 iMac has actually been run.</p>' + table(['Mac', 'Graphics', 'What to expect'], [
        ['<strong>iMac (2017)</strong><br>iMac18,1–18,3',
         '21.5-inch: Iris Plus 640, tested. Retina 4K and 5K: Radeon Pro 555–580 (Polaris), the same design as the tested Radeon Pro WX 5100 in a PC, through amdgpu; not tried on a Mac.',
         'Tested on the iMac18,1. The Retina models have the same Wi-Fi, sound and Bluetooth, and should behave the same.'],
        ['<strong>MacBook Pro (2016–2017)</strong><br>MacBookPro13,1–14,3',
         'Intel HD 530–630, Iris 540–550 and Iris Plus 640–650 (Skylake, Kaby Lake) through i915, like the iMac. 15-inch: also Radeon Pro 450–560 (Polaris), through amdgpu.',
         'The same Wi-Fi (BCM43602) and sound (CS8409) as the iMac. The built-in keyboard and trackpad are connected over SPI, which air/OS has no driver for: use USB ones. The SSD has Apple’s own controller, which probably isn’t seen: install onto an external disk. Every port is Thunderbolt 3: plug the stick and keyboard in before power-on. The Touch Bar stays dark.'],
        ['<strong>MacBook (12-inch, 2015–2017)</strong><br>MacBook8,1–10,1',
         '2015: HD 5300 (Broadwell), without acceleration. 2016–2017: HD 515 and HD 615 through i915.',
         'Its BCM4350 Wi-Fi is in the driver but untried. SPI keyboard and trackpad and Apple’s own SSD controller, as on the 2016–2017 MacBook Pro. The one USB-C port needs a hub for the stick, a keyboard and a mouse.'],
        ['<strong>iMac (2019)</strong><br>iMac19,1–19,2',
         'Radeon Pro 555X–580X (Polaris) and Vega 48, through amdgpu; not tried on a Mac.',
         'The same CS8409 sound as the 2017 iMac. Check the Wi-Fi chip (below).'],
        ['<strong>2013–2015:</strong> MacBook Air (2013–2017), MacBook Pro (late 2013–2015), iMac (late 2013–2015), Mac mini (2014), Mac Pro (2013)',
         'Intel HD 5000 to Iris Pro 6200 (Haswell, Broadwell): Haiku’s intel_extreme sets the screen mode, without acceleration. NVIDIA GeForce GT 750M–GTX 780M (Kepler): nouveau, tested on a desktop Kepler card, not a Mac. AMD: the R9 M295X and M395X (Tonga) are in amdgpu’s range; other Radeons and the Mac Pro’s FirePro stay on Haiku’s radeon_hd or the firmware’s frame buffer.',
         'Most have Broadcom BCM4360 Wi-Fi, which isn’t supported: use Ethernet or a USB Ethernet adapter. The laptops’ keyboards and trackpads are USB devices and should work, the trackpad as a plain mouse. Sound uses Haiku’s HD Audio driver; untried.'],
        ['<strong>2011–2012:</strong> MacBook Air, MacBook Pro, iMac and Mac mini',
         'Intel HD 3000 and HD 4000: intel_extreme, without acceleration. Radeon HD 6000M (2011): radeon_hd or the frame buffer. GeForce GT 640M–GTX 680MX (2012, Kepler): nouveau, untried on a Mac.',
         'Broadcom BCM4331 Wi-Fi isn’t supported. Keyboards and trackpads as on the 2013–2015 laptops. These Macs’ older firmware hasn’t been tried at all.'],
        ['<strong>Mac Pro (2010–2012)</strong><br>MacPro5,1',
         'A graphics card from the ' + s.link(s.url('hardware/'), 'hardware page') + ' is accelerated as in a PC. Startup Manager shows on screen only with a card that has Mac or UEFI firmware.',
         'Its Intel gigabit Ethernet has a driver. Wi-Fi as on the 2011–2012 Macs.'],
        ['<strong>Macs with the T2 chip:</strong> iMac Pro, iMac 27-inch (2020), Mac mini (2018), Mac Pro (2019), MacBook Air (2018–2020) and MacBook Pro (2018–2020)',
         'Intel UHD 617–630 and Iris Plus 645–655 (Gen 9): i915. Radeon Pro, from the 555X to the W6900X (Polaris, Vega, RDNA): amdgpu. The 2020 MacBook Air’s and four-port 13-inch MacBook Pro’s Ice Lake graphics: i915 with <code>haiku_probe all</code> in its settings, untried.',
         'Need the security changes in step 3. The T2 handles the internal SSD, sound, the camera and, on the laptops, the keyboard and trackpad: none of these work, so install onto an external disk and use USB input devices. Their Wi-Fi (BCM4364, BCM4377) isn’t supported. Gigabit Ethernet and the Mac Pro’s Intel 10-gigabit ports should work; the Aquantia 10-gigabit port of the iMac Pro (an option on the Mac mini and 2020 iMac) has no driver.'],
        ['<strong>The first Intel Macs (2006–2007)</strong>', '—',
         'Many have 32-bit EFI and can’t start the 64-bit loader.'],
        ['<strong>Macs with Apple silicon</strong> (M1 and later)', '—',
         'Not this guide: Macs with the M1 chip have their own, ' + s.link('#apple-silicon', 'Apple Silicon Mac') + '. On later chips, run air/OS in ' + s.link(s.url('docs/virtualization/#utm'), 'UTM') + '.'],
    ]) + '<p><strong>Which parts are in yours.</strong> <strong>Apple menu → About This Mac → More Info → System Report</strong> gives the model identifier and the graphics; note them for a report. In Terminal, <code>ioreg -l -p IODeviceTree | grep firmware-abi</code> should print <code>EFI64</code>, and <code>ioreg -r -n ARPT | grep device-id</code> names the Wi-Fi chip on most Intel Macs: <code>&lt;ba430000&gt;</code> is the tested BCM43602; <code>&lt;a3430000&gt;</code> (BCM4350) and <code>&lt;ec430000&gt;</code> (BCM4356) are in the driver but untried; others, such as <code>&lt;a0430000&gt;</code> (BCM4360) and <code>&lt;31430000&gt;</code> (BCM4331), aren’t supported.</p>'
       '<p><strong>Graphics without a driver</strong> still work: air/OS shows the desktop on the frame buffer the firmware set up, at the screen’s resolution, without acceleration. On a 15-inch MacBook Pro with two GPUs, the built-in screen stays on the GPU the firmware chose, and air/OS doesn’t switch between them.</p>')
    mac += step('mac-need', 2, 'What you need', '<ul class="checks">'
                '<li>A USB stick of 8 GB or more (with an adapter on a Mac that has only USB-C).</li>'
                '<li>A <strong>wired USB keyboard and mouse</strong>. Apple’s wireless keyboards, mice and trackpads use Bluetooth: they work in the Mac’s startup menu, but in air/OS only once paired in its Bluetooth preferences. On a MacBook or MacBook Pro from 2015 on, the built-in keyboard and trackpad don’t work.</li>'
                '<li>An <strong>Ethernet cable</strong> (or a USB Ethernet adapter), unless the Mac has the BCM43602 Wi-Fi of the 2017 iMac and the 2016–2017 MacBook Pro. Most other Intel Macs have Broadcom Wi-Fi that air/OS has no driver for.</li>'
                '<li>An external SSD or disk of 32 GB or more for the recommended installation, or 32 GB of free space on the internal disk.</li>'
                '<li>A current Time Machine backup.</li></ul>')
    mac += step('mac-prepare', 3, 'Prepare the Mac', '<ul class="checks">'
                '<li><strong>Macs with the T2 chip:</strong> restart holding <kbd>⌘</kbd>+<kbd>R</kbd> to open macOS Recovery, then choose <strong>Utilities → Startup Security Utility</strong>. Set Secure Boot to <strong>No Security</strong> and External Boot to <strong>Allow booting from external or removable media</strong>.</li>'
                '<li><strong>A firmware password</strong>, if set, is asked for when you choose a startup disk. Have it ready.</li>'
                '<li>Other Intel Macs need no changes.</li></ul>')
    mac += step('mac-write', 4, 'Download the ISO and write the USB stick in macOS', download('x86_64', 'x86-64 ISO') + write_commands(x86, 'USB stick', mac_only=True))
    mac += step('mac-start', 5, 'Start from the stick', '<ol>'
                '<li>Shut the Mac down. Plug in the stick, the wired keyboard and mouse, and Ethernet.</li>'
                '<li>Press the power button, then at once press and hold <kbd>Option</kbd> (<kbd>⌥</kbd>; <kbd>Alt</kbd> on a PC keyboard) until Startup Manager shows the startup disks.</li>'
                '<li>Choose <strong>EFI Boot</strong>, the stick with the air/OS icon, and press <kbd>Return</kbd>.</li></ol>'
                + first_start +
                '<p>Choose <strong>Try air/OS</strong> the first time and check the screen, keyboard, mouse, network and sound before installing.</p>')
    mac += step('mac-external', 6, 'Install onto an external disk (recommended)', whole_disk('BOOTX64.EFI', 'Pick the external disk by its model and size. The internal disk is the one with macOS’s volumes, such as <code>Macintosh HD</code>: don’t choose it.') +
                '<p>To start air/OS, hold <kbd>Option</kbd> at power-on and choose <strong>EFI Boot</strong> on the external disk. Without it, the Mac starts macOS as before.</p>')
    mac += step('mac-alongside', 7, 'Or install alongside macOS on the internal disk', '<p>Don’t do this on an iMac or Mac mini with a <strong>Fusion Drive</strong> (an SSD and a hard disk that macOS joins into one): air/OS sees them as two disks, and changing either breaks the pair. Use an external disk instead.</p><ol>'
                '<li>In macOS, open Disk Utility and choose <strong>View → Show All Devices</strong>. Select the internal disk itself (the top line), click <strong>Partition</strong>, then <strong>+</strong>, and choose <strong>Add Partition</strong> (not Add Volume). Name it <code>AIROS</code>, choose the <strong>MS-DOS (FAT)</strong> format and a size of 32 GB or more, and click <strong>Apply</strong>. macOS shrinks its own partition to make room.</li>'
                + partition_steps.replace('the partition you made for air/OS', 'the <code>AIROS</code> partition you made in macOS') +
                '<li>Choose <strong>Tools → Install EFI loader</strong> and pick the internal disk’s EFI partition (about 200 MB, named <code>EFI</code>). This puts the loader at <code>EFI/BOOT/BOOTX64.EFI</code>, a path macOS doesn’t use. If a Boot Camp installation of Windows already put a loader there, the Installer offers to rename it.</li>'
                '<li>Restart holding <kbd>Option</kbd>: <strong>EFI Boot</strong> starts air/OS and <strong>Macintosh HD</strong> starts macOS, which stays the default.</li></ol>'
                '<p>To remove air/OS later, delete its partition in macOS’s Disk Utility and let macOS take the space back.</p>'
                '<p><strong>The whole internal disk</strong> can be used too, with the whole-disk option above, as on the tested iMac. That erases macOS and its Recovery partition: macOS can then be reinstalled only through Internet Recovery (<kbd>⌥</kbd>+<kbd>⌘</kbd>+<kbd>R</kbd> at power-on).</p>')
    mac += step('mac-trouble', 8, 'If something goes wrong', '<ul class="checks">'
                '<li><strong>Startup Manager shows no EFI Boot.</strong> Write the stick again with <code>dd</code> and try another port. On a T2 Mac, check that external booting is allowed (step 3). A Mac with 32-bit EFI can’t start it.</li>'
                '<li><strong>The air/OS splash stays on screen, or the screen goes black.</strong> Check that the image is from 21 November 2026 or later. Then start again and press <kbd>Space</kbd> repeatedly as air/OS starts, to open its boot menu: choose <strong>Select safe mode options</strong> → <strong>Use fail-safe graphics driver</strong>, then <strong>Continue booting</strong>. To see where it stops, press <kbd>Esc</kbd> instead: air/OS shows its start-up messages, and a photo of the last lines helps a report.</li>'
                '<li><strong>The Installer says the partitions could not be formatted.</strong> The disk has 4 KiB sectors, like the 2017 iMac’s SSD: use an image from 21 November 2026 or later.</li>'
                '<li><strong>The keyboard or mouse doesn’t react in air/OS.</strong> Use wired USB ones, plugged into the Mac directly. On MacBooks from 2015 on and on T2 Macs, the built-in keyboard and trackpad never do.</li>'
                '<li><strong>No network.</strong> Use Ethernet, unless the Mac’s Wi-Fi chip is one that works (step 1).</li>'
                '<li><strong>Whatever happens, please tell us.</strong> ' + s.link(s.url('report/'), 'Report an issue') + ' with the model identifier, the graphics, how far it got and, if it reached the desktop, <code>/var/log/syslog</code>.</li></ul>')

    apple = apple_silicon(s, image_name, download, step)

    platforms = [
        ('pc', 'x86-64 PC', 'Intel and AMD desktops and laptops, UEFI or BIOS.', pc),
        ('arm64', 'ARM64 with UEFI', 'Radxa ROCK 5 ITX, Dragon Q8B and other UEFI machines.', a64),
        ('raspberry-pi', 'Raspberry Pi', 'Pi 4 and Pi 5, from one SD card.', pi),
        ('cubie-a7s', 'Cubie A7S', 'Radxa’s Allwinner A733 board, from an SD card.', cubie),
        ('intel-mac', 'Intel Mac', 'iMac, Mac mini, MacBook and Mac Pro with an Intel processor. Tested on a 2017 iMac.', mac),
        ('apple-silicon', 'Apple Silicon Mac', 'Macs with the M1 chip, next to macOS. Experimental; tested on a 2021 iMac.', apple),
    ]
    # Without JavaScript these are jump links and every guide is shown; site.js
    # turns them into tabs, as on the apps page.
    tabs = '<nav class="app-tabs platform-tabs" aria-label="Platforms" data-app-tabs>'
    tabs += ''.join(f'<a href="#{id}" data-tab="{id}"><strong>{label}</strong><span>{summary}</span></a>' for id, label, summary, _ in platforms)
    tabs += '</nav>'
    panels = ''.join(f'<section id="{id}" class="tab-panel install-panel">{body}</section>' for id, _, _, body in platforms)
    lead = 'Choose the computer you’re installing on. Each guide goes from the download to a system that starts on its own: writing the USB stick or SD card (or, on an Apple Silicon Mac, a partition), starting from it, and installing.'
    html = s.intro('Documentation · Installation', 'Install air/OS.', lead, wide=True)
    html += '<aside class="note"><strong>Before you start.</strong> air/OS is a development build: back up anything on the disk you install onto. Every image but the Apple Silicon one can be tried live before installing, and you can also run air/OS in a ' + s.link(s.url('docs/virtualization/'), 'virtual machine') + ' without touching a disk.</aside>'
    html += tabs + f'<div class="doc-layout no-toc"><div class="doc-body install-body">{panels}</div></div>'
    s.page('docs/install/', 'Installation', 'Install air/OS on an x86-64 PC, an ARM64 machine with UEFI, a Raspberry Pi 4 or 5, a Radxa Cubie A7S, an Intel Mac or an M1 Mac: writing the USB stick, SD card or partition, starting from it and installing.', html)


# ---------------------------------------------------------------- Apple silicon

# The image target CI publishes for Apple Silicon Macs (image-apple-* releases:
# airos-apple.img.xz, airos-apple-loader.efi and their .sha256 files). Until
# scripts/sync.py lists it, the snapshot has no such image and the guide says
# a download is coming; once it does, the download card appears by itself.
APPLE_TARGET = 'apple'
APPLE_LOADER = 'airos-apple-loader.efi'


def apple_silicon(s, image_name, download, step):
    """The Apple Silicon (M1) guide.

    Follows airos-works/haiku docs/apple-silicon/INSTALL.md and MACHINES.md
    (branch apple-generic, 25ba6db860, merging to master 2026-12-05); what
    works on the lab's iMac21,2 is STATUS.md's. Two routes: from macOS with the
    Asahi installer's "UEFI environment only" (untested on a Mac), and from
    Fedora Asahi Remix with a GRUB entry (how the lab iMac was installed, with
    the product image on 2026-12-04). Every step says which it is. Other M1
    Macs are "expected" in MACHINES.md, not run; later chips are declined by
    the loader."""
    tested = '<p class="step-state verified">Tested on the M1 iMac</p>'
    untested = '<p class="step-state untested">Untested: not yet done on a Mac</p>'
    report = s.link(s.url('report/'), 'report an issue')
    doc = lambda name, label: s.link(f'{s.github}/haiku/blob/master/docs/apple-silicon/{name}', label)
    utm = s.link(s.url('docs/virtualization/#utm'), 'UTM')

    def part(id, title, body):
        return f'<section class="guide" id="{id}"><h3>{title}</h3>{body}</section>'

    mac = ('<aside class="note caution"><strong>Experimental, and tested on one Mac.</strong> air/OS runs on a 24-inch iMac with the M1 chip from 2021, '
           'installed beside macOS on its internal SSD. macOS stays as it is, but the steps change the disk’s partitions: '
           '<strong>back up the Mac first</strong> (Time Machine), and never delete, resize or format the macOS partitions or the small ones beside them. '
           'Each step says whether it was tested on that iMac. air/OS uses the Asahi Linux project’s installer as any user does, but it is not an Asahi Linux product '
           'and they don’t support it: please ask us, not them, about anything to do with air/OS.</aside>')
    mac += '<div class="section-heading"><h2>A Mac with Apple silicon.</h2><span>M1 · beside macOS</span></div>'
    mac += ('<p class="section-lead">An Apple Silicon Mac starts only what Apple’s own boot loader accepts. The ' + s.link('https://asahilinux.org/', 'Asahi Linux ↗') + ' project’s installer '
            'sets that up from macOS: boot loaders (m1n1 and U-Boot) on a small partition of their own, which start air/OS’s loader, which starts air/OS from its partition. '
            'You can install air/OS from macOS alone, or from Fedora Asahi Remix if you have it. Only Macs with the M1 chip are supported so far.</p>')

    mac += ('<section class="guide" id="apple-tested"><h3>Tested: iMac (24-inch, M1, 2021)</h3>'
            '<p>The lab’s iMac21,2 has the M1 chip (four performance and four efficiency cores), 16 GB of memory, a 500 GB SSD and two Thunderbolt ports. '
            'air/OS starts on it by itself from its partition on the internal SSD, with every driver from the system image. ' + s.link(s.url('hardware/#imac-m1'), 'The M1 iMac on the hardware page →') + '</p>'
            + table(['Part', 'On the M1 iMac'], [
                ['Starting up', 'From Fedora Asahi Remix’s boot menu, which has an <strong>air/OS</strong> entry, or from a USB stick chosen at U-Boot’s prompt. The first start grows the file system into its partition and copies the Mac’s own firmware files.'],
                ['Internal SSD', 'air/OS runs from its own partition, reading at about 2.2 GB/s, with TRIM. It writes only inside that partition: macOS, its recovery system, the EFI partitions, other systems and the partition table are read-only to air/OS, and were checked unchanged.'],
                ['Display', 'The built-in 4.5K panel (4480 × 2520, 10 bits per colour) at 200 %, with brightness from the Screen preferences and the keyboard’s brightness keys. It runs at the one resolution the Mac set up.'],
                ['Graphics', 'The M1’s GPU through Mesa’s Asahi drivers: OpenGL 4.6, OpenGL ES 3.2 and Vulkan 1.4. GLTeapot draws about 2,500 frames per second; Summit composites pages and runs WebGL on the GPU (the WebGL Aquarium at 60 frames per second).'],
                ['Video', 'Hardware H.264 and HEVC decoding (8 bits per colour), used by MediaPlayer and airTime: airTime plays 4K video at 30 frames per second. HEVC Main 10 and VP9 are decoded by the processor.'],
                ['Wi-Fi', 'Joins WPA2 networks (tested on 5 GHz), about 280 Mbit/s up and 330–360 Mbit/s down, and the saved network again at start-up. The Mac’s own Wi-Fi firmware is copied from the EFI partition, where the Asahi installer put it: no Apple files are in the air/OS image.'],
                ['Bluetooth', 'Finds nearby devices; a Bluetooth mouse pairs and works.'],
                ['USB', 'Both Thunderbolt ports work as USB ports, with USB 3 speeds and hot plug, either way round: hubs, keyboards, mice, card readers and USB sticks. A USB 3 device already plugged in at start-up runs at USB 2 speed until it is plugged in again.'],
                ['Sound', 'The headphone jack plays; the three built-in microphones record. The built-in speakers are never used: without a model of how hot their coils get, driving them can damage them.'],
                ['Camera', 'The built-in 1080p camera, at up to 30 frames per second as the light allows, for any program that uses the Media Kit.'],
                ['Power', 'Sleep from the Deskbar, and waking with the power button or a key on a USB keyboard (about 3 W asleep). The processor’s speed follows the load (up to about 3 GHz), idle cores power down, and the power button brings up the shutdown window. Restart and shut down work.'],
                ['Also working', 'The clock, the fan and temperature sensors, the ambient light sensor (no automatic brightness yet) and the Neural Kit on the GPU.'],
                ['Not working yet', 'External displays and Thunderbolt devices. Ethernet starts, but no cable has been plugged in.'],
            ]) + '</section>')

    mac += step('apple-check', 1, 'Check your Mac', '<p>Choose <strong>Apple menu → About This Mac</strong>: it must say <strong>Chip: Apple M1</strong>. air/OS’s drivers take what differs between Macs from the description of the hardware the Mac hands over, not from what the iMac has, so the other M1 Macs are expected to work, but only the iMac has actually been run.</p>'
                     + table(['Mac', 'What to expect'], [
                         ['<strong>iMac (24-inch, M1, 2021)</strong>, two ports<br>iMac21,2', 'Tested: everything in the table above.'],
                         ['<strong>iMac (24-inch, M1, 2021)</strong>, four ports<br>iMac21,1', 'Expected to work as the tested iMac, untested. Its two USB-C ports without Thunderbolt don’t work yet: use the two Thunderbolt ports. Ethernet on models with the Ethernet power adapter is expected as on the tested iMac.'],
                         ['<strong>Mac mini (M1, 2020)</strong><br>Macmini9,1', 'Expected to work, untested. Connect the display to HDMI and switch it on before the Mac starts: air/OS uses the mode the Mac set up, and a display connected later stays dark. The two USB-A ports don’t work yet: use the two Thunderbolt ports. It has no microphones, camera or light sensor.'],
                         ['<strong>MacBook Air (M1, 2020)</strong>, <strong>MacBook Pro (13-inch, M1, 2020)</strong><br>MacBookAir10,1, MacBookPro17,1', 'Expected to work, untested, with gaps: the built-in keyboard and trackpad don’t work yet (bring a USB keyboard and mouse and a USB-C adapter), there is no battery gauge, closing the lid does nothing, the keyboard backlight and the Touch Bar stay dark, and the 720p camera’s colours are uncalibrated.'],
                         ['<strong>M1 Pro, M1 Max, M1 Ultra, M2 and later</strong>: MacBook Pro (14- and 16-inch), Mac Studio, and every Mac since 2022', 'Not supported yet. air/OS’s loader says so on the screen and goes back to the firmware after 30 seconds; nothing is changed. Run air/OS in ' + utm + ' instead.'],
                     ])
                     + '<p>On every M1 Mac, external displays and Thunderbolt devices don’t work yet, and the speakers are never used (the headphone jack is). ' + doc('MACHINES.md', 'Which Macs, and what works on each ↗') + '</p>'
                     + '<p>If you try one of the untested Macs, please ' + report + ' and say what worked too: the model identifier (<strong>System Information → Hardware</strong>), how far it got, and, if it reached the desktop, <code>/var/log/syslog</code>.</p>')

    mac += step('apple-need', 2, 'What you need', '<ul class="checks">'
                 '<li>An M1 Mac (step 1) with <strong>macOS 13.5 or later</strong> and an administrator account.</li>'
                 '<li><strong>About 30 GB of free space</strong> on the internal disk: 3 GB for the boot loaders’ partitions, the rest for air/OS (at least 4 GB; it grows to fill its partition).</li>'
                 '<li>An Internet connection on the Mac, for the Asahi installer.</li>'
                 '<li>On a MacBook, a USB keyboard and mouse on a USB-C adapter. On a Mac mini, a display on HDMI that is on when the Mac starts.</li>'
                 '<li>A current <strong>Time Machine backup</strong>.</li></ul>')

    asset, im = image_name(APPLE_TARGET)
    if asset:
        loader = next((a for a in im['assets'] if a['name'] == APPLE_LOADER), None)
        get = download(APPLE_TARGET, 'Apple Silicon image')
        if loader:
            get += f'<div class="install-download">{s.link(loader["browser_download_url"], "Download the loader ↓", "button")}<p class="meta"><code>{e(loader["name"])}</code></p></div>'
    else:
        get = ('<div class="install-download"><p><strong class="availability">A download is coming.</strong> There is no published Apple Silicon image yet. '
               'When the build service publishes one, it will appear here and on the ' + s.link(s.url('downloads/#system'), 'downloads page') + '.</p></div>')
    mac += step('apple-files', 3, 'Get the files', get +
                 '<p>An Apple Silicon release has two files, each with a <code>.sha256</code> file to check it:</p><ul class="checks">'
                 '<li><code>airos-apple.img.xz</code>: the system, a compressed image of one partition (a Be File System volume, 3 GiB unpacked). It isn’t written to a whole disk like the other air/OS images, but into a partition of its own, and grows to fill it at the first start.</li>'
                 f'<li><code>{APPLE_LOADER}</code>: air/OS’s boot loader, for the EFI system partition. Always use the loader from the same release as the image: an older loader may not be able to read a newer system.</li></ul>'
                 + pre('# macOS\nshasum -a 256 -c airos-apple.img.xz.sha256\nshasum -a 256 -c airos-apple-loader.efi.sha256\n\n# Linux\nsha256sum -c airos-apple.img.xz.sha256\nsha256sum -c airos-apple-loader.efi.sha256'))

    # ---- from macOS: INSTALL.md "Install from macOS", untested on a Mac
    mac += ('<h2 id="apple-macos">Install from macOS</h2>'
            '<p>All of these steps are done in macOS, in Terminal. This is the way for a Mac with only macOS on it. It hasn’t been done on a Mac yet: '
            'it is written from the tools’ documentation, and the parts that are air/OS’s own (the image, the loader, what air/OS may write) were tested the other way. If you have Fedora Asahi Remix already, '
            + s.link('#apple-fedora', 'install from Fedora') + ' instead, the tested way.</p>')
    mac += step('apple-uefi', 4, 'The boot loaders (Asahi installer)', untested +
                 '<p>Run the Asahi installer:</p>' + pre('curl https://alx.sh | sh') +
                 '<p>It asks for your password, then shows what is on your disk.</p><ol>'
                 '<li>If there is not enough free space, choose <kbd>r</kbd> (resize an existing partition) and shrink macOS so that at least 30 GB are free. Resizing can take a while.</li>'
                 '<li>Choose <kbd>f</kbd> (install an OS into free space).</li>'
                 '<li>From the list of systems choose <strong>UEFI environment only (m1n1 + U-Boot + ESP)</strong>.</li>'
                 '<li>Name it <code>air/OS</code> when asked.</li>'
                 '<li>Follow the installer’s instructions to the end: it shuts the Mac down, you start it while holding the power button, pick the new volume in the startup options and confirm the security settings it asks for in the recovery system. This doesn’t touch macOS.</li></ol>'
                 '<p>This leaves a 2.5 GB macOS volume named air/OS (the stub that starts the boot loaders), a 500 MB EFI partition after it with the boot loaders and the Mac’s firmware files, and the rest of the free space. It also gives the stub the macOS 13.5 system firmware, the version air/OS’s display, GPU and camera drivers are written for. Starting the new volume now ends at U-Boot’s prompt with nothing to start: that is expected until step 7.</p>')
    mac += step('apple-diskutil', 5, 'A partition for air/OS', untested +
                 '<p>List the disk:</p>' + pre('diskutil list disk0') +
                 '<p>Find the air/OS stub (an APFS container named air/OS) and the EFI partition right after it (named “EFI - AIROS” or similar); the free space follows. Note the EFI partition’s identifier, such as <code>disk0s5</code>, and make air/OS’s partition right after it, here 25 GB:</p>'
                 + pre('sudo diskutil addPartition disk0s5 %Linux% %noformat% 25g') +
                 '<p><code>disk0s5</code> is an example: use the identifier you found. This is the call the Asahi installer makes for Linux partitions: a partition without a name, unformatted. <code>diskutil list disk0</code> now shows it after the EFI partition; note its identifier, such as <code>disk0s6</code>. <strong>Check the identifier twice:</strong> the next step overwrites the partition you name, whatever it holds.</p>')
    mac += step('apple-dd', 6, 'The system into the partition', untested +
                 '<p>Unpack <code>airos-apple.img.xz</code> (double-click it in the Finder, or <code>xz -d airos-apple.img.xz</code> with <code>xz</code> from Homebrew) to get <code>airos-apple.img</code>, then copy it into the new partition (<code>rdisk</code> makes it fast):</p>'
                 + pre('sudo dd if=airos-apple.img of=/dev/rdisk0s6 bs=4m') +
                 '<p>air/OS writes to the internal disk only inside its own partition: one of the BFS type, named <code>airOS</code>, or holding a BFS file system, as this one now does. Everything else on the disk is read-only to air/OS (tested on the iMac).</p>')
    mac += step('apple-loader', 7, 'The loader onto the EFI partition', untested +
                 '<p>Mount the EFI partition from step 5 (<code>disk0s5</code> in the example) and find its name under <code>/Volumes</code>; it starts with “EFI” (below, <code>&lt;EFI&gt;</code>). It holds the folders <code>m1n1</code> and <code>vendorfw</code>: leave both as they are.</p>'
                 + pre('sudo diskutil mount disk0s5\nls /Volumes/') +
                 '<p>Copy the loader to where U-Boot looks for it, then unmount the partition:</p>'
                 + pre(f'sudo mkdir -p "/Volumes/<EFI>/EFI/BOOT"\nsudo cp {APPLE_LOADER} "/Volumes/<EFI>/EFI/BOOT/BOOTAA64.EFI"\ndiskutil unmount disk0s5') +
                 '<p>Only ever put the loader on <strong>this</strong> EFI partition, the one the installer made for air/OS. Other systems, such as Fedora Asahi Remix, keep their own loader at the same place on their own EFI partition.</p>')
    mac += step('apple-start', 8, 'Start air/OS', untested +
                 '<p>Shut the Mac down. Press and hold the power button until “Loading startup options” appears, choose <strong>air/OS</strong> and continue. The boot loaders start air/OS’s loader, which finds the system on its partition.</p>'
                 '<p>The first start takes longer: the file system grows into the partition, and air/OS copies the Mac’s Wi-Fi, Bluetooth, camera and light sensor files from the EFI partition (tested on the iMac). The desktop comes up at 200 % on the iMac’s panel; then join your Wi-Fi network from the network icon in the Deskbar or the Network preferences.</p>'
                 '<ul class="checks">'
                 '<li><strong>To start air/OS by default</strong>, choose it in macOS under <strong>System Settings → General → Startup Disk</strong>, or hold <kbd>Control</kbd> while you choose it in the startup options.</li>'
                 '<li><strong>To go back to macOS</strong>, choose it in the startup options.</li>'
                 '<li><strong>If the Mac starts another system</strong> installed with the Asahi installer: U-Boot tries the EFI partitions in disk order, and one earlier on the disk with its own loader comes first. Stop U-Boot’s countdown with a key (a USB keyboard on a USB-C port) and choose air/OS’s loader by hand: <code>bootflow scan -l</code> lists them, then <code>bootflow select &lt;number&gt;</code> and <code>bootflow boot</code>.</li></ul>')

    # ---- from Fedora: INSTALL.md "Install from Linux", tested on the lab iMac
    mac += ('<h2 id="apple-fedora">Or install from Fedora Asahi Remix</h2>'
            '<p>This is how the tested iMac was installed: the released image and loader were installed this way on 4 December 2026 and started on their own. '
            'It needs ' + s.link('https://asahilinux.org/fedora/', 'Fedora Asahi Remix ↗') + ' installed with the Asahi installer (the same <code>curl https://alx.sh | sh</code>, choosing Fedora), with free space left beside it. '
            'Steps 4 to 7 here replace steps 4 to 8 above.</p>')
    mac += step('apple-partition', 4, 'The partition', tested +
                 '<p>In a terminal in Fedora, look at the internal SSD, <code>/dev/nvme0n1</code>. Its partitions are listed with their first and last sectors; the free space is a gap between them or after the last one (the disk has 4096-byte sectors).</p>'
                 + pre('sudo dnf install gdisk\nsudo sgdisk -p /dev/nvme0n1') +
                 '<p>Make a partition named <code>airOS</code> over the free area, with its first and last sector, then check that it is there, with the size you expect:</p>'
                 + pre('sudo sgdisk -n 0:<first>:<last> -c 0:airOS /dev/nvme0n1\nsudo partprobe /dev/nvme0n1\nlsblk -o NAME,SIZE,PARTLABEL /dev/nvme0n1') +
                 '<p>Don’t change, move or renumber anything else.</p>')
    mac += step('apple-fedora-dd', 5, 'The system', tested +
                 pre('xz -dc airos-apple.img.xz | sudo dd of=/dev/disk/by-partlabel/airOS bs=4M conv=fsync status=progress') +
                 '<p><code>/dev/disk/by-partlabel/airOS</code> is the partition you just made, by its name. Never write to <code>/dev/nvme0n1</code> itself: that is the whole disk, macOS included.</p>')
    mac += step('apple-grub', 6, 'The loader and a boot menu entry', tested +
                 '<p>Copy the loader into a folder of its own on Fedora’s EFI partition, and note that partition’s UUID:</p>'
                 + pre(f'sudo mkdir -p /boot/efi/EFI/airos\nsudo cp {APPLE_LOADER} /boot/efi/EFI/airos/haiku_loader.efi\nfindmnt -no UUID /boot/efi') +
                 '<p>Add this entry at the end of <code>/etc/grub.d/40_custom</code> (for example with <code>sudo nano /etc/grub.d/40_custom</code>), with the UUID that <code>findmnt</code> printed, such as <code>1A2B-3C4D</code>, then write the boot menu again:</p>'
                 + pre('menuentry "air/OS" --id airos {\n\tinsmod part_gpt\n\tinsmod fat\n\tinsmod chain\n\tsearch --no-floppy --fs-uuid --set=root <UUID of the EFI partition>\n\tchainloader /EFI/airos/haiku_loader.efi\n}')
                 + pre('sudo grub2-mkconfig -o /boot/grub2/grub.cfg') +
                 '<p>Copy the loader again with every new image.</p>')
    mac += step('apple-grub-start', 7, 'Start air/OS', tested +
                 '<p>Choose <strong>air/OS</strong> in the boot menu, or choose it once from Fedora and restart:</p>'
                 + pre('sudo grub2-reboot airos && sudo systemctl reboot') +
                 '<ul class="checks">'
                 '<li><strong>Restarting</strong> air/OS starts the Mac again from the beginning, and the boot menu then starts its default, Fedora.</li>'
                 '<li><strong>To choose at every start</strong>, have Fedora always show its boot menu: <code>sudo grub2-editenv - unset menu_auto_hide</code> (untested).</li>'
                 '<li><strong>After Shut Down</strong> the Mac stays off until you press its power button.</li></ul>'
                 '<p>The tested iMac’s m1n1 is the lab’s own build of Fedora’s version, which waits longer for a cable to the lab’s test computer; GRUB, U-Boot and the air/OS side are as described here. A stock Fedora Asahi Remix is expected to behave the same, but that exact combination hasn’t been run.</p>')

    # ---- the rest
    mac += part('apple-usb', 'Try it from a USB stick', tested +
                '<p>U-Boot also starts air/OS from a USB stick with two partitions: an EFI partition with the loader, and one with the image. It can use the Thunderbolt ports only. It tries USB <strong>last</strong>, after every EFI partition of the internal disk with a loader: with Fedora Asahi Remix installed, the Mac still starts Fedora with the stick in (tested). Stop U-Boot’s countdown with a key, then <code>bootflow scan -l</code> lists the choices (the stick’s has the <code>usb_mass_storage</code> device), <code>bootflow select &lt;number&gt;</code> and <code>bootflow boot</code> start it (tested). With only the boot loaders of step 4 and no loader on their EFI partition yet, U-Boot should start the stick by itself (untested).</p>'
                '<p>From Linux, with the stick at <code>/dev/sdX</code> (everything on it is lost):</p>'
                + pre('xz -dk airos-apple.img.xz\nsize=$(stat -c %s airos-apple.img)\nsudo sfdisk /dev/sdX <<EOF\nlabel: gpt\nstart=2048, size=131072, type=C12A7328-F81F-11D2-BA4B-00A0C93EC93B, name="EFI"\nstart=133120, size=$((size / 512)), type=42465331-3BA3-10F1-802A-4861696B7521, name="airOS"\nEOF\nsudo mkfs.vfat -F 32 /dev/sdX1\nsudo mount /dev/sdX1 /mnt && sudo mkdir -p /mnt/EFI/BOOT\nsudo cp airos-apple-loader.efi /mnt/EFI/BOOT/BOOTAA64.EFI && sudo umount /mnt\nsudo dd if=airos-apple.img of=/dev/sdX2 bs=4M conv=fsync')
                + '<p>air/OS’s own Installer can’t install onto an Apple Silicon Mac yet: making the partition and putting the loader on the EFI partition are writes outside air/OS’s own partition, which air/OS refuses on purpose to protect macOS. They are done from macOS or Linux, as above.</p>')

    mac += part('apple-keep', 'Keep the Mac able to start', '<p>macOS always starts with a long press of the power button, whatever state the other systems are in: nothing here touches Apple’s boot loader or its recovery system. The boot loaders the Asahi installer added are removed, and with them air/OS, by:</p><ul class="checks">'
                '<li>Deleting, resizing or erasing partitions in macOS’s Disk Utility.</li>'
                '<li><strong>Erase All Content and Settings</strong> in macOS.</li>'
                '<li>Setting <strong>Full Security</strong> in the Startup Security Utility.</li></ul>')

    mac += part('apple-remove', 'Removing air/OS', untested +
                '<p><strong>Installed from macOS:</strong> remove air/OS’s partition, the EFI partition and the stub the Asahi installer made, then give the space back to macOS, with the identifiers from <code>diskutil list disk0</code> (the examples above):</p>'
                + pre('sudo diskutil eraseVolume free free disk0s6\nsudo diskutil eraseVolume free free disk0s5\nsudo diskutil apfs deleteContainer <the air/OS stub\'s container>\nsudo diskutil apfs resizeContainer <macOS\'s container> 0') +
                '<p><strong>Installed from Fedora:</strong> delete the entry from <code>/etc/grub.d/40_custom</code>, run <code>grub2-mkconfig</code> again, and delete the <code>airOS</code> partition. The ' + s.link('https://asahilinux.org/docs/', 'Asahi documentation ↗') + ' describes removing what its installer made, under “Deleting an install”.</p>')

    mac += part('apple-trouble', 'If something goes wrong', '<ul class="checks">'
                '<li><strong>The Mac starts U-Boot and stops there.</strong> The loader isn’t at <code>EFI/BOOT/BOOTAA64.EFI</code> on the stub’s own EFI partition (step 7 from macOS).</li>'
                '<li><strong>The Mac starts another system.</strong> An EFI partition earlier on the disk has its own loader: choose air/OS’s at U-Boot’s prompt (step 8 from macOS).</li>'
                '<li><strong>The screen says “This Mac (…) is not supported by air/OS yet”.</strong> The Mac doesn’t have an M1 (step 1). After 30 seconds the loader returns to U-Boot.</li>'
                '<li><strong>air/OS’s loader shows its boot menu and finds no system.</strong> The image isn’t in the partition, or the loader is older than the image: copy both from the same release.</li>'
                '<li><strong>No Wi-Fi or Bluetooth.</strong> air/OS takes the Mac’s firmware files from the EFI partition the start came through (the <code>vendorfw</code> folder the Asahi installer made; Fedora’s EFI partition has it too). If it is missing, the Asahi installer can repair the installation.</li>'
                '<li><strong>A MacBook’s keyboard or trackpad doesn’t work.</strong> Not supported yet: use a USB keyboard and mouse.</li>'
                '<li><strong>Whatever happens, please tell us, not the Asahi Linux project.</strong> ' + s.link(s.url('report/'), 'Report an issue') + ' with the Mac’s model and the file <code>airos-loader.log</code>, which the loader writes onto the EFI partition it started from, or <code>/var/log/syslog</code> if air/OS reached the desktop.</li></ul>'
                '<p>The full guide, ' + doc('INSTALL.md', 'Installing air/OS on a Mac with Apple M1 ↗') + ', and the ' + doc('STATUS.md', 'state of the port, part by part, with the evidence ↗') + ' are in the source tree.</p>')
    return mac


GITHUB_SUMMIT_DOC = ''


def build(page, url, link, intro, root, github):
    global GITHUB_SUMMIT_DOC
    GITHUB_SUMMIT_DOC = github + '/summit/blob/main/docs/speech-recognition.md'
    s = Site(page, url, link, intro, root, github)
    overview(s)
    kit_differences(s)
    neural_guide(s)
    neural_reference(s)
    neural_examples(s)
    installation(s)
    virtualization(s)
