def summarize_local_history(messages,maximum_chars=1800):
    """Compact a local chat history for display; does not upload data."""
    lines=[]
    for item in messages[-20:]:
        role="You" if item.get("role")=="user" else "Potato"
        text=" ".join(str(item.get("content","")).split())
        if text: lines.append(f"{role}: {text[:240]}")
    summary="\n".join(lines)
    return summary[-maximum_chars:]
