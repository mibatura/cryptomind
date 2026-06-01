from .i18n import t

def resolve_prediction_state(prob_up: float, down_threshold: float, up_threshold: float) -> dict[str, object]:
    if prob_up >= up_threshold:
        return {"label": t("state_up_label"), "tone": "positive", "is_neutral": False, "summary": t("state_up_summary")}
    if prob_up <= down_threshold:
        return {"label": t("state_down_label"), "tone": "negative", "is_neutral": False, "summary": t("state_down_summary")}
    return {"label": t("state_neutral_label"), "tone": "neutral", "is_neutral": True, "summary": t("state_neutral_summary")}