#!/usr/bin/env python3
"""Deterministic, offline checks for an EPSO-style free-text essay (EUFTE) answer.

Measures what can be measured without judgement, mapped to the five published anchors:
logical flow, concision, clarity, audience/purpose, use of the supplied information.
The model (the skill) does the judging; this script gives it facts. Stdlib only.

Usage: eufte_check.py essay.txt [--source source.txt] [--assignment task.txt] [--minutes 40] [--lang en|fr|de] [--json]
"""
import argparse
import json
import re
import sys
from collections import Counter

STOP = {
    "en": set("""a an the and or but if of to in on at by for with from as is are was were be been being this that these those it its
        their there they we you he she i our your his her them not no so than then also which who whom what when where how all any
        can could should would will may might must shall do does did has have had into over under about more most such other
        each per both between within without through while very only just""".split()),
    "fr": set("""le la les un une des et ou mais si de du d l à au aux en dans par pour avec sans sur sous est sont était étaient être
        été ce cet cette ces il elle ils elles nous vous on leur leurs son sa ses qui que quoi dont où ne pas plus moins comme
        aussi donc car tout tous toute toutes peut doit être a ont avait se s y n c qu""".split()),
    "de": set("""der die das ein eine einer eines einem einen und oder aber wenn von zu im in an auf bei für mit aus als ist sind war
        waren sein werden wird dieser diese dieses es ihr ihre sie wir nicht kein keine so auch den dem des sich""".split()),
}

FILLER = {
    "en": ["it is important to note that", "it should be noted that", "in order to", "due to the fact that", "at this point in time",
           "it goes without saying", "needless to say", "as a matter of fact", "the fact that", "in terms of", "with regard to",
           "in the field of", "a number of", "basically", "actually", "really", "very", "quite", "in today's world",
           "last but not least", "all in all", "it is worth mentioning"],
    "fr": ["il est important de noter que", "il convient de noter que", "il faut souligner que", "dans le cadre de",
           "au niveau de", "en ce qui concerne", "force est de constater", "il va sans dire", "de nos jours",
           "le fait que", "en effet", "vraiment", "très", "tout à fait", "dans le domaine de", "afin de pouvoir"],
    "de": ["es ist wichtig zu beachten", "es sei darauf hingewiesen", "im rahmen von", "in bezug auf", "aufgrund der tatsache",
           "eigentlich", "wirklich", "sehr", "im bereich"],
}

CONNECTORS = {
    "en": ["first", "second", "third", "finally", "however", "therefore", "moreover", "in addition", "as a result",
           "consequently", "in contrast", "for example", "for instance", "in conclusion", "to conclude", "overall", "thus"],
    "fr": ["premièrement", "deuxièmement", "d'abord", "ensuite", "enfin", "cependant", "toutefois", "par conséquent",
           "en outre", "de plus", "ainsi", "par exemple", "en conclusion", "pour conclure", "en revanche", "donc"],
    "de": ["erstens", "zweitens", "zunächst", "schließlich", "jedoch", "daher", "deshalb", "außerdem", "zudem",
           "zum beispiel", "abschließend", "insgesamt", "folglich"],
}

AUDIENCES = ["commissioner", "director-general", "director", "head of unit", "minister", "member states", "citizens",
             "press", "journalist", "stakeholders", "parliament", "council", "colleagues", "public", "commissaire",
             "directeur", "chef d'unité", "ministre", "états membres", "citoyens", "presse", "kommissar", "direktor",
             "referatsleiter", "bürger", "mitgliedstaaten"]
GENRES = ["briefing", "note", "memo", "email", "e-mail", "letter", "speech", "press release", "article", "summary",
          "report", "lettre", "discours", "communiqué", "résumé", "rapport", "vermerk", "rede", "brief", "zusammenfassung"]

