def get_text(response):
    content = response.content
    if isinstance(content, str):
        return content
    return "".join(
        part["text"] for part in content
        if isinstance(part, dict) and part.get("type") == "text"
    ) 