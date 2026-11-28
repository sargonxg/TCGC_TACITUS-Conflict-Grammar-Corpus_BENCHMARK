---
title: TACITUS Source Lab
emoji: 🗂️
colorFrom: blue
colorTo: gray
sdk: static
app_file: index.html
---

TACITUS Source Lab analyzes new English passages with CPU-trained models that run in the browser. It supports source-relative claim verification, typed actor spans, and event triggers. Low-performing event participant proposals are opt-in. Input text stays in the browser.

The compact Evidence model is an experimental browser baseline. The Evidence model repository documents a separately evaluated CPU neural adapter when available. No Space GPU or inference API is required.

For a quick check, choose a civic benchmark case in any task and reveal its provisional reference separately. Results remain local. Actor and event result rows link to exact spans in the submitted passage, and the lab exports CSV or full JSON. The civic cases are copied from the pinned benchmark data. From a local checkout, rebuild them with `python toolkit/research/build_civic_examples.py DATASET_CHECKOUT civic-examples.js`.
