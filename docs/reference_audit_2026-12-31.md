# SAGE-MM reference audit — 2026-12-31

> **What this page gives you:** a one-by-one live check of all 38 entries in `paper/sagemm.bib` for the SAGE-MM manuscript — which are verified, which 4 were corrected (with evidence), and which points are left for an author decision.

## At a glance

| Metric | Value | Source |
|---|---|---|
| 📚 Bib entries checked | **38** (22 cited in the PDF + 16 uncited library entries) | §1 Audit summary |
| ✅ Verified real, existing works | **38 / 38** | §1 |
| ✅ OK, no change | **34** (산출) | counted from §3 rows |
| 🛠️ Fixed | **4** entries · 9 field-level corrections · 1 DOI added | §1, §2 |
| ❌ Nonexistent / misattributed / retracted | **0 / 0** | §1 |
| 🔗 Undefined citations · duplicate keys | **0 · 0** | §1 |
| ⚠️ Author-decision notes | **9** (산출) | counted from §4 list |

> [!NOTE]
> Values marked (산출) were counted directly from this file's own rows (§3 table, §4 list); every other value is quoted from §1. The audit is dated 2026-12-31.

### Verification outcome by category

```mermaid
pie showData title Outcome of the 38 bib entries (counted from §3 rows)
    "OK - all fields match" : 34
    "FIXED in this audit" : 4
```

| Group | Entries | ✅ OK | 🛠️ Fixed | Source |
|---|---:|---:|---:|---|
| Cited in the rendered reference list | 22 | 18 (산출) | 4 (산출) | §3 "Cited" + "Status" columns |
| Uncited `.bib` library entries | 16 | 16 (산출) | 0 (산출) | §3, §4 note 3 |
| **Total** | **38** | **34** (산출) | **4** | — |

### What was fixed

| Entry | Cited as | Problem | Section |
|---|---|---|---|
| `agc2025` | [17] | wrong co-author names; missing volume/issue/pages/DOI | §2.1 |
| `grzegorczyk2007islavista` | [8] | author order wrong; pages missing | §2.2 |
| `gama2014drift` | [15] | page range in article-number form | §2.3 |
| `detlefs2004g1` | [4] | co-author given name | §2.4 |

### How the audit was run

```mermaid
flowchart LR
    A["38 entries in<br/>paper/sagemm.bib"] --> B{"DOI-bearing?"}
    B -- "28 with DOI" --> C["Crossref REST<br/>by DOI + title query"]
    C --> D["OpenAlex by DOI<br/>incl. is_retracted"]
    B -- "10 without DOI" --> E["Official USENIX / IEEE /<br/>publisher pages"]
    D --> F["ACM reference strings<br/>article numbers"]
    E --> G["Compare fields<br/>author, venue, year, pages"]
    F --> G
    G --> H["4 entries corrected<br/>+ bib header comment"]
    H --> I["Rebuild with Tectonic<br/>16 pages, 22 bibitems, 0 undefined"]
```

> [!TIP]
> The full 38-row verification table in §3 is folded — expand it, or search for the bib key.

---


Repository: `leemgs/sage-mm` (baseline commit `0d1470279761438587e3ddca48fed703bc7a1f66`)
Manuscript: `paper/main.tex` (shared body `paper/body.tex`; bibliography `paper/sagemm.bib`,
style `paper/IEEEtranDOI.bst`) — SAGE-MM, *Software: Practice and Experience* submission.
Build: `paper/output/main.pdf` rebuilt with Tectonic 0.15.0 (`/workspace/.tools/tectonic`).

## 1. Audit summary

