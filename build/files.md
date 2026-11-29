---
title: Recordings and files
description: What a recording is, what each export format holds, how gaps and the last block are written, what every export reports, and the rule that versions follow.
url: https://docs.intomind.com/files.html
---

# Recordings and files

Every recording made with the Command Center, the Python library, the Rust crates or the JavaScript package is kept the same way, and every export follows the same rules, whichever program asked for it. The Rust crates and the JavaScript package read the same recordings and export them in the same six formats, byte for byte or array for array, as [Rust](https://docs.intomind.com/rust.html#recordings-and-exports) and [JavaScript](https://docs.intomind.com/javascript.html#recordings-and-exports) show. This page is the contract: what a recording is, what each file holds, and what will not change.

## A recording

A recording is a set of files that share one name, in the recordings folder (`captures` by default).

| File | What it holds |
|---|---|
| `name.npz` | The samples, as the converter's own counts for every channel, with each sample's index, device time and host time, and the lead-off word and gap mark that arrived with it. |
| `name.meta.json` | The manifest: when the recording was made, the device and its firmware, its settings, the processing chain, and whether the signal was measured or generated. It also holds where any gaps are, the electrode positions when they were given, and a version number for the manifest itself. |
| `name.events.json` | The markers placed during the recording, each at its device time. |
| `name.inputs.npz` | What a game controller sent during the recording: every event, such as a button pressed or a stick moved, with its type, code and value as Linux reports them. It also holds the time each event happened, on the computer's own clock and as host time. Each time Linux reported that it threw away events before they were read, it holds a row of type EV_SYN and code SYN_DROPPED where the loss came. It is written with the samples, only when a controller was recorded and sent something. The manifest's `inputs` counts the rows, even when there were none. |
| `name.sha256` | A checksum of every file above, written after them. |
| `name.training.json` | The windows a `head_training` run kept to train a head: each window's embedding, index, rep and label, and the states in the order of their labels. It also holds the head's name and its score, the encoder the embeddings came from, and how many windows the run dropped. The Python library, and so the Command Center's program, writes it after the recording is saved, when the run kept any windows, and the checksums do not cover it. The JavaScript package hands the same text in the run's `saved` message as `training`, and the Command Center's page with no program behind it writes it beside the recording. |

Four things hold for every recording:

- The checksums are written after the files they cover. A recording without them stopped partway, and no export or analysis treats it as complete.
- A recording is never rewritten. A fact learned later, such as where the electrodes were, is kept in a separate file beside it, so what the instrument recorded and what a person added afterwards stay distinguishable.
- A manifest field is never renamed, and every older manifest version stays readable. New fields are added and old ones keep their meaning.
- The samples, the manifest, the markers, a controller's events and the training windows are records of their own. The checksums are made from the files they cover. Every export is made from the samples, the manifest and the markers, and can be made again.

## What a run writes

A recording made by running an experiment, in the Command Center, with `Session.run` in Python or with `DaisyChain.run` in JavaScript, says so in its manifest.

| Field | Meaning |
|---|---|
| `run` | which run made it: the experiment's registered name and when the run started, in UTC to the millisecond, the same in every recording of that run |
| `together` | the names of the other recordings saved at the same moment, one for each other device recorded with it. In a run of a built-in experiment, they are every other recording of the run. In an experiment of your own that hands groups of devices to built-in experiments, they are every other recording of its group |
| `ended_by_usb` | true when the device ended its stream itself because USB power appeared, so the recording is complete up to that moment and no further |
| `states` | in a recording made by the `head_training` experiment, one pair for each state, its name and the words that cued it, in the order of the states' labels, from 0 |
| `inputs` | when a game controller was recorded: how many rows its events file holds, even none, and how many came from buttons and how many from axes. It also holds the seconds from the first to the last, and each controller with its buttons and axes. Its `dropped` counts the times Linux reported that it threw away some of a controller's events before they were read. It counts those reports, not the events lost, and reads 0 unless Linux reported a loss. Each report is a row of its own, counted among the rows and neither among the buttons nor the axes. |

## Exports

```python
from intomind import export

export.export("my-recording", "bdf")       # also "edf", "npz", "csv", "tsv" and "mat"
```

Six formats, one call. Every one refuses a recording whose checksums do not match. Every one reports the same six things, `label`, `path`, `format`, `channels`, `samples` and `sample_rate_hz`, and whether every value came out exactly as recorded. Where a value could not, `lossy` is true and `max_error_uv` is the largest error in microvolts.

| Format | What it holds |
|---|---|
| npz | Microvolts per channel as `ch1_uv` and so on, with each sample's index, device time, host time, lead-off word and gap mark, and the manifest. Every value as recorded. |
| csv and tsv | One header row, then one row per sample: `host_time_s`, `device_time`, and a microvolt column per channel. The rows are the samples, in order, and nothing is inserted where samples were lost. Both clocks are there so that a gap shows in the text. |
| mat | MATLAB version 7.3, which needs `h5py`. The microvolts as `uv`, the manifest as one line of text, and the per-sample arrays. Every value as recorded. |
| bdf | BDF+, 24 bits per sample. At 24 bits the step is narrower than one converter count on any recording that does not span the whole converter, so the values are what was recorded and the error is measured, not assumed. |
| edf | EDF+, 16 bits per sample, and therefore lossy by construction. `max_error_uv` says by how much. The step depends on the signal's own range in the file, not on its offset. |

A recording the device generated is marked as generated wherever it goes: the columns are named `ch1_synthetic_uv`, the MATLAB matrix `synthetic_uv`, and the manifest says so.

In BDF and EDF, the header's recording field begins as EDF+ requires. It holds the word `Startdate`, the start date, such as 25-NOV-2026, and the administration, technician and equipment codes, each an X where it is not known. The equipment is the device that made the recording, with an underscore for each space in its name. Words of IntoMind's own follow. They say `SYNTHETIC, not measured:` for a generated signal, the width of the file's samples, with `lossy` where it is narrower than the recording's, the board revision, and the name of the raw record. A board revision the recording does not state, or states as null, is written `unknown`. Where the recording's start cannot be read, the field begins `Startdate X X X`, and the start date and time fields hold 01.01.00 and 00.00.00, since they must hold a date. Each control character in the header or in an annotation is written as a question mark, as a character the format cannot hold is. So every BDF and EDF file opens in EDFbrowser and in other readers that check a file against EDF+.

In a MATLAB file written by 1.4.1 or earlier, the manifest opens as a column of characters. `jsondecode(S.manifest_json(:)')` reads it from a file of any version.

## Time in BDF and EDF files

In BDF and EDF, every sample is written at the time it was recorded, counted from the sample index the device gave it. This is what the files promise, and what changed in 1.4.1.

- **A hole** holds one placeholder for every sample that was lost, so everything after it stays where it belongs, under a `BAD_ACQ_SKIP` annotation over exactly the hole. That is the label MNE gives a hole in its own files: it filters each side of a hole separately, rejects an epoch that overlaps one, and returns the hole as NaN when asked with `get_data(reject_by_annotation="NaN")`. A reader that does not know the label shows a hole as a flat line.
- **The placeholder** repeats the last recorded value, which is what MNE's own writer puts in the block it completes. These formats hold whole numbers, so NaN cannot be written. A value apart from the signal, such as the lowest number the file can store, is a step thousands of microvolts deep that a filter or a spectrum takes for signal. The last value adds no step and costs no precision, because it is already inside the signal's range.
- **The last block.** The files are whole blocks of about a second, and the last block is completed after the last sample with the same placeholder under the same label, so no recorded sample and no marker is left out. Before 1.4.1, the samples after the last whole block were left out of the file and counted in `samples_dropped`, which every export from 1.4.1 on reports as 0.
- **A restart.** A recording whose sample count starts again within its first second begins with samples from before the recording started. The file starts at the restart, and `samples_before_restart` says how many samples were left out. A count that steps back later is a break whose length is not known, and the file is refused rather than given a timeline the recording does not have.
- **The sample rate** is kept exactly. The device's measured rate is rarely a whole number, and these formats need a whole number of samples per block, so the block's duration carries the remainder. Each block starts exactly the duration the header states after the one before it, as EDF+ requires of a continuous file.
- **The range** each signal states in the header is rounded outward, so its lowest and highest samples are never clipped.
- **Markers** are written as annotations at their recorded times.

What these two exports report, beyond the six things every export reports:

| Key | Meaning |
|---|---|
| `gaps` | how many holes the file has |
| `samples_filled` | how many placeholders fill them |
| `tail_filled` | how many placeholders complete the last block |
| `samples_before_restart` | how many samples before a restart were left out |
| `samples_dropped` | how many recorded samples were left out of the file, 0 since 1.4.1 |
| `continuity` | `+C` for a continuous file |
| `bits`, `quantum_uv`, `lsb_uv` | the sample width, the file's step in microvolts, and the recording's own step |

## Lead-off in files

Lead-off detection reports which electrodes have come off, and it runs only when it is turned on. A lead-off reading of zero means every electrode was attached only while detection ran and the reading was a judgment of contact, so every file carries lead-off only where the recording says both, and says so. On the IntoMind One each channel's bit is its positive electrode, and no bit stands for the reference electrode.

On the IntoMind One from firmware 1.4.6, the samples sent before the device's first lead-off judgment of a stream are marked not judged. That judgment comes 0.512 seconds after the stream starts with detection on, or later where samples were lost before then. From firmware 1.4.7 the device says in each packet whether its bits are that judgment, and the samples are marked by what it says, since the judgment can also come later, when the device has to start its 0.512 seconds over for a reason of its own, which no program can see. Every export leaves their lead-off empty instead of calling them attached. Until that judgment every bit reads 0, which says neither that an electrode is attached nor that one is off, and the recording holds `leadoff_judged`, one flag per sample, false for each of those samples. While detection is on, the device samples at gain 1, and a recording carries the gain its packets carry, so its microvolts are scaled by gain 1 there.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact: its lead-off detection does not work, and every electrode reads off whether it touches skin or not. No sample taken with detection on carries a verdict, and a recording holds `leadoff_judged` false for each of them. A recording of such firmware that holds no `leadoff_judged` is read the same way, from the firmware its manifest names. No export of a recording made on that firmware calls an electrode off: csv and tsv have no lead-off column, bdf and edf carry no lead-off label, and `contact` is `not checked`.

- npz and mat carry the lead-off word for every sample, a byte on an IntoMind device, and, beside it, whether detection was running at that sample and, where the recording holds it, whether the sample's lead-off bits are a judgment.
- csv and tsv add a column for each channel the lead-off covers, `ch1_leadoff` and so on: an IntoMind device's first eight channels, or all of them where it has fewer. Each holds 1 where the electrode was off, 0 where it was attached, and empty where nothing was checking or the device had not yet judged contact. The columns are present only when contact was checked somewhere in the recording.
- bdf and edf label each stretch an electrode was off `BAD_LEADOFF` followed by the channel's label, which MNE treats as bad. They label the part of a recording where detection was off `LEADOFF_NOT_CHECKED` and the part where the device had not yet judged contact `LEADOFF_NOT_JUDGED`. The last two are written only when contact was checked somewhere else in the file.
- every export reports `contact`: `checked`, `partly checked`, `not checked`, or `not known` for a recording made before the flag was kept. A sample counts as checked where detection was running and its bits are a verdict. So a recording that starts before the device's first judgment is `partly checked`, and one made on firmware older than 1.4.6 is `not checked`, with no lead-off column and no lead-off label. bdf and edf also report `electrode_off_stretches`.

## Versions

The Python package, the Rust crates and the JavaScript package share one version number. Its minor digit follows the minor version of the protocol, so a package that speaks protocol 1.4 is a 1.4 release. Its last digit counts releases of the packages. A name that has been published, whether a function, a key in a summary, a column in a file or a field in a manifest, keeps its meaning in every later release. New names are added, old names are never removed or renamed. This site describes the released packages, and nothing newer.
