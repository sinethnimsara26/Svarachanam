# Prompt #2 — PhonoLab — Development Environment Capability Verification

Historical archive — original prompt text. Agent: Gemini Task Mode. Superseded by later infrastructure and development goals.

We are beginning development of an extensible, offline-capable, multilingual phonetic auditory training web application.

You are being evaluated as a potential development agent for this project using Gemini Task Mode and its remote computer.

Do not simply describe your theoretical capabilities. Execute actual tests and provide evidence.

## Task 1 — Environment inspection

Determine and report:

- Operating system and architecture.
- Available CPU, memory and disk resources where detectable.
- Available Python, Node.js, npm, Git and FFmpeg installations.
- Whether shell commands can be executed.
- Whether files and directories can be created and modified.
- Whether multiple source files can be managed as a project.
- Whether working files persist across task sessions, distinguishing tested behavior from documented behavior.

## Task 2 — Network and dependency verification

Test whether your code execution environment can:

- Make outbound HTTPS requests.
- Access public GitHub repositories.
- Download public files from Wikimedia Commons.
- Access OpenSLR dataset metadata.
- Install a small open-source Python package in an isolated environment if needed.
- Install JavaScript development dependencies if supported.

Do not download entire large speech datasets yet.

Do not spend money, use paid APIs, request credentials, or modify any existing external repository.

## Task 3 — Audio processing

Locate one genuine, openly licensed Tamil or Malayalam pronunciation recording from Lingua Libre or Wikimedia Commons.

Verify its source URL, contributor, license and associated word.

Download the recording and perform the following operations:

- Inspect its audio format and duration.
- Measure its peak and RMS levels.
- Produce a normalized copy without clipping.
- Verify that the resulting file is decodable.
- Preserve attribution and provenance metadata.

Do not fabricate or substitute TTS audio.

## Task 4 — Minimal web application

Create a small, functional multi-file web application containing:

- HTML, CSS and JavaScript in separate files.
- An external JSON language-pack manifest.
- The downloaded native pronunciation recording.
- A working audio playback button.
- A minimal language-pack loader.
- Large, high-contrast, accessible controls.

The application should demonstrate that future languages and sound categories can be added through data files without modifying the core application logic.

Do not build the full production trainer yet.

## Task 5 — Testing

Determine whether browser automation tools such as Playwright or Chromium are available.

Where supported, run actual browser tests confirming:

- The page loads.
- The manifest loads.
- The audio file is found and decoded.
- The playback control functions.
- No unexpected JavaScript errors occur.

If browser testing is unavailable, run alternative tests and explicitly state what could not be verified.

Never report unexecuted tests as passing.

## Task 6 — Export and handoff

Package all source code, audio, metadata, test scripts and documentation into a downloadable ZIP archive named:

`phonolab-capability-probe.zip`

Include:

- README.md
- CAPABILITY_REPORT.md
- TEST_RESULTS.md
- SOURCE_ATTRIBUTION.md

Document how the project can be run locally on Windows.

Verify that the ZIP contains the complete project and is not merely an HTML file referencing missing external assets.

## Final report

Provide an evidence-based assessment of whether your environment is capable of developing and maintaining this project.

Clearly distinguish:

- Verified capabilities.
- Partially supported capabilities.
- Unsupported capabilities.
- Features requiring user permission or configuration.

Do not deploy the website, create a GitHub repository, purchase services or schedule background tasks.

Begin executing the capability tests now.
