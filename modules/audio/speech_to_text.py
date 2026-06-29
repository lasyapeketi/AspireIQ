"""
speech_to_text.py
─────────────────────────────────────────────
AspireIQ › modules › audio › speech_to_text.py

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
WHAT IS FASTER-WHISPER?  (Beginner Explanation)
━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
Whisper is an AI speech recognition model made by OpenAI.
Faster-Whisper is a re-implementation that runs 4× faster using
CTranslate2 as its backend — same accuracy, much less memory.

It works in three steps:
  1. Load an audio file (WAV, MP3, MP4, M4A, FLAC, OGG, WEBM…)
  2. Split it into small overlapping chunks
  3. For each chunk, a transformer neural network predicts the text

We use the "base" model (74M parameters) — small enough to run on a
CPU laptop in a few seconds for a 2-minute recording.

━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
RESPONSIBILITY:
  • Accept a Streamlit UploadedFile object (audio)
  • Save it to a temporary file on disk
    (Faster-Whisper needs a real file path, not bytes)
  • Run Faster-Whisper transcription
  • Return the full transcript text + per-segment details

HOW IT CONNECTS:
  audio_page.py
      └── calls transcribe_audio(uploaded_file)
                    └── returns TranscriptResult {
                            "transcript":   "My name is...",
                            "segments":     [{"start":0.0, "end":2.1, "text":"..."}, ...],
                            "language":     "en",
                            "duration_sec": 92.4
                        }
                    └── passed to communication_analyzer.analyze(transcript_text)
"""

import os
import io
import tempfile
from typing import TypedDict

# faster-whisper: pip install faster-whisper
from faster_whisper import WhisperModel


# ─────────────────────────────────────────────────────────────────────────────
# MODEL CONFIGURATION
# ─────────────────────────────────────────────────────────────────────────────
# Model size options (bigger = more accurate but slower):
#   "tiny"   –  39M params,  ~1× real-time on CPU  (good for demos)
#   "base"   –  74M params,  ~2× real-time on CPU  ← we use this
#   "small"  – 244M params,  ~5× real-time on CPU
#   "medium" – 769M params, ~10× real-time on CPU
#   "large"  – 1.5B params, ~20× real-time on CPU

MODEL_SIZE    = "base"
COMPUTE_TYPE  = "int8"     # int8 quantisation: faster on CPU, tiny accuracy loss
DEVICE        = "cpu"      # change to "cuda" if you have an NVIDIA GPU

# Supported audio file extensions
SUPPORTED_FORMATS: set[str] = {
    ".wav", ".mp3", ".mp4", ".m4a", ".flac",
    ".ogg", ".webm", ".aac", ".wma",
}

# ─────────────────────────────────────────────────────────────────────────────
# MODULE-LEVEL MODEL INSTANCE
# Loading the model takes ~2 seconds.  We load it once at module level so
# repeated calls to transcribe_audio() reuse the same loaded model.
# ─────────────────────────────────────────────────────────────────────────────
_MODEL: WhisperModel | None = None


def _get_model() -> WhisperModel:
    """
    Return the loaded WhisperModel, loading it on first call (lazy loading).

    Lazy loading means:
    - The model is NOT loaded when Python imports this file.
    - It is loaded the first time transcribe_audio() is called.
    - Every call after that reuses the already-loaded model.

    This keeps app startup fast — if the user never visits the Audio page,
    the model is never loaded.
    """
    global _MODEL
    if _MODEL is None:
        _MODEL = WhisperModel(
            MODEL_SIZE,
            device       = DEVICE,
            compute_type = COMPUTE_TYPE,
        )
    return _MODEL


# ─────────────────────────────────────────────────────────────────────────────
# RETURN TYPE
# ─────────────────────────────────────────────────────────────────────────────
class SegmentInfo(TypedDict):
    start:  float   # start time in seconds
    end:    float   # end time in seconds
    text:   str     # transcribed text of this segment


class TranscriptResult(TypedDict):
    transcript:    str              # full transcript as one string
    segments:      list[SegmentInfo]  # per-segment breakdown
    language:      str              # detected language code, e.g. "en"
    duration_sec:  float            # total audio duration in seconds


# ─────────────────────────────────────────────────────────────────────────────
# PUBLIC FUNCTION
# ─────────────────────────────────────────────────────────────────────────────