| Item | Count |
|---|---|
| Bibliography entries in `paper/sagemm.bib` | **38** |
| `\cite` keys in the manuscript (main.tex/main-wiley.tex + shared fragments) | 22 |
| References rendered in the PDF reference list (`\bibitem`) | 22 |
| Undefined citations / missing bibliography keys | **0** |
| Duplicate bib keys / duplicate entries | **0** |
| Uncited library entries in `.bib` (not rendered by BibTeX) | 16 |
| Verified real, existing works | **38 / 38** |
| Nonexistent / hallucinated / misattributed entries | **0** |
| Retracted works | **0** |
| Entries corrected | **4** (`agc2025`, `grzegorczyk2007islavista`, `gama2014drift`, `detlefs2004g1`) + bib header comment |
| Field-level corrections | 9 (authors 6, pages 3 added/corrected, volume 1, issue 1 — see §2) |
| Verified DOIs added | **1** (`agc2025`: 10.1109/TC.2025.3642636, replaces the bare Xplore URL) |
| URLs added | 0 (all USENIX entries already carried their official presentation URL) |
| Retraction checks | OpenAlex `is_retracted=false` for all 28 DOI-bearing entries; USENIX/books have no retraction record |

All 38 entries were live-verified one by one against Crossref REST (`api.crossref.org/works/{DOI}`
and bibliographic title queries), OpenAlex (by DOI, including the `is_retracted` flag), official
USENIX conference pages (title, author list, venue, year, page numbers via USENIX's own
citation metadata / legacy proceedings pages where available), IEEE Xplore/author PDF metadata
(AGC), ACM author-format reference strings (article numbers for PACMPL/TOPLAS/CSUR), and
publisher/author pages for the two books. OpenAlex's title-search endpoint was rate-limited
(HTTP 429) during this audit; the 10 non-DOI items (7 USENIX papers, 2 books, plus AGC's
early record) were verified against their official USENIX / IEEE / publisher pages instead.

## 2. Modified entries — before / after with evidence

### 2.1 `agc2025` (cited as [17]) — wrong co-author names; missing volume/issue/pages/DOI

| Field | Before | After | Evidence |
|---|---|---|---|
| author | Sun, Hui; **Ding, Hao**; **Tong, Han**; **Cheng, Xiao**; **Chai, Hua**; Qin, Xiao | Sun, Hui; **Ding, Haisheng**; **Tong, Haoqiang**; **Cheng, Xiang**; **Chai, Honggang**; Qin, Xiao | Crossref `10.1109/TC.2025.3642636`; IEEE Xplore document 11298441; author PDF header "IEEE TRANSACTIONS ON COMPUTERS, VOL. 75, NO. 3, MARCH 2026 845 … Hui Sun, Haisheng Ding, Haoqiang Tong, Xiang Cheng, Honggang Chai, and Xiao Qin" |
| volume | (absent) | 75 | Crossref / IEEE TC TOC (Volume 75, Issue 3, Mar. 2026) |
| number | (absent) | 3 | same |
| pages | (absent) | 845--859 | Crossref (`845-859`); IEEE CSDL TOC "pp. 845-859" |
| year | 2026 | 2026 (unchanged) | print issue March 2026 (see note §4.1) |
| doi / url | url = https://ieeexplore.ieee.org/document/11298441 | doi = 10.1109/TC.2025.3642636 | DOI redirects to `ieeexplore.ieee.org/document/11298441`; Crossref + OpenAlex W4417248993 (`is_retracted=false`) |

The former author given names ("Hao", "Han", "Xiao", "Hua") were truncated/misaligned versions of
Haisheng, Haoqiang, Xiang and Honggang. Bib header comment for AGC was updated accordingly.

### 2.2 `grzegorczyk2007islavista` (cited as [8]) — author order wrong; pages missing

| Field | Before | After | Evidence |
|---|---|---|---|
| author | Grzegorczyk, Chris; Soman, Sunil; **Wolski, Rich; Krintz, Chandra** | Grzegorczyk, Chris; Soman, Sunil; **Krintz, Chandra; Wolski, Rich** | Crossref `10.1109/CGO.2007.20`; OpenAlex W2120556493 (author order: Chris Grzegorczyk, Sunil Soman, Chandra Krintz, Rich Wolski) |
| pages | (absent) | 325--340 | Crossref / OpenAlex biblio (first_page 325, last_page 340) |

