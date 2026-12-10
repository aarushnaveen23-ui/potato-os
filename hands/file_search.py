from pathlib import Path

def search_names(manager,query,limit=100):
    """Search names only inside the user's selected workspace."""
    if manager.root is None: raise PermissionError("Choose a workspace folder first.")
    needle=str(query or "").strip().casefold()
    if not needle: return []
    matches=[]
    for item in manager.root.rglob("*"):
        if item.is_symlink(): continue
        manager.resolve(item)
        if needle in item.name.casefold():
            matches.append(item)
            if len(matches)>=max(1,min(500,limit)): break
    return matches