def transcribe_audio(uploaded_file) -> TranscriptResult:
    """
    Transcribe an uploaded audio file using Faster-Whisper.

    Parameters
    ----------
    uploaded_file : Streamlit UploadedFile
        The file object from st.file_uploader().
        Can be WAV, MP3, MP4, M4A, FLAC, OGG, WEBM, etc.

    Returns
    -------
    TranscriptResult (TypedDict) with keys:
        transcript   – full text of the speech
        segments     – list of {start, end, text} dicts
        language     – detected language (e.g. "en")
        duration_sec – total length of the audio in seconds

    Raises
    ------
    ValueError
        If the file is None, unsupported format, or empty.
    RuntimeError
        If Faster-Whisper encounters an error during transcription.

    How it works (step by step)
    ----------------------------
    1. Validate the file extension.
    2. Read the uploaded bytes into memory.
    3. Write those bytes to a TEMPORARY file on disk.
       Faster-Whisper's transcribe() method requires a file path — it cannot
       accept raw bytes or a BytesIO object directly.
    4. Call model.transcribe(temp_file_path).
    5. Iterate the generator it returns to collect all segments.
    6. Join segment texts into one full transcript string.
    7. Delete the temporary file.
    8. Return TranscriptResult.
    """

    # ── Step 1: Validate input ───────────────────────────────────────────────
    if uploaded_file is None:
        raise ValueError("No audio file provided. Please upload an audio file.")

    file_name      = uploaded_file.name.lower()
    _, file_ext    = os.path.splitext(file_name)

    if file_ext not in SUPPORTED_FORMATS:
        raise ValueError(
            f"Unsupported file format: '{file_ext}'. "
            f"Supported formats: {', '.join(sorted(SUPPORTED_FORMATS))}"
        )

    # ── Step 2: Read the uploaded bytes ─────────────────────────────────────
    audio_bytes = uploaded_file.read()

    if len(audio_bytes) == 0:
        raise ValueError("The uploaded file is empty. Please upload a valid audio file.")

    # ── Step 3: Write to a temporary file ───────────────────────────────────
    # We use tempfile.NamedTemporaryFile to create a file with the CORRECT
    # extension so that faster-whisper can detect the format automatically.
    # delete=False means we control deletion manually in the finally block.
    temp_path: str = ""
    try:
        with tempfile.NamedTemporaryFile(
            suffix  = file_ext,
            delete  = False,
        ) as tmp:
            tmp.write(audio_bytes)
            temp_path = tmp.name   # e.g. /tmp/tmpXYZ.mp3

        # ── Step 4: Load model and transcribe ────────────────────────────────
        model = _get_model()

        segments_generator, info = model.transcribe(
            temp_path,
            beam_size          = 5,     # higher = more accurate but slower
            language           = None,  # None = auto-detect language
            vad_filter         = True,  # Voice Activity Detection: skip silences
            vad_parameters     = {
                "min_silence_duration_ms": 500,   # ignore silences < 0.5 sec
            },
            word_timestamps    = False,
        )

        # ── Step 5: Collect segments from the generator ──────────────────────
        # model.transcribe() returns a GENERATOR — we must iterate it to get data.
        # We also track the last segment's end time for total duration.
        collected_segments: list[SegmentInfo] = []
        last_end_time: float = 0.0

        for seg in segments_generator:
            seg_text = seg.text.strip()
            if seg_text:   # skip empty segments
                collected_segments.append(
                    SegmentInfo(
                        start = round(seg.start, 2),
                        end   = round(seg.end,   2),
                        text  = seg_text,
                    )
                )
                last_end_time = seg.end

        # ── Step 6: Build full transcript ────────────────────────────────────
        full_transcript = " ".join(s["text"] for s in collected_segments).strip()

        if not full_transcript:
            raise ValueError(
                "No speech detected in the audio file. "
                "Please check that the file contains clear voice audio "
                "and is not background music or silence only."
            )

        # Use info.duration for total length; fall back to last segment end
        duration = float(getattr(info, "duration", 0) or last_end_time)

        return TranscriptResult(
            transcript   = full_transcript,
            segments     = collected_segments,
            language     = getattr(info, "language", "unknown"),
            duration_sec = round(duration, 2),
        )

    except ValueError:
        raise   # re-raise our own validation errors unchanged

    except Exception as exc:
        raise RuntimeError(
            f"Transcription failed: {exc}\n"
            "Make sure faster-whisper is installed: pip install faster-whisper"
        ) from exc

    finally:
        # ── Step 7: Clean up the temporary file ──────────────────────────────
        if temp_path and os.path.exists(temp_path):
            try:
                os.remove(temp_path)
            except OSError:
                pass   # non-critical if cleanup fails


# ─────────────────────────────────────────────────────────────────────────────
# UTILITY
# ─────────────────────────────────────────────────────────────────────────────

def format_duration(seconds: float) -> str:
    """
    Convert a duration in seconds to a human-readable mm:ss string.

    Parameters
    ----------
    seconds : float   e.g. 92.4

    Returns
    -------
    str   e.g. "1m 32s"
    """
    seconds = int(seconds)
    minutes = seconds // 60
    secs    = seconds % 60
    if minutes > 0:
        return f"{minutes}m {secs:02d}s"
    return f"{secs}s"