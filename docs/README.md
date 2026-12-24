# Paper landing page

The [project page](https://silviuburz.github.io/prediction-market-coherence/)
explains how the study tested prices across linked Polymarket contracts.
IEEE hosts the article. Zenodo holds the raw capture, available on request.
The repository supplies the results needed to check the numbers.

## Page conventions

Keep the publication details, ORCID links and affiliation above the opening
question. Use **Read the paper**, **Code & replication** and **Cite this work**
once each. Place the website link beside the first author's name. Label
the footer link **Research overview**. Keep this page's own canonical URL.

Place **Supplementary material** below the three actions. Show the page
count and link straight to the PDF so readers can skip the ZIP download.

Describe what the study tested and what the software did. Keep author
names in the byline, citations and metadata rather than repeating them
in the methods and findings.

Lead with the worked example. Keep the finding links `#coherence-radius`
and `#post-goal-effect` stable. Start `#methods` with the trading and market
link questions, then explain the calculation. Keep the verbatim abstract
after the questions, followed by materials, citation and licenses.

## Market challenge

Open `#demo` to edit the [two worked examples from Figure 1](../figures/fig1_instrument.py).
The quotes illustrate the method. They are not observations from a match.
Uncheck a market to remove its price limits without changing the payouts.
The bars compare the total of the selected prices with the allowed total.
When the ranges overlap, the page shows one possible split of the probability
among a home win, a draw and an away win. It is not a forecast.

- In panel (c), exactly one contract pays. Any pair of quotes fits, but
  the three bids add up to 104 cents. **Find minimum adjustment** widens
  every range by 4/3 cents on each side. A bid cannot fall below zero.
- In panel (b), both contracts pay on a draw. The asks total 85 cents and
  must reach at least 100 cents. Each side needs 7.50 cents of room.

Drag either price or use the arrow keys to move it one cent at a time.
**Find minimum adjustment** moves the active sliders to the widened prices
and shows the original range beside each market. **Show original ranges**
restores the reader's edits. **Reset quotes** restores the Figure 1 example.
Editing a slider during the preview returns to whole cents and restores
the other quotes before applying the edit.

The limits are 0 and 100 cents. Raising a bid above the ask moves the ask
up with it. Lowering an ask below the bid moves the bid down with it.
The prices within a market stay in order. Prices across markets can still
disagree, even when each quote on its own makes sense.
The page computes these two cases directly. The study uses a linear program
for the full set of contracts.

The World Cup comparison uses [the original contract tests](../figures/data/subsystem_availability_holdout.json)
on the same 125 isolated goals in 51 matches. The `market-data` block in
the page stores each mean change and its 95% interval in cents per bound.
The comparison does not use the corrected headline estimate or edited quotes.

## Local preview

From the repository root, run:

```powershell
python -m http.server 8765 --bind 127.0.0.1 --directory docs
```

Open `http://127.0.0.1:8765/`. Stop the server with Ctrl+C.
There is no package installation or website build step.

Check each panel with the keyboard and on a narrow screen. The panel selector
marks the corresponding area and explains it. With JavaScript off, readers can
still scroll the figure, open it at full size, expand the methods and download
the citation. Print the whole figure without the selection.

Open Graph and Twitter-card metadata use the 1200 x 630 research graphic in
[assets/social-preview.png](./assets/social-preview.png), not a portrait.
Keep its title, author names and publication status aligned with the visible page.
When CSS or JavaScript changes, update its `?v=` value in `index.html` to the
first seven characters of the file's SHA-256 checksum.

## Files and checks

- [index.html](./index.html): title, authors, abstract, results and resource links.
- [styles.css](./styles.css): desktop, mobile and print layout.
- [site.js](./site.js): market challenge, panel selection and BibTeX copying. No remote scripts.
- [assets/instrument.svg](./assets/instrument.svg): the authors' Figure 1,
  exported from the original vector PDF with text converted to paths.
- [citation.bib](./citation.bib): the associated article citation.
- [supplement.pdf](./supplement.pdf): the original four-page PDF from the
  [IEEE Access article](https://doi.org/10.1109/ACCESS.2026.3746471) media
  archive. The PDF header still has placeholders for the date and DOI.
  Use the article record for those details.

The [Crossref record](https://api.crossref.org/works/10.1109/ACCESS.2026.3746471)
lists *IEEE Access* 14 (2026), pp. 164407–164423. Keep the page metadata,
displayed and downloadable BibTeX, and [CITATION.cff](../CITATION.cff) in sync.
Figure 1(c) supplies the three bids in the worked example. The pre/post shares
use the original 0.25-cent test; the expandable note explains the separate
corrected estimate. The [claim map](../CLAIM_MAP.json) links checks to inputs.

Run the site checks from the repository root:

```powershell
python code\test_site.py
```

The tests compare the page with the supplied results and citation files,
then check the links. To include the interaction test, use Python with
Playwright and set `$env:SITE_BROWSER = "msedge"` before running the command
on a machine with Edge. It checks linked prices, extreme values, overlapping
contracts and market switches. Update the affected entries in
[SOURCE_FILES.sha256](../SOURCE_FILES.sha256) after edits.

## GitHub Pages

The publishing source is **Deploy from a branch**, branch **main**,
folder **/docs**. Approved changes go live after they are committed, pushed
and deployed by GitHub Pages.
The [GitHub instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
describe that process.

Relative asset links work at this project address and in the local preview.
The `.nojekyll` file keeps the files as a plain static site.
