---
title: Updating
description: How to update an IntoMind One's firmware and model with the Command Center: what the Update section shows, the device each firmware is offered to, the one press that puts new firmware in both of the device's copies, the battery it needs, what the page says while it runs and when it stops, the model by its name and the firmware it needs to be changed or installed, what the device refuses, and the files IntoMind publishes.
url: https://docs.intomind.com/updating.html
---

# Updating

The Command Center's web page at https://neuroscientific.cc updates an IntoMind One's firmware and its model over Bluetooth, in Chrome or Edge, from the signed files IntoMind publishes at https://download.intomind.com. The program updates them the same way, from the same files. Units ship firmware 1.4.7.

## What the page shows

Open the page, connect the device, and open the Update tab of BCI settings. On a device that takes updates, the section shows the firmware the device runs, and on a device with room for a model, the model it runs, by its name, such as Mu 171K. Beside each it says what IntoMind offers, such as "Firmware 1.4.5. Firmware 1.4.6 is available." or "Model Mu 171K. Up to date." When the device runs firmware newer than the one offered, it says that. When the model on the device does not run, it says "The model on the device does not run." A device that does not answer when asked about its model shows no model line, and Check again asks it again.

Firmware is offered only to the device it is built for. download.intomind.com lists each device it serves with the hardware versions its firmware is built for, and the Command Center finds the connected device in that list by the hardware version the device reports. For a device the list does not name, or one that reports no hardware version, the section shows the firmware it runs, such as "Firmware 1.4.6.", and says "No update is offered for this device." It has Check again and no button that updates.

The page reads what IntoMind offers when the device connects, and again when you press Check again. When it cannot read it, it says so and asks you to press Check again, as in "Could not read what download.intomind.com offers: the site could not be reached. Press Check again." Where it has no reason to give, it says "Could not read what download.intomind.com offers. Press Check again." No file is fetched until you press a button for it.

## A button for each that differs

The section offers a button only for what differs. When IntoMind offers firmware newer than the device's, the button reads "Update the firmware to 1.4.6". When the device runs a model other than the one offered, it reads "Change the model to Mu 171K", and when the model on the device does not run, "Install model Mu 171K". Only the files for the button you press are fetched.

A model is changed or installed only on firmware 1.4.7 or later. On older firmware the section shows the model's line as usual, with no button for the model. Where download.intomind.com offers the device firmware 1.4.7 or later, it says in the button's place "Update the firmware to 1.4.7 or later first."

Before the model changes, the page reads your head slots from the device. If a head in them was not trained with the new model, and so won't fit it, the page names it and asks whether to go on. Such heads stay in their slots, and nothing is fetched unless you go on. Each head records the encoder it was trained on, as [The model and heads](https://docs.intomind.com/model.html) says. Install model asks nothing first, and recording and streaming from the electrodes work while the model on the device does not run.

## One press does the whole update

Each button runs its whole update with no second press. Under the firmware's button the section says "An update puts the new firmware in both of the device's copies, the one it runs and its backup. The device restarts twice and connects again by itself. Keep it switched on and close by until this says it is done." The Command Center sends the file for the copy the device does not run, the device checks it and restarts into it, and the Command Center then does the same for the other copy. Under the model's button the section says "A model change replaces the model on the device and restarts it once. Your heads stay in their slots."

Before anything is sent, the Command Center reads the device's battery and fetches every file the update needs. Under 5% battery and not plugged in, the update does not start, and the page says "Charge the device above 5%, or plug it in, before updating." A file that cannot be fetched stops the update with nothing sent, as in "Could not fetch firmware 1.4.6 from download.intomind.com: the site could not be reached. Nothing was sent to the device." What the site offers is read again at the press, and when it leaves nothing to update, the update ends with nothing sent, and the section shows what the device runs beside what the site now offers.

