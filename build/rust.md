---
title: Rust
description: The intomind Rust crates for the IntoMind One: a client that works over any Bluetooth stack and runtime, with commands, processing, embeddings, head uploads, the timebase, and recordings.
url: https://docs.intomind.com/rust.html
---

# Rust

The `intomind` crate is a client for the IntoMind One. Its `Session` does no Bluetooth input or output itself: you give it the bytes your Bluetooth stack received, and it returns events and the bytes to send. So it works with any Bluetooth library and any async runtime, or none.

```sh
cargo add intomind
```

| Crate | |
|---|---|
| `intomind` | the client, with the timebase and head uploads |
| `intomind-protocol` | the protocol's messages as code. `no_std`, with no dependencies |
| `intomind-pipeline` | the device's processing chain, so a chain can be checked before it is sent |
| `intomind-model` | the encoder's arithmetic, as the device does it. `no_std`. Enable it with `--features model` |
| `intomind-capture` | recordings: recorded and read as every IntoMind program records and reads them, and exported in six formats |

## Connect and stream

Your Bluetooth library reads Device Info once, writes the commands the session builds, and passes every notification to the session.

```rust
use intomind::protocol::uuid_fill;
use intomind::{Event, Session};

fn stream(stack: &mut impl Stack) -> Result<(), Box<dyn std::error::Error>> {
    let mut session = Session::new();
    session.on_device_info(&stack.read(uuid_fill::DEVICE_INFO)?)?;
    let info = *session.info()?;

    let start = session.start_stream();
    stack.write(start.characteristic, &start.bytes, start.with_response)?;

    while let Some((characteristic, bytes)) = stack.next_notification() {
        for event in session.on_notification(characteristic, &bytes) {
            match event {
                Event::Samples(batch) => {
                    for row in 0..batch.rows() {
                        let uv = batch.microvolts(row, 0, &info); // channel 1, in microvolts
                        println!("{} {uv:.2}", batch.index + row as u32);
                    }
                }
                // None when the device restarted its count.
                Event::Gap(gap) => println!("gap {:?}", gap.samples_lost),
                Event::Duplicate { .. } => {} // another program is listening: dropped
                _ => {}
            }
        }
    }
    Ok(())
}

/// What your Bluetooth library provides.
trait Stack {
    fn read(&mut self, fill: u16) -> Result<Vec<u8>, Box<dyn std::error::Error>>;
    fn write(&mut self, fill: u16, bytes: &[u8], with_response: bool) -> Result<(), Box<dyn std::error::Error>>;
    fn next_notification(&mut self) -> Option<(u16, Vec<u8>)>;
}
```

`intomind::protocol::uuid128(fill)` gives each characteristic's full UUID.

## Commands

Every command is checked against what the device reported, and one the device cannot carry out returns an error rather than bytes.

```rust
use intomind::protocol::control::{indicator, mode};
use intomind::protocol::device_info::capability;

if session.can(capability::LEADOFF) {
    let command = session.set_leadoff(true)?;                      // refused on firmware older than 1.4.6
}
// Every batch then says whether detection was running, in `batch.leadoff_active`, and
// `session.leadoff_judged(&batch, row)` whether a row's lead-off is the device's verdict:
// a lead-off byte of zero is an attached electrode only where both hold.
let verbose = session.set_indicator(indicator::VERBOSE)?;          // silent, reserved, verbose
let identify = session.identify(5)?;                               // the status light winks for five seconds
let name = session.set_name("Ada", "Blue", "IntoMind One")?;       // refused unless it fits 29 bytes
let synthetic = session.set_mode(mode::SYNTHETIC)?;                // the generated signal
```

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact: its lead-off detection does not work, and every electrode reads off whether it touches skin or not. On such a device `session.set_leadoff(true)` is refused with `Error::NotCapable("leadoff")` before any command is made, and with detection on no row carries a verdict. `session.set_leadoff(false)` is not refused. From firmware 1.4.6 the device judges each electrode over a block of 0.512 s of samples, and until its first judgment of a stream every bit reads 0. A sample the device loses starts its block over, and each packet carries the bits of its last sample. So on firmware 1.4.6, in a stream the session started with detection on, no row carries a verdict until a batch whose last sample is the round(0.512 × rate)th or later. The count starts at the stream's first sample, and again at the first sample after a gap or a break before then. From firmware 1.4.7 the device says in each packet whether its bits are its judgment, and in any stream the session follows it with no count, since the first judgment can also come later, when the device has to start its 0.512 s over for a reason of its own, which the session cannot see. `session.judged_from(&batch)` gives the first row of a batch that carries one. Every row of a batch carries its packet's bits, so that is 0 or the batch's number of rows. While detection is on, the device samples at gain 1, and `batch.microvolts` scales each sample by the gain its batch carries.

## Processing on the device

```rust
use intomind::protocol::pipeline::{kind, Chain, Stage};
use intomind::{Command, Error, Session};

fn my_chain(session: &Session) -> Result<Command, Error> {
    let mut chain = Chain::NATURAL;                    // no stages
    chain.push(Stage::one(kind::HIGH_PASS, 5))?;       // 0.5 Hz, in tenths of a hertz
    chain.push(Stage::two(kind::NOTCH, 580, 620))?;    // 58 to 62 Hz
    chain.push(Stage::one(kind::LOW_PASS, 0))?;        // the automatic corner
    session.set_pipeline(&chain, 500)                  // refused, with the reason, if it cannot run at 500
}
```

## Embeddings

