---
title: JavaScript
description: The @intomind/sdk package for the IntoMind One: connect from a web page over Web Bluetooth, stream, send commands, drive several devices, run experiments, train and run your own head, decode the protocol in Node, and read, analyze and export recordings.
url: https://docs.intomind.com/javascript.html
---

# JavaScript

The `@intomind/sdk` package connects a web page to an IntoMind One over Web Bluetooth, with nothing for the user to install. It is written in TypeScript and also decodes the protocol in Node.

```sh
npm install @intomind/sdk
```

## Try it

With an IntoMind One switched on and unplugged, and a browser that has [Web Bluetooth](#browsers), you can connect to it from this page. Nothing is recorded, and nothing leaves your browser.

## Connect and stream

```ts
import { requestAndConnect } from "@intomind/sdk";

document.querySelector("#connect")?.addEventListener("click", async () => {
  const link = await requestAndConnect();              // the browser lists the devices nearby

  link.on((event) => {
    if (event.type === "samples") {
      const batch = event.batch;
      for (let row = 0; row < batch.rows; row++) {
        const uv = batch.microvolts(row, 0, link.info);  // channel 1, in microvolts
      }
    } else if (event.type === "gap") {
      console.log("lost", event.gap.samplesLost);        // null when the device restarted its count
    }
  });

  const answer = await link.request(link.session.startStream());
  if (!answer.ok) console.log("refused:", answer.statusName);
});
```

`requestAndConnect` must run from a click, on a page served over HTTPS or from `localhost`. The first connection pairs the device. `link.info` is what the device reported when it connected, and scaling a sample to microvolts needs it. Each batch carries the index and device time of its first sample, and a gap is announced before the batch that follows it.

Every batch says whether lead-off detection was running, in `batch.leadoffActive`, and from which row its lead-off bits are a judgment of contact, in `batch.judgedFrom`, which `batch.leadoffJudged(row)` answers for one row. It says both because a lead-off byte of zero is an attached electrode only where detection was running and the bits are a judgment. On the IntoMind One from firmware 1.4.6, the rows of a stream the session started with detection on are not judged until the device's first lead-off judgment of the stream. That comes 0.512 seconds after the stream starts, or later where samples were lost before then, since a sample the device loses starts its 0.512 seconds over. On firmware 1.4.6 the session counts that time itself. From firmware 1.4.7 the device says in each packet whether its bits are a judgment, and the session goes by what it says, in any stream, since the judgment can also come later, when the device has to start its 0.512 seconds over for a reason of its own, which the session cannot see. Every row of a batch carries its packet's bits, so `judgedFrom` is 0 or the batch's length. While detection is on, the device samples at gain 1, and `batch.microvolts` scales each sample by the gain its batch carries.

A program hears that a link dropped through the `onDisconnect` it gives when connecting. Nothing connects again by itself: `link.connect()` connects the same connection again, with its session and its listeners kept, and starts nothing on the device. Before it subscribes to each characteristic the device notifies on, the connection ends any subscription the browser still holds to it, so a device that restarted or dropped out is heard again once it is connected again.

```ts
import { requestAndConnect } from "@intomind/sdk";

const link = await requestAndConnect({ onDisconnect: () => console.log("the link dropped") });   // hears every drop
link.onUsbStop = (connection) => console.log("USB was plugged in, so the stream ended");       // called each time USB power ends a stream
await link.connect();                                   // the same connection again, its listeners and session kept
```

## Events

| Event | Carries |
|---|---|
| `samples` | samples, with `microvolts(row, channel, info)`, the first sample's index and device time, and whether the device generated them |
| `gap` | how many samples were lost, or `null` when the device restarted its count |
| `status` | battery, charger, whether USB is plugged in, and whether the device is streaming |
| `answer` | the device's answer to a command |
| `prediction` | a head's outputs for one window |
| `duplicate` | a packet that arrived twice and was dropped, because another program is listening to the device |

## Commands

`link.request` sends a command and waits for the device's answer. A command for something the device does not report is refused before it is sent. When the device does not answer in time, to a control request, an exchange with its update service, or a progress check asked for the last time, the package throws `Unanswered`. It is not a `SessionError`, so it is told apart from a refusal, a link that is down, or a write the system turned away, each of which keeps its own class, and its message says what went unanswered.

```ts
import { protocol as P } from "@intomind/sdk";

const s = link.session;
await link.request(s.setRate(250));                     // refused while streaming
await link.request(s.setIndicator("verbose"));          // "silent", "reserved" or "verbose"
await link.request(s.identify(5));                      // the status light winks for five seconds
await link.request(s.setName("Ada", "Blue"));           // "Ada's Blue IntoMind One"
await link.request(s.setPipeline([P.highpass(0.5), ...P.mainsBands(60, 500), P.lowpass()], 500));
await link.request(s.setMode("synthetic"));             // the generated signal, at 500 per second
```

A stream started while USB is plugged in answers status 7: the device does not stream from its electrodes on USB power.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact: its lead-off detection does not work, and every electrode reads off whether it touches skin or not. On such a device `setLeadoff(true)`, on a connection or on its session, is refused with a `SessionError` before anything is sent to the device. Its message ends in words that name the device's own version: "This device's firmware (1.4.5) cannot check electrode contact. Update it to 1.4.6 or later." `setLeadoff(false)` is not refused. The `leadoff` control of `link.session.profile()` then has `supported` false and `options` `[false]`, and carries that sentence under `why`, for an application to show in place of a contact check.

## Run your own head

Train a head in [Python](https://docs.intomind.com/python.html#the-model) or with this package, as shown below, then upload it from a page.

```ts
import { Transfer } from "@intomind/sdk";

const transfer = Transfer.head(link.session, 2, blob);   // slot 2: slot 1 holds the open sex head
await link.transfer(transfer, blob, ({ taken, total }) => console.log(`${taken} of ${total}`));
await link.request(link.session.selectHead(2));
await link.request(link.session.setPredictions(true));
```

A slot is a whole number from 0 to 255. `Transfer.head`, `link.uploadHead`, and the connection's and the session's `selectHead` and `removeHead` refuse any other with `Invalid` before anything is sent.

A browser does not say how large a write its link carries, so `link.transfer` starts at 244 bytes. When the browser refuses a write while the link is up, or a progress check shows the data is not arriving whole, the device is told to drop what it holds. The file then starts again at 101 bytes, and then at 20. The progress callback hears the device's count after each progress check that finds the device holding what was sent, and when the file starts again, so the count goes back to where the device is. Only when 20 fails too does the transfer end in its error. A later transfer on the same connection starts at the size the last one finished at. A transfer that stops while the link is up tells the device to drop what it holds, with ABORT, and waits up to five seconds for its answer before it throws.

A program that drives a `Transfer` itself tells it the largest write its system reports, where above 20, with `limitWrites(n)`, and a data write the system refused with `writeRefused()`. A link that goes down while the file starts again ends the transfer in the write's own error, or in `smallerBecause` where a progress check stopped the larger size. `largestWrite` is the size a later transfer on the same connection is given.

A transfer's errors are in the Python library's words. A refused request says what was asked, as in "the device refused to start the transfer: busy". A finish the device refuses with a status and no verdict throws `Refused` with that status. A checksum that still does not match at the smallest size says, for example, "the device's checksum over 4096 bytes is 0x1a2b3c4d and ours is 0x0badf00d".

Firmware and model weights, which IntoMind signs, go the same way with `Transfer.app` and `Transfer.weights`. `await link.activate()` then puts the verified image in force, as the Python library's `activate` does. It waits five seconds for the device's answer and resolves only on an answer of ok. It throws `Refused` with the device's status when the device refuses, and `Unanswered` when no answer comes in that time, a link that drops first among them.

The package trains a head as the Python library does, from the embeddings the device sends, and scores it the same way.

```ts
import { blockedFolds, trainHead } from "@intomind/sdk/model";

const windows = await link.collectEmbeddings(60);                   // while streaming: 60 windows, at least 4 minutes at a model interval of 0
const labels = windows.map((_w, i) => (i < 30 ? 0 : 1));            // the first half one state, the rest the other
const rows = windows.map((w) => w.embedding ?? []);                 // every window carries one: the form asked for was "window"
const encoderId = windows[0]?.encoderId ?? null;                   // the encoder the windows came from
const head = trainHead(rows, labels, { name: "focus", encoderId });
const score = blockedFolds(rows, labels);                           // on windows it never saw, or null with too few
await link.uploadHead(head, 2, { select: true });
```

`blockedFolds` takes one label for each window, a whole number from 0 to one less than the number of states, for two states or more. It scores a head for two states by whether its one output is above one half, and a head for more states, which has one output for each, by which output is largest. The `head_training` experiment collects the windows, labels them, trains a head and scores it in one run, as in [Python](https://docs.intomind.com/python.html#head-training), with the same `pair`, `reps` and `rep_length`. It also has the same `states`, your own states one to a line as the name, a bar and the cue words, when `pair` is `own`. It refuses before anything is sent what the library refuses, fewer `reps` than states and a `rep_length` below 1 among them. The run puts no head on the device. Its `saved` message carries the head, as hex, with its score, or says in `no_head` why there is none, for the reasons and in the words [Python](https://docs.intomind.com/python.html#head-training) gives. Its `training` holds the labeled windows as the text the Python library writes to `name.training.json`, or null where no window was kept, and the package writes no file of it. `link.uploadHead` puts a head in the slot you choose.

## Browsers

Web Bluetooth is in Chrome on Windows, macOS, ChromeOS and Android, and in Edge and Opera on Windows and macOS. On Linux, Chrome needs `chrome://flags/#enable-web-bluetooth` turned on. Safari and Firefox do not have it, and neither does any browser on an iPhone or iPad.

## Node

Node has no Web Bluetooth, but everything except the connection works there. Pass the session the bytes your Bluetooth library receives, and write the bytes it returns.

```ts
import { Session, FILL } from "@intomind/sdk";

const session = new Session();
session.onDeviceInfo(deviceInfoBytes);                  // read from the Device Info characteristic
for (const event of session.onNotification(FILL.EEG_DATA, notificationBytes)) {
  // the same events as in a browser
}
const command = session.startStream();                  // write command.bytes to its characteristic
```

The package is tested against the protocol's conformance vectors, which the device's firmware generates from the code it runs.

## Record

The session records as the Python library records: the samples, the manifest, the markers and the checksums, in the same files, with the same manifest. The checksums are written last, so a run that dies on the way is never taken for a whole recording. Its clock is the Python library's too. `link.timeSync()` reads both of your computer's clocks either side of each exchange, and the session fits the device's time against the clock that never steps and holds the fit still while the device streams, so a recording's times never jump.

```ts
for (let i = 0; i < 5; i++) await link.timeSync();   // a few exchanges before the stream

link.session.armRecorder();
await link.request(link.session.resetEpoch());
await link.request(link.session.startStream());
// the batches arrive as in Connect and stream
await link.request(link.session.stopStream());

const saved = link.session.saveRecording("my-recording", {}, { extra: { experiment: "my-experiment" } });
// saved.files holds each file's name and bytes: the npz, the manifest and the checksums
```

The second argument declares what no code can discover: the adapter that carried the samples, facts about the hardware such as the mains frequency, and where the electrodes were put. What is not declared is written as unknown. A recording made here names the JavaScript package as the software that made it. Everything else is the file the Python library writes from the same session.

In Node, give each time exchange both clocks yourself, read with `hostClocks()` from `@intomind/sdk/capture` either side of it, to `session.onTimeSyncClocks(answer, before, after)`. `writeRecording(defaultDir(), saved)` from `@intomind/sdk/capture/node` puts the files in the folder the Python library uses.

## Several devices

A `DaisyChain` is this package's counterpart of the Python library's `Session`. It holds the devices a person picked, in the order connected, and places every one on the chain's one reference point. So two devices' samples taken at the same moment carry the same host time, to within the round trips of each device's clock exchanges.

```ts
import { DaisyChain, requestDevice } from "@intomind/sdk";

const chain = new DaisyChain();
document.querySelector("#add")?.addEventListener("click", async () => {
  await chain.connect(await requestDevice());           // one more device, beside the others
});
```

```ts
import { Connection, experiments } from "@intomind/sdk";

const show = (message: experiments.Message) => console.log(message);   // hears what a run says
const [first, second, third] = chain.devices;
if (!first || !second || !third) throw new Error("connect three devices first");
for (const device of chain.devices) if (device instanceof Connection) await device.calibrateClock();

const parts: Uint8Array[] = [];
const stop = chain.recordTo((chunk) => parts.push(chunk));   // every device's samples, the file record_to writes in Python
await chain.startAll();
// ...
await chain.stopAll();
stop();                                                       // stops writing

const names = await chain.run("berger", { block: 20, reps: 8, settle: 3 }, show,
                              { cfgs: [{ subject_id: "S01" }, { subject_id: "S02" }, { subject_id: "S03" }] });

const rest = new experiments.RunCtx(show);                    // two runs at once, each with its own Stop and markers
const work = new experiments.RunCtx(show);
const saved = (await Promise.all([
  chain.run("baseline", { seconds: 60 }, show, { devices: first, ctx: rest }),
  chain.run("record", { max_seconds: 600, markers: "start,end" }, show, { devices: [second, third], ctx: work }),
])).flat();
// work.stop.set() ends the second run alone

await chain.disconnect(third);                                // the others carry on
```

`run` runs any registered experiment, the package's or your own, on the devices named, one device or any collection of them, or on every device of the chain when none is named. It gives back the name of every recording it saved. `recordTo` hands the samples of every device `startAll` starts to `write`, in the columns the Python library's `record_to` writes, and gives back the function that stops writing. Before any device starts, `startAll` refuses a device with more channels than the header names. `disconnect` lets one device go while the others carry on. It calls that device's own `disconnect()`, which first asks the device to end the link. From firmware 1.4.7 the device does, so it is free at once for another computer. Older firmware does not know the request, and the connection lets go of the link itself. What a step does to a device, what a run and a step refuse, and what each device's setup in `cfgs` is are the Python library's, under its [experiments](https://docs.intomind.com/python.html#experiments). JavaScript cannot end a promise from outside, so a step that fails does not end the others beside it as a Python task group does. The experiment's own code ends them by setting the run's Stop, `ctx.stop.set()`, and each saves what it recorded.

## Experiments and analyses

An experiment's function is handed the device itself on a run of one device and a new array of the devices, in the order named, on a run of several, then `emit`, its parameters and `ctx`. It gives back the names of the recordings it made. Every experiment of the package's takes one device or several, so yours can hand groups of them on, in turn or at the same time, passing on the `emit` and `ctx` it was handed.

```ts
import { experiments } from "@intomind/sdk";

const berger = experiments.REGISTRY.get("berger")!.fn;
const baseline = experiments.REGISTRY.get("baseline")!.fn;
experiments.experiment("groups", "Alpha blocking on two devices beside a resting group.",
  [{ name: "block", type: "number", default: 20 }, { name: "reps", type: "number", default: 8 },
   { name: "settle", type: "number", default: 3 }, { name: "seconds", type: "number", default: 60 },
   ...experiments.TONE_PARAMS],
  async (dev, emit, p, ctx) => {
    const all = Array.isArray(dev) ? dev : [dev];                          // a run of one device hands the device itself
    const rest = all.slice(2);                                             // the resting group, none on a run of one or two
    const [x, y] = await Promise.all([berger(all.slice(0, 2), emit, p, ctx), rest.length > 0 ? baseline(rest, emit, p, ctx) : []]);
    return [...x, ...y];
  });
```

An experiment of your own that cues trials, one cue a trial with a rest before each, is built from `experiments.cuedTrials`, the step the package's blink and jaw clench experiments use. `experiments.label(ctx, prefix)` names its recording as the package's experiments name theirs. The name is the prefix, the bias mode the run's setup gives under `bias`, `g` and the gain, and the local date and time as `YYYYMMDD-HHMMSS`, joined by underscores, with `na` for a bias mode or a gain the setup does not give. The trials run in the order given, which the recording keeps as `order`, so shuffle them first with a fixed seed of your own.

```ts
import { capture, experiments } from "@intomind/sdk";

experiments.experiment(
  "my_protocol",
  "One line describing what it measures.",
  [
    { name: "trials", type: "number", default: 20 },
    { name: "hold_s", type: "number", default: 2.0 },
    { name: "note", type: "text", default: "" },
    ...experiments.TONE_PARAMS,
  ],
  async (dev, emit, p, ctx) => {
    const conds = Array.from({ length: Math.floor(Number(p.trials) / 2) }, () => ["go", "sham"]).flat();
    shuffle(conds, 1234);                    // your own shuffle, with a fixed seed, so the order can be told again
    return experiments.cuedTrials(dev, emit, p, ctx, {
      label: experiments.label(ctx, "my"),
      conds,
      texts: { go: "Do the thing", sham: "Stay still" },
      restText: "Rest",
      holdS: Number(p.hold_s),
      restS: 3.0,
      intro: "My protocol. Do the thing when told, rest when told.",
      extra: capture.fromPlain({ experiment: "my_protocol" }),
    });
  },
  { prereg: { name: "my_protocol", window_s: 1.0, min_ratio: 5.0 } },
);
```

`analysis.ANALYSES` holds every analysis by name, the package's own and any you add, and the Command Center runs one on each selected recording separately. One registered with `several: true` is handed the list of the selected recordings' labels instead and runs once on all of them. `analysis.events` places a recording's cues on the same timeline as its samples: each event's `host_time` is the aligned instant where the event could be aligned, and otherwise the time it was stamped with, with `aligned` false. `analysis.inputs` does the same for the controller events a recording has beside it, when it has any. The package's own analyses are the library's, with the same parameters, each with the same type and range in its entry's `params`, and the same report, key for key, at the same `analysis_version`, 16. They take every spectrum as [Python](https://docs.intomind.com/python.html#analyses) says, never across a gap or a break, and give null for a number they cannot compute, as the library gives None. They refuse a recording or a setting the library refuses, in the same order and in the library's words, with a `CaptureError`. Such a refusal writes a value a program passed as JavaScript writes it, such as `null`, `true`, `NaN`, `Infinity`, `"text"`, `[1]` and `{"a": 1}`.

```ts
import { analysis, capture } from "@intomind/sdk";

const cues = analysis.events(recordings, "berger_20260101-102030");       // on the same timeline as the samples
const presses = analysis.inputs(recordings, "berger_20260101-102030");    // a controller's events, when the recording has them

analysis.ANALYSES.set("cue_count", {
  fn: (recordings: capture.Collection, labels: readonly string[]) =>
    capture.fromPlain({ cues: labels.map((label) => analysis.events(recordings, label).length) }),
  needsEvents: true, doc: "How many cues each recording holds.", params: [], several: true,
});
```

The results of `saccade`, `blink` and `jaw` count the trials they left out in `left_out`, as [Python](https://docs.intomind.com/python.html#analyses) says. It has an entry for each condition the recording holds a cue of, each with the counts `gap_inside`, `gap_nearby` and `outside_recording`. A condition of `saccade` or `blink` whose trials were all left out is not among the result's `conditions`, and its count is in `left_out` all the same. `capture.toPlain` gives a result as plain JavaScript, so for a `blink` result, `result.left_out.blink.gap_nearby` is how many blink trials were left out for lying within the high-pass's settle time of a gap or a break.

## Recordings and exports

`@intomind/sdk/capture` reads the recordings the Command Center and the Python library make, and exports them in the same six formats, with the same rules and the same summary. A BDF, EDF, CSV or TSV file exported here is the same file, byte for byte, as one exported from Python, and an NPZ or MATLAB file holds the same arrays. It reads and writes bytes, so it runs in a browser, with the files from a file picker or a download.

```ts
import { Collection, exportRecording } from "@intomind/sdk/capture";

const recordings = new Collection(files);                        // file name -> bytes
const bdf = exportRecording(recordings, "my-recording", "bdf");  // also "edf", "npz", "csv", "tsv" and "mat"
// bdf.bytes is the file, and bdf.summary what the Python library reports for it
```

Lead-off is in every format, and only where the recording says detection was running and the lead-off bits are a judgment of contact. CSV and TSV add a `chN_leadoff` column for each channel the lead-off covers, an IntoMind device's first eight channels, or all of them where it has fewer. Each holds 1 where the electrode was off, 0 where it was attached, and empty where nothing was checking. A recording in which contact was checked nowhere has no such column. Every export reports in `contact` whether contact was checked.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact, as [Commands](#commands) says. Where its detection is on all the same, as another program can leave it, no row of its batches with detection on is a judgment of contact. Its recording then marks every sample sent with detection on as not judged in `leadoff_judged`. A recording from that firmware that holds no `leadoff_judged` is read the same way, from the firmware its manifest names, and the recording `Collection.load` gives says so in `repairs`. No export of a recording made on that firmware calls an electrode off: `contact` reports "not checked", CSV and TSV have no lead-off column, and BDF and EDF carry no lead-off label.

In Node, `@intomind/sdk/capture/node` reads a folder and writes the export where the Python library would.

```ts
import { defaultDir, exportToFile, openCollection } from "@intomind/sdk/capture/node";

const summary = exportToFile(defaultDir(), "my-recording", "bdf");  // the folder the Python library uses
const recording = openCollection().load("my-recording");            // refused if its checksums do not match
```

A recording one of whose samples carries no verdict on contact holds `leadoff_judged`, which a `Recording` gives as `leadoffJudged`, and the session's recordings hold it as the Python library's do. What every file holds and promises is on [Recordings and files](https://docs.intomind.com/files.html).

## License

Free software under the GNU Affero General Public License, version 3. For a commercial license, write to contact@intomind.com.
