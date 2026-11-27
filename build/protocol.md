---
title: IntoMind BLE Protocol v1.4
description: Version 1.4 of the IntoMind Bluetooth protocol: USB power, the heads' encoder ids, embedding notifications that fit every link, lead-off detection on the IntoMind One, and an update as the device takes it.
url: https://docs.intomind.com/protocol.html
---

# IntoMind BLE Protocol v1.4

Status: as built in firmware 1.4.2 and later. Units ship firmware 1.4.6,
2026-11-15, which changes how the IntoMind One detects lead-off, with
nothing on the wire changed (section 28). Firmware 1.4.5, 2026-10-05,
keeps every queued sample at a numbering restart.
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

Two things defined earlier change. The LIST_HEADS trailer of 1.3 is
withdrawn, because with it the answer is longer than any answer may be,
and no device ever sent it (section 26.1). And the size of an embedding
notification, which section 19.2 of 1.2 tied to the negotiated MTU with a
wrong count, is now at most 156 bytes on every link (section 27). Nothing
else already defined in 1.0, 1.1, 1.2, or 1.3 changes meaning, size, or
number. Section 29 changes nothing on the wire: it says what the device
does where sections 3, 6 and 9 of 1.0 and 1.1, and section 17.2 of 1.2,
say otherwise.

Device Info's `app_slot_bytes` and `weights_image_bytes` keep their
meaning. Firmware 1.4.0 divides its flash anew and reports 290816 and
401408 in them, where the field list of 1.0 shows the earlier
237568 and 507904. A host reads the two fields and never assumes them.

## Numbers assigned by 1.4

| Kind | Number | Meaning |
|---|---|---|
| Control status | 7 | refused while USB power is present, section 25 |
| Control opcode | 0x8A | LIST_HEAD_ENCODERS, section 26 |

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

Nothing on the wire changes: SET_LEADOFF, `leadoff_active` and `loff_statp`
keep their numbers and meaning, and bit n set is still channel n+1 off.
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

The reference electrode is not judged, and no bit stands for it.

## 29. An update as the device takes it

Sections 3, 6 and 9 of 1.0 and 1.1, and section 17.2 of 1.2, say several
things about an update and about the link that the device does otherwise.
This section says what the device does, as built in firmware 1.4.2 and
later. No number is assigned, and nothing on the wire changes.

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
