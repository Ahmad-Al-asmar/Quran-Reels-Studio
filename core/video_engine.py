"""
Video Engine for Quranic Reels.
Composes background video, recitation audio, and ASS subtitles into a 9:16 vertical reel
with dark vignette, cinematic color grading, and smooth transitions using FFmpeg.
"""
import os
import subprocess
import json

def get_media_duration(file_path: str) -> float:
    """Gets duration in seconds of an audio or video file using ffprobe."""
    cmd = [
        "ffprobe", "-v", "error",
        "-show_entries", "format=duration",
        "-of", "json",
        file_path
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode == 0:
        data = json.loads(res.stdout)
        return float(data.get('format', {}).get('duration', 0.0))
    return 0.0

def render_reel(
    bg_video_path,
    audio_path: str,
    ass_path: str,
    output_path: str,
    fonts_dir: str = "fonts",
    ambient_audio_path: str = None,
    ambient_volume: float = 0.12,
    target_width: int = 1080,
    target_height: int = 1920,
    dark_vignette: bool = True,
    transition: str = "fade",
    transition_duration: float = 0.6,
    crf: int = 19,
    preset: str = "medium"
) -> bool:
    """
    Renders the final Quranic reel.
    Supports either a single video path or a list of multiple video paths for multi-clip sequencing.
    Supports transitions: 'fade' (fade in & fade out to black between clips), 'crossfade', or 'none'.
    """
    os.makedirs(os.path.dirname(os.path.abspath(output_path)), exist_ok=True)
    
    duration = get_media_duration(audio_path)
    if duration <= 0:
        raise ValueError(f"Could not determine valid duration for audio: {audio_path}")
        
    ass_filter_path = os.path.abspath(ass_path).replace("\\", "/").replace(":", "\\:")
    fonts_filter_dir = os.path.abspath(fonts_dir).replace("\\", "/").replace(":", "\\:")
    
    # Normalize bg_video_path into list
    if isinstance(bg_video_path, str):
        video_list = [bg_video_path]
    elif isinstance(bg_video_path, (list, tuple)):
        video_list = [v for v in bg_video_path if v and os.path.exists(v)]
        if not video_list and len(bg_video_path) > 0:
            video_list = [bg_video_path[0]]
    else:
        video_list = [str(bg_video_path)]

    # Common grading & subtitles filters
    post_grading = []
    if dark_vignette:
        post_grading.append("vignette=angle=PI/3.2:aspect=9/16")
        post_grading.append("eq=contrast=1.05:brightness=-0.06:saturation=1.08")
    post_grading.append(f"ass='{ass_filter_path}':fontsdir='{fonts_filter_dir}':shaping=1")
    post_filter_str = ",".join(post_grading)

    is_multi = len(video_list) > 1

    if is_multi:
        # Multi-clip Sequencing Mode
        num_clips = len(video_list)
        slice_dur = duration / num_clips
        t_dur = min(transition_duration, slice_dur / 3.0)
        fade_out_st = max(0.0, slice_dur - t_dur)
        print(f"🎞️ Multi-Clip Montage: {num_clips} clips selected. Each clip: {slice_dur:.2f}s (Total: {duration:.2f}s)")
        print(f"✨ Transition: '{transition}' (Duration: {t_dur:.2f}s)")

        inputs = []
        filter_parts = []
        concat_inputs = []

        for idx, v_path in enumerate(video_list):
            inputs.extend(["-stream_loop", "-1", "-an", "-i", v_path])
            
            fade_filter = ""
            if transition == "fade":
                # Fade in at start of each clip, and fade out to black at the end
                fade_filter = f",fade=t=in:st=0:d={t_dur:.3f},fade=t=out:st={fade_out_st:.3f}:d={t_dur:.3f}"

            filter_parts.append(
                f"[{idx}:v]"
                f"crop='min(iw,ih*9/16)':'min(ih,iw*16/9)':(iw-ow)/2:(ih-oh)/2,"
                f"scale={target_width}:{target_height}:force_original_aspect_ratio=decrease,"
                f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2:black,"
                f"setsar=1,fps=30,trim=0:{slice_dur:.3f},setpts=PTS-STARTPTS{fade_filter}[v_prep_{idx}]"
            )
            concat_inputs.append(f"[v_prep_{idx}]")

        filter_parts.append(f"{''.join(concat_inputs)}concat=n={num_clips}:v=1:a=0[v_concat]")
        filter_parts.append(f"[v_concat]{post_filter_str}[v]")

        # Audio inputs: Recitation audio is index num_clips
        recitation_idx = num_clips
        inputs.extend(["-i", audio_path])

        if ambient_audio_path and os.path.exists(ambient_audio_path):
            ambient_idx = num_clips + 1
            inputs.extend(["-stream_loop", "-1", "-i", ambient_audio_path])
            filter_parts.append(
                f"[{recitation_idx}:a]volume=1.0[recitation];"
                f"[{ambient_idx}:a]volume={ambient_volume}[ambient];"
                f"[recitation][ambient]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[a]"
            )
            audio_map = "[a]"
        else:
            audio_map = f"{recitation_idx}:a"

        filter_complex = ";".join(filter_parts)

    else:
        # Single Video Mode
        single_video = video_list[0]
        video_filters = [
            f"crop='min(iw,ih*9/16)': 'min(ih,iw*16/9)': '(iw-ow)/2': '(ih-oh)/2'",
            f"scale={target_width}:{target_height}:force_original_aspect_ratio=decrease",
            f"pad={target_width}:{target_height}:(ow-iw)/2:(oh-ih)/2:black"
        ]
        if dark_vignette:
            video_filters.append("vignette=angle=PI/3.2:aspect=9/16")
            video_filters.append("eq=contrast=1.05:brightness=-0.06:saturation=1.08")
        video_filters.append(f"ass='{ass_filter_path}':fontsdir='{fonts_filter_dir}':shaping=1")
        v_filter_str = ",".join(video_filters)

        inputs = [
            "-stream_loop", "-1", "-an", "-i", single_video,
            "-i", audio_path
        ]

        if ambient_audio_path and os.path.exists(ambient_audio_path):
            inputs.extend(["-stream_loop", "-1", "-i", ambient_audio_path])
            filter_complex = (
                f"[0:v]{v_filter_str}[v];"
                f"[1:a]volume=1.0[recitation];"
                f"[2:a]volume={ambient_volume}[ambient];"
                f"[recitation][ambient]amix=inputs=2:duration=first:dropout_transition=2:normalize=0[a]"
            )
            audio_map = "[a]"
        else:
            filter_complex = f"[0:v]{v_filter_str}[v]"
            audio_map = "1:a"
        
    # Try hardware accelerated NVENC first for super-fast render, fallback to libx264
    cmd_nvenc = [
        "ffmpeg", "-y"
    ] + inputs + [
        "-filter_complex", filter_complex,
        "-map", "[v]",
        "-map", audio_map,
        "-c:v", "h264_nvenc",
        "-rc", "vbr",
        "-cq", str(crf),
        "-b:v", "0",
        "-pix_fmt", "yuv420p",
        "-c:a", "aac",
        "-b:a", "192k",
        "-t", f"{duration:.3f}",
        "-movflags", "+faststart",
        output_path
    ]
    
    print(f"Rendering Reel ({duration:.1f}s) to: {output_path} (NVENC accelerated)...")
    res = subprocess.run(cmd_nvenc, capture_output=True, text=True)
    
    if res.returncode != 0:
        print("NVENC fallback to libx264 CPU...")
        cmd_cpu = [
            "ffmpeg", "-y"
        ] + inputs + [
            "-filter_complex", filter_complex,
            "-map", "[v]",
            "-map", audio_map,
            "-c:v", "libx264",
            "-preset", "veryfast",
            "-crf", str(crf),
            "-pix_fmt", "yuv420p",
            "-c:a", "aac",
            "-b:a", "192k",
            "-t", f"{duration:.3f}",
            "-movflags", "+faststart",
            output_path
        ]
        res = subprocess.run(cmd_cpu, capture_output=True, text=True)
    
    if res.returncode == 0:
        print(f"SUCCESS! Output saved to: {output_path}")
        return True
    else:
        print(f"FFmpeg render error:\n{res.stderr[-1000:]}")
        return False
