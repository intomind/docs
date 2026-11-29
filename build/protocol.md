---
title: IntoMind BLE Protocol v1.4
description: Version 1.4 of the IntoMind Bluetooth protocol: USB power, the heads' encoder ids, embedding notifications that fit every link, lead-off detection on the IntoMind One and a flag for its judgments, an update as the device takes it, DISCONNECT, the sample index and the model's windows, the synthetic signal's timing and what it excludes, a device with no working model, and the copy not running in boot information.
url: https://docs.intomind.com/protocol.html
---

# IntoMind BLE Protocol v1.4

Status: as built in firmware 1.4.2 and later. Units ship firmware 1.4.7,
2026-11-27, which adds DISCONNECT, the copy not running in boot
information and a flag for lead-off judgments, and corrects what sections
29 and 31 to 33 describe (sections 28.3 and 29 to 34). Firmware 1.4.6,
2026-11-15, changed how the IntoMind One detects lead-off, with nothing on
the wire changed (section 28). Firmware 1.4.5, 2026-10-05, keeps every
queued sample at a numbering restart.
Firmware 1.4.1 built all of it but section 27, and firmware 1.4.0,
2026-10-02, all but sections 26 and 27. It supersedes 1.3 under the
rules of section 0 of 1.1: a 1.3 host works against a 1.4 device, and a
1.4 host reads a 1.3 device's version and asks it nothing new.

What 1.4 adds:

- **USB power** (section 25): a device that is not run on its wearer while
  plugged in refuses to stream the natural signal while USB power is
  present, and stops a stream of it when USB power appears. The generated
  signal of section 22 still streams. One control status.
- **The heads' encoder ids in a request of their own** (section 26), so
  that every answer fits. One control opcode.
- **Every embedding notification within 156 bytes** (section 27), so that
  every notification but EEG Data fits the smallest MTU the contract
  allows, as section 3 of 1.0 has always said. No new number.
- **An update as the device takes it** (section 29): how many writes the
  device holds, what START and FINISH answer, what ACTIVATE does when its
  answer cannot be sent, who sets the link's MTU and interval, and what the
  lamp shows during a transfer. No new number.
- **DISCONNECT** (section 30): a host asks the device to end the link from
  its own side. One control opcode.
- **The sample index and the model's windows** (section 31): the index
  starts at 1, a window is exactly the samples it names, no window spans a
  lost sample, a window says when a sample in it never reached the host,
  and the next output says when one before it was never sent. No new
  number.
- **The synthetic signal's timing and what it excludes** (section 32): its
  timestamps keep the device clock's time, a stream starts with index 1,
  and synthetic mode excludes lead-off detection and a weights update. No
  new number.
- **A device with no working model** (section 33): what it claims and what
  it answers. No new number.
- **The copy not running in boot information** (section 34). Four bytes
  appended to GET_BOOT_INFO.
- **A flag for lead-off judgments** (section 28.3). One data flag.

Sections 30 to 34, the flag, and the passages of section 29 marked so are
as built in firmware 1.4.7.

Some things defined earlier change. The LIST_HEADS trailer of 1.3 is
withdrawn, because with it the answer is longer than any answer may be,
and no device ever sent it (section 26.1). The size of an embedding
notification, which section 19.2 of 1.2 tied to the negotiated MTU with a
wrong count, is now at most 156 bytes on every link (section 27). From
firmware 1.4.7 the answer to GET_BOOT_INFO is 12 bytes where it was 8
(section 34), `window_samples`, capability bit 7 and `encoder_id` say what
sections 31.2 and 33 give them, and START, FINISH and QUERY answer as the
passages of section 29 marked "from firmware 1.4.7" say. Nothing else
already defined in 1.0, 1.1, 1.2, or 1.3 changes meaning, size, or number.
Section 29 otherwise changes nothing on the wire: it says what the device
does where sections 3, 6 and 9 of 1.0 and 1.1, and section 17.2 of 1.2,
say otherwise.

