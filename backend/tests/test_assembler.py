from pipeline.assembler import assemble_page
from moviepy.editor import VideoFileClip


def test_creates_output_file(sample_video_path, sample_audio_path, tmp_path):
    out = str(tmp_path / "output.mp4")
    assemble_page(str(sample_video_path), str(sample_audio_path), out)
    assert (tmp_path / "output.mp4").exists()


def test_duration_matches_audio(sample_video_path, sample_audio_path, tmp_path):
    out = str(tmp_path / "output.mp4")
    assemble_page(str(sample_video_path), str(sample_audio_path), out)
    clip = VideoFileClip(out)
    duration = clip.duration
    clip.close()
    assert abs(duration - 10.0) < 0.6  # audio was 10s, tolerance 0.5s
