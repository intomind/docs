---
title: Python
description: The intomind Python library for the IntoMind One: install, connect one device or several, stream, run experiments, set up the device, collect embeddings, train and run heads, read recordings, export, and analyze.
url: https://docs.intomind.com/python.html
---

# Python

The `intomind` package is the Python library for the IntoMind One. It connects to one device or several, streams their signal, runs experiments on them, and reads, exports and analyzes recordings. The [Command Center](https://docs.intomind.com/command-center.html) is built on it.

```sh
pip install 'intomind[analysis]'
```

It needs Python 3.11 or newer. The `analysis` extra installs SciPy, which reading recordings, exporting and the analyses need. For MATLAB export, install `'intomind[analysis,mat]'`.

```python
import asyncio

from intomind.client import display_names, scan
from intomind.session import Session


async def main():
    found = await scan()                       # every device that answered
    names = display_names(found)               # address to name, numbered when two share one
    device = next(d for d in found if names[d.address] == "Ada's IntoMind One")

    session = Session()
    await session.connect(device)              # only the device you picked
    device = session.devices[0]

    device.on_sample = lambda dev, sample: print(sample.index, sample.uv)
    await device.start()
    await asyncio.sleep(5)
    await device.stop()
    await session.close()


asyncio.run(main())
```

Each sample carries the device's index (`sample.index`), the device time at which it was converted (`sample.device_time`), that time on your computer's clock (`sample.host_time`), and one value per channel in microvolts (`sample.uv`).

The first connection pairs the device with your computer, and later connections reuse the pairing. On Linux the library answers the pairing request itself, so no settings window is needed and a computer without a screen works. If a connection fails because the link could not be secured, the error says what to do.

## Several devices

A `Session` holds every device you connect, in the order connected, and places all of them on one reference point. So two devices' samples taken at the same moment carry the same host time, to within the round trips of each device's clock exchanges.

```python
from intomind.client import display_names, scan
from intomind.session import Session

found = await scan()
names = display_names(found)
picked = [d for d in found if names[d.address] in ("Ada's IntoMind One", "Ada's Blue IntoMind One")]

session = Session()
await session.connect(*picked)                 # only the devices you picked
first, second = session.devices

stop = session.record_to("together.csv")       # every device's samples, as they arrive
await session.start_all()
await asyncio.sleep(60)
await session.disconnect(second)               # the first streams on, into the file too
await asyncio.sleep(60)
await session.stop_all()
stop()                                         # stops writing and closes the file
await session.close()
```

The file has one row per sample, with the last four characters of its device's id. It has as many channel columns as the connected device with the most channels has, so a device with fewer channels leaves the columns it lacks empty. The channel columns are headed in microvolts. `record_to` gives back the function that stops writing. Before any device starts, `start_all` refuses by name a device with more channels than the header names.

The library hands every sample to its own consumers, this file and any recording among them, before any callback a program sets, so neither depends on `on_sample`. A program that sets or replaces `on_sample` during a run takes no sample away from the recording, and a callback that raises an exception costs the recording no sample.

## Experiments

An experiment is a recording with a protocol around it: cues spoken aloud, markers, and a manifest that says what was asked. `Session.run` runs any registered experiment, the library's or your own, on the devices you name or on every connected device, and gives back the name of every recording it saved.

```python
from intomind.experiments import REGISTRY


async def show(message):                       # hears what the run says
    print(message)

found = await scan()                           # the devices nearby, as in Several devices
names = display_names(found)
trio = [d for d in found if names[d.address] in ("Ada's IntoMind One", "Ada's Blue IntoMind One", "Bo's IntoMind One")]
session = Session()
await session.connect(*trio)                   # the three devices the runs below use

sorted(REGISTRY)                               # baseline, berger, blink, head_training, jaw_clench, protocol, record, saccade
names = await session.run("berger", {"block": 20, "reps": 8, "settle": 3}, show,
                          cfgs=[{"subject_id": "S01"}, {"subject_id": "S02"}, {"subject_id": "S03"}])   # who wears each, in the devices' order
```

`cfgs` is each device's setup, one per device in the run's order: who wears it as `subject_id`, `notes`, and what the instrument was, which land in that device's own manifest. Each device is saved as its own recording, and what every recording of a run says about the run is on [Recordings and files](https://docs.intomind.com/files.html#what-a-run-writes).

Several runs go at once on different devices, each with its own `RunCtx`, so its own Stop, markers and events. A run never touches a device it was not handed.

```python
import asyncio

from intomind.experiments import RunCtx

first, second, third = session.devices
rest, work = RunCtx(show), RunCtx(show)
async with asyncio.TaskGroup() as group:
    group.create_task(session.run("baseline", {"seconds": 60}, show, devices=first, ctx=rest))
    group.create_task(session.run("record", {"max_seconds": 600, "markers": "start,end"}, show,
                                  devices=[second, third], ctx=work))
    await asyncio.sleep(120)
    work.stop.set()                            # Stop for the second run alone
```

An experiment's function is handed `(dev, rec, emit, p, ctx)`. The first is the device itself on a run of one device, and a new list of the devices, in the order named, on a run of several. Then come the run's recorder, a function that hears what it says, its parameters, and the `RunCtx` whose `stop` ends it and whose `marker` stamps an event. Every experiment of the library's takes one device or a list, so your own can hand any group of its devices to them, in turn or at the same time. Each device handed to a step is saved as its own recording.

```python
from intomind.experiments import TONE_PARAMS, baseline, berger, experiment


@experiment("groups", "Alpha blocking on the first two devices beside a rest on the others, then on the others.",
            [dict(name="block", type="number", default=20),
             dict(name="reps", type="number", default=8),
             dict(name="settle", type="number", default=3),
             dict(name="seconds", type="number", default=60)] + TONE_PARAMS)
async def groups(dev, rec, emit, p, ctx):
    async with asyncio.TaskGroup() as group:   # at the same time: a step that fails ends the others
        a = group.create_task(berger(dev[:2], rec, emit, p, ctx))
        b = group.create_task(baseline(dev[2:], rec, emit, p, ctx))
    swapped = await berger(dev[2:], rec, emit, p, ctx)   # in turn: the first two rest unrecorded, streaming only if they were before
    return a.result() + b.result() + swapped


names = await session.run("groups", {"block": 20, "reps": 8, "settle": 3, "seconds": 60}, show)
```

A step starts the streams of the devices it records that were not running, and stops only those it started. A device another step or another run is recording is refused, in words that name it, before anything is sent to any device of the step. It is refused because a second recording would restart its sample count in the middle of the first. A device whose link is down when a step starts is not recorded, and the step says so and goes on with the others. When one of the library's experiments needs a parameter as a number and the parameter is missing or is not a finite number, the run is refused, in words that name the parameter, before the experiment records anything. A parameter that an experiment does not take is ignored.

Cued experiments speak and play tones through the operating system's own programs: `spd-say` and `aplay` on Linux, `say` and `afplay` on macOS, and Windows PowerShell, through the system's speech synthesizer and sound player, on Windows. Where the program is missing or fails to start, the cue is silent and the recording goes on.

```python
from intomind import audio

audio.available()                           # the tones, and whether this computer can play one or speak
```

## What the device reports

The library holds no table of hardware. What a device can do is what it reports, and a request for anything else is refused before it is sent, with an error that names the missing capability.

```python
device = session.devices[0]   # the first device the session holds
device.info.channels          # 4
device.info.adc_bits          # 24
device.info.rates             # the sample rates it offers
device.can("model")           # True when it reports that capability
```

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact: its lead-off detection does not work, and every electrode reads off whether it touches skin or not. On such a device `device.set_leadoff(True)` is refused with a RuntimeError before anything is sent to the device, in words that name the device's own version: "This device's firmware (1.4.5) cannot check electrode contact. Update it to 1.4.6 or later." `device.set_leadoff(False)` is not refused. The `leadoff` control of `device.profile()` then has `supported` False, offers only `[False]`, and carries that sentence under `why`, for an application to show in place of a contact check. [Updating](https://docs.intomind.com/updating.html) says how to update the firmware.

## Processing on the device

The device filters its signal through a chain you can read and change, and only the chain's output streams. The device refuses changes while it streams: stop, set, and start again.

```python
from intomind import protocol

state = await device.pipeline()                        # the chain in force
await device.set_pipeline([protocol.highpass(0.5),
                           *protocol.mains_bands(60, 500),  # 60 Hz and the harmonics 500 per second can carry
                           protocol.lowpass()])        # the automatic corner
await device.restore_pipeline_default()
await device.clear_pipeline()                          # no processing
```

A chain that cannot run at the device's rate is refused, with the reason, before anything is sent.

## The light, the name, and the registers

```python
await device.set_indicator("verbose")       # "silent", "reserved" or "verbose"
await device.identify(5)                    # the status light winks for five seconds

await device.set_name("Ada", "Blue")        # refused if the whole name would not fit
protocol.compose_name("Ada", "Blue")        # "Ada's Blue IntoMind One"

regs = await device.converter_registers()   # the ADC's registers, while not streaming
regs.describe()                             # its settings, in words
```

## Electrode contact

```python
if device.can("leadoff"):
    await device.set_leadoff(True)          # while not streaming, and refused on firmware older than 1.4.6
device.on_sample = lambda dev, s: print(s.leadoff, s.leadoff_active, s.leadoff_judged)
await device.start()
await asyncio.sleep(5)
await device.stop()
```

Lead-off detection passes a very small current through the electrodes, so it is off until you turn it on, and the device takes the change only while it is not streaming. Every sample says whether detection was running, in `sample.leadoff_active`, and whether its lead-off bits are the device's verdict on contact, in `sample.leadoff_judged`. A lead-off byte of zero is an attached electrode only where both are true.

From firmware 1.4.6 the IntoMind One judges each electrode over a block of 0.512 s of samples, and until its first judgment of a stream every bit reads 0. A sample the device loses starts its block over, and each packet carries the bits of its last sample. So on firmware 1.4.6, in a stream the library started with detection on, `leadoff_judged` is false until a packet whose last sample is the round(0.512 × rate)th or later. The count starts at the stream's first sample, and again at the first sample after a gap or a break before then. From firmware 1.4.7 the device says in each packet whether its bits are its judgment, as `leadoff_judged` on each packet `device.on_packet` receives, and in any stream `sample.leadoff_judged` follows it with no count, since the first judgment can also come later, when the device has to start its 0.512 s over for a reason of its own, which the library cannot see. While detection is on, the device samples at gain 1, and each sample is scaled by the gain its packet carries.

## The synthetic signal

```python
await device.set_mode("synthetic")          # the generator, at 500 samples per second
await device.set_mode("normal")             # back to the electrodes
```

Turn embeddings and predictions off first, because the device runs one neural network at a time. From firmware 1.4.7 turn lead-off detection off first too, because detection measures the electrodes and the synthetic signal does not come from them: synthetic mode is refused while detection is on, and `device.set_leadoff(True)` is refused in synthetic mode. Synthetic mode, and the start of a synthetic stream, are also refused while a model is being sent to the device or the model on it does not run, since the generator is installed with the model. Every generated sample has `sample.synthetic` set. See [the device](https://docs.intomind.com/device.html#the-synthetic-signal) for what the signal is.

## The model

This example collects 60 windows of embeddings with eyes open and 60 with eyes closed, trains a head that tells them apart, and runs it on the device. Collecting 60 windows takes at least four minutes.

```python
from intomind.model import train_head

await device.start()
opened = await device.collect_embeddings(60, form="window")    # 60 windows, at least 4 minutes, eyes open
closed = await device.collect_embeddings(60, form="window")    # eyes closed

head = train_head([w.embedding for w in opened + closed],
                  [0] * len(opened) + [1] * len(closed),
                  name="eyes closed", encoder_id=opened[0].encoder_id)

await device.stop()                                            # a head goes on while the device is not streaming
await device.upload_head(head, slot=2, select=True)
device.on_prediction = lambda dev, p: print(p.outputs)
await device.set_predictions(True)
await device.start()                                           # predictions come with the stream
```

A slot is a whole number from 0 to 255. `upload_head`, `select_head`, `remove_head` and `transfer` refuse any other slot, such as 256, 2.0 or True, with `protocol.Invalid` before anything is sent.

[The model and heads](https://docs.intomind.com/model.html) explains embeddings, heads, and how often the model runs.

## Head training

The `head_training` experiment does the collecting, labeling and training in one run. It cues two or more states in turn, `reps` reps in all, and from each rep it keeps up to `rep_length` of the windows the device describes, labeled with the state cued. It leaves out the first two windows of each rep, which may have begun before the cue, and any window with a gap or an electrode off. It then trains a head on the kept windows and, where enough of them can be held out, scores it by heads each trained without one block of the windows and tested on that block.

```python
names = await session.run("head_training", {"pair": "eyes", "reps": 8, "rep_length": 15}, show)
```

`pair` names the states: `mental`, relaxed against mental arithmetic, `eyes`, open against closed, `jaw`, relaxed against clenched, or `own`, when `states` holds your own. Your own states are two or more, one to a line as the state's name, a bar, and the words that cue it.

```python
params = {"pair": "own", "reps": 9, "rep_length": 15,
          "states": "Song | Hear a song you know in your head.\n"
                    "Words | Say the alphabet backward in your head.\n"
                    "Rest | Rest, and think of nothing in particular."}
names = await session.run("head_training", params, show)
```

The reps go through the states in order, so two states alternate. With two states the head has one output, which says the second state. With more it has one output for each state, and the state whose output is largest is the one it says. When `pair` is `own`, the run is refused before anything is sent to any device if a line of `states` is not written as a name, a bar and cue words. It is refused the same way if two lines give one name, or if `states` holds fewer than two states. Whatever the pair, the run is refused the same way when `reps` is fewer than the states, which would leave a state never cued, or `rep_length` is below 1, which would keep no window. The refusal says why, naming the line at fault where there is one. The run puts no head on the device. Its `saved` message carries the head, as hex, with its score, or says in `no_head` why there is none. The labeled windows, when any were kept, are saved beside the recording as `name.training.json`, and `device.upload_head` puts the head in the slot you choose. On several devices each rep is cued once, and each device's own windows train its own head.

No head is trained when the link to the device drops, when the run ends on an error, or when no windows were kept or none of one of the states. No head is trained either when no more windows were kept than an embedding has values. The same holds when the windows kept, or those left once a block of them is held out to score the head, do not vary enough to determine a head. `no_head` says which in plain words, and gives any other refusal of `train_head` or `blocked_folds` in the library's words.

The score is `blocked_folds`: how well a head trained on these windows tells their states apart on windows it never saw, for any number of states.

```python
from intomind.model import blocked_folds

windows, labels = opened + closed, [0] * len(opened) + [1] * len(closed)   # the windows of The model, above
score = blocked_folds([w.embedding for w in windows], labels)   # labels 0 and 1 for two states, 0, 1 and 2 for three
score["accuracy"], score["chance"]                               # the share right, and what always guessing the commonest state scores
```

It cuts the windows into blocks in the order they were collected, so neighboring windows never sit on both sides of a split, and scores each block by a head trained on the others, as the device would score it. It answers `None` when there are too few windows to hold any out.

## Gaps and repeated packets

```python
from intomind import analysis

capture = analysis.load("my-recording")    # checks the checksums first
capture.gap_before                         # one flag per sample: True where samples were lost before it
capture.meta["synthetic"]                  # True when the device generated the signal
```

The device numbers every sample, so a loss has an exact count. When the device restarts its count, the library reports a break of unknown length, never a count.

When another program on the same computer listens to the device, every packet arrives twice. The library drops the copies and counts them in `device.duplicates`.

## Where recordings go

```python
from pathlib import Path

from intomind import provenance

provenance.use_captures_dir(Path.home() / "study" / "captures")
provenance.use_site({"mains_hz": 60, "electrode_montage": "four over the forehead"})
```

Recordings go to `~/.local/share/intomind/captures` unless `INTOMIND_CAPTURES` or `use_captures_dir` names another folder. `use_site` records facts about where you record. Anything you do not declare is recorded as unknown.

## Game controllers

The library records a game controller beside a device's samples. This works on Linux, where it reads the controller from Linux's input devices. Connect the controller by USB or by its 2.4 GHz dongle, not over Bluetooth, which would make it a second client of your computer's Bluetooth radio. `find_gamepads` lists the gamepads Linux reports, a `Controller` reads one, and an `InputRecorder` keeps the events the controller sends, with the time each happened. When Linux throws away events before they are read, it reports the loss with an event of type EV_SYN and code SYN_DROPPED. The recorder keeps that event as a row, at the time Linux gave it, and counts each such report in `dropped`. The controller then reads every button and axis again from Linux, and gives an event, timed then, for each one whose value changed while events were lost. `pad.poll()` raises the error of a controller that was unplugged, so it never reads as one nobody touches. Give the `InputRecorder` to a recorder's `save` as `inputs`, and the recording holds the events in `name.inputs.npz` and counts them in the manifest's `inputs`, as [Recordings and files](https://docs.intomind.com/files.html#a-recording) says.

```python
from intomind.controller import Controller, InputRecorder, find_gamepads
from intomind.experiments import Recorder

rec, inputs = Recorder(), InputRecorder()
device.on_sample, device.on_packet = rec.on_sample, rec.on_packet
with Controller(find_gamepads()[0]["event_node"]) as pad:   # the first gamepad Linux lists
    inputs.add_source(pad)
    rec.arm(device)                            # armed before the stream starts, so no sample is missed
    await device.start()
    for _ in range(600):                       # about a minute
        inputs.feed(pad.poll())                # every event since the last read, with the time it happened
        await asyncio.sleep(0.1)
    await device.stop()
rec.save(device, "play", {"experiment": "play"}, inputs=inputs)   # name.npz, name.inputs.npz, the manifest and the checksums
```

## Exports

```python
from intomind import export

export.export("my-recording", "bdf")       # also "edf", "npz", "csv", "tsv" and "mat"
```

Each export reports whether every value came out exactly as recorded, and if not, the largest error in microvolts. A recording whose checksums do not match is refused.

In BDF and EDF, every sample stays at the time it was recorded. Where samples were lost, the file holds one placeholder for each of them, repeating the last recorded value, under a `BAD_ACQ_SKIP` annotation that MNE reads as its own. So MNE leaves the hole out of filtering and returns it as NaN when asked. A reader that does not know the label shows a hole as a flat line. The files are whole blocks of about a second, and the last block is completed after the last sample the same way, so no recorded sample is left out. `export.export` reports how many placeholders it wrote in `samples_filled` and `tail_filled`. What every file holds and promises is on [Recordings and files](https://docs.intomind.com/files.html).

Lead-off is in every format, and only where the recording says detection was running and the lead-off bits are a judgment of contact, because a lead-off status of zero is an attached electrode there and nothing at all anywhere else. CSV and TSV add a `chN_leadoff` column for each channel the lead-off covers, an IntoMind device's first eight channels, or all of them where it has fewer. Each holds 1 where the electrode was off, 0 where it was attached, and empty where nothing was checking. A recording in which contact was checked nowhere has no such column. BDF and EDF label each stretch an electrode was off `BAD_LEADOFF` and the channel, which MNE treats as bad. NPZ and MATLAB hold the flags themselves as `leadoff_active` and, where the recording has it, `leadoff_judged`. Every export reports in `contact` whether contact was checked, counting a sample as checked only where its bits are a verdict, so a recording that starts before the device's first judgment is "partly checked". A recording made before the flag was kept reports "not known".

On the IntoMind One from firmware 1.4.6, the samples sent before the device's first lead-off judgment of a stream are marked not judged in `leadoff_judged`. That judgment comes 0.512 seconds or more after the stream starts with detection on, or after the last gap or break before it. Every export leaves their lead-off empty instead of calling them attached: CSV and TSV leave the column empty, and BDF and EDF label their stretch `LEADOFF_NOT_JUDGED` where contact was checked elsewhere in the file.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact, as [What the device reports](#what-the-device-reports) says. Where its detection is on all the same, as another program can leave it, the library marks every sample the device sends with detection on as not judged in `leadoff_judged`. A recording from that firmware that holds no `leadoff_judged` is read the same way, from the firmware its manifest names, and `analysis.load` says so in `Capture.repairs`. No export of a recording made on that firmware calls an electrode off: `contact` reports "not checked", CSV and TSV have no lead-off column, and BDF and EDF carry no lead-off label.

## Analyses

```python
analysis.summary("my-recording")           # offset, noise, band power, spectral slope
analysis.psd_curve("my-recording")         # the power spectrum of every channel
analysis.berger("my-recording")            # alpha with eyes closed against eyes open
```

Every spectrum is taken within stretches with no gap and no break, never across one. `summary`, `psd_curve` and `compare` take theirs in segments of `nperseg` samples, 2,048 unless you give another, averaged over each stretch at least one segment and one second long. A recording with no such stretch has the spectrum of its longest stretch, the first where several are as long. Where filtering is asked for, each stretch is filtered and trimmed first. Where no stretch taken then holds a whole segment, the spectrum is that of the longest, in one segment as long as it is. `summary`'s `n_runs` counts the stretches its spectrum was taken from, and its `kept_frac` is the share of the recording's samples they hold. The table that `psd_curve` and `compare` return beside the curves, each channel's median power spectral density from 5 to 45 Hz, is of the same spectrum as the curves, filtered where they are and in the same segments. `berger` compares blocks that start at the recording's events of the conditions closed and open, and `jaw` leaves out a trial whose rest or clench window holds a gap or a break. `saccade` and `blink` filter the whole recording in one pass, the samples on each side of a gap or a break taken as next to each other. They leave out a trial whose samples, from `pre_s` before its cue to `post_s` after it, hold a gap or a break. They also leave out one that begins less than the high-pass's settle time after a gap or a break, or ends less than that before one. The filters run through a gap or a break, so what the signal moved by across it passes through the high-pass as a step, whose response lasts for seconds on both sides and would read as a response to the cue. The settle time is three of the high-pass's time constants, 4.8 s at the default `hp` of 0.1 Hz, and none with the high-pass off. The recording's own first and last samples are not breaks, so a trial of `saccade`, `blink` or `jaw` that ends at the recording's last sample is kept.

The results of `saccade`, `blink` and `jaw` count the trials they left out in `left_out`. It has an entry for each condition the recording holds a cue of: `left`, `right` and `sham` in `saccade`, `blink` and `sham` in `blink`, and `clench` in `jaw`. Each entry has three counts. `gap_inside` counts the trials whose samples hold a gap or a break, or in `jaw` whose rest or clench window holds one. `gap_nearby` counts those within the high-pass's settle time of a gap or a break, and is always 0 in `jaw`, which runs no high-pass. `outside_recording` counts those that run past either end of the recording. Each trial is counted once: as outside the recording where it runs past an end, else as inside where it holds a gap or a break, else as nearby. So after `result = analysis.blink("my-recording")`, `result["left_out"]["blink"]["gap_nearby"]` is how many blink trials were left out for lying within the settle time of a gap or a break. In `saccade` and `blink`, a condition whose trials were all left out is not among the result's `conditions`, and its count is in `left_out` all the same.

Every analysis reads a recording through `analysis.load`, which checks the checksums first. It refuses, with a ValueError, a recording whose counts are not channels by samples, as a file made elsewhere may hold. A recording saved before any sample came loads with no channels and no samples.

Every analysis is registered by name in `analysis.ANALYSES`. Each entry's `params` lists the settings a form offers for the analysis, each with its `name`, its `type` and its `default`, and with the range in which the analysis can use it:

- A `"select"` is one of its `choices`.
- A `"number"` is a finite number, at least its `min`, above its `above`, at most its `max` and below its `below`, where it has them. A `below` is a number, or the name of another setting of the same analysis, as a band's low edge is below its high edge.
- A filter's setting, `hp`, `lp` or `notch`, has an `off` value, 0, which turns that filter off, as None does, and which is accepted outside the range.
- `rate` and `samples` bound a number by the recording's sample rate, so they are checked once the rate is known. A `rate` of `"below half"` is below half the rate, and one of `"at most half"` at most half the rate. A setting whose `rate` is `"lowered"` is taken as 1 Hz below half the rate where it is at or above half the rate. A `samples` bounds a time in seconds: that time multiplied by the rate is at most the largest number a 64-bit float holds and, with its fraction dropped, at least that many samples.
- A notch's width at half power, its frequency over `notch_q`, is below half the rate as well.

Every analysis but `contact`, whose settings carry no range, refuses a setting outside its range before using it. Each refusal that follows is a ValueError, in words naming the recording, and a refusal of a setting also names the setting and says what it must be. An analysis refuses, in this order, each where it applies:

1. before the recording is read, a setting whose range needs no recording, among them a low edge, `slope_lo`, `lo_hz`, `alpha_lo` or `ref_lo`, that is not below its high edge. `nperseg` and the filter settings come later in this list
2. for `berger`, `saccade`, `blink` and `jaw`, a recording with no events, and for `berger` one with no event of the condition closed or open, naming the conditions its events have
3. a recording of fewer than 2 samples, before its rate or any setting that depends on the recording is checked: as too few for a spectrum, or for `saccade` and `blink` with any filter on, as too few to filter. `summary`, `psd_curve` and `compare` also refuse a recording whose longest stretch with no gap and no break holds fewer than 2 samples
4. a recording whose sample rate cannot be measured, because it states no rate above 0 Hz and the host times of its samples measure none
5. a setting that counts samples: an `nperseg` that is not a finite number of at least 2, and an `epoch_s`, `pre_s` or `post_s` that is not a finite number of seconds holding at least 1 sample at the recording's rate. It also refuses a `window_s` that is not a finite number of seconds holding at least 32 samples, and any of these times whose samples at that rate are past the largest number a 64-bit float holds. `berger` then refuses a `settle`, the time it leaves out at the start of each block, other than a number of at least 0 s and below the recording's block length
6. a setting bound by the rate: `berger`'s `alpha_lo` or `ref_lo` that is not below half the rate, and `jaw`'s `lo_hz` that is not below its `hi_hz` as taken at the rate
7. a high-pass, low-pass or notch, with its `notch_q`, from which no filter can be made at the recording's rate, saying what the setting must be
8. before filtering, a recording or a stretch of one too short for its filters, naming its samples and the samples and time the filters need

A number an analysis cannot compute is None, which JSON carries as null. In `summary`, each median power spectral density, `psd_5_45`, `psd_60_90`, `psd_100_200` and `psd_60`, is None where the spectrum holds no frequency in its range, and so is each channel's median in the table of `psd_curve` and `compare`. `summary`'s `slope_2_40` is None where fewer than 8 frequencies from `slope_lo` to `slope_hi` Hz, leaving out 7 to 14 Hz, have power above 0. In `saccade`, a condition's `ch1_ch2_corr` is None where either channel's mean response does not vary over the second after the cue, as a flat channel's does not, and `polarity_inverted_left` or `polarity_inverted_right` is then false.

In `berger`'s tests on paired blocks, a difference is a closed block's value less that of the open block paired with it. `cohens_dz` is None where every difference is the same, `p_paired_t` is None where every difference is 0, and `p` is None where the Wilcoxon test gives no p-value. `denominator_artifact` is false where the absolute or the relative `p` is None. `reference_band_ratio`, the reference band's mean power over the closed blocks over that over the open blocks, is None where that is not a finite number, as where the open blocks' mean is 0. An `interpretation`, where there is one, then says the ratio could not be computed. A channel's `slope_2_40` is None where fewer than 8 frequencies from 2 to 40 Hz, leaving out the alpha band widened by 1 Hz at each end, have power above 0.

In `jaw`, a `hi_hz` at or above half the recording's rate is taken as 1 Hz below half the rate, and `lo_hz` is below `hi_hz` both as given and as taken. Each rest window and each clench window lasts `window_s`, which holds at least 32 samples, the fewest a window's power is taken from. A channel's `ratio`, its mean clench power over its mean rest power, is None where that is not a finite number, as where its mean rest power is 0. Such a channel meets `min_ratio` in `power_ratio` where its mean clench power is above 0, and does not where that is 0 too, since power in neither window is no evidence of a clench. A channel's `p` is None where the Wilcoxon test gives no p-value, and such a channel does not count toward `significant`.

The results of `berger`, `saccade`, `blink`, `jaw` and `contact` carry `analysis_version`, which goes up with any change that can alter a reported number.

The `contact` analysis gives each channel its `contact`, the device's own judgment. It is "contact" where the device found the electrode on in at least three quarters of the samples whose contact was checked, and "no contact" where it did not. It is "not checked" where no sample's contact was checked, as where detection was off or the firmware is older than 1.4.6. Its lead-off figures count only those samples. Beside it each channel keeps its DC offset and AC level, with `dc_ok`, `ac_ok` and `verdict` against `dc_min_uv` and `ac_min_uv`, as in every earlier release. A recording that holds no samples has no offset or level to judge: each channel's `dc_uv` and `ac_rms_uv` are None, its `dc_ok` and `ac_ok` false, and its `verdict` "NOT CHECKED (no samples)".

The Command Center runs an analysis on each selected recording separately. An analysis registered with `several=True` is handed the list of the selected recordings' labels instead and runs once on all of them, for whatever compares recordings, such as the devices of one run.

```python
from intomind.analysis import ANALYSES, load


def swing(labels, channel=1):
    """The largest swing of one channel in each recording, side by side."""
    uv = [load(label).uv(channel - 1) for label in labels]
    return dict(labels=labels, channel=channel, swing_uv=[float(x.max() - x.min()) for x in uv])


ANALYSES["swing"] = dict(fn=swing, needs_events=False, several=True, doc="The largest swing in each recording.",
                         params=[dict(name="channel", type="number", default=1)])
```

## Other hardware

An adapter, in a package of its own, adds methods under `device.extra` for the devices it claims. A device without one behaves as documented here. See `adapters.py` in the [repository](https://github.com/intomind/api).

## License

Free software under the GNU Affero General Public License, version 3. For a commercial license, write to contact@intomind.com.
