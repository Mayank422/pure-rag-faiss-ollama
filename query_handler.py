import re

def parse_year_filter(query: str):
    query = query.lower()
    years = re.findall(r"\d{4}", query)
    years = [int(y) for y in years]

    if "after" in query and years:
        return {"type": "after", "year": years[0]}

    if years:
        return {"type": "exact", "year": years[0]}

    return {"type": "all"}
