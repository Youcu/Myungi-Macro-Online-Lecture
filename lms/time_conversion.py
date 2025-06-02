def to_sec(t):
    """
    시간 문자열을 초 단위로 변환합니다.
    
    Args:
        t (str): "HH:MM:SS" 또는 "MM:SS" 또는 "SS" 형식의 시간 문자열
        
    Returns:
        int: 초 단위로 변환된 시간
    """
    parts = list(map(int, t.split(':')))
    if len(parts) == 3:
        h, m, s = parts
        return h*3600 + m*60 + s
    elif len(parts) == 2:
        m, s = parts
        return m*60 + s
    else:
        return int(parts[0])
        
def to_hhmmss(seconds):
    """
    초 단위 시간을 "HH:MM:SS" 또는 "MM:SS" 형식의 문자열로 변환합니다.
    
    Args:
        seconds (int): 초 단위 시간
        
    Returns:
        str: "HH:MM:SS" 또는 "MM:SS" 형식의 시간 문자열
    """
    h = seconds // 3600
    m = (seconds % 3600) // 60
    s = seconds % 60
    if h > 0:
        return f"{h}:{m:02}:{s:02}"
    else:
        return f"{m}:{s:02}" 