Two sentences of earlier versions are restated. Section 6 of 1.0 says
RESET_EPOCH zeroes `sample_index`: the first sample of a stream and of an
epoch is index 1 (section 31.1). Section 20.1 of 1.3 puts timed windows at
sample n × T × rate from the epoch: they start with the stream's first
sample, at index 1 + n × T × rate (section 31.5). Sections 31 to 33
otherwise say what a device does from firmware 1.4.7 where sections 5, 6
and 10 of 1.1, section 19 of 1.2 and sections 20, 22 and 23 of 1.3 name a
thing without defining it, or where the device did otherwise.

Device Info's `app_slot_bytes` and `weights_image_bytes` keep their
meaning. Firmware 1.4.0 divides its flash anew and reports 290816 and
401408 in them, where the field list of 1.0 shows the earlier
237568 and 507904. A host reads the two fields and never assumes them.

## Numbers assigned by 1.4

| Kind | Number | Meaning |
|---|---|---|
| Control status | 7 | refused while USB power is present, section 25 |
| Control opcode | 0x8A | LIST_HEAD_ENCODERS, section 26 |
| Control opcode | 0x54 | DISCONNECT, section 30, from firmware 1.4.7 |
| Data flag | bit 5 | `leadoff_judged`, section 28.3, from firmware 1.4.7 |
| GET_BOOT_INFO bytes 8..11 | appended | the copy not running, section 34, from firmware 1.4.7 |

None of these collides with a number in use or reserved (section 14 of
1.1, the numbers of 1.2 and 1.3). Control status 6 stays unassigned,
because the Update service answers 6 for a failed verification, and a
reader that sees both services should never meet one number with two
meanings.

## 25. USB power

The IntoMind One is not worn while it is plugged in. From 1.4 the device
holds to that itself: nothing that needs the device on someone's head runs
while USB power is present. USB power is what Status reports as
`usb_present`, flag bit 0.

### 25.1 What is refused

While `usb_present` is set, START_STREAM answers status 7 unless the
device is in the synthetic mode of section 22. That covers every mode that
reads the converter: the natural signal from the electrodes (mode 0), the
converter's own test signal (mode 1), and its shorted inputs (mode 2). The
converter is not started. Electrode contact quality and everything the
device computes from the natural signal ride on such a stream, so they do
not run either.

Settings are not refused: a host may choose a mode, a rate, a gain or a
chain while plugged in, and they take effect on the next stream.

Precedence, extending section 6 of 1.0: invalid argument, then
unsupported, then busy, then USB power, then hardware.

### 25.2 What stops

A stream of the natural signal that is running when USB power appears
ends at once. Its last sample is the last one converted before the device
saw USB power, and no sample after it is streamed. Samples already queued
are still sent, and every packet sent after the device saw USB power
carries `usb_present`, data flag bit 4, so a host can tell from the
packets alone. The next Status message, within one second, reads state 0
with `usb_present` set, and that pair is the reason. A host tells its user
to unplug to record. The samples streamed are complete and the stream
simply ends, so there is no gap inside it to mark. The device does not
resume when USB power goes away. A host starts a new stream.

### 25.3 What runs

The synthetic signal of section 22 streams while plugged in, with its
processing chain and the one model of section 22. So does everything that
does not read the electrodes: the connection, Device Info, settings, the
name, the lamp, updates, battery and charger state.

### 25.4 A 1.3 host

A 1.3 host does not know status 7. Under section 0 of 1.1 it treats any
status other than 0 as a refusal, so its user sees a stream that did not
start, or one that ended, with `usb_present` set in the same Status.

## 26. The heads' encoder ids

### 26.1 LIST_HEADS answers as it did in 1.2

1.3 appended to LIST_HEADS the encoder id each head names, one eight byte
id per record after the records (section 21.1 of 1.3). An IntoMind One
lists five records, the built-in slot and its four user slots, and with
the trailer that answer is 194 bytes. No answer on Control Response may be
longer than 156 bytes (section 3 of 1.0), so no device ever sent it:
firmware 1.3 and 1.4.0 answered LIST_HEADS with status 2.

