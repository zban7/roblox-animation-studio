"""Reproducible acoustic candidates from the original mix."""
import numpy as np

from . import media


SAMPLE_RATE = 16000
FFT_SIZE = 1024
HOP = 160
BAND_EDGES = (0, 250, 2000, SAMPLE_RATE / 2)


def onset_peaks(flux):
    middle = float(np.median(flux))
    threshold = middle + 3 * max(float(np.median(abs(flux - middle))), 1e-6)
    peaks = []
    for index in range(1, len(flux) - 1):
        if flux[index] <= threshold or not flux[index] > flux[index - 1] or flux[index] < flux[index + 1]:
            continue
        if peaks and index - peaks[-1] < 6:
            if flux[index] > flux[peaks[-1]]:
                peaks[-1] = index
        else:
            peaks.append(index)
    return peaks, threshold


def rhythm(flux, peaks, start):
    """Periodicity and phase of transient candidates in the mix, near 60–180 BPM."""
    if len(flux) < 300 or len(peaks) < 4:
        return None, []
    series = flux - np.mean(flux)
    norm = float(series @ series)
    if norm <= 0:
        return None, []
    scores = {lag: float(series[lag:] @ series[:-lag] / norm) for lag in range(33, 101)}
    local_maxima = [lag for lag in range(34, 100) if scores[lag] >= max(scores[lag - 1], scores[lag + 1])]
    lag = max(local_maxima, key=scores.get, default=None)
    if lag is None or scores[lag] < 0.15:
        return None, []
    phase = max(range(lag), key=lambda offset: sum(flux[offset::lag]))
    stamps = [start + frame * HOP / SAMPLE_RATE for frame in range(phase, len(flux), lag)]
    return {"bpm": 60 * SAMPLE_RATE / (HOP * lag), "normalized_periodicity": scores[lag]}, stamps


def features(signal, start):
    if len(signal) < FFT_SIZE:
        raise ValueError("Áudio insuficiente para a análise espectral HPE.")
    padded = np.pad(signal, FFT_SIZE // 2)
    frames = np.lib.stride_tricks.sliding_window_view(padded, FFT_SIZE)[::HOP]
    frames = frames[:(len(signal) + HOP - 1) // HOP]
    magnitude = abs(np.fft.rfft(frames * np.hanning(FFT_SIZE), axis=1))
    log_magnitude = np.log1p(magnitude)
    flux = np.r_[0, np.maximum(0, np.diff(log_magnitude, axis=0)).mean(axis=1)]
    peaks, threshold = onset_peaks(flux)
    tempo, beats = rhythm(flux, peaks, start)
    frequencies = np.fft.rfftfreq(FFT_SIZE, 1 / SAMPLE_RATE)
    bands = [((frequencies >= low) & (frequencies < high)) for low, high in zip(BAND_EDGES, BAND_EDGES[1:])]
    bands[-1] |= frequencies == BAND_EDGES[-1]
    windows = []
    for offset in range(0, len(frames), 50):
        right = min(offset + 50, len(frames))
        spectrum = (magnitude[offset:right] ** 2).sum(axis=0)
        total = float(sum(spectrum))
        chunk = signal[offset * HOP:right * HOP]
        windows.append({
            "start_source_s": start + offset * HOP / SAMPLE_RATE,
            "end_source_s": start + min(right * HOP, len(signal)) / SAMPLE_RATE,
            "rms_dbfs": float(10 * np.log10(max(float(np.mean(chunk ** 2)), 1e-12))),
            "dominant_bin_hz": float(frequencies[spectrum.argmax()]) if total > 0 else None,
            "relative_band_energy": [float(spectrum[band].sum() / total) if total else None for band in bands],
        })
    candidates = [{"kind": "onset", "source_s": start + index * HOP / SAMPLE_RATE,
                   "spectral_flux": float(flux[index]), "source_label": None} for index in peaks]
    return {
        "duration_s": len(signal) / SAMPLE_RATE, "audio_sample_rate": SAMPLE_RATE,
        "hop_s": HOP / SAMPLE_RATE, "onset_threshold": threshold, "acoustic_candidates": candidates,
        "onsets_source_s": [candidate["source_s"] for candidate in candidates],
        "tempo_candidate": tempo, "beat_candidates_source_s": beats, "energy_band_edges_hz": BAND_EDGES,
        "energy_windows": windows, "words": None,
        "limitations": [
            "Periodicidade e espectro descrevem o mix. A fala e os efeitos podem influenciar a grade de batidas.",
            "O bin dominante não mede frequência fundamental. Onsets são candidatos sem fonte identificada.",
            "FFmpeg relata tempos de silêncio relativos ao WAV.",
        ],
    }


def measure(wav, start, whisper):
    pcm = media.call("ffmpeg", "-nostdin", "-v", "error", "-i", wav, "-ac", 1, "-ar", SAMPLE_RATE,
                     "-f", "f32le", "-").stdout
    signal = np.frombuffer(pcm, dtype="<f4")
    result = features(signal, start)
    result["ffmpeg_log"] = media.mix_diagnostics(wav)
    if whisper:
        result.update(media.word_evidence(signal, start, whisper))
    return result
