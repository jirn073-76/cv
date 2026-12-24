"""Static content and structure tests for the CV redesign.

Uses only the Python standard library. Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

BOOK_TITLE = (
    "Public Money, Public Blockchain: Open Government Data und die "
    "Austrian Public Service Blockchain"
)
IRIS_TITLE = (
    "Temporal Validity as a Guardrail for Legal AI Agents: A Date-Indexed "
    "Retrieval Interface for Austrian and Swiss Federal Law"
)
TELFOR_TITLE = "Federated Telecom LLM Fine-Tuning under GDPR"
AI_COURSE_TITLE = "Artificial Intelligence: Theoretische Grundlagen moderner KI-Systeme"

STUDENT_NAMES = [
    "Armin Islamovic",
    "Marko Pavlovic",
    "Filip Josipovic",
    "Salih Erdinc",
    "Aleksandar Latinovic",
    "Nick Müllner",
    "David Nikolic",
    "Ridoy Rahman",
    "Sebastian Sacher",
    "Elias Zessner-Spitzenberg",
]

GERMAN_THESIS_TITLES = [
    "Vergleich einer Cloud-basierten und einer lokalen Architektur für ein automatisiertes Rechnungssystem",
    "Analyse von Windows-Artefakten zur Rekonstruktion von Benutzeraktivitäten und den Auswirkungen anti-forensischer Techniken",
    "Migration von einer virtuellen Umgebung zu einer Container Umgebung: Implementierung einer CI/CD-Pipeline, welche Container Images auf bestimmte Kriterien untersucht, um Best-Practices sicherzustellen",
    "Einsatz von Vektordatenbanken zur KI-basierten Marktregime-Erkennung",
    "Analyse von Datenschutz- und Sicherheitsrisiken durch systemnahe Monitoring-Mechanismen in modernen Betriebssystemen",
]

APSB_THESIS_TITLE = "The Austrian Public Service Blockchain in Connection with Open Government Data"
TRADING_THESIS_TITLE = (
    "Developing a Liquidity-based Trading Algorithm for Cryptocurrency Future Contracts"
)

ALLOWED_CVES = {"CVE-2026-55458", "CVE-2026-16743"}
ALLOWED_GHSAS = {"GHSA-8QX7-J2V2-X6Q5"}

FONT_FILES = [
    "IBMPlexSans-Regular.woff2",
    "IBMPlexSans-SemiBold.woff2",
    "IBMPlexSansCondensed-SemiBold.woff2",
    "IBMPlexMono-Regular.woff2",
    "IBMPlexMono-Medium.woff2",
]

# WCAG 2.x AA for normal-size text; the accent is used on small labels too.
AA_NORMAL_TEXT = 4.5

VOID_TAGS = {
    "area", "base", "br", "col", "embed", "hr", "img", "input", "link",
    "meta", "param", "source", "track", "wbr",
}


def norm(text):
    return " ".join(
        text.replace("\xad", "").replace("’", "'").replace("‘", "'").split()
    )


class Node:
    def __init__(self, tag, attrs=None, parent=None):
        self.tag = tag
        self.attrs = dict(attrs or [])
        self.parent = parent
        self.children = []

    def text(self):
        parts = []
        for child in self.children:
            parts.append(child if isinstance(child, str) else child.text())
        return " ".join(parts)

    def norm_text(self):
        return norm(self.text())

    def has_class(self, name):
        return name in self.attrs.get("class", "").split()


class TreeBuilder(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.root = Node("#document")
        self.stack = [self.root]

    def handle_starttag(self, tag, attrs):
        if tag in ("li", "tr"):
            scope_tags = ("ul", "ol") if tag == "li" else ("table", "tbody", "thead", "tfoot")
            for i in range(len(self.stack) - 1, 0, -1):
                open_tag = self.stack[i].tag
                if open_tag == tag:
                    del self.stack[i:]
                    break
                if open_tag in scope_tags:
                    break
        node = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)
        if tag not in VOID_TAGS:
            self.stack.append(node)

    def handle_startendtag(self, tag, attrs):
        node = Node(tag, attrs, self.stack[-1])
        self.stack[-1].children.append(node)

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, 0, -1):
            if self.stack[i].tag == tag:
                del self.stack[i:]
                return

    def handle_data(self, data):
        self.stack[-1].children.append(data)


def parse_html(text):
    parser = TreeBuilder()
    parser.feed(text)
    parser.close()
    return parser.root


def walk(node):
    yield node
    for child in node.children:
        if isinstance(child, Node):
            yield from walk(child)


def entry_blocks(root):
    return [
        node for node in walk(root)
        if node.tag in ("li", "article", "tr") or node.has_class("entry")
    ]


def matching_blocks(root, *needles):
    """Innermost entry blocks containing needles[0] and every remaining needle in that one block."""
    if not needles:
        raise ValueError("matching_blocks requires at least one anchor needle")
    anchor = norm(needles[0]).lower()
    rest = [norm(n).lower() for n in needles[1:]]
    candidates = [
        node for node in entry_blocks(root)
        if anchor in node.norm_text().lower()
    ]
    innermost = []
    for node in candidates:
        descendant_blocks = [desc for desc in entry_blocks(node) if desc is not node]
        if not any(anchor in desc.norm_text().lower() for desc in descendant_blocks):
            innermost.append(node)
    return [
        node for node in innermost
        if all(n in node.norm_text().lower() for n in rest)
    ]


def by_id(root, element_id):
    for node in walk(root):
        if node.attrs.get("id") == element_id:
            return node
    return None


def meta_content(root, name):
    for node in walk(root):
        if node.tag == "meta" and node.attrs.get("name", "").lower() == name.lower():
            return node.attrs.get("content", "")
    return None


def css_at_rules(css_text):
    """Return (prelude, body) pairs for CSS at-rules, matching braces."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    rules = []
    for match in re.finditer(r"@[a-zA-Z-]+[^{;]*\{", clean):
        prelude = match.group(0)[:-1].strip()
        start = match.end()
        depth = 1
        pos = start
        while pos < len(clean) and depth:
            if clean[pos] == "{":
                depth += 1
            elif clean[pos] == "}":
                depth -= 1
            pos += 1
        body = clean[start:pos - 1] if depth == 0 else clean[start:]
        rules.append((prelude, body))
    return rules


