# Prompt: bulk Paper-in-brief generation for the MicroLab website

Copy everything below the line into a new session, after connecting the folder with the PDFs.
Edit the two settings at the top if the repository layout changes.

---

**Settings**
- Repository: `https://github.com/s-mikula/econ-muni` (clone it; read the files from the clone, not from memory)
- Spec: `paper-in-brief.md` · Build script: `paper-in-brief/build_pib.py` · Taxonomy: `paper-in-brief/taxonomy.md` · This prompt: `paper-in-brief/PROMPT.md`

## Task

I have connected a folder with research papers in PDF. For every **unique** paper, produce one complete zip file with a Paper-in-brief for the MicroLab website, following the spec in the repository. The texts will be copy-pasted into Umbraco, so the deliverable is a page with one copy button per field, built by `build_pib.py`.

Work unattended: don't stop to ask. When something is uncertain, take the most defensible choice, and record it in that paper's `review.md`.

## Steps

1. **Set up.** Clone the repository. Read `paper-in-brief.md` (the spec), `taxonomy.md` and `build_pib.py`. The word limits are in the spec's "Word limits" table. If they differ from the constants at the top of `build_pib.py` (`TEASER_MAX`, `BRIEF_MAX`, `EXHIBITS_MAX`, `FINDINGS_N`, `FINDING_MAX`, `NOTE_MAX`, `ALT_MAX`), update the constants and say so in the batch report. If the spec has fields that the script doesn't produce, stop and report it rather than improvising.
   **Field order on the page:** "Projects" must come immediately before "Closest topic(s)". If `build_pib.py` lists them the other way round, swap the two entries in its `fields` list before building, and note the change in the batch report. Change nothing else in the script.
2. **Inventory.** List every PDF in the folder (including subfolders) and copy them into the workspace. For each, extract the text, title, authors, DOI and date.
3. **Remove duplicates.** Two files are the same paper if they share a DOI, or if their titles match after normalisation (case, punctuation and subtitle variants ignored) and they share at least one author. Keep one version, in this order of preference:
   1. the published journal version;
   2. the latest working paper or manuscript (latest date).

   List every dropped file and the reason in the batch report. Don't merge content across versions, except that an e-mail address or affiliation missing from the kept version may be taken from a dropped version.
4. **Write each paper's fields** (see the editorial rules below), save the exhibits as PNG files, and write `review.md`.
5. **Build:** `python3 build_pib.py fields.json OUTDIR --zip`. If the script stops, fix the content and run it again. Never edit the script to get past a limit.
6. **Check** each result before moving on:
   - open the exhibits and look at them;
   - confirm that every number in the text, the findings and the captions appears in the paper;
   - confirm that every project appears in the paper's acknowledgements and that the topics come from `taxonomy.md`.
7. **Deliver:**
   - Write the zips into a new subfolder `paper-in-brief-output/` of the connected folder, together with `batch-report.md` and `index.csv`.
   - If you can't write to the connected folder, send the files to me instead.

## Contents of each zip

Name: `<YYYY-MM-DD>_<surnames>_<short-slug>.zip`, for example `2025-10-16_mikula-pytlikova_desulfurization.zip`. Surnames are lowercase and ASCII, joined with hyphens. Use the first author plus `et-al` when there are more than three authors.

- `<slug>.html`: the copy-paste page built by `build_pib.py`
- `<slug>.json`: the fields file
- the exhibit images (1–2 PNG files, 800 px wide)
- `review.md`: items for a human to check before publishing (see below)

## Editorial rules

**Audience and voice.** The readers are researchers and knowledgeable non-specialists. Write in the authors' voice ("we find"), concretely and without hype. Technical terms are fine, but explain any that a labour economist outside the subfield wouldn't know. Follow the paper's spelling (US or UK). Keep political or conflict topics neutral and descriptive, and make no claims about strategic or political effects beyond what the paper says.

**Paper-in-brief text.** Write plain paragraphs with no subheadings, since subheadings count towards the word limit. Usually five or six paragraphs, each with one job:
1. the question;
2. the setting;
3. data and design, including the identifying assumption in one sentence;
4. main results with magnitudes;
5. heterogeneity or mechanisms;
6. what it means.

Fit within the limit by cutting detail, not by squeezing sentences.

**Magnitudes.**
- Give effect sizes in interpretable units: percentage points, % of the mean, euros. Never coefficients with significance stars.
- Report the estimates the paper itself treats as preferred. When the headline differs from those (for example the abstract says "at least 40%" but the preferred estimates are 33–38%), follow the estimates and flag the gap in `review.md`.
- Don't convert probit or logit coefficients into percentage points unless the paper reports marginal effects. If the paper does that conversion without marginal effects, give the direction only and flag it.

**Caveats.** The spec has no caveats field. Work the one or two limitations that matter most into the results paragraph, such as:
- an estimate that can't be read as causal;
- results driven by a subsample;
- effects that are not significant in an important specification.

Don't hide a weakness that a referee would ask about.

**Five key findings.**
- One sentence each, within the spec's limit per finding.
- At least two contain a number.
- Order them: main result, persistence or size, heterogeneity, mechanism, robustness or placebo.
- No caveats in this list.

**Teaser/abstract.** Within the word limit, give the setting, the method in a few words and the headline result. It must make sense on its own, for example in a list of papers.