While the update runs, the page says each step, such as "Step 1 of 2. Sending firmware 1.4.6 to the device: 42%.", and the device's state reads "Taking an update", or "Restarting for an update" while it restarts. The live view pauses for the update and comes back when it ends. The page then says "Done. The device runs firmware 1.4.6, and its backup copy holds 1.4.6 too." or "Done. The device runs model Mu 171K." A restart selects the device's built-in head again, and when you had selected another, the page says "The device restarted, so its built-in head is selected again. Your heads are still in their slots."

From the press until the update ends, the Command Center sends the device nothing but the update and the library's clock check, which waits while a file is being sent. The device's other controls wait, and any other request for it is answered with its name, such as "Ada's Blue IntoMind One is taking an update. Wait until it ends." Disconnect asks first, and stops the update. Other devices work as before. Opened on its own in a browser, the page asks before it is closed or reloaded during an update, and another tab cannot take the device until the update ends. The buttons wait while a run is recording from the device, and a press while the device is still being set up after it connects waits for that to end.

## After the restart

The page connects to the device again by itself when it is back, and then says whether the device runs what it was sent. What it says follows the firmware the device reports, even when the device does not answer which of its copies it started from. New firmware starts on trial, and the device goes back to the firmware it ran if the new one cannot confirm itself. New weights are checked as the device starts.

