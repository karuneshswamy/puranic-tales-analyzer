"""PuranicTales Pre-Publish Reel Analyzer package."""

from .video_checks import analyze_video
from .voice_generator import VOICE_PRESETS, format_for_dramatic_tts, generate_voiceover_mp3
from .audio_checks import analyze_audio, check_ffmpeg_available
from .hook_transcript import transcribe_hook
from .diagnostics import run_diagnostics, apply_safe_zone_overlay
from .prompt_generator import generate_claude_fix_prompt
from .seo_generator import generate_seo_package, generate_story_seo_package, suggest_topic
from .story_generator import (
    CTA_MODES,
    HOOK_ARCHETYPES,
    build_claude_ready_master_prompt,
    build_claude_script_prompt,
    build_elevenlabs_narration,
    build_full_hinglish_script,
    build_full_story_direction,
    estimate_narration_stats,
    evaluate_viral_guardrails,
    generate_fresh_story_with_gemini,
    generate_stories,
    get_next_unused_story,
    get_story_pool_stats,
    load_stories_bank,
    reset_used_stories,
)

__all__ = [
    "analyze_video",
    "analyze_audio",
    "check_ffmpeg_available",
    "transcribe_hook",
    "run_diagnostics",
    "apply_safe_zone_overlay",
    "generate_claude_fix_prompt",
    "generate_seo_package",
    "suggest_topic",
    "load_stories_bank",
    "generate_stories",
    "build_full_story_direction",
    "build_claude_script_prompt",
    "build_claude_ready_master_prompt",
    "build_elevenlabs_narration",
    "estimate_narration_stats",
]
