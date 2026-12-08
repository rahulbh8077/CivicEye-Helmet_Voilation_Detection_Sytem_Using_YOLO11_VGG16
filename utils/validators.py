from urllib.parse import urlsplit


def validate_rtsp(value):
    try:
        parsed = urlsplit(value)
        if parsed.scheme not in {"rtsp", "rtsps"} or not parsed.hostname:
            raise ValueError
        _ = parsed.port
    except ValueError:
        raise ValueError("Enter a valid RTSP or RTSPS camera URL.") from None
    return value
