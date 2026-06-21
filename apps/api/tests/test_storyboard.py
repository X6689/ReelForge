from app.models import StoryboardPreviewRequest
from app.services.storyboard import build_storyboard


def test_storyboard_respects_count_and_duration():
    shots = build_storyboard(
        StoryboardPreviewRequest(
            idea="A creator turns one messy product note into a crisp short video.",
            duration_seconds=17,
            shot_count=4,
        )
    )

    assert len(shots) == 4
    assert sum(shot.duration_seconds for shot in shots) == 17
    assert shots[0].visual_prompt

