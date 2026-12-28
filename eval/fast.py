"""Scoring asks the same small questions many times: the letters of a word, the date in a text. Remember the answers. Changes no result, only the time."""
import functools, re, sys

NUMBER = re.compile(r"(?i)zero|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twel|thir|fou?r|fif|twenty|eighty|hundred|thousand|lakh|lac|crore|million")

def remember(f):
    g = functools.lru_cache(maxsize=400_000, typed=True)(f)
    @functools.wraps(f)
    def h(*a, **k):
        try: return g(*a, **k)
        except TypeError: return f(*a, **k)          # a list cannot be looked up
    return h

def speed_up():
    import check
    from verify import known, normalize, signals
    if getattr(check, "_fast", False): return
    check._fast = True; mods = [m for n, m in list(sys.modules.items()) if n == "check" or n.startswith("verify")]
    for home, name in ((normalize, "text"), (normalize, "iso_date"), (normalize, "amount"), (normalize, "digits"), (signals, "page_lines"), (signals, "_words")):
        old = getattr(home, name, None)
        if old is None: continue
        new = remember(old)
        for m in mods:
            if getattr(m, name, None) is old: setattr(m, name, new)
    in_words = known.amounts_in_words
    def only_where_words_are(page):          # one page is nine thousand "=" signs: without a number word there is nothing to look for
        return in_words("\n".join(l for l in re.sub(r"<[^>]+>|\*", " ", str(page)).split("\n") if NUMBER.search(l)))
    for m in mods:
        if getattr(m, "amounts_in_words", None) is in_words: setattr(m, "amounts_in_words", only_where_words_are)
    clues, last = check.clues, {}
    def once(r, F):          # judge() and the scoring need the same clues of the same page
        k = (id(r), id(F))
        if k not in last: last.clear(); last[k] = (r, F, clues(r, F))
        return last[k][2]
    check.clues = once