### 2.3 `gama2014drift` (cited as [15]) — page range in article-number form

| Field | Before | After | Evidence |
|---|---|---|---|
| pages | 1--37 | 44:1--44:37 | ACM CSUR 46(4), **Article 44**, 37 pages (ACM DL; Eindhoven TU/e portal "Article number 44, Pages 44/1-37"; Authenticus WoS "Pages: 44:1-44:37"); DOI `10.1145/2523813`; OpenAlex W2099419573 |

Formatting now matches the article-number style already used for `snowflake2017` (95:1–95:25)
and `xlang2018` (8:1–8:43).

### 2.4 `detlefs2004g1` (cited as [4]) — co-author given name

| Field | Before | After | Evidence |
|---|---|---|---|
| author | Heller, **Steven** | Heller, **Steve** | Crossref `10.1145/1029873.1029879` ("Steve Heller"); OpenAlex W2101464091; ACM DL/DBLP author record (David L. Detlefs, Christine H. Flood, Steve Heller, Tony Printezis) |

Initials in the rendered reference remain "S. Heller"; the shorter given names for Detlefs/Flood
were left untouched (only an initial is printed).

## 3. Complete verification table (all 38 `.bib` entries)

<details>
<summary>Full verification table — all 38 .bib entries, one row per reference</summary>


Status legend: **OK** = all fields match primary record; **FIXED** = corrected in this audit.
"Cited" = appears in the rendered reference list (22); uncited entries remain in `.bib` only.

