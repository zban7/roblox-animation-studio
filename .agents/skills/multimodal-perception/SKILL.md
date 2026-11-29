---
name: multimodal-perception
description: Coordinate evidence-grounded video and audio perception for Roblox Animation Studio. Use for authorized clip calibration, timestamped frame review, visual and audio analysis, or comparisons between local tools, Gemini and manually reviewed evidence.
---

# Multimodal perception

1. Read `knowledge/PROJECT_STATUS.md`, `knowledge/STUDIO_DNA.md` and `knowledge/QUALITY_FRAMEWORK.md`. Use the approved local clip and fixed source time window. Confirm SHA-256, PTS and allowed use. Store results outside Git.
2. Build the local reference with FFprobe, FFmpeg and the existing `references.multimodal` CLI. Use neighboring frames and OpenCV deltas for cut and motion candidates. Inspect the frames to distinguish a cut from a fast move or effect. Use the extracted WAV independently. Use Faster Whisper for candidate word times and Librosa for measurements, including onset and pitch with thresholds recorded.
3. For semantic analysis, use the documented synthetic Flash Lite inline baseline. Use real media only after confirming the precise model, permissions and Free quota. Preserve the original checkpoints and hold new uncertain calls. Compare 8 and 24 FPS at default resolution before considering high resolution. Evaluate scene context, framing, motion, expressions, effects and omissions along with cuts.
4. Convert returned offsets to source PTS. Keep direct observations, inferences, hypotheses and suggestions separate. Use `references.multimodal review` to consolidate. Include review coverage, limitations and discrepancies by dimension.
5. Use manual AI Studio reports as a separately attributed comparison. Compare local multimodal model output only after its own validation on the same clip. Preserve the distinction between a visual sequence, a transcript, acoustic measurements and a model's audiovisual inference.
6. For local WeMM CUDA runs, follow `knowledge/PHASE_04.1.2_WEMM.md`. Verify the pinned model with the offline text test, then run the synthetic video, WAV and audiovisual passes. Use the runtime's sampled frame indices and FFprobe PTS to measure actual coverage. Compare the approved real window after reviewing the synthetic results. Report omissions, unsupported details, sound comprehension, latency, RAM and VRAM by pass.

See `knowledge/PHASE_04.1.1_CALIBRATION.md` for validated paths and current limits.
