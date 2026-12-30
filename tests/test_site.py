"""Checks for the static site: facts, links and local assets."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
PAGES = ["index.html", "cv.html", "theses.html"]
CSS = "index_files/style.css"
CVES = {"CVE-2026-55458", "CVE-2026-16743", "CVE-2026-94435"}
STUDENTS = ["Islamovic", "Pavlovic", "Josipovic", "Erdinc", "Latinovic", "Müllner",
            "Nikolic", "Rahman", "Sacher", "Zessner-Spitzenberg"]


class Page(HTMLParser):
    def __init__(self, name):
        super().__init__()
        self.tags, self.chunks, self.links = [], [], []
        self.raw = (ROOT / name).read_text(encoding="utf-8")
        self.feed(self.raw)
        self.text = " ".join(" ".join(self.chunks).split())
        self.ids = [a["id"] for _, a in self.tags if "id" in a]

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))
        if tag == "a":
            self.links.append([dict(attrs).get("href", ""), ""])

    def handle_data(self, data):
        self.chunks.append(data)
        if self.links and self.get_starttag_text().startswith("<a"):
            self.links[-1][1] += data


def luminance(colour):
    channels = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    r, g, b = [c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels]
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    hi, lo = sorted((luminance(a), luminance(b)), reverse=True)
    return (hi + 0.05) / (lo + 0.05)


class SiteTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages = {n: Page(n) for n in PAGES}
        cls.css = (ROOT / CSS).read_text(encoding="utf-8")

    def assert_has(self, name, *needles):
        for needle in needles:
            with self.subTest(page=name, needle=needle):
                self.assertIn(needle, self.pages[name].text)

    def test_the_site_is_english_only(self):
        self.assertFalse((ROOT / "de").exists())
        for name, page in self.pages.items():
            self.assertIn('<html lang="en">', page.raw, name)
            for _, attrs in page.tags:
                self.assertNotIn("hreflang", attrs, name)
                self.assertFalse((attrs.get("href") or "").startswith("de/"), name)

    def test_local_references_and_fragments_resolve(self):
        for name, page in self.pages.items():
            for _, attrs in page.tags:
                ref = attrs.get("href") or attrs.get("src") or ""
                parts = urlsplit(ref)
                if not ref or parts.scheme:
                    continue
                with self.subTest(page=name, ref=ref):
                    if parts.path:
                        target = (ROOT / name).parent / parts.path
                        target = target / "index.html" if target.is_dir() else target
                        self.assertTrue(target.is_file())
                    else:
                        self.assertIn(parts.fragment, page.ids)

    def test_nothing_loads_from_other_hosts(self):
        for name, page in self.pages.items():
            for tag, attrs in page.tags:
                ref = attrs.get("src") or attrs.get("href")
                if ref and (tag in {"img", "script"} or attrs.get("rel") in {"stylesheet", "icon"}):
                    self.assertFalse(urlsplit(ref).netloc, name)
            for ref in re.findall(r"document\.write\('<link[^>]*href=\"([^\"]+)\"", page.raw):
                self.assertTrue(((ROOT / name).parent / ref).is_file(), name)
        for url in re.findall(r"url\('([^']+)'\)", self.css + (ROOT / "index_files/eva.css").read_text(encoding="utf-8")):
            self.assertTrue((ROOT / "index_files" / url).is_file(), url)

    def test_external_links_and_images(self):
        for name, page in self.pages.items():
            for tag, attrs in page.tags:
                if attrs.get("target") == "_blank":
                    self.assertIn("noopener", attrs.get("rel", ""), name)
                if tag == "img":
                    self.assertTrue(attrs.get("alt"), name)

    def test_experience_comes_first(self):
        order = [a["id"] for t, a in self.pages["index.html"].tags if t == "section" and "id" in a]
        self.assertEqual(order, ["work", "teaching", "research", "security", "personal", "music"])
        order = [a["id"] for t, a in self.pages["cv.html"].tags if t == "section"]
        self.assertEqual(order[0], "experience")

    def test_only_known_cves_and_the_pending_one_is_unlinked(self):
        for name, page in self.pages.items():
            found = set(re.findall(r"CVE-\d{4}-\d{4,}", page.raw, re.I))
            self.assertEqual({c.upper() for c in found}, set() if "theses" in name else CVES, name)
            for href, text in page.links:
                self.assertNotIn("94435", href + text, name)
        for name in ("index.html", "cv.html"):
            self.assertRegex(self.pages[name].text, r"(?i)CVE-2026-94435 ?to be published")

    def test_facts(self):
        for name in ("index.html", "cv.html"):
            self.assert_has(name, "EUASTRA GmbH", "Prof. Dr. Tilmann Altwicker",
                            "ao. Univ.-Prof. i.R. Mag. Dr. Dr. Erich Schweighofer",
                            "Caddy, CVSS 3.7", "accountsservice, CVSS 5.5")
            self.assertNotIn("Thurein", self.pages[name].text)
        self.assert_has("cv.html", "Eviden", "TGM", "MA 5", "IBM", "Raiffeisen Bank International",
                        "Guglielmo Marconi", "Iowa State University", "HTL Donaustadt",
                        "ISBN 978-3-99072-013-4", "IngG 2017", "WZRI")

    def test_each_score_links_to_the_page_that_states_it(self):
        for name in ("index.html", "cv.html"):
            scores = {text.strip(): href for href, text in self.pages[name].links if text.startswith("CVSS")}
            self.assertEqual(scores, {"CVSS 3.7": "https://access.redhat.com/security/cve/cve-2026-55458",
                                      "CVSS 5.5": "https://access.redhat.com/security/cve/cve-2026-16743"}, name)

    def test_timeline_matches_the_listed_years(self):
        raw = self.pages["cv.html"].raw
        branches = re.findall(r'href="#((?:experience|education)-\d+)" class="branch[^>]*data-years="([^"]+)"', raw)
        self.assertEqual(len(set(branches)), 15)
        for uid, years in branches:
            with self.subTest(row=uid):
                listed = re.search(rf'id="{uid}">(?:<div class="meta">)?<p class="when">([^<]+)<', raw).group(1)
                self.assertEqual(listed.replace("&ndash;", "–"), years)

    def test_institutions_carry_their_english_names(self):
        for name in PAGES:
            self.assertNotRegex(self.pages[name].text, r"FH Technikum|PH Wien|Hochschule|Universität", name)
        self.assert_has("cv.html", "University of Applied Sciences Technikum Vienna", "Università degli Studi Guglielmo Marconi")
        self.assertNotIn("Guglielmo Marconi University", self.pages["cv.html"].text)

    def test_notes_have_no_final_period(self):
        for name, page in self.pages.items():
            for note in re.findall(r'<p class="note">(.*?)</p>', page.raw):
                self.assertFalse(note.endswith("."), (name, note))

    def test_every_job_and_programme_says_where_it_is(self):
        raw = self.pages["cv.html"].raw
        places = re.findall(r'id="(?:experience|education)-\d+"><div class="meta"><p class="when">[^<]+</p><p class="where">([^<]+)</p>', raw)
        self.assertEqual(len(places), 15)
        self.assertEqual(set(places), {"Vienna", "Zurich", "Rome", "Ames, IA, USA"})

    def test_wording_the_owner_ruled_out(self):
        for name, page in self.pages.items():
            self.assertNotIn("forthcoming", page.raw.lower(), name)
            self.assertNotRegex(page.raw.lower(), r"on the side|nebenbei|off duty|episode|[.>] ?(accepted|presented|in production)\.", name)
            self.assertNotIn("git-for-law.org", page.raw, name)
            self.assertNotRegex(page.text, r"(October|Oktober) 2026", name)
            self.assertNotRegex(page.text, r"(?i)summer term|Software Engineering and Architecture|key strategic projects|tools for structuring", name)

    def test_contact_details_are_limited_to_the_public_address(self):
        for name, page in self.pages.items():
            self.assertLessEqual(set(re.findall(r"[\w.]+@[\w.]+\w", page.raw)), {"d.ramadani@ieee.org"}, name)
            self.assertNotIn("+43", page.raw, name)

    def test_theses(self):
        self.assert_has("theses.html", *STUDENTS)
        self.assertIn('content="noindex"', self.pages["theses.html"].raw)
        self.assertNotIn("theses", (ROOT / "robots.txt").read_text())

    def test_git_for_law_link_is_present(self):
        links = [(href, " ".join(text.split()).rstrip(".")) for href, text in self.pages["index.html"].links]
        self.assertIn(("https://git-for-law.at", "git-for-law.at"), links)

    def test_text_colours_meet_aa(self):
        root = dict(re.findall(r"--([\w-]+): (#[0-9a-f]{6});", self.css.split("@media")[0]))
        for text in ("text", "muted", "accent"):
            with self.subTest(text=text):
                self.assertGreaterEqual(contrast(root[text], root["page"]), 4.5)
        self.assertGreater(luminance(root["page"]), 0.8)


if __name__ == "__main__":
    unittest.main()