| # | Bib key | Short reference | Cited | Verification source / ID | Status |
|---|---|---|---|---|---|
| 1 | `lxr2022` | Zhao, Blackburn, McKinley; PLDI 2022, pp. 76–91 | yes [10] | DOI 10.1145/3519939.3523440; OpenAlex W4281848108 | OK |
| 2 | `platinum2020` | Wu et al.; USENIX ATC 2020, pp. 159–172 | yes [11] | usenix.org/conference/atc20/presentation/wu-mingyu (citation meta: 10 authors, first 159, last 172, 2020) | OK |
| 3 | `agc2025` | Sun et al.; IEEE Trans. Computers 75(3):845–859, 2026 | yes [17] | DOI 10.1109/TC.2025.3642636; OpenAlex W4417248993; IEEE Xplore 11298441 | **FIXED** |
| 4 | `dumpkv2024` | Zhuang, Zeng, Chen; PVLDB 18(4):1223–1236, 2024 | yes [18] | DOI 10.14778/3717755.3717778; OpenAlex W4410537711 | OK |
| 5 | `farmem2019` | Lagar-Cavilla et al.; ASPLOS 2019, pp. 317–330 | yes [3] | DOI 10.1145/3297858.3304053; OpenAlex W2933229475 (14 authors) | OK |
| 6 | `snowflake2017` | Parkinson et al.; PACMPL 1(OOPSLA):95:1–95:25, 2017 | yes [1] | DOI 10.1145/3141879; OpenAlex W2749562936; ACM ref format "Article 95 (October 2017), 25 pages" | OK |
| 7 | `xlang2018` | Grimmer et al.; TOPLAS 40(2):8:1–8:43, 2018 | yes [2] | DOI 10.1145/3201898; OpenAlex W2806285345; ACM ref format "Article 8 (May 2018), 43 pages" (corrigendum 10.1145/3283723 adds Mössenböck, already listed) | OK |
| 8 | `jones1996gc` | Jones, Lins; Garbage Collection (book), Wiley 1996 | no | ISBN 0-471-94148-4 / 978-0-471-94148-4; Kent Academic Repository 21358; Google Books/Blackwell (Wiley, 1996) | OK |
| 9 | `jones2011handbook` | Jones, Hosking, Moss; The Garbage Collection Handbook (book), Chapman & Hall/CRC 2011 | no | ISBN 978-1-4200-8279-1; hosking.github.io/bibliography/JHM2011.html; Blackwell/Bookwire (CRC Press, Aug 2011) | OK |
| 10 | `appel1989generational` | Appel; SPE 19(2):171–183, 1989 | no | DOI 10.1002/spe.4380190206; OpenAlex W2141157907 | OK |
| 11 | `ungar1984scavenging` | Ungar; SDE 1 (SIGSOFT/SIGPLAN) 1984, pp. 157–167 | no | DOI 10.1145/800020.808261; OpenAlex W4231060654 | OK |
| 12 | `blackburn2008immix` | Blackburn, McKinley; PLDI 2008, pp. 22–32 | no | DOI 10.1145/1375581.1375586; OpenAlex W2050801173 | OK |
| 13 | `detlefs2004g1` | Detlefs et al.; ISMM 2004, pp. 37–48 | yes [4] | DOI 10.1145/1029873.1029879; OpenAlex W2101464091 | **FIXED** |
| 14 | `hertz2005quantifying` | Hertz, Berger; OOPSLA 2005, pp. 313–326 | no | DOI 10.1145/1094811.1094836; OpenAlex W2104098106 | OK |
| 15 | `bacon2003metronome` | Bacon, Cheng, Rajan; POPL 2003, pp. 285–298 | no | DOI 10.1145/604131.604155; OpenAlex W2148746214 | OK |
| 16 | `boehm1988uncooperative` | Boehm, Weiser; SPE 18(9):807–820, 1988 | no | DOI 10.1002/spe.4380180902; OpenAlex W2005907808 | OK |
| 17 | `stefanovic1999age` | Stefanović, McKinley, Moss; OOPSLA 1999, pp. 370–381 | no | DOI 10.1145/320384.320425; OpenAlex W2068583978 | OK |
| 18 | `yang2006cramm` | Yang et al.; USENIX OSDI 2006, pp. 103–116 | yes [9] | usenix.org/conference/osdi-06/cramm-virtual-memory-support-garbage-collected-applications; legacy page "Pp. 103–116 of the Proceedings" | OK |
| 19 | `maas2020llama` | Maas et al.; ASPLOS 2020, pp. 541–556 | yes [16] | DOI 10.1145/3373376.3378525; OpenAlex W3011083606 | OK |
| 20 | `maas2015trashday` | Maas et al.; USENIX HotOS XV 2015 | no | usenix.org/conference/hotos15/workshop-program/presentation/maas (title, 4 authors, 2015; no page numbers in proceedings record) | OK |
| 21 | `lion2016coldjvm` | Lion et al.; USENIX OSDI 2016, pp. 383–400 | no | usenix.org/conference/osdi16/technical-sessions/presentation/lion (citation meta first 383, last 400) | OK |
| 22 | `dean2013tail` | Dean, Barroso; CACM 56(2):74–80, 2013 | yes [12] | DOI 10.1145/2408776.2408794; OpenAlex W1982063824 | OK |
| 23 | `denning1968working` | Denning; CACM 11(5):323–333, 1968 | yes [19] | DOI 10.1145/363095.363141; OpenAlex W4235336266 | OK |
| 24 | `carr1981wsclock` | Carr, Hennessy; SOSP 1981, pp. 87–95 | no | DOI 10.1145/800216.806596; OpenAlex W4241286244 | OK |
| 25 | `jiang2002lirs` | Jiang, Zhang; SIGMETRICS 2002, pp. 31–42 | yes [20] | DOI 10.1145/511334.511340; OpenAlex W2072853307 | OK |
| 26 | `megiddo2003arc` | Megiddo, Modha; USENIX FAST 2003, pp. 115–130 | no | usenix.org/conference/fast-03/arc-self-tuning-low-overhead-replacement-cache; cited as pp. 115–130 in IEEE Computer 37(4) 2004 | OK |
| 27 | `zhou2001multiqueue` | Zhou, Philbin, Li; USENIX ATC 2001, pp. 91–104 | no | usenix.org/conference/2001-usenix-annual-technical-conference/multi-queue-replacement-algorithm-second-level; legacy HTML "Pp. 91–104 of the Proceedings" | OK |
| 28 | `park2006cflru` | Park et al.; CASES 2006, pp. 234–241 | yes [21] | DOI 10.1145/1176760.1176789; OpenAlex W2038619757 | OK |
| 29 | `waldspurger2002esx` | Waldspurger; USENIX OSDI 2002, pp. 181–194 | yes [22] | usenix.org/conference/osdi-02/memory-resource-management-vmware-esx-server; ACM DOI 10.1145/1060289.1060307 (pp. 181–194) | OK |
| 30 | `hoerl1970ridge` | Hoerl, Kennard; Technometrics 12(1):55–67, 1970 | yes [13] | DOI 10.1080/00401706.1970.10488634; OpenAlex W4234698323 | OK |
| 31 | `dawid1984prequential` | Dawid; JRSS A 147(2):278–292, 1984 | yes [14] | DOI 10.2307/2981683; OpenAlex W2796293253; JSTOR scan pp. 278–292 | OK |
| 32 | `gama2014drift` | Gama et al.; ACM Comput. Surv. 46(4):44:1–44:37, 2014 | yes [15] | DOI 10.1145/2523813; OpenAlex W2099419573; ACM Article 44 | **FIXED** |
| 33 | `brecht2006heapgrowth` | Brecht et al.; TOPLAS 28(5):908–941, 2006 | yes [6] | DOI 10.1145/1152649.1152652; OpenAlex W2048907983 | OK |
| 34 | `grzegorczyk2007islavista` | Grzegorczyk et al.; CGO 2007, pp. 325–340 | yes [8] | DOI 10.1109/CGO.2007.20; OpenAlex W2120556493 | **FIXED** |
| 35 | `hertz2005paging` | Hertz, Feng, Berger; PLDI 2005, pp. 143–153 | yes [7] | DOI 10.1145/1065010.1065028; OpenAlex W4247419475 | OK |
| 36 | `soman2004dynamic` | Soman, Krintz, Bacon; ISMM 2004, pp. 49–60 | no | DOI 10.1145/1029873.1029880; OpenAlex W2140638092 | OK |
| 37 | `wilson1995survey` | Wilson et al.; IWMM 1995 (LNCS), pp. 1–116 | yes [5] | DOI 10.1007/3-540-60368-9_19; OpenAlex W1899349177; Crossref pp. 1–116, Springer | OK |
| 38 | `berger2002reconsidering` | Berger, Zorn, McKinley; OOPSLA 2002, pp. 1–12 | no | DOI 10.1145/582419.582421; OpenAlex W2038897371 | OK |

