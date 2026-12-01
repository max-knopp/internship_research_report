"""Watch-list documents of the five cases and the rules the replay applies to them.

Each document is either a robots.txt file (evaluated for the route the venture uses) or a page of terms
(compared through the whole sentences that contain the keywords). The keywords cover the three kinds of clause
whose change triggers a new assessment (report, section 5.5): automated access, storage and reuse. Documents whose provider changed its address
are joined into one series. The order of DOCUMENTS is the order of the replay log.
"""

# Last date covered by the replay: the corpus was retrieved on 20 November 2026.
CUTOFF = "20261120"

# Keywords for German terms: clauses on automated access (including circumvention of protective measures),
# and clauses on storage and reuse of the content.
DE_ACCESS = (r"Crawler|Spider|Scraper|Robots|Webspider|automatisierte (Mechanismen|Analyse|Mittel|Verfahren)"
             r"|Data-Mining|44b|Programmierschnittstelle|zu umgehen|umgangen|Umgehung|Schutzmaßnahme|Sicherheitsmaßnahme")
DE_REUSE = (r"[Vv]ervielfältig|Verwertung|[Vv]erwerten|Weitergabe|weitergeben|[Kk]opieren|Datenbank"
            r"|gewerbliche Zwecke|persönliche Zwecke|Informationszwecke|bestimmungsgemäß|[Ss]peichersystem")
DE_TERMS = f"({DE_ACCESS}|{DE_REUSE})"
# Google's terms (English): automated access and circumvention, copying of the services, content of others.
EN_TERMS = (r"(robots\.txt|automated means|bypassing|protective measures|copy, modify, distribute|belongs to other people"
            r"|permission or as otherwise allowed by law)")

# key: url, sampling step in months, kind, series, and either routes (robots) or keywords (terms).
# language: pattern a capture must contain to be evaluated (Google serves some captures in other languages).
# final: name of the copy retrieved directly from the provider on 20 Nov 2026 (not archived, optional input).
DOCUMENTS = {
    "gnews_robots": dict(case="1 Google News", url="news.google.com/robots.txt", step=1, kind="robots",
                         routes=["/rss/search?q=gastronomie&hl=de&gl=DE&ceid=DE:de"], final="gnews_robots.txt"),
    "google_tos": dict(case="1 Google News", url="policies.google.com/terms", step=3, kind="terms",
                       keywords=EN_TERMS,
                       language=r"Terms of Service", final="google_tos.html"),
    "rp_robots": dict(case="2 Rheinische Post", url="www.rp-online.de/robots.txt", step=1, kind="robots",
                      routes=["/nrw/staedte/duesseldorf/neues-restaurant-eroeffnet_aid-123456"], final="rp_robots.txt"),
    "rp_terms": dict(case="2 Rheinische Post", url="rp-online.de/info/agb/mitglied/", step=3, kind="terms",
                     keywords=DE_TERMS),
    "ka_robots_old": dict(case="3 Kleinanzeigen", url="www.ebay-kleinanzeigen.de/robots.txt", step=1, kind="robots",
                          series="ka_robots", before="20230503",
                          routes=["/s-gastronomie/duesseldorf/k0c277l2068", "/s-gastronomie/duesseldorf/k0c277l2068r10"]),
    "ka_robots": dict(case="3 Kleinanzeigen", url="www.kleinanzeigen.de/robots.txt", step=1, kind="robots",
                      from_="20230503", final="ka_robots.txt",
                      routes=["/s-gastronomie/duesseldorf/k0c277l2068", "/s-gastronomie/duesseldorf/k0c277l2068r10"]),
    "ka_terms_old": dict(case="3 Kleinanzeigen", url="themen.ebay-kleinanzeigen.de/nutzungsbedingungen/", step=3,
                         kind="terms", series="ka_terms", keywords=DE_TERMS),
    "ka_terms": dict(case="3 Kleinanzeigen", url="themen.kleinanzeigen.de/nutzungsbedingungen/", step=3, kind="terms",
                     keywords=DE_TERMS, final="ka_agb.html"),
    "ba_robots": dict(case="4 Arbeitsagentur", url="www.arbeitsagentur.de/robots.txt", step=1, kind="robots",
                      routes=["/jobsuche/suche?was=koch"], final="ba_www_robots.txt"),
    "ba_terms": dict(case="4 Arbeitsagentur", url="www.arbeitsagentur.de/nutzungsbedingungen", step=1, kind="terms",
                     keywords=DE_TERMS, final="ba_nutzungsbedingungen.html"),
    "insol_robots_www": dict(case="5 Insolvency portal", url="www.insolvenzbekanntmachungen.de/robots.txt", step=1,
                             kind="robots", routes=["/ap/suche.jsf"]),
    "insol_robots_neu": dict(case="5 Insolvency portal", url="neu.insolvenzbekanntmachungen.de/robots.txt", step=1,
                             kind="robots", routes=["/ap/suche.jsf"], final="insol_robots.txt"),
    "insol_faq": dict(case="5 Insolvency portal", url="neu.insolvenzbekanntmachungen.de/ap/faq.jsf", step=1,
                      kind="terms", keywords=r"(Einzelabfrage|Einzelabruf|automatisiert|Robot|Crawler|Überblick|Massenabfrage|Datenbank|Herunterladen)",
                      final="insol_faq.html"),
}
