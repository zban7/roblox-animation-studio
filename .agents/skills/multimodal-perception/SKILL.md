---
name: multimodal-perception
description: Coordinate evidence-grounded video and audio perception for Roblox Animation Studio. Use for authorized clip calibration, timestamped frame review, visual and audio analysis, or comparisons between local tools, Gemini and manually reviewed evidence.
---

# Multimodal perception

1. Read `knowledge/PROJECT_STATUS.md`, `knowledge/STUDIO_DNA.md` and `knowledge/QUALITY_FRAMEWORK.md`. Confirm source version, hash, approved time interval and permitted use. Keep inputs, derivatives and evidence outside Git.
2. Start with the offline HPE command in `references.multimodal`. Record decoded, computed, model-input and semantically reviewed frames separately. Use 20–30 s for context, 9 s for calibration and 1–3 s for detailed review. Verify apparent cuts, flashes and fades against adjacent source frames.
3. Use source PTS and scoped, reviewer-seeded regions for stylized faces, bodies and accessories. Inspect original-resolution crops around rapid actions, occlusion and insufficient support. Treat global flow as apparent image motion, and treat residual motion as a candidate. Check preparation, action, recovery and contact with the visible source.
4. Preserve the original mix for listening. Keep word timestamps, measured acoustic candidates, proposed sound sources and extracted stems distinct. Treat local cut/onset proximity as a listening cue and require support before assigning a source or causal relationship.
5. For model semantics, consult the validated Flash Lite comparison and obtain exact Free authorization before sending media. Preserve checkpoints and reconcile uncertain requests. Run costly models sequentially. Use WeMM as an optional comparison and inspect the actual encoder frames, pixels, context, output length and memory before raising density.
6. Resolve disagreements from the original interval and suitable modality. Convert model offsets to source PTS, compare matched event content and use `references.multimodal review` to retain findings, counterevidence, limitations and inconclusive cases. Promote reviewed evidence using the Studio DNA contracts.
7. For reference studies, follow `knowledge/REFERENCE_STUDY_PROTOCOL.md`. Record coverage and gaps for each pass in Reference DNA and link Evidence Registry items to the study pass and dimension. Reuse evidence IDs for the same observation across passes.

See `knowledge/PHASE_04.1.2_HPE.md` for measured results, `knowledge/PHASE_04.1.2_TEMPORAL_PERCEPTION.md` for WeMM calibration, and `knowledge/PHASE_04.1.2_FINALIZATION.md` for follow-up comparisons and recovery steps. Use a dedicated process and private Numba cache for legacy Librosa pitch checks when native errors recur.

For an integral offline study, use `python -m references.multimodal.study` with the authorized manifest and existing HPE result. Preserve the full mix separately from the visual window. Use the exported PTS, boundary frames and native sequences for review. Independent review is required to promote candidate boundaries or assign sound sources. Track unresolved methods in `knowledge/HPE_EVOLUTION_BACKLOG.md`.