</details>


## 4. Conflicts and author-decision notes

1. **AGC year (2025 vs 2026).** The paper is in IEEE Transactions on Computers vol. 75, no. 3,
   pp. 845–859, **March 2026** (Crossref `published-print: 2026-03`; the IEEE-formatted author PDF
   header reads "VOL. 75, NO. 3, MARCH 2026"). The IEEE Xplore early-access record is dated
   Dec 2025 and OpenAlex's `publication_year` is 2025. The bib keeps **2026**, matching the IEEE
   citation of record. If the author prefers to cite the early-access year, change to 2025.
2. **USENIX entries carry no publisher DOI** (ATC, OSDI, FAST, HotOS before ~2020); they keep
   their stable USENIX presentation URLs (already present). `waldspurger2002esx` (OSDI 2002) also
   has an ACM-proceedings DOI (`10.1145/1060289.1060307`, also `10.1145/844128.844146` for the
   SIGOPS OSR version); it was **not** added, to keep the cited USENIX venue and the bib's stated
   convention ("USENIX papers carry no publisher DOI; cited by URL"). Author may add it if desired.
3. **16 uncited `.bib` entries were retained** (library entries only; BibTeX prints only cited
   keys, so the 22-reference list is unaffected): `jones1996gc`, `jones2011handbook`,
   `appel1989generational`, `ungar1984scavenging`, `blackburn2008immix`,
   `hertz2005quantifying`, `bacon2003metronome`, `boehm1988uncooperative`, `stefanovic1999age`,
   `maas2015trashday`, `lion2016coldjvm`, `carr1981wsclock`, `megiddo2003arc`,
   `zhou2001multiqueue`, `soman2004dynamic`, `berger2002reconsidering`. All 16 were verified as
   real and bibliographically correct; none was deleted (author may prune them if not needed).