From 1.4 LIST_HEADS answers exactly as in 1.2: `u8 active_slot, u8
n_entries`, then the records, and nothing after them. On the IntoMind One
the answer is 154 bytes. A 1.2 or 1.3 host parses it as it always has. The
encoder ids are in LIST_HEAD_ENCODERS.

### 26.2 LIST_HEAD_ENCODERS

| Opcode | Name | Arg | Response payload | Notes |
|---|---|---|---|---|
| 0x8A | LIST_HEAD_ENCODERS | | `u8 n_entries`, then `n_entries` records of 9 bytes | one record for each LIST_HEADS record, in the same order |

```
u8     slot
u8[8]  encoder_id   the id the head names, all zero for an empty slot or a head that does not say
```

On the IntoMind One the answer is 48 bytes. Without a model runtime the
request answers status 2, as LIST_HEADS does. A device before 1.4 answers
it with status 1, so a host asks it only of a device that reports 1.4 or
later.

A host does with these ids what section 21.1 of 1.3 says. A host that is
refused this request knows nothing of which encoder the heads name, and
shows each head as it shows one that does not say.

### 26.3 Every answer fits

No answer on Control Response, at its largest, is longer than 156 bytes.
A device that fails to compose an answer, which a device that keeps to
this contract never does, answers status 5. It never answers status 2,
which says the device does not do what was asked, and never answers
status 0 with less than the whole answer. The same holds on Update
Control, where the status is 5 as well.

## 27. Embedding notifications fit 156 bytes

Section 3 of 1.0 holds every notification and indication but EEG Data to
156 bytes, so that an MTU of 159, the smallest the contract allows for
them, carries each one whole. Section 19.2 of 1.2 said instead that an
embedding notification carries as many values as fit the negotiated MTU,
and that 96 values fit at that smallest MTU. The count is wrong: after the
28 byte header, 64 values fit. And firmware 1.2 to 1.4.1 kept neither
rule. It filled a part with up to 108 values, 244 bytes, whatever the MTU,
so the launch model's 76 value vectors each went as one notification of
180 bytes, which a host below an MTU of 183 received cut short.

From 1.4, as built in firmware 1.4.2, an embedding notification carries at
most 64 values, 156 bytes, on every link. A vector wider than that goes in
parts exactly as section 19.2 of 1.2 defines: each part names its `first`
value, and every part but the last sets `more_parts`. The launch model's
vectors go in two parts, 64 values and 12. A host puts parts back together
as it always has, so a 1.2 or 1.3 host reads them unchanged, and a
notification from an earlier firmware reads as it did.

No number is assigned, and nothing else changes.

## 28. Lead-off detection

SET_LEADOFF, `leadoff_active` and `loff_statp` keep their numbers and
meaning, and bit n set is still channel n+1 off. From firmware 1.4.7 one
data flag is added, bit 5 (section 28.3). Nothing else on the wire changes.
Section 28.1 holds for every device that claims the `leadoff` capability.
Sections 28.2 and 28.3 hold for the IntoMind One from firmware 1.4.6, which
detects lead-off in a way that works without a bias electrode, which it does
not have. Before 1.4.6, every electrode on it read off whether it touched skin
or not.

### 28.1 Detection and the signal

A device detects lead-off only while a host has turned detection on with
SET_LEADOFF 1, and it accepts SET_LEADOFF only while it is not streaming.
Every packet sent while detection is on has `leadoff_active` set, so a host
can tell which samples were taken with detection on. On a device that detects
lead-off by passing a current through the electrodes, as the IntoMind One
does, that current may distort the signal for as long as detection is on. A
host that wants the signal without it sends SET_LEADOFF 0 before starting the
stream.

### 28.2 Gain 1 while detection is on