NUM = re.compile(r"\b\d+(?:[.,]\d+)*(?!\w)")
WORD = re.compile(r"[^\W\d_][\w'’-]*", re.UNICODE)
SENT = re.compile(r"(?<=[.!?])\s+(?=[A-ZÀ-ÖØ-Þ0-9«\"“(•-])")


def words(text):
    return WORD.findall(text)


def guess_lang(text):
    toks = [w.lower() for w in words(text)]
    score = {k: sum(1 for t in toks if t in v) for k, v in STOP.items()}
    return max(score, key=score.get) if toks else "en"


def sentences(text):
    out = []
    for para in paragraphs(text):
        if is_heading(para):
            continue
        for s in SENT.split(para.replace("\n", " ")):
            if words(s):
                out.append(s.strip())
    return out


def paragraphs(text):
    return [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]


def is_heading(p):
    first = p.splitlines()[0].strip()
    return (len(p.splitlines()) == 1 and len(words(first)) <= 8 and not first.endswith((".", "?", "!"))) \
        or first.startswith("#") or bool(re.match(r"^(subject|objet|betreff|to|à|an|from|de|von)\s*:", first, re.I))


def keywords(text, lang, n=25):
    stop = STOP.get(lang, set()) | STOP["en"]
    c = Counter(w.lower() for w in words(text) if len(w) > 4 and w.lower() not in stop)
    return [w for w, _ in c.most_common(n)]


def copied_spans(essay, source, n=10):
    """Runs of >= n consecutive words copied verbatim from the source."""
    ew = [w.lower() for w in words(essay)]
    sw = [w.lower() for w in words(source)]
    grams = {tuple(sw[i:i + n]) for i in range(len(sw) - n + 1)}
    spans, i = [], 0
    while i <= len(ew) - n:
        if tuple(ew[i:i + n]) in grams:
            j = i + n
            while j < len(ew) and tuple(ew[j - n + 1:j + 1]) in grams:
                j += 1
            spans.append(" ".join(ew[i:j]))
            i = j
        else:
            i += 1
    return spans


def count_phrases(text_l, phrases):
    hits = {}
    for p in phrases:
        k = len(re.findall(r"(?<![\w])" + re.escape(p) + r"(?![\w])", text_l))
        if k:
            hits[p] = k
    return hits