def css_urls(text):
    return [
        u.strip() for u in re.findall(r"url\(\s*['\"]?([^'\")]+)['\"]?\s*\)", text)
    ]


def is_local_ref(url):
    lowered = url.lower()
    return not (
        lowered.startswith(("http://", "https://", "//", "mailto:", "tel:", "data:"))
    )


def css_declarations(css_text, selector):
    """Merged declarations of every innermost rule whose selector list contains selector."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    declarations = {}
    for prelude, body in re.findall(r"([^{};]+)\{([^{}]*)\}", clean):
        if selector not in [" ".join(part.split()) for part in prelude.split(",")]:
            continue
        for item in body.split(";"):
            if ":" in item:
                name, value = item.split(":", 1)
                declarations[name.strip().lower()] = value.strip().lower()
    return declarations


def media_bodies(css_text, pattern):
    return [
        body for prelude, body in css_at_rules(css_text)
        if prelude.lower().startswith("@media") and re.search(pattern, prelude.lower())
    ]


def repository_matches(pattern):
    """Uppercased matches of pattern in every UTF-8 text file below ROOT, .git excluded."""
    root = ROOT.resolve()
    found = set()
    for path in ROOT.rglob("*"):
        if ".git" in path.relative_to(ROOT).parts or path.is_symlink() or not path.is_file():
            continue
        if not path.resolve().is_relative_to(root):
            continue
        data = path.read_bytes()
        if b"\x00" in data:
            continue
        try:
            text = data.decode("utf-8")
        except UnicodeDecodeError:
            continue
        found.update(m.upper() for m in re.findall(pattern, text, re.I))
    return found


def is_light_color(value):
    value = value.split("!")[0].strip().lower()
    if value == "white":
        return True
    if re.fullmatch(r"#[0-9a-f]{3}", value):
        return all(int(c * 2, 16) >= 235 for c in value[1:])
    if re.fullmatch(r"#[0-9a-f]{6}", value):
        return all(int(value[i:i + 2], 16) >= 235 for i in (1, 3, 5))
    return False


def css_root_variables(css_text):
    """Custom properties declared in :root blocks that sit outside every at-rule."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    for _, body in css_at_rules(clean):
        clean = clean.replace("{" + body + "}", "{}", 1)
    return root_block_variables(clean)


def root_block_variables(css_text):
    variables = {}
    for block in re.findall(r":root\s*\{([^}]*)\}", css_text):
        for name, value in re.findall(r"--([\w-]+)\s*:\s*([^;}]+)", block):
            variables[name] = value.strip()
    return variables


