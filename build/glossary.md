---
title: Glossary
description: The terms used in the IntoMind One documentation, from ADC and channel to embedding, head, token and window.
url: https://docs.intomind.com/glossary.html
---

# Glossary

| Term | Meaning |
|---|---|
| ADC | The analog-to-digital converter, which turns the electrodes' voltages into numbers. The IntoMind One uses a Texas Instruments ADS1299-4. |
| Capability | A feature a device reports that it supports. Software asks a device only for what it reports. |
| Channel | One electrode, measured against the reference. The IntoMind One has four. |
| Command Center | The Neuroscientific Command Center, built by IntoMind, the app for using the device from your computer: a web page at https://neuroscientific.cc that runs in Chrome or Edge, or a program on your computer that shows its page in your browser. |
| Device time | The device's own clock, which stamps every sample. Software maps it onto your computer's clock. |
| Embedding | The 76 numbers the encoder produces for each window. Heads read them. |
| Encoder | The neural network on the device that produces embeddings and tokens. |
| Filter | A high-pass filter removes slow drift, a low-pass filter removes fast content, and a notch filter removes a narrow band, such as the mains frequency. |
| Firmware | The software the device runs. Units ship firmware 1.4.6, and the Command Center [updates it](https://docs.intomind.com/updating.html). |
| Gain | How much the ADC amplifies the signal before converting it, from 1 to 24. |
| Gap | A place in a stream where samples were lost. The stream says where and how many. |
| Generator | The small model on the device that produces the synthetic signal. |
| Head | A small set of weights that turns an embedding into up to 32 numbers. You train heads and run them on the device. |
| Lead-off detection | A check that shows which electrodes touch the skin, by passing a very small current through them. On the IntoMind One it works from firmware 1.4.6, which samples at gain 1 while detection is on, and the signal streamed during it is not EEG. |
| Mains frequency | The frequency of household electricity, 50 or 60 Hz, which every EEG picks up. |
| Pairing | The first connection between a computer and the device, which sets up the encryption for every later one. |
| Placeholder | A value written in a BDF or EDF file where a sample was lost, repeating the last recorded value, under the label that marks the hole. |
| Processing chain | The filters the device applies to its signal before streaming it. Every stream states its chain. |
| Protocol | The contract for the Bluetooth messages between an IntoMind device and any software. |
| Python library | The Python package `intomind`, for scripts, recordings and analysis. |
| Reconstruction head | The open head that turns tokens back into signal. |
| Recording | A set of files that share one name: the samples, the manifest, the markers and the checksums. |
| Reference | The electrode every channel is measured against. |
| Sample | One measurement of every channel at one moment. |
| Sample rate | How many samples the device takes per second: 250, 500 or 1000. |
| SDK | The Rust crates and the JavaScript package for building your own applications. |
| Security counter | A number in every signed update image. The device refuses an image whose security counter is lower than the installed image's. |
| Slot | One of four places on the device for a head you upload. |
| Synthetic signal | A signal the device generates in place of its electrodes, marked as generated wherever it goes. |
| Token | One of the 80 vectors the encoder produces for each window, one per channel for each fifth of a second. |
| Web Bluetooth | The browser feature that lets a web page connect to a Bluetooth device. |
| Window | The span of signal the model describes at once: as many samples as its weights say, four seconds for the model units ship with. |
| µV | A microvolt, one millionth of a volt. EEG is measured in microvolts. |