**Graphical abstract (up to the spec's number of exhibits).**
- **Choosing exhibits.** Prefer exhibits that show the main result (an event study, a raw comparison, a gradient), then the mechanism or the identifying variation. Skip maps or charts whose message isn't visible at 800 px.
- **Taking a figure from the paper.**
  - Render the page at 250–300 dpi and crop to the figure. Leave out the paper's caption and figure number.
  - Rotate landscape pages.
  - Resize to exactly 800 px wide.
  - Look at the result before using it.
- **Drawing a new chart.** When the paper's figure is weak or missing (for example indistinct lines, cryptic labels such as "(1)–(6)", or a key result that exists only in a table), draw a new chart from the reported estimates with matplotlib.
  - Use a dot-and-whisker chart with 95% intervals.
  - Colour the main estimates `#1f3b73` and placebo or non-significant estimates `#8a8a8a`.
  - Thin lines and a dashed zero line; no chart title inside the image; labels written out in plain words.
  - Size 8 × ~4 in at 100 dpi, which gives 800 px.
  - Say in the caption which tables the chart is drawn from.
- **Captions.**
  - Start with a bold one-line title.
  - Then say what is plotted, the units and the intervals.
  - End with the data source and "Source: Author and Author (year), Fig. X". Add the licence if the paper is open access (for example CC BY 4.0).
  - Captions must make sense without the paper. They don't count towards the paper-in-brief quota, but have their own limit in the spec.
- **Alt text** is one sentence describing what the chart shows, within the spec's limit.
- **Licences.** If the paper isn't open access, note in `review.md` that reusing its figures depends on the publisher's author-rights terms. Charts drawn from estimates don't raise this issue.

**Metadata.**
- **Stable URL:** the DOI link (`https://doi.org/...`). For a working paper, the series page, for example the IZA DP page. Otherwise leave it empty and flag it.
- **Authors:** use the name, affiliation and e-mail as printed in the paper. If an e-mail address is missing, you may use one printed in another paper of the same batch. Otherwise leave it empty (the page marks it), and never guess an address. For several affiliations, join them with "; ".
- **Citation:** APA 7. Format:
  - Journal: `Author, A., & Author, B. (Year). Title. <em>Journal, Vol</em>(Issue), pages or article number. <a href="https://doi.org/...">https://doi.org/...</a>`. Omit the issue number if the PDF doesn't give it, and flag the omission.
  - Working paper: `(Series No. X)` followed by the institution.
  - Manuscript: `[Unpublished manuscript]` followed by the institution.
- **Publication date (YYYY-MM-DD):**
  - Journal articles: the date the article was first published or available online, as printed in the PDF.
  - Working papers: the release date.
  - Manuscripts: the date on the title page.
  - If only a month is known, use the first day of the month and flag it.

**Classification:**
- **Projects:** take them from the paper itself. There is no list in advance.
  - **Where to look:** the funding acknowledgement, usually in a first-page footnote, an "Acknowledgements" or "Funding" section, or a statement at the end of the paper.
  - **What counts:** every project, grant or programme the paper says supported the work. Only an explicit acknowledgement counts; topical similarity doesn't. Don't include data providers, institutional affiliations, or thanks to seminar participants and referees.
  - **Format:** one entry per grant, `Project title (Funder, grant number)`, for example `Research on Peripheries to Strengthen the Resilience of Czech Society (OP JAK, CZ.02.01.01/00/23_025/0008727)`.
    - If the paper gives no project title, use `Funder grant number`, for example `Czech Science Foundation grant GA20-31615S`.
    - Use the funder's English name as the paper gives it.
    - Copy grant numbers exactly.
  - **Consistency across the batch:** the same grant must have the same string in every paper. When papers word it differently, use the most complete version, and list the variants you merged in the batch report.
  - If the paper acknowledges no funding, leave the list empty and say so in `review.md`.
- **Topics:** one or more of the topics in `taxonomy.md`; a paper may belong to several. Give the main one first, and add others only when the paper is substantially about them, not just as a mechanism. There are no categories beyond the topics.

**Papers outside MicroLab.** If no author has a Masaryk University affiliation, process the paper anyway and flag it at the top of `review.md`.

## review.md (per paper)

Use short bullets, most important first:
1. Version used, and any duplicate files dropped for this paper.
2. Places where the brief departs from the paper's own wording, and why.
3. Inconsistencies found in the paper, such as the abstract against the tables, the text against the figures, or wrong figure references.
4. Weaknesses a reader may notice in the exhibits (for example wide intervals or pre-trends).
5. Missing metadata: e-mail addresses, issue number, URL, an approximate date.
6. Licence status of each exhibit.
7. Projects: any acknowledgement that was ambiguous (no grant number, unclear whether it is a project), or the absence of a funding statement.

## Batch outputs

- `batch-report.md`:
  - the number of PDFs found, unique papers and zips built;
  - the duplicates removed, with the reasons;
  - papers that failed, with the reasons;
  - any spec or script changes;
  - all projects found, with the papers acknowledging each, and the wording variants that were merged.
- `projects.csv`, one row per paper–project pair, with these columns: `project, funder, grant_number, slug, page_name`. This lets you create the project pages in Umbraco.
- `index.csv`, one row per zip, with these columns: `slug, page_name, date, authors, projects, topics, doi_or_url, source_pdf, flags`. Here `flags` is the number of items in that paper's `review.md`.

Finish with a short summary in chat:
- what was produced;
- the papers that need the most attention;
- the projects found, with the number of papers for each.
