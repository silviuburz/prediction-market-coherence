"""Check the paper site's links, citation, vector figure and numerical claims."""
import hashlib
import json
import os
import re
import struct
import unittest
import xml.etree.ElementTree as ET
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]
SITE = ROOT / "docs"
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input",
        "link", "meta", "param", "source", "track", "wbr"}


class PaperPage(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.ids = set()
        self.links = []
        self.stack = []
        self.values = {}
        self.meta = {}
        self.images = []
        self.scripts = []
        self.figure_scrollers = []
        self.visible = []

    def handle_starttag(self, tag, attributes):
        attributes = dict(attributes)
        identifier = attributes.get("id")
        if identifier:
            if identifier in self.ids:
                raise ValueError(f"Duplicate page ID: {identifier}")
            self.ids.add(identifier)
        for key in ("href", "src"):
            if key in attributes:
                self.links.append(attributes[key])
        if tag == "meta":
            key = attributes.get("name") or attributes.get("property")
            if key:
                self.meta.setdefault(key, []).append(attributes["content"])
        if tag == "div" and attributes.get("class") == "figure-scroll":
            self.figure_scrollers.append(attributes)
        if tag == "img":
            self.images.append(attributes)
        if tag == "script":
            self.scripts.append(attributes)
        if tag not in VOID:
            field = attributes.get("data-claim") or identifier
            self.stack.append((tag, field))
            if field:
                self.values[field] = ""

    def handle_endtag(self, tag):
        if tag in VOID:
            return
        if not self.stack or self.stack[-1][0] != tag:
            raise ValueError(f"Unexpected closing tag: {tag}")
        self.stack.pop()

    def handle_data(self, data):
        for _tag, field in self.stack:
            if field:
                self.values[field] += data
        if not any(tag in ("script", "style", "head") for tag, _field in self.stack):
            self.visible.append(data)


def read_page():
    page = PaperPage()
    page.feed((SITE / "index.html").read_text(encoding="utf-8"))
    page.close()
    if page.stack:
        raise ValueError("Unclosed HTML elements")
    return page


class PaperSiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.page = read_page()

    def test_title_authors_and_doi_match_citation_metadata(self):
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        preferred = cff.split("preferred-citation:", 1)[1]
        title = re.search(r'(?m)^  title: "([^"]+)"$', preferred)[1]
        doi = re.search(r'(?m)^  doi: "([^"]+)"$', preferred)[1]
        self.assertEqual(self.page.values["paper-title"], title)
        self.assertEqual(self.page.meta["citation_title"], [title])
        self.assertEqual(self.page.meta["citation_doi"], [doi])
        volume = re.search(r'(?m)^  volume: (\d+)$', preferred)[1]
        start = re.search(r'(?m)^  start: "(\d+)"$', preferred)[1]
        end = re.search(r'(?m)^  end: "(\d+)"$', preferred)[1]
        self.assertEqual(self.page.meta["citation_volume"], [volume])
        self.assertEqual(self.page.meta["citation_firstpage"], [start])
        self.assertEqual(self.page.meta["citation_lastpage"], [end])
        self.assertRegex(self.page.values["bibtex"], rf"volume\s*=\s*\{{{volume}\}}")
        self.assertRegex(self.page.values["bibtex"], rf"pages\s*=\s*\{{{start}--{end}\}}")
        self.assertEqual(self.page.meta["citation_author"],
                         ["Burz, Silviu", "Chiru, Costin-Gabriel"])
        self.assertIn("https://doi.org/" + doi, self.page.links)

    def test_raw_capture_doi_matches_citation_file(self):
        cff = (ROOT / "CITATION.cff").read_text(encoding="utf-8")
        doi = re.search(r'(?m)^  - type: doi\n    value: "([^"]+)"$', cff)[1]
        self.assertIn("https://doi.org/" + doi, self.page.links)
        self.assertIn("https://doi.org/" + doi, (ROOT / "README.md").read_text(encoding="utf-8"))

    def test_visible_results_match_the_supplied_artifacts(self):
        data = ROOT / "figures" / "data"
        corrected = json.loads((data / "corrected_specification.json").read_text())
        corrected = next(row for row in corrected["runs"] if row["cohort"] == "holdout")
        original = json.loads((data / "event_study_holdout.json").read_text())
        threshold = next(row for row in original["thresholds"] if row["threshold"] == "0.25c")
        subsystems = json.loads((data / "subsystem_availability_holdout.json").read_text())
        without_exact = subsystems["subsystems"]["no-exact-score"]
        provenance = json.loads((ROOT / "PROVENANCE.json").read_text())
        expected = {
            "corrected-effect": f"{corrected['D_cents']:+.3f}",
            "corrected-low": f"{corrected['ci_cents'][0]:.3f}",
            "corrected-high": f"{corrected['ci_cents'][1]:.3f}",
            "evaluation-goals": str(corrected["n_events"]),
            "evaluation-matches": str(corrected["n_matches"]),
            "positive-matches": str(corrected["n_pos"]),
            "original-effect": f"{100 * original['isolated']['D']:+.3f}",
            "threshold-pre": f"{threshold['pre']:.1f}%",
            "threshold-post": f"{threshold['post']:.1f}%",
            "without-exact": f"{100 * without_exact['D']:+.3f}",
            "without-exact-low": f"{100 * without_exact['ci'][0]:.3f}",
            "without-exact-high": f"{100 * without_exact['ci'][1]:.3f}",
            "without-exact-positive": str(without_exact["n_pos"]),
            "corpus-files": f"{provenance['raw_corpus']['n_files']:,}",
            "corpus-matches": str(provenance["split"]["n_dev"]
                                  + provenance["split"]["n_holdout"]),
        }
        for field, value in expected.items():
            with self.subTest(field=field):
                self.assertEqual(self.page.values[field].strip(), value)
        visible = " ".join(" ".join(self.page.visible).split())
        self.assertIn("not a second confirmation", visible)
        self.assertIn("23.70 GB raw corpus is not included", visible)
        self.assertIn("not executable profit", visible)

    def test_starting_quotes_match_both_worked_examples(self):
        figure = (ROOT / "figures" / "fig1_instrument.py").read_text(encoding="utf-8")
        examples = json.loads(self.page.values["market-data"])["examples"]
        for name, key in (("match", "ml"), ("overlap", "geo")):
            with self.subTest(example=name):
                bounds = re.search(
                    rf"LO_{key}, HI_{key} = np\.array\((\[.*?\])\), np\.array\((\[.*?\])\)", figure)
                self.assertIsNotNone(bounds)
                bids, asks = map(json.loads, bounds.groups())
                self.assertEqual([row[1:] for row in examples[name]],
                                 [[round(100 * bid), round(100 * ask)] for bid, ask in zip(bids, asks)])

    def test_contract_comparison_uses_original_same_sample_estimates(self):
        source = ROOT / "figures" / "data" / "subsystem_availability_holdout.json"
        results = json.loads(source.read_text(encoding="utf-8"))["subsystems"]
        groups = json.loads(self.page.values["market-data"])["groups"]
        for key in ("full", "no-exact-score", "exact-score"):
            with self.subTest(group=key):
                result = results[key]
                self.assertEqual(result["n_events"], int(self.page.values["evaluation-goals"]))
                self.assertEqual(result["n_matches"], int(self.page.values["evaluation-matches"]))
                self.assertEqual(groups[key], [round(100 * x, 6) for x in (result["D"], *result["ci"])])

    @unittest.skipUnless(os.environ.get("SITE_BROWSER"), "Set SITE_BROWSER for the Playwright checks")
    def test_quote_controls_and_payoff_boundaries(self):
        from playwright.sync_api import sync_playwright

        with sync_playwright() as pw:
            browser = pw.chromium.launch(channel=os.environ["SITE_BROWSER"])
            page = browser.new_page(reduced_motion="reduce")
            page.set_default_timeout(4000)
            page.goto((SITE / "index.html").as_uri() + "#demo")
            demo = page.locator("#demo")
            sliders = demo.get_by_role("slider")
            adjust = demo.locator("#adjust")
            split = demo.locator("#split strong")

            for checkbox in demo.get_by_role("checkbox").all():
                checkbox.uncheck()
                self.assertTrue(adjust.is_disabled())
                checkbox.check()
                self.assertTrue(adjust.is_enabled())
            original = [slider.input_value() for slider in sliders.all()]
            adjust.click()
            self.assertEqual(split.all_inner_texts(), ["53\u2154%", "24\u2154%", "21\u2154%"])
            for i, slider in enumerate(sliders.all()):
                expected = float(original[i]) + (4 / 3 if i % 2 else -4 / 3)
                self.assertAlmostEqual(float(slider.input_value()), expected, places=5)
                self.assertEqual(slider.get_attribute("aria-valuetext"), f"{expected:.2f} cents")
            adjust.click()
            self.assertEqual([slider.input_value() for slider in sliders.all()], original)

            for _ in range(4):
                sliders.nth(4).press("ArrowLeft")
            self.assertTrue(adjust.is_disabled())
            self.assertEqual(split.all_inner_texts(), ["55%", "26%", "19%"])
            sliders.nth(4).press("ArrowRight")
            self.assertTrue(demo.locator("#split").is_hidden())
            adjust.click()
            self.assertAlmostEqual(float(sliders.nth(4).input_value()), 20 - 1 / 3, places=5)
            adjust.click()
            self.assertEqual(sliders.nth(4).input_value(), "20")

            for i in (0, 2, 4):
                sliders.nth(i).press("End")
                self.assertEqual(sliders.nth(i + 1).input_value(), "100")
            self.assertTrue(demo.locator("#split").is_hidden())
            adjust.click()
            self.assertIn("66.67", demo.locator("#fit").inner_text())
            self.assertEqual(split.all_inner_texts(), ["33\u2153%"] * 3)

            sliders.nth(5).press("Home")
            self.assertEqual(sliders.nth(4).input_value(), "0")
            adjust.click()
            self.assertEqual(split.all_inner_texts(), ["50%", "50%", "0%"])
            for i in (1, 3):
                sliders.nth(i).press("Home")
            adjust.click()
            self.assertIn("33.33", demo.locator("#fit").inner_text())

            demo.locator("#example").select_option("overlap")
            adjust.click()
            self.assertEqual(split.all_inner_texts(), ["47\u00bd%", "0%", "52\u00bd%"])
            self.assertEqual([float(s.input_value()) for s in sliders.all()], [22.5, 47.5, 27.5, 52.5])
            adjust.click()
            self.assertEqual([s.input_value() for s in sliders.all()], ["30", "40", "35", "45"])
            for i in (0, 2):
                sliders.nth(i).press("End")
            self.assertTrue(adjust.is_disabled())
            self.assertEqual(split.all_inner_texts(), ["0%", "100%", "0%"])
            for checkbox in demo.get_by_role("checkbox").all():
                checkbox.uncheck()
            self.assertTrue(demo.locator("#ranges").is_hidden())
            self.assertTrue(demo.locator("#split").is_hidden())
            browser.close()

    def test_local_links_and_page_anchors_resolve(self):
        for link in self.page.links:
            parsed = urlsplit(link)
            if parsed.scheme:
                self.assertEqual(parsed.scheme, "https", link)
                continue
            self.assertFalse(parsed.netloc, link)
            self.assertFalse(parsed.path.startswith("/"), link)
            if parsed.path:
                path = (SITE / unquote(parsed.path)).resolve()
                self.assertTrue(path.is_relative_to(SITE), link)
                self.assertTrue(path.is_file(), link)
            else:
                self.assertIn(parsed.fragment, self.page.ids, link)

    def test_supplement_links_directly_to_a_local_pdf(self):
        self.assertIn("supplement.pdf", self.page.links)
        pdf = (SITE / "supplement.pdf").read_bytes()
        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertTrue(pdf.rstrip().endswith(b"%%EOF"))

    def test_bibtex_download_and_display_are_identical(self):
        citation = (SITE / "citation.bib").read_text(encoding="utf-8").strip()
        self.assertEqual(self.page.values["bibtex"].strip(), citation)
        self.assertIn("{Burz, Silviu and Chiru, Costin-Gabriel}", citation)
        self.assertIn("{10.1109/ACCESS.2026.3746471}", citation)

    def test_figure_is_accessible_vector_artwork(self):
        self.assertEqual(len(self.page.images), 1)
        image = self.page.images[0]
        self.assertGreater(len(image["alt"]), 80)
        svg = ET.parse(SITE / image["src"]).getroot()
        namespace = "{http://www.w3.org/2000/svg}"
        self.assertFalse(svg.findall(".//" + namespace + "image"))
        self.assertFalse(svg.findall(".//" + namespace + "script"))
        self.assertGreater(len(svg.findall(".//" + namespace + "path")), 100)
        for element in svg.iter():
            for key, value in element.attrib.items():
                if key.rsplit("}", 1)[-1] == "href":
                    self.assertTrue(value.startswith("#"), value)

    def test_site_has_no_external_runtime_dependencies(self):
        version = hashlib.sha256((SITE / "site.js").read_bytes()).hexdigest()[:7]
        self.assertEqual(self.page.scripts, [
            {"src": f"site.js?v={version}", "defer": None},
            {"type": "application/json", "id": "market-data"},
        ])
        css = (SITE / "styles.css").read_text(encoding="utf-8")
        self.assertNotIn("@import", css)
        self.assertNotIn("url(", css)
        self.assertIn("prefers-reduced-motion", css)
        self.assertTrue((SITE / ".nojekyll").is_file())
        self.assertIn('href="#main"', (SITE / "index.html").read_text())

    def test_figure_scroller_has_keyboard_access_and_instructions(self):
        self.assertEqual(len(self.page.figure_scrollers), len(self.page.images))
        for scroller in self.page.figure_scrollers:
            self.assertEqual(scroller["tabindex"], "0")
            self.assertEqual(scroller["role"], "region")
            self.assertIn("Figure", scroller["aria-label"])
            instructions = self.page.values[scroller["aria-describedby"]]
            self.assertIn("scroll horizontally", instructions)

    def test_social_preview_is_local_and_matches_the_research_page(self):
        base = "https://silviuburz.github.io/prediction-market-coherence/"
        self.assertEqual(self.page.meta["og:url"], [base])
        self.assertEqual(self.page.meta["og:type"], ["article"])
        self.assertEqual(self.page.meta["twitter:card"], ["summary_large_image"])
        self.assertEqual(self.page.meta["og:description"], self.page.meta["description"])
        preview_url = self.page.meta["og:image"][0]
        self.assertTrue(preview_url.startswith(base))
        preview = SITE / preview_url.removeprefix(base)
        image = preview.read_bytes()
        self.assertEqual(image[:8], b"\x89PNG\r\n\x1a\n")
        size = struct.unpack(">II", image[16:24])
        self.assertEqual(size, (int(self.page.meta["og:image:width"][0]),
                                int(self.page.meta["og:image:height"][0])))
        self.assertIn("https://silviuburz.com/", self.page.links)
        self.assertIn("https://silviuburz.com/research/", self.page.links)


if __name__ == "__main__":
    unittest.main()