def analyse(essay, source=None, assignment=None, minutes=40, lang=None):
    lang = lang or guess_lang(essay)
    text_l = essay.lower()
    w = words(essay)
    sents = sentences(essay)
    lens = [len(words(s)) for s in sents]
    paras = paragraphs(essay)
    body = [p for p in paras if not is_heading(p)]
    r = {
        "language": lang,
        "words": len(w),
        "words_per_minute": round(len(w) / minutes, 1) if minutes else None,
        "paragraphs": len(body),
        "headings_or_header_lines": len(paras) - len(body),
        "sentences": len(sents),
        "avg_sentence_words": round(sum(lens) / len(lens), 1) if lens else 0,
        "long_sentences": [s[:120] for s, n in zip(sents, lens) if n > 35],
        "one_sentence_paragraphs": sum(1 for p in body if len(sentences(p)) <= 1),
        "longest_paragraph_words": max((len(words(p)) for p in body), default=0),
        "filler": count_phrases(text_l, FILLER.get(lang, FILLER["en"])),
        "connectors": count_phrases(text_l, CONNECTORS.get(lang, CONNECTORS["en"])),
        "first_person_singular": len(re.findall(r"\b(i|je|j'|ich)\b", text_l)),
    }
    flags = []
    if r["words"] < 150:
        flags.append("short: under 150 words; a 40-minute answer usually has room for more substance")
    if r["words"] > 700:
        flags.append("long: over 700 words in 40 minutes; concision is one of the anchors")
    if r["avg_sentence_words"] > 25:
        flags.append(f"sentences average {r['avg_sentence_words']} words; aim for 15-22")
    if r["long_sentences"]:
        flags.append(f"{len(r['long_sentences'])} sentence(s) over 35 words")
    if r["paragraphs"] < 3:
        flags.append("fewer than 3 body paragraphs: structure is hard to see")
    if r["longest_paragraph_words"] > 180:
        flags.append("a paragraph over 180 words: split it")
    if sum(r["filler"].values()) >= 3:
        flags.append("filler phrases: " + ", ".join(r["filler"]))
    if len(r["connectors"]) < 2:
        flags.append("few signposting words: the reader must guess how points connect")
    if assignment:
        a_l = assignment.lower()
        aud = [a for a in AUDIENCES if a in a_l]
        gen = [g for g in GENRES if re.search(r"(?<![\w])" + re.escape(g) + r"(?![\w])", a_l)]
        r["assignment_audience"] = aud
        r["assignment_genre"] = gen
        r["audience_named_in_essay"] = [a for a in aud if a in text_l]
        if aud and not r["audience_named_in_essay"]:
            flags.append("the essay never addresses the audience the assignment names: " + ", ".join(aud))
        task_kw = keywords(assignment, lang, 12)
        r["assignment_keywords_missing"] = [k for k in task_kw if k not in text_l]
    if source:
        kw = keywords(source, lang, 25)
        used = [k for k in kw if k in text_l]
        r["source_keywords_used"] = f"{len(used)}/{len(kw)}"
        r["source_keywords_missing"] = [k for k in kw if k not in text_l][:15]
        spans = copied_spans(essay, source)
        r["copied_from_source"] = spans
        copied_words = sum(len(s.split()) for s in spans)
        r["copied_share"] = round(copied_words / max(1, len(w)), 2)
        if r["copied_share"] > 0.15:
            flags.append(f"{int(r['copied_share'] * 100)} % of the essay is copied verbatim from the source: select and rephrase")
        if kw and len(used) / len(kw) < 0.3:
            flags.append("uses few of the source's key terms: check the essay draws on the supplied information")
        nums_src = set(NUM.findall(source))
        nums_ess = set(NUM.findall(essay))
        r["figures_from_source"] = sorted(nums_ess & nums_src)
        r["figures_not_in_source"] = sorted(nums_ess - nums_src)
        if r["figures_not_in_source"]:
            flags.append("figures not found in the source: " + ", ".join(r["figures_not_in_source"][:8]) + " (check them)")
    r["flags"] = flags
    return r


def render(r):
    out = [f"Language: {r['language']}   Words: {r['words']} ({r['words_per_minute']}/min)   "
           f"Paragraphs: {r['paragraphs']} (+{r['headings_or_header_lines']} header lines)   "
           f"Sentences: {r['sentences']}, avg {r['avg_sentence_words']} words"]
    if r["connectors"]:
        out.append("Signposts: " + ", ".join(r["connectors"]))
    if "source_keywords_used" in r:
        out.append(f"Source key terms used: {r['source_keywords_used']}; missing: {', '.join(r['source_keywords_missing'][:10])}")
        out.append(f"Copied verbatim: {int(r['copied_share'] * 100)} %")
    if "assignment_audience" in r:
        out.append(f"Assignment asks for: {', '.join(r['assignment_genre']) or '?'} to {', '.join(r['assignment_audience']) or '?'}")
    out.append("Flags:" if r["flags"] else "Flags: none")
    out += ["- " + f for f in r["flags"]]
    for s in r["long_sentences"][:5]:
        out.append("  long: " + s + "…")
    return "\n".join(out)


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("essay")
    ap.add_argument("--source")
    ap.add_argument("--assignment")
    ap.add_argument("--minutes", type=int, default=40)
    ap.add_argument("--lang", choices=sorted(STOP))
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    read = lambda p: open(p, encoding="utf-8").read() if p else None
    r = analyse(read(a.essay), read(a.source), read(a.assignment), a.minutes, a.lang)
    print(json.dumps(r, ensure_ascii=False, indent=2) if a.json else render(r))


if __name__ == "__main__":
    sys.exit(main())
