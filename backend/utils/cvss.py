def calculate_cvss_3_1(metrics: dict):
    # Mapping
    AV = {"N": 0.85, "A": 0.62, "L": 0.55, "P": 0.2}
    AC = {"L": 0.77, "H": 0.44}
    PR = {"N": 0.85, "L": 0.62, "H": 0.27}
    UI = {"N": 0.85, "R": 0.62}
    S = {"U": 6.42, "C": 7.52}
    C = {"N": 0.0, "L": 0.22, "H": 0.56}
    I = {"N": 0.0, "L": 0.22, "H": 0.56}
    A = {"N": 0.0, "L": 0.22, "H": 0.56}

    # Extract
    av = AV.get(metrics.get("AV", "N"), 0.85)
    ac = AC.get(metrics.get("AC", "L"), 0.77)
    
    pr_val = metrics.get("PR", "N")
    scope_val = metrics.get("S", "U")
    if scope_val == "U":
        pr = PR.get(pr_val, 0.85)
    else:
        pr_map_changed = {"N": 0.85, "L": 0.68, "H": 0.50}
        pr = pr_map_changed.get(pr_val, 0.85)
        
    ui = UI.get(metrics.get("UI", "N"), 0.85)
    
    c = C.get(metrics.get("C", "N"), 0.0)
    i = I.get(metrics.get("I", "N"), 0.0)
    a = A.get(metrics.get("A", "N"), 0.0)
    
    # Base score calc
    iss = 1 - ((1 - c) * (1 - i) * (1 - a))
    
    if scope_val == "U":
        impact = 6.42 * iss
    else:
        impact = 7.52 * (iss - 0.029) - 3.25 * ((iss - 0.02)**15)
        
    exploitability = 8.22 * av * ac * pr * ui
    
    if impact <= 0:
        base_score = 0.0
    else:
        if scope_val == "U":
            base_score = min(impact + exploitability, 10.0)
        else:
            base_score = min(1.08 * (impact + exploitability), 10.0)
            
    # Round up
    import math
    base_score = math.ceil(base_score * 10) / 10.0
    
    # Determine severity
    severity = "info"
    if base_score >= 9.0: severity = "critical"
    elif base_score >= 7.0: severity = "high"
    elif base_score >= 4.0: severity = "medium"
    elif base_score >= 0.1: severity = "low"
    
    return {
        "score": base_score,
        "severity": severity,
        "exploitability": round(exploitability, 2),
        "impact": round(impact, 2)
    }
