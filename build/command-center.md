---
title: Command Center
description: The Neuroscientific Command Center for the IntoMind One, as a web page in Chrome or Edge and as a program on your computer: install and run it, connect one device or several, watch the signal and each device's state, check electrode contact, record, analyze, export, use the model, set up and update the device, update the Command Center itself, load your own experiments, use the page without the program, and report an issue.
url: https://docs.intomind.com/command-center.html
---

# Command Center

The Neuroscientific Command Center, built by IntoMind, is the app for using an IntoMind One from your computer. It comes two ways: a web page at https://neuroscientific.cc that runs in Chrome or Edge with nothing to install, and a program that runs a small server on your computer and shows its page in your browser. Either way you connect to one device or several, watch the signal, record, and export, and your recordings stay on your computer.

```sh
git clone https://github.com/intomind/commandcenter
cd commandcenter
pip install 'intomind[analysis]>=1.4.4' aiohttp
python3 hub.py
```

Then open http://localhost:8080. It needs Python 3.11 or newer and the `intomind` library 1.4.4 or later. Started on an older library, it ends before it sets anything up and says so, as in "The Command Center needs the intomind library 1.4.4 or later. This computer has 1.4.3." If another program already uses port 8080, it stops at once and says so. The page also works with no device connected, so you can review recordings anywhere. On Linux, `./install-launcher.sh` adds it to your applications. Its icon starts the program on the first Python that has the modules the program needs and an `intomind` library new enough for it. Where none has such a library, it says the program's sentence, and to install the library or set `COMMAND_CENTER_PYTHON` to a Python that has it. Its page links to its own user guide and developer guide.

## What it does

- Lists the IntoMind devices nearby and connects only the ones you pick, one or several, and the program's list puts the one you picked last time first. The Device tab of BCI settings shows the selected device's firmware where the device reports it, from Intermediate its channels, and in Advanced its protocol version where the device reports it.
- Shows the live signal of every connected device, up to four channels of each, every trace labeled with its device and with its channel's own unit. While contact detection is on, each channel's trace says "contact unknown" until the device first judges its electrodes, and then says whether the channel's electrode is attached or off. The IntoMind One, from firmware 1.4.6, first judges its electrodes 0.512 seconds after its stream starts with detection on, or later where samples were lost before then. A device's detection is on while its Contact detection setting is on and while a contact check runs on it, and the traces of a device whose detection is on say the signal may be distorted.
- Records, with markers or with cued protocols such as eyes open and closed, blinks, jaw clenches and eye movements, and trains a head on states it cues in turn.
- Asks where an IntoMind One sits before a run, and every recording from it says so.
- Reads recordings back, runs analyses on them, and exports them.
- Uploads and removes heads, selects a head on the device and shows its predictions, sets how often the model runs, and saves the model's embeddings to a file for training heads.
- Sets the status light and the device's name, and makes the device identify itself.
- Says above the trace when the selected device's signal does not come from the electrodes, and when another program on the computer is also listening to the selected device. It also says when more than two devices are connected, or when two or more are set to stream above 250 samples per second, a load beyond what [one computer is known to carry](https://docs.intomind.com/device.html#several-devices-at-once). It then says that nothing is refused, so each recording should be watched for gaps.

The page has three levels, Basic, Intermediate and Advanced. Each level shows in BCI settings what is needed at it, and whatever it shows of a setting you can change there, where the device lets it be changed. Basic shows what a first-time user needs. In the Device tab that is the device's name, state, battery and firmware, its name to change, and Identify this device. In the Signal tab it is Check electrode contact and the mains region, in the Model tab the head and predictions on or off, and in the Update tab the update. In Basic, an experiment offers only its everyday settings, such as its length, its repetitions and its trials. Intermediate adds what a person who records changes. In the Device tab it adds the device's hardware, channels, resolution and link, its battery's voltage, Read again and Forget other computers. In the Signal tab it adds the Configuration list, with the gain, the sample rate, contact detection and the light, and the device's processing chain. In the Model tab it adds how often the model works on a window, what the model reads, your slots, Embeddings and your own training. It also offers every setting of an experiment, and shows the window and scale of the traces. Advanced adds what an engineer reads. In the Device tab it adds the device's vendor and protocol and how it started. In the Signal tab it adds the settings a device marks for Advanced, such as the signal source and the bias. In the Model tab it adds what the model is made of and a chain of the model's own. It also shows the filters and parameters of an analysis. It adds the Diagnostics tab, with the device's own diagnostics, each on a device that offers it. They are its ADC's settings read from the registers, the bias output it measured in millivolts, and the kinds of stage its processing chains can be built from. Reading one changes nothing on the device, and the live view pauses while the registers are read. At every level the traces say when the signal is not the electrodes and when contact detection is on.