While detection is on the device samples at gain 1. Every packet's
`gain_code` and Status's `gain_code` say so: they carry 0, gain 1, for as
long as detection is on, whatever gain a host chose. A SET_GAIN sent while
detection is on is accepted, and that gain is in force the moment
detection goes off. A host scales every sample by the gain its packet
carries, as section 5 of 1.0 says, and needs no change for this.

### 28.3 When the bits mean something

Each electrode is judged over 0.512 s of samples, and the judgment is
renewed every 0.512 s for as long as the stream runs. Until the first
judgment of a stream, every bit reads 0. A host that judges contact from
a check uses the samples after the first 0.512 s, and a check of one
second leaves about half a second to judge from. A check of three seconds
leaves five judgments.

From firmware 1.4.7 a packet says whether its bits are a judgment. Data
flag bit 5, `leadoff_judged`, is set when `loff_statp` in that packet is
the device's judgment of each electrode. It is clear while detection is on
and no judgment has been made yet in the stream, when the bits read 0 and
say nothing, and it is clear whenever `leadoff_active` is clear. Once a
stream has a judgment the bit stays set to the stream's end, and the bits
are the latest judgment.

The first judgment comes 0.512 s after the stream's first sample only when
nothing interrupts it. A lost sample starts the 0.512 s over. So does a
reversal of the detection current that does not take: the device reverses
that current every 0.256 s, and when a reversal fails, the 0.512 s under
way has no proper wave to judge and is started over. A host cannot see
that. So on a
device with firmware 1.4.7 or later a host reads the bits from the packets
that carry bit 5, and keeps no clock of its own. A device before 1.4.7
never sets the bit, and a host judges its bits from 0.512 s after the
stream's first sample, as above.

The reference electrode is not judged, and no bit stands for it.

## 29. An update as the device takes it

Sections 3, 6 and 9 of 1.0 and 1.1, and section 17.2 of 1.2, say several
things about an update and about the link that the device does otherwise.
This section says what the device does, as built in firmware 1.4.2 and
later. No number is assigned. Five passages are marked "from firmware
1.4.7": there the device does from 1.4.7 what the passage says, and did
before it what the text around it says. Three of them change what a host
reads in an answer: `chunk_max` in START's (29.2), FINISH's status on a
failed transfer, and the bytes QUERY's `crc32` covers (29.3). No other
request or answer changes.

### 29.1 Writes, and the progress check

Section 9.3 says the link layer delivers Update Data writes without loss,
and suggests a QUERY every 32 writes. Writes reach the device in the order
they were sent, and the device can still lose them. While a transfer is
under way the device holds at most 8 writes and requests that it has not
yet acted on, and it loses whatever arrives beyond them: a lost write's
bytes are missing from the transfer, and a lost request is never answered.

A host sends at most 8 writes, then QUERY, and waits for the answer before
it writes again. It compares `offset` and `crc32` with its own count. When
the device holds fewer bytes than the host has sent, the host continues
from `offset`.

### 29.2 What START answers

- `chunk_max` equals `update_chunk_max` in Device Info whatever the MTU.
  Section 9.2 says it is smaller when the MTU is smaller, and it is not.
  On a link whose MTU is below 247, a host writes at most MTU − 3 bytes at
  a time.
  From firmware 1.4.7 `chunk_max` is what section 9.2 says it is: the
  smaller of `update_chunk_max` and the link's MTU less 3, as the link
  stands when START is answered. A host that cannot read the link's MTU
  writes `chunk_max` bytes at a time. An identical START sent on another
  link, as after a reconnect, is answered for that link.
- `resume_offset` counts the bytes held from an identical START whose
  transfer the device is still receiving, and is 0 otherwise. A dropped
  link does not end a transfer: the device holds it until FINISH, ABORT or
  a restart, and a host that reconnects sends the identical START and
  continues from `resume_offset`.
