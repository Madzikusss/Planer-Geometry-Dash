from datetime import date


def parse_date(text):
    text = text.strip()
    if text == "":
        return None
    try:
        return date.fromisoformat(text)
    except ValueError:
        raise ValueError("Niepoprawna data „" + text + "”. Użyj formatu RRRR-MM-DD, np. 2026-12-24.")


def validate_plan(start, target, record):
    start_date = parse_date(start)
    target_date = parse_date(target)
    if start_date and target_date and target_date < start_date:
        raise ValueError("Planowane ukończenie nie może być wcześniejsze niż data startu.")
    try:
        record = int(record)
    except ValueError:
        raise ValueError("Rekord musi być liczbą całkowitą.")
    if record < 0 or record > 100:
        raise ValueError("Rekord musi mieścić się w zakresie 0–100%.")
    return record


def parse_run(text):
    parts = text.strip().split("-")
    if len(parts) != 2 or not parts[0].strip().isdigit() or not parts[1].strip().isdigit():
        raise ValueError("Run wpisz w formacie „od-do”, np. 9-26.")
    start = int(parts[0])
    end = int(parts[1])
    if start < 0 or end > 100 or start >= end:
        raise ValueError("Run: wartości 0–100, a początek musi być mniejszy niż koniec.")
    return start, end


def days_left(target, today=None):
    target_date = parse_date(target)
    if target_date is None:
        return None
    if today is None:
        today = date.today()
    return (target_date - today).days
