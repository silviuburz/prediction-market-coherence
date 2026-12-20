# Paper landing page

The [project page](https://silviuburz.github.io/prediction-market-coherence/)
explains how the study tested prices across linked Polymarket contracts.
IEEE hosts the article. Zenodo holds the raw capture, available on request.
The repository supplies the results needed to check the numbers.

## Page conventions

Keep the publication details, ORCID links and affiliation above the opening
question. Use **Read the paper**, **Code & replication** and **Cite this work**
once each. Link Silviu's website beside his name and the research overview
in the footer. Keep this page's own canonical URL.

Lead with the worked example. Keep the finding links `#coherence-radius`
and `#post-goal-effect` stable. Put method questions after the findings and
before the verbatim abstract. Follow it with materials, citation and licenses.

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
- [site.js](./site.js): panel selection and BibTeX copying. No remote scripts.
- [assets/instrument.svg](./assets/instrument.svg): the authors' Figure 1,
  exported from the original vector PDF with text converted to paths.
- [citation.bib](./citation.bib): the associated article citation.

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
then check the links. Update the affected entries in
[SOURCE_FILES.sha256](../SOURCE_FILES.sha256) after edits.

## GitHub Pages

The publishing source is **Deploy from a branch**, branch **main**,
folder **/docs**. Approved changes go live after they are committed, pushed
and deployed by GitHub Pages.
The [GitHub instructions](https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site)
describe that process.

Relative asset links work at this project address and in the local preview.
The `.nojekyll` file keeps the files as a plain static site.
