# Lexical semantics for first-century Koine Greek and free digital resources for translating Matthew

Research date: 2026-12-20. "Checked" below means the file, repository API or metadata record was read directly; "search snippet" means only a search-result summary was seen.

## Q1. How should a word's meaning in context be determined (method, fallacies, Septuagint and papyri evidence)?

### Takeaway
Decide from usage close in time and genre to Matthew (Matthew itself, then NT, Septuagint, documentary Koine), let the sentence select one sense, and treat etymology and later theological meaning as weak evidence. The sources read directly support the fallacy definitions; the step-by-step procedure below is my synthesis, not a published standard.

### Cited Findings
- Root fallacy: assigning a word's supposed original meaning to its later uses, ignoring semantic change. — [Wallace, "Lexical Fallacies by Linguists"](https://danielbwallace.com/2014/12/08/lexical-fallacies-by-linguists/)
- Illegitimate totality transfer: assuming all the meanings a word had at a time apply in each occurrence. — [Wallace](https://danielbwallace.com/2014/12/08/lexical-fallacies-by-linguists/). The term comes from James Barr, *The Semantics of Biblical Language* (1961), criticising Kittel's theological dictionary (search snippet) — [First Things, "Totality Transfer and Systematics"](https://firstthings.com/totality-transfer-and-systematics)
- "Diachronic priority" (treating earlier usage as still current) is the nearest thing the article names to a chronological fallacy; it does not use the word "anachronism". — [Wallace](https://danielbwallace.com/2014/12/08/lexical-fallacies-by-linguists/)
- Caveats: synchronic usage has priority but not exclusivity; etymology matters for newly coined words; "etymology is always worthless" is itself an overstatement. — [Wallace](https://danielbwallace.com/2014/12/08/lexical-fallacies-by-linguists/)
- Abbott-Smith marks for each headword the Hebrew words it renders in the Septuagint (e.g. δικαιοσύνη chiefly for צֶדֶק; πίστις chiefly for אֱמוּנָה; παρθένος chiefly for בְּתוּלָה but also נַעֲרָה and עַלְמָה; ᾅδης chiefly for שְׁאוֹל). — [Abbott-Smith TEI XML](https://raw.githubusercontent.com/translatable-exegetical-tools/Abbott-Smith/master/abbott-smith.tei.xml) (checked)
- Deissmann used papyri and inscriptions to show that many apparent Hebraisms in the Septuagint and NT were ordinary vernacular Greek (search snippet) — [Deissmann, Bible Studies](https://archive.org/details/biblestudiescont00deisuoft); [bible-researcher overview](https://bible-researcher.com/language-nt.html)
- Caution: Hemer argued Deissmann and J. H. Moulton carried that enthusiasm too far (search snippet) — [Tyndale Bulletin, "Reflections on the Nature of New Testament Greek Vocabulary"](https://tyndalebulletin.org/article/30557-reflections-on-the-nature-of-new-testament-greek-vocabulary.pdf)
- A recent SBL volume's introduction holds that Septuagint, NT and documentary Greek share grammar and that the authors used the Greek of their time; the volume treats vocabulary (search snippet) — [Bons & Joosten, SBL 2024](https://www.sbl-site.org/wp-content/uploads/2024/11/BonsJoosten.pdf)
- Septuagint Greek also shows Egyptian interference, including calques and semantic shifts (search snippet) — [Torallas Tovar, "How Egyptian is the Greek of the Septuagint"](https://knowledge.uchicago.edu/record/4967/files/How-Egyptian-is-the-Greek-of-Septuagint.pdf)

### Inferences
Recommended per-word procedure for an agent:
1. Take lemma and parsing from MorphGNT; read the whole sentence and pericope.
2. List every Matthean occurrence of the lemma (grep the lemma column).
3. Collect the candidate senses from at least two lexica (Abbott-Smith plus LSJ/TBESG; Thayer and Moulton-Milligan as older checks).
4. Check the syntax: case of complements, prepositions, voice, collocations, contrasts and parallels in the context (including Synoptic parallels, without forcing Matthew to match them).
5. Check Septuagint usage, especially where Matthew quotes or echoes it, and the Hebrew behind it.
6. Check documentary papyri for everyday usage near the first century, noting date and register.
7. Choose the sense that fits this sentence with the least imported information; do not add senses the context does not activate. Record alternatives and confidence.
8. Choose English last, by modern American usage, not by inherited church vocabulary.

- Anachronism guard (my formulation): do not read back later meanings (later church institutions, later doctrinal definitions, later images of hell) or Modern Greek senses; date each piece of evidence.
- Pauline usage is not automatically Matthean usage (relevant to δικαιοσύνη and πίστις).
- Older works (Thayer 1889, Abbott-Smith 1922) predate much of the papyrus, Dead Sea Scroll and linguistic evidence, so they should not be the last word.

### Gaps
- I did not read Barr, Silva (*Biblical Words and Their Meaning*) or Louw directly; these are copyrighted books.
- No openly licensed, Koine-specific methodological manual was found.

## Q2. Which lexica are standard, and which are free and downloadable?

### Takeaway
Abbott-Smith (public domain, TEI XML), Dodson (CC0), Perseus LSJ (CC BY-SA 4.0) and STEPBible TBESG/TFLSJ (CC BY 4.0) are the usable machine-readable core; BDAG and Louw-Nida are copyrighted and should not be ingested.

### Cited Findings
| Lexicon | Status / license | Format and URL |
|---|---|---|
| Abbott-Smith, *Manual Greek Lexicon* (1922) | Public domain per README | TEI XML: https://raw.githubusercontent.com/translatable-exegetical-tools/Abbott-Smith/master/abbott-smith.tei.xml ; releases https://github.com/translatable-exegetical-tools/Abbott-Smith/releases ; scan https://archive.org/details/manualgreeklexic00abborich |
| Dodson | CC0 (repo license); README says public domain | CSV and XML: https://github.com/biblicalhumanities/Dodson-Greek-Lexicon (dodson.csv, dodson.xml) |
| LSJ (Perseus) | CC BY-SA 4.0 (repo license) | TEI XML: https://github.com/PerseusDL/lexica/tree/master/CTS_XML_TEI/perseus/pdllex/grc/lsj |
| TBESG (brief, mostly Abbott-Smith-based) and TFLSJ (full LSJ for Bible vocabulary) | CC BY 4.0 (file header) | Tab-delimited text: https://github.com/STEPBible/STEPBible-Data/tree/master/Lexicons |
| Thayer (1889) | archive.org flags NOT_IN_COPYRIGHT | PDF and OCR text: https://archive.org/details/agreekenglishle00wilkgoog |
| Moulton-Milligan, *Vocabulary of the Greek Testament* (1914-1929) | No rights field on the scan | PDF and OCR text: https://archive.org/details/vocabularyofgree00mouluoft |
| Strong's Greek dictionary | No repo license detected by GitHub; underlying work is 19th century | XML/JS/dat: https://github.com/openscriptures/strongs/tree/master/greek |

- Licensing/readme evidence: [Abbott-Smith README](https://github.com/translatable-exegetical-tools/Abbott-Smith), [Dodson README](https://github.com/biblicalhumanities/Dodson-Greek-Lexicon), [Perseus license](https://github.com/PerseusDL/lexica/blob/master/license.md), [TBESG file](https://github.com/STEPBible/STEPBible-Data/tree/master/Lexicons) (all checked); [Thayer metadata](https://archive.org/metadata/agreekenglishle00wilkgoog), [Moulton-Milligan metadata](https://archive.org/metadata/vocabularyofgree00mouluoft) (checked).
- The older biblicalhumanities/Abbott-Smith repo warns its root XML holds uncorrected OCR; use the translatable-exegetical-tools repo. — [biblicalhumanities README](https://github.com/biblicalhumanities/Abbott-Smith) (checked)
- The TBESG header explicitly permits including the data in software and sending it to AI servers, with attribution to Tyndale House and STEPBible.org; it also asks that copies of the file not be posted elsewhere. — [STEPBible lexicons](https://github.com/STEPBible/STEPBible-Data/tree/master/Lexicons) (checked)
- jtauber/greek-lemma-mappings maps headwords between NT lexica, MorphGNT lemmas and Strong's/GK numbers (no license detected). — [repo](https://github.com/jtauber/greek-lemma-mappings) (checked)
- Logeion (https://logeion.uchicago.edu/) answered HTTP 200; lsj.gr returned 403 to automated requests. (checked)
- BDAG (3rd ed., University of Chicago Press, 2000) is in copyright with no free public-domain version (secondary source, search snippet) — [Mounce on BDAG](https://billmounce.com/bdag); [Logos listing](https://www.logos.com/ex/product/3878/a-greek-english-lexicon-of-the-new-testament-and-other-early-christian-literature-3rd-ed)

### Inferences
- Louw-Nida (United Bible Societies, 1988) should be treated as copyrighted; MACULA's `ln`/`domain` attributes come from UBS MARBLE "used with permission", so the CC BY 4.0 label on MACULA should not be assumed to extend to them ([MACULA LICENSE](https://github.com/Clear-Bible/macula-greek/blob/main/LICENSE.md)).
- Moulton-Milligan fascicles (all pre-1931) are very likely US public domain.
- Do not commit STEPBible files into the project repo without weighing the "do not post copies" request against the CC BY label; fetching at run time avoids the question.

### Gaps
- No publisher statement on BDAG or Louw-Nida licensing was retrieved.
- The Abbott-Smith releases page assets and the internal layout of the LSJ directory were not inspected.

## Q3. What morphologically tagged texts, concordances and grammars exist (URLs, licenses, formats)?

### Takeaway
MorphGNT/sblgnt is SBLGNT-aligned, plain text, with the tagging under CC BY-SA 3.0; MACULA Greek adds SBLGNT syntax trees under CC BY 4.0. The SBLGNT text itself is CC BY 4.0 in the Faithlife repo.

### Cited Findings
**Base text**
- https://github.com/Faithlife/SBLGNT : CC BY 4.0; `data/sblgnt/{text,xml}` plus `data/sblgntapp` (apparatus); v1.2 (2023-07-10); copyright 2010 SBL and Logos. — [README](https://github.com/Faithlife/SBLGNT) (checked)

**Tagged texts**
- https://github.com/morphgnt/sblgnt : Matthew file https://raw.githubusercontent.com/morphgnt/sblgnt/master/61-Mt-morphgnt.txt . Space-separated columns: book/chapter/verse, part of speech, parsing code, text with punctuation, word, normalized word, lemma. Parsing code positions: person, tense, voice, mood, case, number, gender, degree. Version 6.12; DOI 10.5281/zenodo.376200; last push 2024-01-21. — [README](https://github.com/morphgnt/sblgnt) (checked; Matthew file downloaded, 18,329 tokens)
- MorphGNT license: parsing and lemmatization CC BY-SA 3.0; its README still says the text is under the old SBLGNT EULA and links sblgnt.com/license, which returned 404. — [README](https://github.com/morphgnt/sblgnt) (checked)
- https://github.com/morphgnt/morphological-lexicon : YAML analysis of forms and lexemes; no license detected. (checked)
- https://github.com/Clear-Bible/macula-greek/tree/main/SBLGNT : CC BY 4.0 (Biblica); `lowfat`, `nodes`, `tei`, `tsv`; syntax trees, morphology, semantic frames, participant referents; includes third-party data with their own terms, including English glosses from the Berean Interlinear (public domain) and Cherith (CC BY 4.0). — [LICENSE.md](https://github.com/Clear-Bible/macula-greek/blob/main/LICENSE.md) (checked)
- https://github.com/STEPBible/STEPBible-Data : "TAGNT Mat-Jhn" amalgamated tagged Greek NT, tab text, CC BY 4.0. It merges editions, so filter for SBLGNT readings. — [repo](https://github.com/STEPBible/STEPBible-Data) (file list checked)
- biblicalhumanities/greek-new-testament is obsolete; data moved to MACULA. — [README](https://github.com/biblicalhumanities/greek-new-testament) (checked)
- OpenText.org (discourse/syntax annotation) is reachable: https://opentext.org/ (license not checked).

**Concordances**
- Moulton & Geden, *Concordance to the Greek Testament* (1897), NOT_IN_COPYRIGHT: https://archive.org/details/aconcordanceto00mouluoft (PDF/OCR; based on Westcott-Hort and others, not SBLGNT). — [metadata](https://archive.org/metadata/aconcordanceto00mouluoft)
- Hatch & Redpath, *Concordance to the Septuagint* (1897; supplement volume 1906): https://archive.org/details/concordancetosep00hatc_0 and https://archive.org/details/HatchRedpath3 (PDF/OCR). — [metadata](https://archive.org/metadata/concordancetosep00hatc_0)

**Grammars** (PDF and OCR text on archive.org; metadata checked, none marked access-restricted)
- J. H. Moulton, *Grammar of NT Greek* vol. 1 (Prolegomena), 1908: https://archive.org/details/grammarofnewtest0001unse
- A. T. Robertson, *Grammar of the Greek NT in the Light of Historical Research*, 1915 scan: https://archive.org/details/grammarofgreekne00robe_1
- H. W. Smyth, *Greek Grammar for Colleges*, 1920 (Classical-focused), NOT_IN_COPYRIGHT: https://archive.org/details/agreekgrammarfo02smytgoog
- E. D. Burton, *Syntax of the Moods and Tenses in NT Greek*, 1900, NOT_IN_COPYRIGHT: https://archive.org/details/syntaxmoodsandt00burtgoog
- A. Deissmann, *Bible Studies*, 1901 (papyrus-based word studies), NOT_IN_COPYRIGHT: https://archive.org/details/biblestudiescont00deisuoft

### Inferences
- CC BY-SA on MorphGNT and LSJ means redistributed derivatives of that data must be share-alike; keep it separate from the project's own output and attribute it. If the project wants attribution-only terms, MACULA (CC BY 4.0) is the alternative for morphology.
- MorphGNT may not track SBLGNT v1.2; I did not diff the two. Treat the Faithlife text as authoritative.
- Older grammars predate modern verbal-aspect theory.

### Gaps
- Modern standard grammars (BDF, Wallace's *Greek Grammar Beyond the Basics*) are copyrighted; no legal free copy was looked for or found.
- Perseus Hopper returned 403 and scaife.perseus.org did not respond to automated checks on this date.

## Q4. What Septuagint and papyri search tools are freely available?

### Takeaway
For papyri use papyri.info (site plus bulk EpiDoc XML, CC BY 3.0). For the Septuagint, the Swete text (CC BY-SA 4.0) is the cleanest openly licensed option; Rahlfs-based tagged data carries non-commercial restrictions.

### Cited Findings
**Septuagint**
- Swete edition, plain data derived from First1KGreek, CC BY-SA 4.0 (code MIT): https://github.com/nathans/lxx-swete — [README](https://github.com/nathans/lxx-swete) (checked). Source TEI XML: https://github.com/OpenGreekAndLatin/First1KGreek/tree/master/data/tlg0527 (CC BY-SA 4.0).
- CATSS/CCAT morphologically tagged Rahlfs: https://ccat.sas.upenn.edu/gopher/text/religion/biblical/lxxmorph/ . User agreement forbids commercial use without written consent and requires recipients to register an agreement. — [user declaration](https://ccat.sas.upenn.edu/gopher/text/religion/biblical/lxxmorph/0-user-declaration.txt) (checked)
- https://github.com/eliranwong/LXX-Rahlfs-1935 : CC BY-NC-SA 4.0; word lists, lexemes, morphology, glosses; derived from CCAT. — [README](https://github.com/eliranwong/LXX-Rahlfs-1935) (checked)
- https://github.com/CenterBLC/LXX : Text-Fabric format, repo labelled MIT, but derived from the eliranwong/CATSS data. — [README](https://github.com/CenterBLC/LXX) (checked)
- openscriptures/GreekResources says CCAT's license prevents it from redistributing the text; it has lemma lists. — [README](https://github.com/openscriptures/GreekResources) (checked)
- https://www.septuagint.bible/ answered HTTP 200 (terms not checked); academic-bible.com returned 403 to automated requests.

**Papyri**
- Search UI: https://papyri.info/search . Bulk data: https://github.com/papyri/idp.data (EpiDoc XML: `DDB_EpiDoc_XML` documentary texts, `DCLP` literary, `HGV_meta_EpiDoc` dates/places), CC BY 3.0 with attribution to the projects. — [README](https://github.com/papyri/idp.data) (checked)
- Trismegistos offers APIs and table dumps under CC BY-SA 4.0 (metadata, dates, places; search snippet) — [data services](https://trismegistos.org/dataservices)

### Inferences
- The CenterBLC MIT label conflicts with the upstream non-commercial terms; do not rely on it.
- For an agent, cloning idp.data and searching the XML for a stem is more reliable than driving the web UI. Text is split by editorial markup (restorations, line breaks) and accentuation, so strip tags and diacritics first, and check whether a hit is restored by the editor.
- Filter papyri by HGV date (about 100 BCE to 200 CE) before using them as evidence for Matthew.

### Gaps
- I did not test a papyri.info query or confirm its search syntax.

## Q5. Which Matthew words are hard or contested, and what is the defensible range of senses?

### Takeaway
Most disputes come from a Greek word whose range is wider than any one English word, or from a Hebrew/Aramaic background competing with ordinary Greek usage. Ranges are listed without a preferred choice; entries marked "(my summary)" are background knowledge not verified in this session and need checking.

### Cited Findings
Counts and references are from the [MorphGNT Matthew file](https://raw.githubusercontent.com/morphgnt/sblgnt/master/61-Mt-morphgnt.txt) (computed directly). "AS" = [Abbott-Smith](https://raw.githubusercontent.com/translatable-exegetical-tools/Abbott-Smith/master/abbott-smith.tei.xml) (checked).

**ἐπιούσιος** (1x, 6:11)
- Occurs only in Mt 6:11, Lk 11:3 and the Didache's form of the prayer; Origen regarded it as apparently a new coinage. — [Wikipedia, Epiousios](https://en.wikipedia.org/wiki/Epiousios)
- Proposed senses: daily (traditional, via Latin); necessary for existence (Origen); for the coming day / tomorrow (described there as the majority scholarly view); supersubstantial (Jerome); other proposals include not running out. — [Wikipedia](https://en.wikipedia.org/wiki/Epiousios). Derivations from ἐπιοῦσα, ἐπί + οὐσία, or ἐπί + εἶναι each give a different sense. — AS
- The once-cited papyrus parallel was found on 1998 re-examination to read ἐλαίου ("oil"). — [Wikipedia](https://en.wikipedia.org/wiki/Epiousios)

**μακάριος** (13x): Septuagint equivalent of אַשְׁרֵי; "blessed" or "happy", classically used of gods and the dead, common in congratulatory formulas. — AS. (my summary) Candidates: blessed, happy, fortunate, how well off; the issue is whether it states God's favor or congratulates.

**δικαιοσύνη** (7x: 3:15; 5:6, 10, 20; 6:1, 33; 21:32): AS gives conformity to the divine will in purpose, thought and action, and at 6:1 the active duties of religious life. — AS. Scholarship divides between God's gift and God's demand: Strecker reads all seven as demand, Fiedler all seven as gift and demand, others decide passage by passage; Przybylski argues for demand (search snippet) — [Cambridge, Przybylski, *Righteousness in Matthew*](https://www.cambridge.org/core/books/abs/righteousness-in-matthew-and-his-world-of-thought/problem-of-the-meaning-and-significance-of-the-matthaean-concept-of-righteousness/F0F90FD0A45D0164671E562FBCE53361). English range (my summary): righteousness, what is right, justice.

**ἐκκλησία** (3 tokens: 16:18; 18:17 twice): ordinary Greek civic assembly; Septuagint assembly/congregation of Israel; NT gathering, local community, or whole body of Christians. AS classes 16:18 as the whole body and 18:17 with a noted dissent (Hort). — AS. Options (my summary): assembly, congregation, community, church; "church" risks later institutional associations.

**μετανοέω / μετάνοια** (5x / 2x): change of mind or purpose, hence repent; NT usage of repentance from sin involving amendment of life. — AS. Debate (my summary): inward regret vs. change of mind vs. turning of conduct (Hebrew שׁוּב). Root-fallacy risk in deriving the sense from μετά + νοῦς alone.

**παρθένος** (4x: 1:23; 25:1, 7, 11): maiden, virgin; in the Septuagint chiefly for בְּתוּלָה, also נַעֲרָה and at Isa 7:14 עַלְמָה; 1:23 is a Septuagint quotation. — AS. Range: virgin; young unmarried woman. Keep the Greek of Matthew distinct from the Hebrew of Isaiah.

**πορνεία** (3x: 5:32; 15:19; 19:9): AS gives sexual immorality outside marriage, distinguished from μοιχεία at 15:19 but equated with it at 5:32 and 19:9. — AS. Readings of the exception clauses: adultery/marital unfaithfulness; unchastity during betrothal; forbidden (incestuous) unions; sexual immorality generally (search snippet) — [Wikipedia, Matthew 5:32](https://en.wikipedia.org/wiki/Matthew_5:32); [NTS article on the clauses](https://www.cambridge.org/core/journals/new-testament-studies/article/matthew-532-and-199-exception-or-exceptional-situation/59DCFBC06818D9E9D7326FC37C28C65C)

**ᾅδης** (2x: 11:23; 16:18): in Greek literature the god Hades and the underworld; Septuagint chiefly for Sheol; NT abode of departed spirits. — AS. Keep distinct from γέεννα. Options (my summary): Hades, the realm of the dead, the grave.

**γέεννα** (7x: 5:22, 29, 30; 10:28; 18:9; 23:15, 33): from the Hebrew/Aramaic "Valley of Hinnom"; used as a name for the place of future punishment. — AS. AS also says the valley became the city's rubbish dump; that claim is traced to David Kimhi (c. 1200 CE) and reported to lack earlier literary or archaeological support, with some scholars not ruling it out (search snippet) — [BiblePlaces](https://www.bibleplaces.com/?p=12853). Do not repeat the dump claim as fact. Options (my summary): Gehenna, hell (carries later imagery).

**Χριστός** (16x): adjective "anointed"; Septuagint for מָשִׁיחַ; as a noun, the Messiah / the Christ. — AS. Choice (my summary): "Messiah" (role) vs. "Christ" (reads as a name in modern English); decide per occurrence.

**ὁ υἱὸς τοῦ ἀνθρώπου** (about 30x, by counting υἱός followed closely by ἄνθρωπος): generally taken to reflect an Aramaic expression for "human being"; disputed whether it is a title or an ordinary idiom (Vermes: idiom; Casey rejected that it could mean simply "I"), and which Aramaic form underlies it (search snippet) — [NTS, "Idiom and Translation"](https://cambridge.org/core/journals/new-testament-studies/article/idiom-and-translation-some-aspects-of-the-son-of-man-problem/E6B73E063631AF0BD6873F236ACDAD91); [Wikipedia](https://www.wikipedia.org/wiki/Son_of_Man_(Christianity)). Daniel 7:13 is the Septuagint/Theodotion background AS cites under υἱός.

**πίστις** (8x: 8:10; 9:2, 22, 29; 15:28; 17:20; 21:21; 23:23): faith, belief, trust, confidence; Septuagint chiefly for אֱמוּנָה. — AS. Morgan argues first-century pistis/fides centres on trust, a relational notion, though the range includes belief (search snippet) — [Themelios review](https://www.thegospelcoalition.org/themelios/review/roman-faith-and-christian-faith-pistis-and-fides-teresa-morgan/). (my summary) At 23:23, listed beside judgment and mercy, faithfulness is a live option.

**Other words worth a glossary entry** (counts computed; senses from AS where given)
- βασιλεία (55x): sovereignty/reign (abstract) or realm (concrete). — AS
- ἀφίημι (47x): send away, let go, divorce, remit debts, forgive sins, leave alone. — AS. A textbook case against totality transfer.
- τέλειος (3x): complete, mature, perfect. — AS
- πραΰς (3x): gentle, meek; Septuagint for עָנָו / עָנִי ("lowly, afflicted"). — AS
- υἱός (89x): son, descendant, and a Semitic-influenced "one characterised by". — AS
- Also flag for later study: πληρόω (16x), σκανδαλίζω (14x), ὑποκριτής (13x), σῴζω (15x), παραδίδωμι (31x), κύριος (80x), προσκυνέω (13x), ψυχή (16x), πνεῦμα (19x), οὐρανός (82x), νόμος (8x), πειρασμός (2x), διαθήκη (1x), λύτρον (1x), ὀφείλημα (1x), βιάζω (1x), ἁπλοῦς (1x).

### Inferences
- A project glossary should record, per contested lemma: references, candidate senses with evidence, chosen rendering per occurrence, confidence, and a footnote where alternatives remain live. Consistency is desirable but not at the cost of context (ἀφίημι, υἱός).
- Abbott-Smith entries are public domain but reflect early 20th-century, largely Christian scholarship and quote older English versions; use them as evidence, not as renderings to copy.

### Gaps
- LSJ and Thayer entries for these words were not extracted; BDAG was not consulted.
- Positions attributed via search snippets or Wikipedia should be checked against the primary literature before being cited in the translation's notes.
- No modern English Bible translation was quoted or copied in these notes.