def relative_luminance(hex_color):
    match = re.fullmatch(r"#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})", hex_color)
    if not match:
        raise ValueError(f"Not an opaque hex colour: {hex_color!r}")
    digits = match.group(1)
    if len(digits) == 3:
        digits = "".join(c * 2 for c in digits)
    channels = []
    for i in (0, 2, 4):
        c = int(digits[i:i + 2], 16) / 255
        channels.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return 0.2126 * channels[0] + 0.7152 * channels[1] + 0.0722 * channels[2]


def contrast_ratio(first, second):
    lighter, darker = sorted((relative_luminance(first), relative_luminance(second)), reverse=True)
    return (lighter + 0.05) / (darker + 0.05)


def webp_size(data):
    """Pixel dimensions from a WebP header (lossy, lossless or extended)."""
    if data[:4] != b"RIFF" or data[8:12] != b"WEBP":
        raise ValueError("Not a WebP file")
    chunk = data[12:16]
    if chunk == b"VP8 ":
        return (
            int.from_bytes(data[26:28], "little") & 0x3FFF,
            int.from_bytes(data[28:30], "little") & 0x3FFF,
        )
    if chunk == b"VP8L":
        bits = int.from_bytes(data[21:25], "little")
        return (bits & 0x3FFF) + 1, ((bits >> 14) & 0x3FFF) + 1
    if chunk == b"VP8X":
        return (
            int.from_bytes(data[24:27], "little") + 1,
            int.from_bytes(data[27:30], "little") + 1,
        )
    raise ValueError(f"Unknown WebP chunk {chunk!r}")


def disallowed_for_all(robots_text, path):
    groups = []
    agents, disallows = [], []
    seen_rule = False
    for raw in robots_text.splitlines():
        line = raw.split("#", 1)[0].strip()
        if not line or ":" not in line:
            continue
        key, value = line.split(":", 1)
        key, value = key.strip().lower(), value.strip()
        if key == "user-agent":
            if seen_rule or not agents:
                if agents:
                    groups.append((agents, disallows))
                agents, disallows = [], []
            agents.append(value.lower())
            seen_rule = False
        else:
            seen_rule = True
            if key == "disallow":
                disallows.append(value)
    if agents:
        groups.append((agents, disallows))

    blocked_by = []
    for group_agents, rules in groups:
        if "*" not in group_agents:
            continue
        for rule in rules:
            prefix = rule.rstrip("*")
            if prefix and path.startswith(prefix):
                blocked_by.append(rule)
    return blocked_by


def lang_de_containers(root):
    matches = []

    def visit(node, current_lang):
        if "lang" in node.attrs:
            current_lang = node.attrs["lang"].lower().split("-")[0]
        if current_lang == "de" and node.tag != "html":
            matches.append(node)
        for child in node.children:
            if isinstance(child, Node):
                visit(child, current_lang)

    visit(root, "")
    return matches