If the device is not back within a minute, the page says "The device has not come back yet. Keep it switched on and close by, then press Connect to carry on." Press Connect once it is back, and the update carries on. The device may refuse to start the new firmware, or the request to start it may never reach the device. The page then says, for example, "The device holds firmware 1.4.6 but did not restart into it: the connection to the device dropped. It runs firmware 1.4.5. Press Update the firmware to 1.4.6 to try again." In the second step it says instead that the update is not finished, and in a model change that the model does not run, each with the reason. If the device stays connected and has not restarted into the new firmware, the page says "The device holds firmware 1.4.6 and starts it the next time it is switched on. Switch it off and on, then press Connect to carry on." If it still cannot connect, [Firmware updates](https://docs.intomind.com/device.html#firmware-updates) says what to do.

## When an update stops

When an update stops, the page says what happened, what the device runs, and what to press. Every stop is also said once in an error notice, except a stop you asked for with Disconnect. The same button carries on from what the device holds, as after "The update stopped while firmware 1.4.6 was being sent: the connection to the device dropped. The device runs firmware 1.4.5 as before. Press Update the firmware to 1.4.6 to carry on." An update that stops while the link to the device is still up has the device drop what it holds, so the same button sends the file again from the start.

The Command Center sends a file in writes of up to 244 bytes, and the program in writes no larger than the computer's Bluetooth says the link carries. When the computer refuses a write, or the device's progress checks show that the file is not arriving whole, the Command Center has the device drop what it holds. It then sends the file again from the start, in writes of 101 bytes, and then of 20, in the same press. The percentage counts only what the device's progress checks find it holds, so on a link that does not carry the larger writes whole it stays at 0 until the smaller writes arrive, and never goes up and back down. The page says nothing else of it. A device that holds part of the same file that does not match it is sent the file again the same way. When the file does not arrive whole in writes of 20 bytes either, the update stops, with a reason such as "the file arrived damaged".

When the first copy is done and the backup is not, the page says, for example, "The device runs firmware 1.4.6. The update is not finished: the connection to the device dropped. Press Finish the update." The section then reads "Firmware 1.4.6. The update is not finished: the backup copy does not hold 1.4.6 yet." and its button, "Finish the update", writes the backup copy alone. The Command Center keeps a note of this for that device on that computer, so the button is there the next time the device connects there. Opened on its own in a browser, the page keeps the note in that browser. From firmware 1.4.7 the device itself says what its backup copy holds, so a note left over on a device whose backup copy already holds the firmware it runs is dropped when the device connects, and the section reads "Up to date".

When new firmware does not start, the device goes back to the firmware it ran, and the page says "The device went back to firmware 1.4.5: firmware 1.4.6 did not start. Press Update the firmware to 1.4.6 to try again." When the device has not finished starting the firmware it runs, the update does not start, and the page says "The device has not finished starting the firmware it runs. Disconnect it, connect it again, then press the button again."

When a model change stops after the device began writing the model, the model on the device does not run until a model is installed. The page says, for example, "The update stopped while model Mu 171K was being sent: the connection to the device dropped. The model on the device does not run until a model is installed. Recording and streaming from the electrodes work as before. Press Install model Mu 171K."

## What the device refuses

The device checks every file it is sent and refuses one it should not run. The update then stops, and the page gives the device's reason in these words:

| The device refuses a file | The page gives the reason |
|---|---|
| whose security counter is lower than the installed image's | "the file is older than the firmware the device accepts" |
| whose signature is not valid | "the file is not signed by IntoMind" |
| whose content does not match its hash | "the file arrived damaged" |
| signed with a key the device does not hold, which it refuses as its first bytes arrive | "the file is not made for this device" |

When the device refuses a file it cannot write to its memory, the page gives the reason "the device could not write to its memory". For a file it refuses while busy with another transfer, the reason is "the device is busy with another transfer". A refused firmware file leaves the device on the firmware it runs, as in "The device refused firmware 1.4.6: the file is not signed by IntoMind. It runs firmware 1.4.5 as before." Before anything is sent, the Command Center itself refuses a file that is not the update it asked for, such as one built for the device's other copy. It says, for example, "Could not fetch firmware 1.4.6 from download.intomind.com. Nothing was sent to the device."

## What the site holds

| Path on https://download.intomind.com | What it holds |
|---|---|
| `devices.json` | every device the site serves, the folder its files are in, such as `one` for the IntoMind One, and the hardware versions that folder's firmware is built for |
| `one/latest.json` | the newest firmware for an IntoMind One, by its version, and the model a One runs, by its name and its id |
| `one/fw/<version>/app-a.imup` and `one/fw/<version>/app-b.imup` | that firmware, signed, built for each of the device's two copies, in a folder named for the version with dashes for dots, such as `one/fw/1-4-6/` |
| `model/<name>/weights.imup` | the model's weights, signed, in a folder named for the model's name in lowercase with a hyphen for each space, such as `model/mu-171k/weights.imup` for Mu 171K |
| `model/<name>/heads.json` | the heads IntoMind offers for that model, each by its name, what it gives, and its file |
| `model/<name>/head/<file>` | each of those heads, such as `model/mu-171k/head/age.imh`, which the Command Center offers as [The model and heads](https://docs.intomind.com/model.html#heads-from-intomind) says |
| `commandcenter/latest.json` | the newest Command Center, by its version, and the version of the library it runs on, which an installed Command Center reads as [Command Center](https://docs.intomind.com/command-center.html#updating-the-command-center) says |

`devices.json` is a JSON object with one field, `devices`, a list of the devices the site serves, each with its `name`, its `folder`, and the `hardware` versions its firmware is built for. A hardware version is under one device only.

```json
{"devices": [{"name": "IntoMind One", "folder": "one", "hardware": ["1.1.7"]}]}
```

`one/latest.json` is a JSON object with two fields: `firmware`, a version such as 1.4.6, and `model`, the model's `name` and its `id` in 16 hexadecimal digits.

```json
{"firmware": "1.4.6", "model": {"name": "Mu 171K", "id": "e2f9b60f411f0e73"}}
```

The model's id is the encoder id a head records. The Command Center compares it with the device's and with each head's, and shows the model by its name.

`model/mu-171k/heads.json` is a JSON object with one field, `heads`, a list of the heads offered for Mu 171K, each with its `name`, what it `gives`, and its `file` in `head/` beside the list. A model with no heads has no such list.

```json
{"heads": [{"name": "age", "gives": "age, in years", "file": "age.imh"}, {"name": "sex", "gives": "a score, higher for female", "file": "sex.imh"}]}
```