## Electrode contact

On a device that reports lead-off detection, the Signal tab of BCI settings offers Check electrode contact. The check turns lead-off detection on, streams for three seconds, reads which electrodes the device found attached, and turns detection off again. It reads only the samples after the device's first judgment, 0.512 s in or later.

Contact detection can also be left on as a setting, and each channel's trace then says whether its electrode is attached. It passes a very small current through every electrode, which may distort the signal, so it is off unless you turn it on. While contact detection is on, the IntoMind One samples at gain 1, and a gain chosen meanwhile takes effect when detection goes off.

## Several devices

Add device, shown once a device is connected, connects another device beside those connected. With two or more connected, each is listed at the top of the window, and clicking one selects it: BCI settings then shows its settings, contact and model, and the Experiment panel its position. Every connected device is drawn live. To record from several at once, tick each one in the Experiment panel's list headed "record from, and who wears each", and type who wears it beside it. The experiment runs on all of them together, and each device is saved as its own recording, named by the run and by the device, with who wore it and, under `together`, the names of the recordings made with it. A step's cues go into the recordings of the devices that step records, and a marker you place goes into every recording. When a device's link drops during a run, what that device recorded is saved, marked as ended by a lost link, while the others carry on. A device plugged into USB while it records ends its stream, and its recording is saved complete up to that moment.

Several experiments can run at once, each on its own devices, in its own panel with its own Stop, markers, cue and progress. A run is refused a device that is taking an update, and a device that another run is recording at that moment, because a second recording would restart its sample count.

Recordings made together, by one run, are listed as one group, and clicking the group's heading selects all of them. With several recordings selected, an analysis that takes recordings together runs once on all of them, and the power spectrum runs once as one chart of all of them. Any other analysis runs on each in turn, with every result shown under its recording's name.

## Each device

The Device tab of BCI settings says what a device is doing: connecting, connected and not streaming, streaming, recording, taking an update, restarting for an update, plugged in, or disconnected. It also says which signal it streams when that is not the electrodes. With two or more devices connected, its entry at the top of the window shows the same words when you point at it. Its trace's label says when it is plugged in, taking an update, restarting for one or disconnected, and which signal it streams when that is not the electrodes. Plugged in means an IntoMind device is on [USB power](https://docs.intomind.com/device.html#charging) and so stopped streaming, and its live view starts again by itself when you unplug it, once no run holds it.

Each connected device shows its battery at the top of the window, between its light and its name: a small cell filled to the charge, then the percent, such as 61%, as the device itself last reported it. A device that reports no battery shows none.