4. **`xlang2018` corrigendum.** ACM published a corrigendum (`10.1145/3283723`, TOPLAS 40(4),
   Article 18) noting that Hanspeter Mössenböck's name had been omitted from the article byline.
   The bib already lists Mössenböck as the sixth author, so no change was needed.
5. **`gama2014drift` page style.** Changed `1--37` to the ACM article-number form `44:1--44:37`
   (Article 44). This matches the style already used for `snowflake2017` and `xlang2018`. The
   journal name stays "ACM Computing Surveys".
6. **`detlefs2004g1` author names.** ACM's record gives "David L. Detlefs, Christine H. Flood,
   Steve Heller, Tony Printezis". Only "Steven" → "Steve" was changed; "David"/"Christine" were
   kept as they render identically as initials.
7. **`wilson1995survey`.** `booktitle = {Proc. IWMM}` is a short form of "International Workshop
   on Memory Management (IWMM 1995)" (Springer LNCS 986); DOI and pages verified, left as is.
8. **`agc2025` URL → DOI.** The entry's Xplore URL (`document/11298441`) was replaced by the
   verified DOI `10.1109/TC.2025.3642636`, which redirects to that same Xplore page. The bib
   header comment was updated (it previously stated no DOI could be confirmed).
9. **Build environment.** The repo's `paper/scripts/build.sh` (pdflatex + bibtex) could not run in
   this environment because the installed TinyTeX lacks `pgfplots.sty`
   (`! LaTeX Error: File 'pgfplots.sty' not found.`). The manuscript was rebuilt with Tectonic
   0.15.0 (XeTeX + BibTeX, `IEEEtranDOI.bst`), as the task brief permits. The rebuilt
   `paper/output/main.pdf` is 16 pages (unchanged from the previous 16-page pdflatex PDF), 0 LaTeX
   errors, 0 undefined citations/references, 0 `??` in text, 22 `\bibitem` entries. Note the file
   size differs (Tectonic/XeTeX font embedding: 158,811 bytes vs the previous 483,572-byte
   pdflatex PDF) while page count and layout are unchanged. `paper/output/graphical_abstract.pdf`
   was not rebuilt (it contains no citations and was unchanged).

## 5. Build verification

Commands (run from `paper/`):

```bash
/workspace/.tools/tectonic -X compile main.tex --keep-intermediates --keep-logs
# then copy main.pdf -> output/main.pdf
```

- Output: `paper/output/main.pdf` — 16 pages, 158,811 bytes,
  SHA-256 `7b96aa339888fe6bce03c5723bbd6efde2da5c09dfab02376c02568b25542e75`
- `main.log`: no errors, no undefined citations/references, no LaTeX warnings other than the
  pre-existing hyperref "Object @table/@figure already defined" notices.
- `main.blg`: BibTeX 0.99d, `IEEEtranDOI.bst`, database `sagemm.bib`, completed with no warnings.
- `main.bbl`: 22 `\bibitem` entries; `??` occurrences in extracted PDF text: 0.
- Previous `paper/output/main.pdf`: 16 pages, 483,572 bytes,
  SHA-256 `cd814c8e65b8825288048b35f5ae94ab09d04141adcb9ac23728c230b89efed1`.

Grep/consistency checks: only `paper/sagemm.bib`, `paper/output/main.pdf` and the new audit doc
changed; no changes to manuscript prose, experimental numbers, or results fragments.