```rust
use intomind::embeddings::{Assembler, Form};

let ask = session.set_embeddings(Some(Form::Window))?;
let mut windows = Assembler::new(4, 20, Form::Window);  // channels, tokens per channel
// for each Event::Embedding(part): if let Some(window) = windows.feed(part) { ... }
```

## Run your own head

A transfer tells you what to write, and you tell it what the device answered.

```rust
use intomind::{Step, Transfer};

let mut transfer = Transfer::head(&session, 2, &blob)?;   // slot 2: slot 1 holds the open sex head
loop {
    match transfer.step(&blob) {
        Step::Send(command) => {
            write(&command);
            transfer.on_answer(&update_answer()?, &blob)?;
        }
        Step::Data { from, to, .. } => {
            write_data(&blob[from..to]);
            transfer.sent(to - from);
        }
        Step::Verified(_) => break,
    }
}
```

A write is never larger than 244 bytes or the device's own limit, and a link may carry less. Before the transfer starts, give it the largest write your system reports for the link, where above 20, with `transfer.limit_writes(n)`. Where no figure is given, it starts at 244. Tell it a data write the system refused while the link is up with `transfer.write_refused()`. Where it gives true, the transfer starts the file again at the next smaller size, and where it gives false, none remains, and the write's own error ends the transfer.

The file also starts again at a smaller size where a progress check shows the data is not arriving whole: the sizes are 101 bytes and then 20, and `step` asks for an abort and a start before the data. A link that goes down during that abort ends the transfer in the write's own error, or in `transfer.smaller_because()` where a progress check stopped the larger size. Only when 20 fails too does the transfer end in its error. `transfer.largest_write()` is the size a later transfer on the same connection is given with `limit_writes`.

`transfer.progress()` gives a figure after every answer. Show as progress only those the Python library reports: after a progress check that finds the device holding what was sent, after the answer to the start that begins the file again, and before the verdict where the device's answer to the first start says it already holds the whole file. A transfer's errors are in the Python library's words, such as "the device refused to start the transfer: busy".

Then select it with `session.select_head(2)` and turn predictions on with `session.set_predictions(true)`. Heads are trained in [Python](https://docs.intomind.com/python.html#the-model).

## The timebase

`Timebase` maps device time onto your computer's clock from time exchanges with the device. One exchange gives the offset between the clocks, and a rate needs at least three.

```rust
use intomind::{Exchange, Timebase};

let mut timebase = Timebase::new(info.time_tick_hz);
timebase.observe(Exchange { before, after, device_ticks });
let seconds = timebase.host_time(device_ticks);
```

The crates are tested against the protocol's conformance vectors, which the device's firmware generates from the code it runs.

## Record

The session records as the Python library records: the samples, the manifest, the markers and the checksums, in the same files, with the same manifest. The checksums are written last, so a run that dies on the way is never taken for a whole recording. Its clock is the Python library's too. Give each time exchange both of your computer's clocks, read either side of it, and the session fits the device's time against the clock that never steps. It holds the fit still while the device streams, so a recording's times never jump.

```rust
use intomind::capture::record::{Run, Setup};
use intomind::capture::recording::Collection;
use intomind::HostClocks;

// Each time exchange: send session.time_sync() and wait for its answer.
let before = HostClocks::now();
session.on_time_sync_clocks(&answer, before, HostClocks::now())?;

session.arm_recorder();             // then send reset_epoch() and start_stream()
// Every notification goes to session.on_notification, as in Connect and stream.
// Send stop_stream() at the end.
let mut run = Run::default();
run.extra.set("experiment", "my-experiment".into());
let recordings = Collection::open(Collection::default_dir());
let manifest = session.save_recording(&recordings, "my-recording", &Setup::default(), &run)?;
```

`Setup` declares what no code can discover: the adapter that carried the samples, facts about the hardware such as the mains frequency, and where the electrodes were put. What is not declared is written as unknown. A recording made here names the Rust crates as the software that made it, where one made by the Python library names Python. Everything else is the file the Python library writes from the same session.

## Recordings and exports

`intomind::capture` reads the recordings the Command Center and the Python library make, and exports them in the same six formats, with the same rules and the same summary. A BDF, EDF, CSV or TSV file exported here is the same file, byte for byte, as one exported from Python, and an NPZ or MATLAB file holds the same arrays.

```rust
use intomind::capture::{export, recording::Collection};

let recordings = Collection::open(Collection::default_dir());
let summary = export::export(&recordings, "my-recording", "bdf", None)?;   // also "edf", "npz", "csv", "tsv" and "mat"
println!("{} samples, largest error {} µV", summary["samples"], summary["max_error_uv"]);

let recording = recordings.load("my-recording")?;                       // refused if its checksums do not match
let ch1 = recording.uv(0)?;
```

`Collection::default_dir()` is the folder the Python library uses. An export with no path goes in `exports` beside it. An error from `intomind::capture` names a label, an export format, or a value a program gave its `Run` or `Setup`, in Rust's spelling. Rust's spelling is text in double quotes as `{:?}` writes a string, `true` and `false`, `null` for a JSON null, a float as `{:?}` writes one, such as `0.5` or `1e308`, a list in brackets and an object in braces. A recording one of whose samples carries no verdict on contact holds `leadoff_judged`, which `recording.leadoff_judged()` gives, and the session's recordings hold it as the Python library's do. What every file holds and promises is on [Recordings and files](https://docs.intomind.com/files.html).

## License

Free software under the GNU Affero General Public License, version 3. For a commercial license, write to contact@intomind.com.
