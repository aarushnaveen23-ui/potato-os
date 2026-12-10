import re

def clean_user_text(value,maximum=12000):
    return str(value or "").replace("\x00","").strip()[:maximum]

def safe_display_name(value,maximum=100):
    cleaned=re.sub(r'[\\/:*?"<>|\x00-\x1f]',"_",str(value or "")).strip(" .")
    return cleaned[:maximum] or "Untitled"
