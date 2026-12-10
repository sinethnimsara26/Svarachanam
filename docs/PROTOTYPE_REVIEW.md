# Svarachanam v0.1 review

1. Extract the entire ZIP to a folder.
2. Double-click **Start-Svarachanam.cmd**. The default browser opens a local page. Windows needs an installed Python 3.9+ accessible as `py -3` or `python`. The launcher needs no packages or administrator rights.
3. Keep the launcher window open while using the app. Close the window or press Ctrl+C to stop. If port 8765 is busy, run `Start-Svarachanam.cmd --port 0` from a command prompt in the extracted folder.

Choose **Tamil (Listening Pilot)** under Language pack. The verification sample is also available.

- **Sound library** has all six pilot recordings, normalized and original playback, and a source details panel.
- **Sound comparison** has two curated pairs, ordinary and retroflex N and L.
- **Blind listening** is exploratory and unscored. Listen through the recording, choose a sound, then read the expected label. Replay is available.
- **Dark and large text** are on at first launch. Use Theme for extra-dark Night or muted Light. Your settings are remembered on the same local URL. Use Tab and Shift+Tab, Enter/Space, and arrow keys between controls. Use Up/Down in select menus and Left/Right to move between controls. Escape stops playback.

The recordings and Rust WASM are bundled and served locally. Opening an external attribution link requires internet access. The prototype has no PWA installation or offline cache. Expected labels await native Tamil auditory review. Sinhala guides are approximate. The review is limited to the bundled Tamil material and does not assess mastery or speaker-independent performance.

See the [recording credits](docs/SOURCE_ATTRIBUTION.md) and [bundled Rust dependency notices](LICENSES/).