For an IntoMind device, the Device tab also says what its battery is doing, when the device measures it: the charge and the charger's state, and from Intermediate the voltage. In Advanced it says which of its two firmware slots it started from, whether the firmware in that slot has confirmed itself or is on trial, why the device last started, and how many times it has started. Read again, from Intermediate, reads all of this from the device once more.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact: its lead-off detection does not work, and every electrode reads off whether it touches skin or not. On such a device the page offers no contact check and no contact detection, with or without the program. In place of each it says, with the device's own version: "This device's firmware (1.4.5) cannot check electrode contact. Update it to 1.4.6 or later." The program, and the page with no program behind it, refuse a contact check there, and contact detection turned on, in the same words, before anything is sent to the device. [Updating](https://docs.intomind.com/updating.html) says how to update the firmware.

Forget other computers has the device forget every computer paired with it except yours, the next time your computer disconnects from it. Each of the others then has to [pair again](https://docs.intomind.com/device.html#connecting) before it can connect. The page asks first, naming the device.

On a device that drives a bias electrode, you can set the bias in the Signal tab of BCI settings, in Advanced: off, on or loop open. [The protocol](https://docs.intomind.com/protocol-1-1.html#165-bias) has the bias off at power on, and the device cannot report it, so the page shows it as unknown until you set it. The recordings list shows the bias a recording's run was set to, where its setup gave one, and no bias where it gave none, as for every recording of an IntoMind One.

From Intermediate, the Model tab of BCI settings says what [the model reads](https://docs.intomind.com/model.html#what-the-model-reads), and you can point it at a source the device offers: the stream as it is or the natural, unfiltered signal. In Advanced, on a device that runs processing chains, you can also point it at a chain of the model's own. The device keeps the choice until it is changed or predictions are turned off.

## Updates

On a device that takes updates, the Update tab of BCI settings shows the [firmware](https://docs.intomind.com/device.html#firmware-updates) the device runs, and the [model](https://docs.intomind.com/model.html#the-weights) on a device with room for one, by its name, such as Mu 171K. Each is shown beside what IntoMind offers at download.intomind.com, or Up to date. What it offers is read when the device connects, and Check again reads it once more. A button appears for each that differs, Update the firmware and Change the model, or Install model where the model on the device does not run, and only that is fetched. A device that does not answer when asked about its model shows no model line, and Check again asks it again. [Updating](https://docs.intomind.com/updating.html) says which device is offered firmware, and the firmware a model change needs. Before the model changes, the page names the heads in your slots that were not trained with the new model, so they won't fit it. Heads come from your own files, from training them in the page, or from [IntoMind's heads](https://docs.intomind.com/model.html#heads-from-intomind) for the model.

Each button runs its whole update on one press, as [Updating](https://docs.intomind.com/updating.html) says. Update the firmware puts the new firmware in both of the device's copies, the one it runs and its backup, so the device restarts twice, and the page connects it again by itself each time. New firmware starts on trial, and if it cannot confirm itself the device goes back to the firmware it ran. Under 5% battery and not plugged in, an update does not start, and the page says to charge the device or plug it in. The page shows each step and its progress, and says how the update ended. When an update stops, the page says what happened, what the device runs and what to press, and where the backup copy does not yet hold the new firmware, the button reads Finish the update. Every stop is also said once in an error notice, except a stop you asked for with Disconnect. From the press until the update ends, the Command Center sends the device nothing but the update and the library's clock check, which waits while a file is being sent. Any other request for it in that time is answered that the device is taking an update. When the device refuses a file, such as one whose security counter is lower than the installed image's, the page says why. When the page cannot read what download.intomind.com offers, it says so and offers nothing until Check again reads it.

## Updating the Command Center

The program looks at download.intomind.com for a newer Command Center when it starts, and again when you open its page and its last look is more than six hours old. When one is available, the page shows a notice that stays, such as "Command Center 1.4.6 is available. This one is 1.4.5.", with Update now and Later. Later, or the notice's close mark, puts it away until the program next starts. The page with no program behind it shows none of this.

Update now is refused while a recording runs or a device takes an update, and the notice says why, as in "A recording is running. Stop it, then update." Otherwise the page says "Updating the Command Center to 1.4.6. This page comes back by itself." The program lets its devices go and ends, and the update fetches the new version from the Command Center's public repository on GitHub and the library it runs on from PyPI, then starts the new version on trial. Once the new version answers, the page comes back and says "The Command Center is now 1.4.6.", and you connect your devices again. If any step fails, the update puts the old version back, with the library it ran on, and starts it. The page says why, as in "Could not update the Command Center: the new version did not start. This one is 1.4.5, as before." Your recordings, your exports and your own files in the Command Center's folder are left as they are.

Started from a terminal while it is being updated, the program says "The Command Center is being updated. It starts by itself when the update is done." and ends. Started from its icon then, it waits up to five minutes for the updated Command Center and opens its window onto it.

## Analyses

An analysis takes the settings its form offers, each a number or one of the choices offered, and a setting left empty takes the analysis's own default. Before the analysis runs, each setting is held to the type and range its entry in the analysis registry gives it. That registry is the Python library's through the program, and the JavaScript package's through the page with no program behind it. The types and ranges are those [Python](https://docs.intomind.com/python.html#analyses) lists: a number is a finite number within its `min`, `above`, `max` and a `below` that is a number, or is its `off` value. A choice is one of the choices its entry offers, whether those are numbers or text. Then each band's low edge, a setting whose `below` names another setting, is held below that setting, each as given or by its default. An analysis of your own is held to the types and ranges its own entry gives. A setting that fails is refused before anything runs, in a sentence that names it in words. A range that depends on the recording's sample rate, an entry's `rate` or `samples`, is checked by the analysis once it has read the recording, and its refusal names each setting in words too.

A number one of the analyses that come with the Command Center could not compute, which the library and the package give as null, shows as a dash in the results. The result of an analysis of your own shows as it came, so a number it could not compute reads null. A sentence that gives a p-value says where it could not be computed. A p-value that could not be computed is never taken as below a threshold, nor a spectral slope that could not be computed as near 0.

In a result of the saccade or blink analysis, each condition's count of the trials kept is followed, where any of its cues were left out, by how many and why: near a gap, with a gap inside, or outside the recording, as in "2 (5 left out: 4 near a gap, 1 with a gap inside)". A condition every cue of which was left out has a row of its own, with a count of 0. Under the table of a jaw result, one line says how many clench cues were left out and why.

## Your own experiments and analyses

```sh
python3 hub.py --load my_experiments.py --load more_of_mine/
```

`--load` takes a Python file of your own experiments and analyses, or a folder, whose Python files directly inside it load in name order, and it can be given as many times as you like. Each file runs once at start, before the server starts listening, and what it registers appears in the lists beside the built-in ones, marked as yours. A file that fails to load is reported with its error, and with its line where the error is in that file, nothing it registered is kept, and the program starts anyway. Nothing but the command line loads code. How an experiment and an analysis are written is on the [Python](https://docs.intomind.com/python.html#experiments) page, and the program's own developer guide, at http://localhost:8080/docs/dev while it runs, lists its routes.

## Without the program

The page is one file, and it also works with no program behind it. Served by any web server, over HTTPS or from your own computer, in Chrome or Edge on a computer or in Chrome on Android, it reaches IntoMind devices itself over [Web Bluetooth](https://docs.intomind.com/javascript.html#browsers), through the JavaScript package beside it. On a phone the page is laid out at the phone's width, and an open tab of BCI settings is one column that scrolls. Open https://neuroscientific.cc in Chrome or Edge, press Connect, and pick your device in the browser's list. The page connects to IntoMind One devices over Bluetooth from the browser itself, and connects a device again by itself when its link drops. Recordings are then kept in that browser's storage for the page, on that computer, and leave it only as files you download, and the JavaScript package makes the exports. Your own experiments and analyses load from a JavaScript file you choose at the top of the Experiment panel, a module that imports `@intomind/sdk` and registers with it, as the [JavaScript](https://docs.intomind.com/javascript.html#experiments-and-analyses) page shows. The page says what the file registered or why it failed, and loads nothing from anywhere but that file.

Every refusal reads alike with the program behind the page and without it. Each value it quotes is written one way, whether the Python library wrote it in Python's spelling or the JavaScript package in JavaScript's. That way is text in double quotes, as JSON writes it, a list in brackets, true and false, and none where there is nothing. So no sentence a person reads carries True, False or None.

## Recordings

Recordings are saved in the `captures` folder inside the Command Center's folder, and exports in `exports`. A recording holds its samples, its events, and a record of how it was made: the device and its firmware, its settings, the processing chain, whether the signal was measured or generated, and where any gaps are. Checksums are written last, so a recording that stopped partway is never mistaken for a complete one.

## Exports

| Format | |
|---|---|
| BDF | 24-bit biosignal format, every value kept |
| EDF | the older 16-bit format, rounded to 16 bits |
| npz | NumPy arrays |
| CSV and TSV | text tables |
| MATLAB | version 7.3 files, every value kept |

Each export reports whether every value came out exactly as recorded. An export to BDF, EDF, npz or MATLAB also gives the largest error. Beside it, the page gives the recording's LSB, what one count in the recording is worth. An export to CSV or TSV gives the step its values were written to instead. The error, the LSB and the step are in microvolts. A recording whose checksums do not match is not exported. The program uses the Python library's exporters, so a file it exports matches one exported from a script. The page with no program behind it uses the JavaScript package's, which write the same BDF, EDF, CSV and TSV files byte for byte, and the same arrays in npz and MATLAB.

In BDF and EDF every sample stays at the time it was recorded. Where samples were lost, the file fills the hole with a placeholder that repeats the last recorded value and labels it `BAD_ACQ_SKIP`, which MNE reads as a gap, and the page says how many samples it filled. A program that does not know the label shows a hole as a flat line. These files are made of whole blocks of about a second, and the last block is completed after the last sample the same way, so no recorded sample is left out, and the page says how many placeholders that took. What every file holds and promises is on [Recordings and files](https://docs.intomind.com/files.html).

Every format carries electrode contact where detection was on during the recording and the device had judged contact, and only there, because a reading of "attached" means nothing when nothing was checking. CSV and TSV add a column for each channel the recording's lead-off covers, every channel of an IntoMind One. Each holds 1 where the electrode was off, 0 where it was attached, and empty where detection was off or the device had not yet judged contact. BDF and EDF label each stretch an electrode was off `BAD_LEADOFF`, which MNE treats as bad. The page says whether contact was checked. A recording made before this was kept says it is not known.

On the IntoMind One from firmware 1.4.6, the samples sent before the device's first lead-off judgment of a stream are marked not judged. That judgment comes 0.512 seconds after the stream starts with detection on, or later where samples were lost before then. The program's exports, and the exports the page makes with no program behind it, leave their contact empty instead of calling them attached: CSV and TSV leave the column empty, and BDF and EDF label that stretch `LEADOFF_NOT_JUDGED`.

An IntoMind One whose firmware is older than 1.4.6 cannot check electrode contact. The program's exports of a recording made on that firmware, and the exports the page makes of it with no program behind it, have no contact column in CSV or TSV and no lead-off label in BDF or EDF. The page says the recording's contact was not checked.

## Reporting an issue

Report an issue or request a feature, in the page's footer, opens a card under the header that asks "What went wrong, or what should be added?", for an answer of up to 300 characters. The card has two boxes below, both ticked. "Include my operating system and browser" includes them as the browser names them. "Include my device's firmware and model", there while a device is shown, includes them with the device's product name and hardware version, and never the name you gave the device. Untick either to leave it out. Every error notice has Report this as an issue, which opens the same boxes inside the notice and reports the notice's own words in place of yours.

Nothing is sent until you press Send. The report then goes to IntoMind at feedback.intomind.com, with an id made for it, the Command Center's version, and whether the program serves the page. When it cannot be sent, the page says "Could not send. Try again." and keeps what you typed. Once it is sent, the page says "Sent. Thank you." and "If you share your contact info we may follow up with you. We won't use this data for anything else." You may then give your email and your name, leave "Send me updates on IntoMind products" ticked or untick it, and press Send, or press No thanks.

## It answers only your computer

The server listens only on your own computer, and it refuses requests from web pages on other sites, so a page you visit cannot reach it. The page loads nothing from the internet. With no program behind it, it reaches download.intomind.com for a device's update, the heads IntoMind offers for the device's model, and the lists that name them. With or without the program, it reaches feedback.intomind.com only when you send a [report](#reporting-an-issue). The program reaches download.intomind.com for the same things, and for whether a newer Command Center is available. It reaches the Command Center's public repository on GitHub and PyPI only on [Update now](#updating-the-command-center).

## License

Free software under the GNU Affero General Public License, version 3. For a commercial license, write to contact@intomind.com.