- A transfer that has completed, failed or been aborted is not resumed.
  START then begins a new transfer at offset 0, whatever its parameters.
  While the device is receiving a transfer, a START with other parameters
  is refused with status 3.

### 29.3 A file the device refuses

Section 9.4 says the device rejects an image linked for the other slot
before any flash is written. It does the same for every fault it can see
in the envelope. The device checks the envelope as soon as its 32 bytes
have arrived. An envelope that is malformed, names the other target or the
other slot, carries an unknown `key_id`, states a length that disagrees
with `total_len`, or states a payload larger than the region it is for
fails the transfer there: QUERY reports state 3 with `offset` 32, and the
device takes no further writes. FINISH then gives the reason in
`verify_result`.

FINISH sent before all `total_len` bytes have arrived fails the transfer
with status 6 and `verify_result` 1. A failed transfer cannot be resumed.

From firmware 1.4.7, FINISH on a transfer that has already failed answers
status 6 with the reason in `verify_result`, as section 9.2 has it. Before
1.4.7 it answered status 4 with the same reason.

From firmware 1.4.7, QUERY's `crc32` covers exactly the `offset` bytes it
reports. On a file refused at its envelope that is the envelope's 32
bytes. Before 1.4.7 it covered the whole of the write that carried the
envelope's last byte.

### 29.4 ACTIVATE

The device answers ACTIVATE and then restarts (section 9.2). When the
answer cannot be sent, as on a link that has just dropped, the device does
not restart. The activation still holds: the new application image
starts, or the new weights load, the next time the device starts.

Once the device has acted on ACTIVATE it holds no transfer, and a second
ACTIVATE is answered with status 4.

### 29.5 The link, and the Control Point during a transfer

Section 3 says the device requests an ATT MTU of 247 and a connection
interval. The device requests neither. The host asks for the MTU, and the
device agrees to at most 247. The host chooses the connection interval.

From firmware 1.4.7 the device asks for one thing. Five seconds after a
connection, when the link's supervision timeout is under 4 seconds, it asks
the host for a timeout of 4 seconds, with the connection interval and the
latency the link already has, so that a short dropout in the radio does
not end the link and the stream with it. A host may refuse, and the link
then stays as the host set it. On a link whose timeout is 4 seconds or
more the device asks for nothing.

Section 6 gives the Control Point's status 3 as "refused while streaming
or while a transfer is active". The device refuses no Control Point
request because a transfer is active. What a stream and a transfer
exclude is in section 9.1: START is refused with status 3 while the device
streams.

### 29.6 The lamp during a transfer

Section 17.2 of 1.2 says the lamp shows "update in progress" while an
image is being carried over the update service, and names only an image.
The update service carries a user head as well (section 9 of 1.1), and the
lamp shows "update in progress" during every transfer over the update
service, a head included.

From firmware 1.4.7 the lamp shows it while a transfer is being received,
and while a verified image waits for ACTIVATE, and at no other time. A
head's transfer is over at its verified FINISH, because nothing activates
a head. A Control Point request during a transfer does not change what
the lamp shows. Before 1.4.7 such a request put the lamp back to connected
until the next Update Control request, and a head's finished transfer left
it showing "update in progress" until the next Control Point request.

## 30. DISCONNECT

A program that lets go of a link does not always end it. Some systems keep
the link to a paired device after the program that used it has let go, and
the device then stays connected, does not advertise, and cannot be found
by another host until it is switched off. Only the device can end such a
link. From firmware 1.4.7 a host can ask it to.

| Opcode | Name | Arg | Response payload | Notes |
|---|---|---|---|---|
| 0x54 | DISCONNECT | | | the device answers, then ends the link from its own side |

The device answers status 0 and then disconnects. It disconnects once the
host has confirmed the answer, and it disconnects all the same when the
answer could not be sent.

What follows is what follows any lost link. A stream stops, and embeddings
are turned off (section 19 of 1.2). A transfer under way is kept (section
29.2). CLEAR_BONDS, when it was asked for, takes effect (section 6 of
1.0). The device then advertises again.