class SiteTests(unittest.TestCase):
    maxDiff = None

    def setUp(self):
        self.index_path = ROOT / "index.html"
        self.theses_path = ROOT / "theses.html"
        self.css_path = ROOT / "index_files" / "style.css"
        self.robots_path = ROOT / "robots.txt"
        self.index_html = self.index_path.read_text(encoding="utf-8")
        self.theses_html = self.theses_path.read_text(encoding="utf-8")
        self.css_text = self.css_path.read_text(encoding="utf-8")
        self.robots_text = self.robots_path.read_text(encoding="utf-8")
        self.index = parse_html(self.index_html)
        self.theses = parse_html(self.theses_html)

    def test_home_document_metadata(self):
        html_nodes = [n for n in walk(self.index) if n.tag == "html"]
        self.assertTrue(html_nodes, "Missing <html> element")
        self.assertEqual(html_nodes[0].attrs.get("lang"), "en")

        titles = [n.norm_text() for n in walk(self.index) if n.tag == "title"]
        self.assertEqual(len(titles), 1, f"Expected one <title>, got {titles}")
        title = titles[0]
        self.assertNotEqual(title, "Homepage / Dionis Ramadani", "Generic placeholder title still in use")
        self.assertIn("Dionis Ramadani", title)

        description = meta_content(self.index, "description")
        self.assertIsNotNone(description, "Missing meta description")
        self.assertGreaterEqual(len(description.strip()), 20, "Meta description is too short/empty")

        canonicals = [
            n.attrs.get("href", "")
            for n in walk(self.index)
            if n.tag == "link" and "canonical" in n.attrs.get("rel", "").lower().split()
        ]
        self.assertEqual(len(canonicals), 1, f"Expected one canonical link, got {canonicals}")
        self.assertEqual(canonicals[0].rstrip("/"), "https://dramadani.com")

    def test_main_section_ids(self):
        ids = {n.attrs.get("id") for n in walk(self.index) if n.attrs.get("id")}
        missing = [s for s in ("research", "experience", "education", "also") if s not in ids]
        self.assertEqual(missing, [], f"Missing main section ids: {missing}")

    def test_internal_anchor_targets_exist(self):
        ids = {n.attrs["id"] for n in walk(self.index) if "id" in n.attrs}
        broken = []
        for node in walk(self.index):
            href = node.attrs.get("href", "")
            if href.startswith("#"):
                target = href[1:]
                if not target or target not in ids:
                    broken.append(href)
        self.assertEqual(broken, [], f"Internal anchor hrefs without matching id: {broken}")

    def test_forthcoming_book_details(self):
        expected_fragments = [
            "Dionis Ramadani",
            "Josephine Pfeiffer",
            "Informations- und Medienrecht",
            "Band 14",
            "2027",
            "978-3-99072-013-4",
            "Danzig & Unfried",
        ]
        blocks = matching_blocks(self.index, BOOK_TITLE, *expected_fragments)
        self.assertTrue(
            blocks,
            f"No single innermost book entry contains all of {expected_fragments}: {BOOK_TITLE}",
        )
        self.assertTrue(
            any(re.search(r"\bforthcoming\b", b.norm_text(), re.I) for b in blocks),
            "Book entry lacks a visible forthcoming label in the matching book block",
        )
        research = by_id(self.index, "research")
        self.assertIsNotNone(research, "Missing #research section")
        self.assertTrue(
            matching_blocks(research, BOOK_TITLE, *expected_fragments),
            "Complete book entry is not inside #research",
        )

    def test_iris_accepted_entry(self):
        blocks = matching_blocks(self.index, IRIS_TITLE, "accepted", "25 February 2027")
        self.assertTrue(
            blocks,
            "IRIS entry must state accepted status and 25 February 2027 in one entry block",
        )

    def test_telfor_forthcoming_proceedings_entry(self):
        blocks = matching_blocks(self.index, TELFOR_TITLE, "Josephine Pfeiffer")
        self.assertTrue(blocks, "TELFOR entry with Josephine Pfeiffer not found")
        self.assertTrue(
            any(
                re.search(
                    r"(proceedings.{0,60}forthcoming|forthcoming.{0,60}proceedings)",
                    b.norm_text().lower(),
                )
                for b in blocks
            ),
            "TELFOR entry does not describe proceedings as forthcoming in the matching entry",
        )

    def test_numbered_publications_are_only_the_published_theses(self):
        lists = [n for n in walk(self.index) if n.has_class("publication-list")]
        self.assertEqual(len(lists), 1, "Expected exactly one .publication-list")
        numbered = [n for n in walk(lists[0]) if n.has_class("entry")]
        titles = [
            [n.norm_text() for n in walk(entry) if n.has_class("entry-title")]
            for entry in numbered
        ]
        self.assertEqual(titles, [[APSB_THESIS_TITLE], [TRADING_THESIS_TITLE]])

        for entry, label in zip(
            numbered,
            ("Master's thesis, University of Vienna.", "Master's thesis, FH Technikum Wien."),
        ):
            paragraphs = [n.norm_text() for n in walk(entry) if n.tag == "p"]
            self.assertTrue(
                any(text.startswith(label) for text in paragraphs),
                f"No line starts with {label!r}: {paragraphs}",
            )

        for title in (BOOK_TITLE, IRIS_TITLE, TELFOR_TITLE):
            with self.subTest(title=title):
                self.assertEqual(matching_blocks(lists[0], title), [], "Listed as published")
                blocks = matching_blocks(self.index, title)
                self.assertEqual(len(blocks), 1, "Expected exactly one entry")
                statuses = [n.norm_text() for n in walk(blocks[0]) if n.has_class("status")]
                self.assertEqual(len(statuses), 1, "Expected exactly one .status element")
                self.assertTrue(statuses[0], "Empty .status element")

    def test_book_isbn_and_title_line_breaking(self):
        isbn_nodes = [n for n in walk(self.index) if n.has_class("isbn")]
        self.assertEqual(len(isbn_nodes), 1, "Expected exactly one .isbn element")
        self.assertIn("978-3-99072-013-4", isbn_nodes[0].norm_text())
        self.assertEqual(css_declarations(self.css_text, ".isbn").get("white-space"), "nowrap")

        hyphenating = [
            body for body in media_bodies(self.css_text, r"max-width")
            if css_declarations(body, '[lang="de"]').get("hyphens") == "auto"
        ]
        self.assertTrue(hyphenating, "German titles are no longer hyphenated on phones")
        for body in hyphenating:
            self.assertEqual(
                css_declarations(body, '.entry-title [lang="de"]').get("hyphens"), "manual"
            )

    def test_current_roles_and_education_entries(self):
        checks = [
            ("UZH Dr. iur.", ("University of Zurich", "Dr. iur.", "2026")),
            ("PH Wien BEd", ("Pädagogische Hochschule Wien", "BEd", "October 2026", "present")),
            ("EUASTRA role", ("EUASTRA", "March 2026", "present")),
            ("Eviden role", ("Eviden", "Software Engineer", "May 2025", "present")),
            ("FH Technikum Wien role", ("FH Technikum Wien", "September 2025", "present")),
            ("TGM role", ("TGM", "September 2025", "present")),
        ]
        failures = []
        for label, needles in checks:
            if not matching_blocks(self.index, *needles):
                failures.append(f"{label}: expected an entry containing {needles}")

        course_blocks = matching_blocks(self.index, AI_COURSE_TITLE)
        if not course_blocks:
            failures.append(f"AI course not found: {AI_COURSE_TITLE}")
        elif not any(
            re.search(r"\b3\s+ECTS\b", b.norm_text(), re.I)
            and re.search(r"(summer term|summer semester|sommersemester)\s+2027", b.norm_text(), re.I)
            for b in course_blocks
        ):
            failures.append("AI course entry must specify 3 ECTS and summer term 2027")
        self.assertEqual(failures, [])

    def test_teaching_award_and_certified_engineer(self):
        failures = []
        if not matching_blocks(self.index, "Teaching Award", "2026", "Big Data"):
            failures.append("Missing 2026 Teaching Award for Big Data entry")
        if not matching_blocks(self.index, "Certified Engineer", "IngG 2017", "September 2025"):
            failures.append("Missing Certified Engineer (IngG 2017, September 2025) credential")
        self.assertEqual(failures, [])

    def test_inline_education_honours(self):
        edu = by_id(self.index, "education")
        self.assertIsNotNone(edu, "Missing #education section to check inline honours")
        failures = []
        if not matching_blocks(edu, "MSc", "Software Engineering", "Excellence Scholarship", "December 2025"):
            failures.append("FH MSc Excellence Scholarship (December 2025) missing from MSc entry in #education")
        if not matching_blocks(edu, "Iowa State", "Fall 2022", "Dean's List", "January 2023"):
            failures.append("Iowa State Fall 2022 Dean's List (issued January 2023) missing from Iowa entry in #education")
        if not matching_blocks(edu, "BSc", "Business Informatics", "Excellence Scholarship", "November 2022"):
            failures.append("FH BSc Excellence Scholarship (November 2022) missing from BSc entry in #education")
        htl_blocks = matching_blocks(edu, "HTL Donaustadt", "June 2021", "1.0")
        if not any(re.search(r"distinguished|distinction", b.norm_text(), re.I) for b in htl_blocks):
            failures.append("HTL distinguished graduation (June 2021, GPA 1.0) missing from #education")
        self.assertEqual(failures, [])

    def test_volunteering_current_and_past_dates(self):
        also = by_id(self.index, "also")
        self.assertIsNotNone(also, "Missing #also section to check volunteering entries")
        icann_blocks = [
            b for b in entry_blocks(also)
            if re.search(r"october\s+2026", b.norm_text(), re.I)
            and "present" in b.norm_text().lower()
            and re.search(r"wzri|icann|legal informatics", b.norm_text(), re.I)
        ]
        self.assertTrue(icann_blocks, "Missing current WZRI/ICANN volunteering entry (October 2026-present)")

        past_blocks = [
            b for b in entry_blocks(also)
            if re.search(r"special projects|sopro|öh", b.norm_text(), re.I)
            and "2025" in b.norm_text()
            and "2026" in b.norm_text()
            and "present" not in b.norm_text().lower()
        ]
        self.assertTrue(past_blocks, "Missing clearly past ÖH Special Projects entry dated 2025-2026")

    def test_public_cve_allowlist(self):
        found = repository_matches(r"\bCVE-\d{4}-\d{4,}\b")
        self.assertEqual(
            found,
            ALLOWED_CVES,
            f"Repository CVE identifiers must be exactly {sorted(ALLOWED_CVES)}; found {sorted(found)}",
        )

    def test_public_ghsa_allowlist(self):
        found = repository_matches(r"\bGHSA(?:-[0-9a-z]{4}){3}\b")
        self.assertEqual(
            found,
            ALLOWED_GHSAS,
            f"Repository GHSA identifiers must be exactly {sorted(ALLOWED_GHSAS)}; found {sorted(found)}",
        )

    def test_caddy_advisory_not_pending_and_links_ghsa(self):
        cve_blocks = matching_blocks(self.index, "CVE-2026-55458")
        self.assertTrue(cve_blocks, "CVE-2026-55458 row missing from index.html")
        caddy_blocks = [b for b in cve_blocks if "caddy" in b.norm_text().lower()]
        self.assertTrue(caddy_blocks, "CVE-2026-55458 block does not identify Caddy")
        block = caddy_blocks[0]
        self.assertNotRegex(block.norm_text(), r"(?i)\bpending\b", "Caddy row still labelled pending")
        hrefs = [
            n.attrs.get("href", "")
            for n in walk(block)
            if n.tag == "a"
        ]
        self.assertTrue(
            any("ghsa-8qx7-j2v2-x6q5" in h.lower() for h in hrefs),
            f"Caddy row does not link GHSA-8qx7-j2v2-x6q5; links found: {hrefs}",
        )

    def test_no_git_for_law_hyperlink(self):
        hrefs = [
            n.attrs.get("href", "")
            for n in walk(self.index)
            if n.tag == "a"
        ]
        offending = [h for h in hrefs if "git-for-law.at" in h.lower()]
        self.assertEqual(offending, [], f"git-for-law.at hyperlinks are not allowed: {offending}")

    def test_local_file_references_resolve(self):
        missing = []
        for page_path, tree in ((self.index_path, self.index), (self.theses_path, self.theses)):
            page_name = page_path.name
            for node in walk(tree):
                if node.tag == "img":
                    refs = [node.attrs.get("src", "")]
                elif node.tag == "link":
                    refs = [node.attrs.get("href", "")]
                elif node.tag == "script":
                    refs = [node.attrs.get("src", "")]
                elif node.tag == "a":
                    refs = [node.attrs.get("href", "")]
                else:
                    continue
                for ref in refs:
                    ref = ref.strip()
                    if not ref or ref.startswith("#") or not is_local_ref(ref):
                        continue
                    rel_path = unquote(urlsplit(ref).path)
                    if not rel_path:
                        continue
                    target = (page_path.parent / rel_path).resolve()
                    if not target.is_file():
                        missing.append(f"{page_name}: {ref} -> {target}")
        for url in css_urls(self.css_text):
            if is_local_ref(url):
                target = (self.css_path.parent / unquote(urlsplit(url).path)).resolve()
                if not target.is_file():
                    missing.append(f"style.css: url({url}) -> {target}")
        self.assertEqual(missing, [], f"Unresolved local references: {missing}")

    def test_image_alt_and_blank_target_noopener(self):
        problems = []
        for page_name, tree in (("index.html", self.index), ("theses.html", self.theses)):
            for node in walk(tree):
                if node.tag == "img" and not node.attrs.get("alt", "").strip():
                    problems.append(f"{page_name}: <img src={node.attrs.get('src')!r}> lacks nonempty alt")
                if node.attrs.get("target", "").lower() == "_blank":
                    rel_tokens = node.attrs.get("rel", "").lower().split()
                    if "noopener" not in rel_tokens:
                        problems.append(f"{page_name}: target=_blank without rel noopener: {node.attrs}")
        self.assertEqual(problems, [])

    def test_theses_student_names_and_noindex(self):
        page_text = self.theses.norm_text()
        missing = [name for name in STUDENT_NAMES if name not in page_text]
        self.assertEqual(missing, [], f"Missing advised-theses student names: {missing}")
        robots_meta = meta_content(self.theses, "robots") or ""
        self.assertIn("noindex", robots_meta.lower(), "theses.html must keep meta robots noindex")

    def test_theses_german_titles_lang_de(self):
        de_nodes = lang_de_containers(self.theses)
        unmarked = [
            title for title in GERMAN_THESIS_TITLES
            if not any(norm(title) in node.norm_text() for node in de_nodes)
        ]
        self.assertEqual(unmarked, [], f"German thesis titles not inside a lang=\"de\" element: {unmarked}")

    def test_robots_does_not_disallow_theses(self):
        blocked = disallowed_for_all(self.robots_text, "/theses.html")
        self.assertEqual(blocked, [], f"robots.txt disallows /theses.html via rules {blocked}")

    def test_stylesheet_local_font_faces_and_no_google_fonts(self):
        font_rules = [
            (p, b) for p, b in css_at_rules(self.css_text) if p.lower().startswith("@font-face")
        ]
        self.assertTrue(font_rules, "Stylesheet has no @font-face declarations")
        families = set()
        problems = []
        for _, body in font_rules:
            fam_match = re.search(r"font-family\s*:\s*([^;}]+)", body, re.I)
            if fam_match:
                families.add(fam_match.group(1).strip().strip("'\""))
            urls = css_urls(body)
            if not urls:
                problems.append(f"@font-face rule without local url() src: {body.strip()[:80]}")
            for url in urls:
                if not is_local_ref(url):
                    problems.append(f"@font-face uses non-local source {url}")
        self.assertEqual(problems, [])
        required_families = {"IBM Plex Sans", "IBM Plex Sans Condensed", "IBM Plex Mono"}
        self.assertTrue(
            required_families.issubset(families),
            f"Missing local @font-face families {sorted(required_families - families)}; declared {sorted(families)}",
        )
        for label, text in (("style.css", self.css_text), ("index.html", self.index_html), ("theses.html", self.theses_html)):
            self.assertNotIn("fonts.googleapis.com", text.lower(), f"{label} references Google Fonts CSS")
            self.assertNotIn("fonts.gstatic.com", text.lower(), f"{label} references Google Fonts static host")

    def test_every_font_face_swaps(self):
        faces = [
            body for prelude, body in css_at_rules(self.css_text)
            if prelude.lower().startswith("@font-face")
        ]
        self.assertEqual(len(faces), len(FONT_FILES))
        for body in faces:
            self.assertRegex(body, r"font-display\s*:\s*swap\b", f"No font-display: swap in {body.strip()}")

    def test_font_assets_exist_with_license(self):
        fonts_dir = ROOT / "index_files" / "fonts"
        problems = []
        for name in FONT_FILES:
            path = fonts_dir / name
            if not path.is_file():
                problems.append(f"missing {name}")
            elif path.read_bytes()[:4] != b"wOF2":
                problems.append(f"{name} is not a WOFF2 file")

        referenced = {
            (self.css_path.parent / unquote(urlsplit(url).path)).resolve()
            for prelude, body in css_at_rules(self.css_text)
            if prelude.lower().startswith("@font-face")
            for url in css_urls(body)
        }
        unreferenced = [n for n in FONT_FILES if (fonts_dir / n).resolve() not in referenced]
        if unreferenced:
            problems.append(f"not declared in any @font-face: {unreferenced}")
        problems.extend(f"@font-face file missing: {p}" for p in sorted(referenced) if not p.is_file())

        license_path = fonts_dir / "OFL.txt"
        if not license_path.is_file():
            problems.append("missing OFL.txt")
        elif "SIL OPEN FONT LICENSE" not in license_path.read_text(encoding="utf-8").upper():
            problems.append("OFL.txt does not contain the SIL Open Font License")
        self.assertEqual(problems, [])

    def test_portrait_is_local_webp_with_intrinsic_size(self):
        portraits = [n for n in walk(self.index) if n.tag == "img" and n.has_class("portrait")]
        self.assertEqual(len(portraits), 1, "Expected exactly one portrait image")
        portrait = portraits[0]
        self.assertEqual(portrait.attrs.get("src"), "index_files/Img_RAMA.webp")
        webp_path = ROOT / "index_files" / "Img_RAMA.webp"
        self.assertTrue(webp_path.is_file(), "Missing index_files/Img_RAMA.webp")
        declared = (int(portrait.attrs.get("width", 0)), int(portrait.attrs.get("height", 0)))
        self.assertEqual(declared, webp_size(webp_path.read_bytes()), "width/height differ from the file")

        png_path = ROOT / "index_files" / "Img_RAMA.png"
        self.assertTrue(png_path.is_file(), "The source PNG (og:image) must be kept")
        self.assertLess(webp_path.stat().st_size, png_path.stat().st_size)

    def test_no_external_runtime_requests(self):
        external = []
        for page_name, tree in (("index.html", self.index), ("theses.html", self.theses)):
            for node in walk(tree):
                refs = [node.attrs.get("src", "")]
                if node.tag == "link" and "canonical" not in node.attrs.get("rel", "").lower().split():
                    refs.append(node.attrs.get("href", ""))
                external.extend(f"{page_name}: {r}" for r in refs if r and not is_local_ref(r.strip()))
                if node.tag == "script":
                    external.append(f"{page_name}: <script> element")
        external.extend(f"style.css: {u}" for u in css_urls(self.css_text) if not is_local_ref(u))
        if re.search(r"@import\b", self.css_text, re.I):
            external.append("style.css: @import")
        self.assertEqual(external, [])

    def test_text_colors_meet_wcag_aa_contrast(self):
        screen = css_root_variables(self.css_text)
        required = ("page", "surface", "text", "muted", "accent")
        missing = [name for name in required if name not in screen]
        self.assertEqual(missing, [], f"Missing :root colour variables: {missing}")
        self.assertLess(relative_luminance(screen["page"]), 0.02, "Screen page colour is not near-black")

        printed = dict(screen)
        for prelude, body in css_at_rules(self.css_text):
            if re.fullmatch(r"@media\s+print", prelude.lower()):
                printed.update(root_block_variables(body))
        self.assertGreater(relative_luminance(printed["page"]), 0.8, "Print page colour is not light")

        failures = []
        for medium, palette in (("screen", screen), ("print", printed)):
            for foreground in ("text", "muted", "accent"):
                for background in ("page", "surface"):
                    ratio = contrast_ratio(palette[foreground], palette[background])
                    if ratio < AA_NORMAL_TEXT:
                        failures.append(f"{medium}: --{foreground} on --{background} is {ratio:.2f}:1")
        self.assertEqual(failures, [])

        body_rule = re.search(r"(?:^|\})\s*body\s*\{([^}]*)\}", self.css_text)
        self.assertIsNotNone(body_rule, "Missing body rule")
        self.assertRegex(body_rule.group(1), r"background(?:-color)?\s*:\s*var\(--page\)")
        self.assertRegex(body_rule.group(1), r"(?<![\w-])color\s*:\s*var\(--text\)")

    def test_stylesheet_phone_breakpoints_and_reduced_motion(self):
        rules = css_at_rules(self.css_text)
        media_preludes = [p.lower() for p, _ in rules if p.lower().startswith("@media")]
        max_widths = []
        for p in media_preludes:
            for m in re.finditer(r"max-width\s*:\s*(\d+(?:\.\d+)?)\s*px", p):
                max_widths.append(float(m.group(1)))
        self.assertTrue(any(w <= 720 for w in max_widths), "Missing phone max-width breakpoint <= 720px")
        self.assertTrue(any(w <= 480 for w in max_widths), "Missing narrow phone max-width breakpoint <= 480px")
        self.assertTrue(
            any("prefers-reduced-motion" in p for p in media_preludes),
            "Missing @media (prefers-reduced-motion: ...) block",
        )

    def test_stylesheet_print_uses_light_colors(self):
        print_bodies = [
            b for p, b in css_at_rules(self.css_text)
            if p.lower().startswith("@media") and re.search(r"\bprint\b", p.lower())
        ]
        self.assertTrue(print_bodies, "Missing @media print block")
        bg_values = []
        for body in print_bodies:
            bg_values.extend(re.findall(r"(?:background-color|background)\s*:\s*([^;}]+)", body, re.I))
        self.assertTrue(
            any(is_light_color(v) for v in bg_values),
            f"Print styles do not set a light paper background; backgrounds found: {bg_values}",
        )

    def test_print_hides_navigation_links(self):
        bodies = media_bodies(self.css_text, r"\bprint\b")
        self.assertTrue(bodies, "Missing @media print block")
        for selector in (".section-link", ".site-nav"):
            with self.subTest(selector=selector):
                self.assertTrue(
                    any(css_declarations(b, selector).get("display") == "none" for b in bodies),
                    f"{selector} is not hidden in print",
                )


if __name__ == "__main__":
    unittest.main()
