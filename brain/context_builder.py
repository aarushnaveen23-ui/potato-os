from perception.system_info import get_device_summary

def build_user_context(username,workspace_name=None):
    """Context intentionally excludes usernames' personal files and process lists."""
    workspace=f"User-selected workspace: {workspace_name}." if workspace_name else "No workspace selected."
    return f"Signed-in local profile: {username}. {workspace} {get_device_summary()}"