DISCONNECT takes no argument. Sent with one it answers status 1, and the
link stays.

A device before firmware 1.4.7 does not know the request and answers
status 1, as it answers every opcode it does not know. A host that gets
status 1, or no answer, lets go of the link as it did before.

## 31. The sample index, and the model's windows

Section 10 of 1.1 says a window is the `window_samples` raw samples
starting at `sample_index`, and that a host aligns predictions with its
recording through the index it uses for the stream. Section 2 says any
loss is announced. This section says what the device does from firmware
1.4.7 so that both hold for predictions (section 10 of 1.1) and embeddings
(section 19 of 1.2) at every rate and across every loss.

### 31.1 The index starts at 1

The first sample of a stream carries `sample_index` 1, and so does the
first sample after RESET_EPOCH, in EEG Data and in synthetic data
(section 22 of 1.3) alike. Section 6 of 1.0 says RESET_EPOCH zeroes the
index. The count is zeroed, and the first sample after it is 1.

The measured stream has been numbered this way by every firmware. From
firmware 1.4.7 the synthetic stream is too. Before 1.4.7 the first
synthetic sample after RESET_EPOCH carried 0.

The first packet of a stream, and the first after RESET_EPOCH, is flagged
as a break with no count (section 5). When that packet's `sample_index` is
n, greater than 1, the n − 1 samples before it were lost at the start.

### 31.2 A window is the samples it names

- `sample_index` and `device_time` are the index and the device time of
  the window's first raw sample, the values that sample carries in the
  stream. Before 1.4.7 `device_time` was worked out from the stream's
  start at the nominal rate, and moved away from the sample's own time as
  the stream ran.
- `window_samples` is the window's length in raw samples at the stream's
  rate. For the launch model's window of 2000 samples at its native 500
  SPS that is 1000 at 250 SPS, 2000 at 500 and 4000 at 1000. Before 1.4.7
  the field read 2000 at every rate.
- A window starts on a sample of the stream. At 250 SPS, where the model's
  copy holds a value between each two samples, a window starts on a
  sample and never between two.
- The model's copy takes consecutive samples only. When the stream loses a
  sample, a step in the index (section 5), the copy starts over at the
  next sample, as it does at a new stream. No window spans a lost sample,
  and a result that was being computed when the sample was lost is not
  sent. Before 1.4.7 the copy closed the hole up, and every later window
  of the stream named an index too early by the number of samples lost.
- RESET_EPOCH starts the copy over as well. No window spans a reset, and
  the windows after it are numbered in the new epoch. Before 1.4.7 they
  kept the old epoch's numbers.

### 31.3 `gap_in_window`

Bit 0 of the prediction flags and of the embedding flags is named in
section 10 of 1.1 and section 19.2 of 1.2 and defined in neither. It is
set when at least one raw sample inside the window never reached the host.

With 31.2, no window holds a sample the device never took, since such a
loss starts the model's copy over. What remains is a sample the device
took and could not keep for the host, because its buffer of samples
waiting to be sent was full: the model had the sample, the host did not,
and the stream marks the loss (section 5). The window that holds such a
sample sets bit 0. A host that sees the bit knows its own recording has a
hole inside that window. Before 1.4.7 the bit was never set.

### 31.4 An output the device made and could not send

Section 20.3 of 1.3 sets bit 1 on a window when at least one window
between it and the one described before it went undescribed. From
firmware 1.4.7 that covers every output the device made and the host
never got:

- A prediction that gave way in the device's queue. The device queues
  predictions for the host and never waits for it. When the queue is full
  the oldest prediction gives way to the newest. Before 1.4.7 a full queue
  lost the newest and the oldest.
- A prediction, or a part of an embedding, that the link could not carry
  whole, on a link whose MTU is under the 159 that section 3 of 1.0
  requires.
- An embedding window the host did not finish taking in the time the
  device allows a part.
- An embedding window left incomplete by a change of form (31.6).
- The windows around a lost sample (31.2), when a window had been
  described earlier in the stream.

The next prediction that is sent carries bit 1, and so does every part of
the next embedding window the device builds. Predictions and embeddings
are marked each on their own. As section 20.3 says, the bit is clear on
the first window described after START, and it is clear on the first
after RESET_EPOCH.

At each new connection the device empties its queues of predictions and
embeddings, and at the end of each connection it starts the model's copy
over. A host never receives an output made for the host before it.

### 31.5 Timed windows start with the stream's first sample

Section 20.1 of 1.3 puts the windows of an interval T at sample
n × T × rate from the epoch, for n = 0, 1, 2 and on. With the first sample
at index 1, window n starts at index 1 + n × T × rate, and the first window
begins with the stream's first sample.

Interval 0 is not on that grid. The device takes the newest complete
window at the moment its pass begins (section 20.1), which is a few
samples after that window's last sample arrived. The first window of a
stream therefore starts a few samples after index 1, and the windows that
follow it back to back keep that start. Section 20.1 says 0 and 4 describe
the same windows on the IntoMind One. They are windows of the same length
at the same spacing, and they start a few samples apart.

Before 1.4.7 the device started timed windows at index n × T × rate for
n = 1, 2 and on, so the first T × rate − 1 samples of a stream were in no
window.

After a lost sample the grid is where it was. The next window described
is the first one on the grid that the model's copy holds whole (31.2).

### 31.6 A change of the embeddings form

SET_EMBEDDINGS (section 19.1 of 1.2) may be sent while embeddings are on.
From firmware 1.4.7 the new form takes effect at once. The device stops
building and sending the earlier form when it acts on the request, so
nothing in the earlier form follows the answer to SET_EMBEDDINGS except a
notification that was already on its way to the link. A window that was
going out when the form changed is left incomplete, and the next window
carries bit 1 (31.4). A window the model was still computing is sent in
the new form. Form 0 stops embeddings the same way.

A host puts its reader for the new form in place when the answer arrives.
Before 1.4.7 the device finished the window it was sending in the earlier
form.

## 32. The synthetic signal

### 32.1 Its timing

Section 22 of 1.3 streams synthetic samples with the stream's own
timestamps, indices and cadence. From firmware 1.4.7:

- A synthetic stream's samples are 1/500 s apart in `device_time` from its
  first sample, and each sample is issued when the device clock reaches
  its time. A synthetic packet's `device_time` and TIME_SYNC
  (section 6 of 1.0) therefore stay together for as long as the stream
  runs. Before 1.4.7 samples left the device slower than their timestamps
  said, and the timestamps fell steadily behind the device clock.
- A stream starts when the generator has made its first slice. START is
  answered at once, and the first packet follows when that slice is
  ready. Its first sample is index 1, and its `device_time` is the moment
  it was issued. Before 1.4.7 the stream's clock started at START, the
  samples due before the first slice was ready were passed over, and the
  stream opened at whatever index the generator had caught up at, flagged
  as an ordinary start.
- A slice that is not ready when its samples are due is still a gap the
  stream marks, as section 22.2 says.

### 32.2 Synthetic mode and lead-off detection

Synthetic mode and lead-off detection exclude each other, as synthetic
mode and the model do (sections 22.1 and 22.4 of 1.3). Detection measures
the electrodes through the converter, which a synthetic stream does not
run.

- SET_MODE 3 answers status 3 while detection is on.
- SET_LEADOFF 1 answers status 3 in synthetic mode. SET_LEADOFF 0 is not
  refused.

A synthetic packet therefore never has `leadoff_active` set. Before 1.4.7
both requests were accepted, and a synthetic packet could say detection
was on over samples no electrode had produced, with every lead-off bit 0.

### 32.3 Synthetic mode and a weights update

The generator and its decoder travel in the weights image (section 22 of
1.3), and that image is written in place (section 23 of 1.3).

- While a weights transfer is in progress, a device that is not in
  synthetic mode answers SET_MODE 3 with status 3, and one that is answers
  START_STREAM with status 3.
- After a transfer that wrote to the weights and did not end in a restart,
  when GET_MODEL_INFO reports state 1, both requests answer status 2 until
  a restart puts verified weights in force.
- The `generator` byte of GET_MODEL_INFO (section 20.2 of 1.3) reads 0 in
  both cases.

A converter mode is never refused for the weights, and the measured
signal streams whatever state they are in. Before 1.4.7 neither request
was refused.

## 33. A device with no working model

A device that carries the model runtime can be without weights it vouches
for: its weights did not verify at power on, or a weights transfer wrote
to them and did not end in a restart (section 23 of 1.3). From firmware
1.4.7 such a device says so the same way everywhere.

- **Device Info.** A device whose weights did not verify at power on sets
  capability bit 7, model, and leaves bits 8 (model_ready), 9, 12 and 15
  clear. Before 1.4.7 bit 7 was clear as well, and the device read
  as one built without a model. Device Info says how the weights stood at
  power on. GET_MODEL_INFO says how they stand now.
- **GET_MODEL_INFO** answers status 0 with `model_state` 1. Before 1.4.7
  it answered status 2.
- **Every other model request** answers status 2: SET_PREDICTIONS,
  SELECT_HEAD, LIST_HEADS, LIST_HEAD_ENCODERS, REMOVE_HEAD,
  SET_MODEL_INTERVAL, GET_MODEL_INTERVAL, SET_PREDICTION_INPUT,
  GET_PREDICTION_INPUT, and SET_EMBEDDINGS with a form other than 0. A
  device that claimed embeddings at power on still answers SET_EMBEDDINGS
  0 with status 0, so a host can always turn them off. Before 1.4.7, after
  a transfer had broken the weights, SET_PREDICTION_INPUT,
  GET_PREDICTION_INPUT and SET_EMBEDDINGS were still accepted, and
  embeddings a host had asked for never came.
- **`encoder_id`** in GET_MODEL_INFO reads zero unless `model_state` is 2,
  as section 6 of 1.1 says. With no weights there is no model to name, and
  during a weights transfer, state 3, the old id no longer names what the
  device holds. Before 1.4.7 the device kept showing the old id during a
  transfer.
- **A transfer leaves the model as it finds it** (section 23 of 1.3). A
  model that was not working before a weights transfer is not working
  after one that is aborted or fails. Before 1.4.7 a transfer that was
  aborted before it wrote anything left such a device reporting state 2.
- **The weights version.** `weights_major`, `weights_minor` and
  `weights_patch` read 0 on the IntoMind One. Its weights carry no version
  of their own, and `encoder_id` is what tells one model from another.

A host re-reads GET_MODEL_INFO after any weights transfer, as section 23
of 1.3 says.

## 34. Boot information: the copy not running

GET_BOOT_INFO (section 6 of 1.0) gains four bytes, appended at offset 8:

```
offset type   field
8      u8     other_state    the application copy the device is not running:
                             0 no image it would start
                             1 written and activated, waiting for its first start
                             2 started on trial and not yet confirmed
                             3 ran and confirmed itself
                             4 refused: it did not start on trial, or it is older than the device accepts
                             5 being written by an update since the device started
9      u8     other_major
10     u8     other_minor
11     u8     other_patch    the firmware version that copy holds, 0.0.0 in states 0 and 5
```

A 1.0 host reads eight bytes and never sees them. A host reading a device
before firmware 1.4.7 sees the answer end at eight bytes and knows nothing
of the other copy.

States 0 to 4 are what the device's own boot record says of that copy, as
the device found it when it last started. From the first byte an update
writes to that copy, the state reads 5 and the version 0.0.0 until the
device next starts, because the record no longer describes what the copy
holds.

A host learns from these bytes whether the copy a device would fall back
to holds the firmware it expects: state 3, with that version.
