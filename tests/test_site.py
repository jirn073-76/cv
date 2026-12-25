"""Static content and structure tests for the bilingual personal CV site.

Uses only the Python standard library. Run from the repository root with:
    python3 -m unittest discover -s tests -v
"""

import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit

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

FIRST_SUPERVISOR_TITLE = "Prof. Dr. Tilmann Altwicker"
SECOND_SUPERVISOR_TITLE = "ao. Univ.-Prof. i.R. Mag. Dr. Dr. Erich Schweighofer"
GREEN_PORTRAIT_WEBP = "index_files/Dionis_Ramadani_Photo_Green_Bg.webp"

EXPECTED_SECTION_IDS = ["experience", "short-cv", "research", "education", "personal"]
EXPECTED_EN_SECTION_HEADINGS = [
    "Experience",
    "Short CV",
    "Research on the side",
    "Education",
    "Personal",
]
EXPECTED_EN_SHORT_CV_OPENINGS = [
    "In 2021, I completed my diploma in Computer Science and Software Engineering at HTL Donaustadt",
    "In early 2023, I joined IBM as a Software Engineer",
    "In 2024, I joined the City of Vienna's Magistrate's Finance Department (MA 5)",
    "Since May 2025, I've been working as an independent contractor",
    "In March 2026, together with two good friends, I founded",
]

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

ENGLISH_THESIS_TITLES = [
    "Game Design Principles for Perceived Statefulness in Stateless iGaming Systems",
    "Engineering and Mathematics of Perceived Statefulness in Stateless RNG-based Systems",
    "Design and Evaluation of an Algorithm for Personalized Antihypertensive Medication Scheduling",
    "Service Level Objective-based evaluation of Kubernetes-based Function as a Service-platforms for Scientific Workloads on On-Premises-Clusters",
    "Exploring a Context-sensitive Recommendation System within a Book-Organization Tool",
]

APSB_THESIS_TITLES = {
    "index.html": "The Austrian Public Service Blockchain in Connection with Open Government Data",
    "de/index.html": "Die Austrian Public Service Blockchain im Zusammenspiel mit Open Government Data",
}
TRADING_THESIS_TITLE = (
    "Developing a Liquidity-based Trading Algorithm for Cryptocurrency Future Contracts"
)

ALLOWED_CVES = {"CVE-2026-55458", "CVE-2026-16743", "CVE-2026-94435"}
ALLOWED_GHSAS = {"GHSA-8QX7-J2V2-X6Q5"}
JBOSS_DISCLOSURE_TEXTS = {
    "index.html": "CVE-2026-94435 To be published JBoss/Undertow.",
    "de/index.html": "CVE-2026-94435 Wird noch veröffentlicht JBoss/Undertow.",
}

GERMAN_PAGE_ENGLISH_TERMS = [
    "Software Engineer", "Computer Science", "Cloud Computing", "Big Data",
    "Coordinated Disclosure", "At-Large Structure", "Backtesting", "Teaching Award",
    "Dean's List", "Management Information Systems", "Iowa State University",
    "Master of", "Bachelor of", "Austrian Public Service Blockchain",
    "Open Government Data", "Job Control Language Expert", "Machine Learning Specialist",
    "Microsoft", "Bloomberg", "SetIconFile",
]

PUBLIC_PAGES = {
    "index.html": {
        "lang": "en",
        "canonical": "https://dramadani.com/",
        "alternates": {
            "en": "https://dramadani.com/",
            "de": "https://dramadani.com/de/",
        },
        "switch_target": "de/index.html",
    },
    "de/index.html": {
        "lang": "de",
        "canonical": "https://dramadani.com/de/",
        "alternates": {
            "en": "https://dramadani.com/",
            "de": "https://dramadani.com/de/",
        },
        "switch_target": "index.html",
    },
    "theses.html": {
        "lang": "en",
        "canonical": "https://dramadani.com/theses.html",
        "alternates": {
            "en": "https://dramadani.com/theses.html",
            "de": "https://dramadani.com/de/theses.html",
        },
        "switch_target": "de/theses.html",
    },
    "de/theses.html": {
        "lang": "de",
        "canonical": "https://dramadani.com/de/theses.html",
        "alternates": {
            "en": "https://dramadani.com/theses.html",
            "de": "https://dramadani.com/de/theses.html",
        },
        "switch_target": "theses.html",
    },
}

FONT_FILES = [
    "IBMPlexSans-Regular.woff2",
    "IBMPlexSans-SemiBold.woff2",
    "IBMPlexSansCondensed-SemiBold.woff2",
    "IBMPlexMono-Regular.woff2",
    "IBMPlexMono-Medium.woff2",
]

PUBLIC_DELIVERABLES = [*PUBLIC_PAGES, "index_files/style.css", "robots.txt"]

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
    """Innermost entry blocks containing every needle in that one block."""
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


def has_lang(node, lang):
    current = node
    while current is not None:
        if "lang" in current.attrs:
            return current.attrs["lang"].lower().split("-")[0] == lang
        current = current.parent
    return False


def text_nodes(node):
    """(text, parent element) pairs in document order."""
    for child in node.children:
        if isinstance(child, str):
            yield child, node
        else:
            yield from text_nodes(child)


def main_sections(root):
    mains = [n for n in walk(root) if n.tag == "main"]
    if len(mains) != 1:
        return []
    return [child for child in mains[0].children if isinstance(child, Node) and child.tag == "section"]


def section_signature(section):
    return (
        section.attrs.get("id"),
        sum(1 for n in walk(section) if n.tag == "h2"),
        sum(1 for n in walk(section) if n.has_class("entry")),
    )


def local_target_path(page_path, url):
    rel_path = unquote(urlsplit(url).path)
    target = (page_path.parent / rel_path).resolve() if rel_path else page_path.resolve()
    if rel_path.endswith("/") or target.is_dir():
        target = target / "index.html"
    return target.resolve()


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


def is_print_only_media(prelude):
    lowered = prelude.lower()
    return (
        lowered.startswith("@media")
        and bool(re.search(r"\bprint\b", lowered))
        and not re.search(r"\bnot\s+print\b", lowered)
    )


def without_print_media(css_text):
    """Stylesheet text with print-only @media blocks removed, keeping other media blocks."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)

    def remove_from(text, offset):
        spans = []
        pos = 0
        pattern = re.compile(r"@[a-zA-Z-]+[^{;]*\{")
        while pos < len(text):
            match = pattern.search(text, pos)
            if not match:
                break
            start, open_pos = match.start(), match.end() - 1
            depth, cur = 1, open_pos + 1
            while cur < len(text) and depth:
                if text[cur] == "{":
                    depth += 1
                elif text[cur] == "}":
                    depth -= 1
                cur += 1
            prelude = match.group(0)[:-1].strip()
            if is_print_only_media(prelude):
                spans.append((offset + start, offset + cur))
            else:
                spans.extend(remove_from(text[open_pos + 1:cur - 1], offset + open_pos + 1))
            pos = cur
        return spans

    out, last = [], 0
    for start, end in sorted(remove_from(clean, 0)):
        if start < last:
            continue
        out.append(clean[last:start])
        out.append(" ")
        last = end
    out.append(clean[last:])
    return "".join(out)


def deliverable_matches(pattern):
    """Uppercased matches of pattern in the raw text of the public deliverable files."""
    found = set()
    for rel_path in PUBLIC_DELIVERABLES:
        text = (ROOT / rel_path).read_text(encoding="utf-8")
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


def without_at_rules(css_text):
    """Stylesheet text with the body of every at-rule emptied."""
    clean = re.sub(r"/\*.*?\*/", "", css_text, flags=re.S)
    for _, body in css_at_rules(clean):
        clean = clean.replace("{" + body + "}", "{}", 1)
    return clean


def css_root_variables(css_text):
    """Custom properties declared in :root blocks that sit outside every at-rule."""
    return root_block_variables(without_at_rules(css_text))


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

    def load_page(self, rel_path):
        path = ROOT / rel_path
        if not path.is_file():
            self.fail(f"Missing public page: {rel_path}")
        text = path.read_text(encoding="utf-8")
        return path, text, parse_html(text)

    def test_document_metadata_canonicals_and_hreflang_alternates(self):
        for rel_path, expected in PUBLIC_PAGES.items():
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                html_nodes = [n for n in walk(tree) if n.tag == "html"]
                self.assertTrue(html_nodes, "Missing <html> element")
                self.assertEqual(html_nodes[0].attrs.get("lang"), expected["lang"])

                titles = [n.norm_text() for n in walk(tree) if n.tag == "title"]
                self.assertEqual(len(titles), 1, f"Expected one <title>, got {titles}")
                self.assertNotEqual(titles[0], "Homepage / Dionis Ramadani")
                self.assertIn("Dionis Ramadani", titles[0])
                if expected["lang"] == "de":
                    en_title = "Dionis Ramadani | Software engineer and lecturer, Vienna"
                    self.assertNotEqual(titles[0], en_title, "German title is still the English title")
                    self.assertNotIn("Software engineer and lecturer", titles[0])
                    if rel_path == "de/theses.html":
                        self.assertNotIn("Advised Theses", titles[0])

                canonicals = [
                    n.attrs.get("href", "")
                    for n in walk(tree)
                    if n.tag == "link" and "canonical" in n.attrs.get("rel", "").lower().split()
                ]
                if expected["lang"] == "de":
                    description = meta_content(tree, "description")
                    self.assertIsNotNone(description, "German page lacks a meta description")
                    self.assertGreaterEqual(len(description.strip()), 20, "German meta description is too short")
                    en_description = meta_content(self.index if "index" in rel_path else self.theses, "description")
                    if en_description is not None:
                        self.assertNotEqual(description, en_description, "German description is still English")
                    self.assertEqual(len(canonicals), 1, f"Expected one canonical link, got {canonicals}")
                    self.assertEqual(canonicals[0].rstrip("/"), expected["canonical"].rstrip("/"))
                elif rel_path == "index.html":
                    description = meta_content(tree, "description")
                    self.assertIsNotNone(description, "Missing English home meta description")
                    self.assertGreaterEqual(len(description.strip()), 20)
                    self.assertEqual(len(canonicals), 1, f"Expected one canonical link, got {canonicals}")
                    self.assertEqual(canonicals[0].rstrip("/"), expected["canonical"].rstrip("/"))

                base_url = canonicals[0] if canonicals else expected["canonical"]
                for hreflang, target_url in expected["alternates"].items():
                    alternates = [
                        n.attrs.get("href", "")
                        for n in walk(tree)
                        if n.tag == "link"
                        and "alternate" in n.attrs.get("rel", "").lower().split()
                        and n.attrs.get("hreflang", "").lower() == hreflang
                    ]
                    self.assertEqual(
                        [urljoin(base_url, href).rstrip("/") for href in alternates],
                        [target_url.rstrip("/")],
                        f"Incorrect reciprocal hreflang={hreflang} alternate",
                    )

    def test_main_section_order_and_no_now_or_also_dashboard(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                sections = main_sections(tree)
                ids = [s.attrs.get("id") for s in sections]
                self.assertEqual(ids, EXPECTED_SECTION_IDS, f"Main section order is {ids}")
                self.assertIsNone(by_id(tree, "also"), "Separate #also section must be removed")
                self.assertFalse(
                    any(n.has_class("now-list") for n in walk(tree)),
                    "Dashboard-style .now-list must be removed",
                )
                for section in sections:
                    headings = [n.norm_text() for n in walk(section) if n.tag == "h2"]
                    self.assertEqual(len(headings), 1, f"Section #{section.attrs.get('id')} needs one h2")
                    if rel_path == "index.html":
                        self.assertEqual(
                            headings[0],
                            EXPECTED_EN_SECTION_HEADINGS[sections.index(section)],
                        )
                    else:
                        self.assertNotIn(headings[0], EXPECTED_EN_SECTION_HEADINGS + ["Also"])

    def test_internal_anchor_targets_exist(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                ids = {n.attrs["id"] for n in walk(tree) if "id" in n.attrs}
                broken = []
                for node in walk(tree):
                    href = node.attrs.get("href", "")
                    if href.startswith("#"):
                        target = href[1:]
                        if not target or target not in ids:
                            broken.append(href)
                self.assertEqual(broken, [], f"Internal anchor hrefs without matching id: {broken}")

    def test_explicit_language_switch_links(self):
        for rel_path, expected in PUBLIC_PAGES.items():
            with self.subTest(page=rel_path):
                page_path, _, tree = self.load_page(rel_path)
                target = (ROOT / expected["switch_target"]).resolve()
                matches = []
                for node in walk(tree):
                    if node.tag != "a":
                        continue
                    href = node.attrs.get("href", "").strip()
                    if not href or not is_local_ref(href) or href.startswith("#"):
                        continue
                    if local_target_path(page_path, href) == target:
                        matches.append(node)
                self.assertTrue(
                    matches,
                    f"No explicit language link from {rel_path} to {expected['switch_target']}",
                )
                self.assertTrue(
                    any(n.norm_text() or n.attrs.get("aria-label", "").strip() for n in matches),
                    "Language switch link has no accessible label",
                )

    def test_german_pages_have_no_untranslated_interface_labels(self):
        index_labels = {
            "Skip to content", "Language", "Sections", "Site", "Experience", "Short CV",
            "Research on the side", "Research", "Education", "Also", "Personal",
            "Security disclosures", "Book", "Published theses", "Credentials",
            "Selected training", "Advised theses",
        }
        theses_labels = {
            "Skip to content", "Language", "Site", "Back to home page", "Advised Theses",
            "Master's and Diploma Theses (primary advisor)",
            "Master's and Diploma Theses (secondary advisor)",
            "Bachelor Theses (advisor)",
        }
        for rel_path, banned in (
            ("de/index.html", index_labels),
            ("de/theses.html", theses_labels),
        ):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                leafish = [n for n in walk(tree) if n.tag in ("a", "h1", "h2", "h3", "h4", "span", "dt")]
                found = sorted({n.norm_text() for n in leafish if n.norm_text() in banned})
                self.assertEqual(found, [], f"Untranslated German interface labels: {found}")
                aria_labels = [norm(n.attrs["aria-label"]) for n in walk(tree) if "aria-label" in n.attrs]
                self.assertTrue(aria_labels, "No aria-label attributes found")
                banned_aria = banned | {f"Permalink: {APSB_THESIS_TITLES['index.html']}"}
                found_aria = sorted(set(aria_labels) & banned_aria)
                self.assertEqual(found_aria, [], f"Untranslated German aria-labels: {found_aria}")
                skip_links = [n.norm_text() for n in walk(tree) if n.has_class("skip-link")]
                self.assertTrue(skip_links, "Missing skip link")
                self.assertNotIn("Skip to content", skip_links)

    def test_apsb_thesis_title_and_permalink_label_per_language(self):
        for rel_path, title in APSB_THESIS_TITLES.items():
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                blocks = matching_blocks(tree, title)
                self.assertEqual(len(blocks), 1, f"Expected one entry titled {title!r}")
                headings = [n for n in walk(blocks[0]) if n.has_class("entry-title")]
                self.assertEqual([n.norm_text() for n in headings], [title])
                self.assertTrue(
                    has_lang(headings[0], PUBLIC_PAGES[rel_path]["lang"]),
                    "APSB title is marked with the wrong language",
                )
                labels = [
                    n.attrs.get("aria-label") for n in walk(blocks[0])
                    if n.tag == "a" and "AC17827974" in n.attrs.get("href", "")
                ]
                self.assertEqual(labels, [f"Permalink: {title}"])

    def test_german_home_page_marks_english_terms(self):
        _, _, tree = self.load_page("de/index.html")
        body = next(n for n in walk(tree) if n.tag == "body")
        nodes = [(norm(text), parent) for text, parent in text_nodes(body)]
        for term in GERMAN_PAGE_ENGLISH_TERMS:
            with self.subTest(term=term):
                hits = [(text, parent) for text, parent in nodes if term in text]
                self.assertTrue(hits, f"{term!r} not found on the German page")
                unmarked = [text for text, parent in hits if not has_lang(parent, "en")]
                self.assertEqual(unmarked, [], f"{term!r} is not marked lang=en")

    def test_english_and_german_structural_parity(self):
        _, _, en_index = self.load_page("index.html")
        _, _, de_index = self.load_page("de/index.html")
        self.assertEqual(
            [section_signature(s) for s in main_sections(de_index)],
            [section_signature(s) for s in main_sections(en_index)],
            "German and English main sections differ in order, h2 count, or entry count",
        )

        _, _, en_theses = self.load_page("theses.html")
        _, _, de_theses = self.load_page("de/theses.html")
        self.assertEqual(
            [section_signature(s) for s in main_sections(de_theses)],
            [section_signature(s) for s in main_sections(en_theses)],
            "German and English advised-theses pages differ in section structure",
        )

    def test_english_short_cv_five_paragraphs_and_openings(self):
        section = by_id(self.index, "short-cv")
        self.assertIsNotNone(section, "Missing #short-cv section")
        paragraphs = [n.norm_text() for n in walk(section) if n.tag == "p"]
        self.assertEqual(len(paragraphs), 5, f"Expected five Short CV paragraphs, got {len(paragraphs)}")
        for index, (paragraph, opening) in enumerate(zip(paragraphs, EXPECTED_EN_SHORT_CV_OPENINGS), 1):
            self.assertTrue(paragraph.startswith(opening), f"Short CV paragraph {index} lacks opening {opening!r}: {paragraph[:100]!r}")
            self.assertGreaterEqual(len(paragraph), 80, f"Short CV paragraph {index} is a caption, not prose")

        detail_groups = [
            ("Raiffeisen", "Business Informatics", "Dean's List"),
            ("IBM", "Software Engineering", "Computer Science"),
            ("MA 5", "Information and Media Law"),
            ("ERV", "TGM", "Software Engineering"),
            ("EUASTRA", "Boss4J", "AstraMap", "Proxima"),
        ]
        for index, needles in enumerate(detail_groups):
            lowered = paragraphs[index].lower()
            for needle in needles:
                self.assertIn(needle.lower(), lowered, f"Short CV paragraph {index + 1} lacks {needle!r}")
        self.assertTrue(
            "FH Technikum" in paragraphs[3] or "UAS Technikum" in paragraphs[3],
            "Fourth Short CV paragraph must name teaching at FH/UAS Technikum",
        )

    def test_german_short_cv_five_translated_prose_paragraphs(self):
        _, _, tree = self.load_page("de/index.html")
        section = by_id(tree, "short-cv")
        self.assertIsNotNone(section, "Missing German #short-cv section")
        paragraphs = [n.norm_text() for n in walk(section) if n.tag == "p"]
        self.assertEqual(len(paragraphs), 5, f"Expected five German Short CV paragraphs, got {len(paragraphs)}")
        for index, paragraph in enumerate(paragraphs, 1):
            self.assertGreaterEqual(len(paragraph), 80, f"German Short CV paragraph {index} is too short")
            self.assertFalse(paragraph.startswith("In 2021,") or paragraph.startswith("In early 2023"), "English Short CV paragraph left untranslated")
        first_person_hits = sum(
            len(re.findall(r"\b(ich|mein\w*)\b", p, re.I)) for p in paragraphs
        )
        self.assertGreaterEqual(first_person_hits, 5, "German Short CV does not keep first-person narration")

        for index, needles in enumerate((
            ("2021", "HTL", "Raiffeisen", "Iowa"),
            ("2023", "IBM"),
            ("2024", "MA 5"),
            ("2025", "TGM", "ERV"),
            ("2026", "EUASTRA", "Boss4J", "AstraMap", "Proxima"),
        )):
            for needle in needles:
                self.assertIn(needle.lower(), paragraphs[index].lower(), f"German Short CV paragraph {index + 1} lacks fact {needle!r}")
        self.assertRegex(paragraphs[4], r"(?i)\bzwei\b.{0,30}freund", "Fifth German paragraph loses the two-friends founding detail")

    def test_english_personal_two_paragraphs_and_old_site_content(self):
        section = by_id(self.index, "personal")
        self.assertIsNotNone(section, "Missing #personal section")
        paragraphs = [n.norm_text() for n in walk(section) if n.tag == "p"]
        self.assertEqual(len(paragraphs), 2, f"Expected two Personal paragraphs, got {len(paragraphs)}")
        self.assertTrue(
            paragraphs[0].startswith("Outside work, I enjoy developing side-projects"),
            f"Personal prose lacks old-site opening: {paragraphs[0][:100]!r}",
        )
        for paragraph in paragraphs:
            self.assertGreaterEqual(len(paragraph), 80)
        full_text = " ".join(paragraphs)
        for needle in (
            "algorithmic trading", "coordinated disclosure", "BeSt Vienna", "IEEE",
            "IT-LAW.AT", "Foreign Policy and United Nations Association of Austria",
            "Returning Officer", "2024",
        ):
            self.assertIn(needle.lower(), full_text.lower(), f"Personal prose lacks {needle!r}")
        self.assertRegex(full_text, r"\bAI\b", "Personal prose must mention AI side projects")
        self.assertTrue("WZRI" in full_text or "ICANN" in full_text, "Personal prose lacks WZRI/ICANN")

        oeh_sentences = [
            s for s in re.split(r"(?<=[.!?])\s+", full_text)
            if "ÖH" in s or "SoPro" in s
        ]
        self.assertTrue(oeh_sentences, "Personal prose lacks ÖH SoPro")
        self.assertTrue(
            any(
                re.search(r"2025\s*(?:/|–|-)\s*26\b", s) or ("2025" in s and "2026" in s)
                for s in oeh_sentences
                if not re.search(r"\b(present|currently)\b", s, re.I)
                and re.search(r"\b(served|was|were|former)\b", s, re.I)
            ),
            f"ÖH SoPro must be stated as past service for 2025/26: {oeh_sentences}",
        )

    def test_german_personal_two_translated_prose_paragraphs(self):
        _, _, tree = self.load_page("de/index.html")
        section = by_id(tree, "personal")
        self.assertIsNotNone(section, "Missing German #personal section")
        paragraphs = [n.norm_text() for n in walk(section) if n.tag == "p"]
        self.assertEqual(len(paragraphs), 2, f"Expected two German Personal paragraphs, got {len(paragraphs)}")
        for paragraph in paragraphs:
            self.assertGreaterEqual(len(paragraph), 80)
        full_text = " ".join(paragraphs)
        self.assertGreaterEqual(len(re.findall(r"\b(ich|mein\w*)\b", full_text, re.I)), 4, "German Personal must remain first-person")
        for token in ("BeSt", "IEEE", "IT-LAW.AT", "ÖH", "2024", "2025"):
            self.assertIn(token.lower(), full_text.lower(), f"German Personal lacks {token!r}")
        self.assertTrue("WZRI" in full_text or "ICANN" in full_text, "German Personal lacks WZRI/ICANN")

        oeh_sentences = [
            s for s in re.split(r"(?<=[.!?])\s+", full_text)
            if "ÖH" in s or "SoPro" in s
        ]
        self.assertTrue(oeh_sentences, "German Personal lacks ÖH SoPro")
        self.assertTrue(
            any(
                (re.search(r"2025\s*(?:/|–|-)\s*26\b", s) or ("2025" in s and "2026" in s))
                and re.search(r"\b(?:war|gehörte)\b|\behemalig\w*|\bbis\s+2026\b", s, re.I)
                and not re.search(r"\b(?:derzeit|aktuell|heute|seit)\b", s, re.I)
                for s in oeh_sentences
            ),
            f"German ÖH SoPro must be in the past for 2025/26: {oeh_sentences}",
        )

    def test_full_doctoral_supervisor_titles_and_labels(self):
        expectations = (
            ("index.html", "First supervisor", "Second supervisor"),
            ("de/index.html", "Erstbetreuer", "Zweitbetreuer"),
        )
        for rel_path, first_label, second_label in expectations:
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                research = by_id(tree, "research")
                self.assertIsNotNone(research, "Missing #research section")
                text = research.norm_text()
                for label, title in ((first_label, FIRST_SUPERVISOR_TITLE), (second_label, SECOND_SUPERVISOR_TITLE)):
                    pattern = rf"{re.escape(label)}\s*:?\s*{re.escape(title)}"
                    self.assertRegex(text, pattern, f"Missing paired label/title {label!r} + {title!r}")

    def test_no_forthcoming_on_public_html(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, html, _ = self.load_page(rel_path)
                self.assertIsNone(
                    re.search(r"(?i)\bforthcoming\b", html),
                    f"{rel_path} still contains public 'forthcoming'",
                )

    def test_book_in_production_details(self):
        details = ["Dionis Ramadani", "Josephine Pfeiffer", "Informations- und Medienrecht", "Band 14", "2027", "978-3-99072-013-4", "Danzig & Unfried"]
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                blocks = matching_blocks(tree, BOOK_TITLE, *details)
                self.assertTrue(blocks, f"Book entry missing one of {details}")
                research = by_id(tree, "research")
                self.assertIsNotNone(research)
                self.assertTrue(matching_blocks(research, BOOK_TITLE, *details), "Book is outside #research")
                statuses = [n.norm_text() for n in walk(blocks[0]) if n.has_class("status")]
                self.assertEqual(len(statuses), 1, f"Expected one .status on book: {statuses}")
                expected_status = "in production" if rel_path == "index.html" else "in produktion"
                self.assertIn(expected_status, statuses[0].lower())

    def test_iris_accepted_entry(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                needles = ("accepted", "IRIS 2027") if rel_path == "index.html" else ("angenommen", "IRIS 2027")
                blocks = matching_blocks(tree, IRIS_TITLE, *needles)
                self.assertTrue(blocks, f"IRIS entry lacks status/venue {needles}")
                if rel_path == "index.html":
                    self.assertTrue(any("25 February 2027" in b.norm_text() for b in blocks), "IRIS date must be 25 February 2027")
                else:
                    self.assertTrue(any(re.search(r"25\.\s*Februar\s+2027", b.norm_text()) for b in blocks), "German IRIS date must be 25. Februar 2027")

    def test_telfor_presented_and_proceedings_to_follow(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                blocks = matching_blocks(tree, TELFOR_TITLE, "Josephine Pfeiffer")
                self.assertTrue(blocks, "TELFOR entry with Josephine Pfeiffer not found")
                if rel_path == "index.html":
                    self.assertTrue(
                        any("presented" in b.norm_text().lower() and re.search(r"proceedings.{0,40}to follow|to follow.{0,40}proceedings", b.norm_text(), re.I) for b in blocks),
                        "TELFOR entry must say presented and IEEE proceedings to follow",
                    )
                else:
                    self.assertTrue(
                        any("proceedings folgen" in b.norm_text().lower() for b in blocks),
                        "German TELFOR entry must state Proceedings folgen",
                    )
                statuses = [n.norm_text() for n in walk(blocks[0]) if n.has_class("status")] if blocks else []
                self.assertEqual(len(statuses), 1, "TELFOR entry needs one .status element")

    def test_numbered_publications_are_only_the_published_theses(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                lists = [n for n in walk(tree) if n.has_class("publication-list")]
                self.assertEqual(len(lists), 1, "Expected exactly one .publication-list")
                numbered = [n for n in walk(lists[0]) if n.has_class("entry")]
                titles = [
                    [n.norm_text() for n in walk(entry) if n.has_class("entry-title")]
                    for entry in numbered
                ]
                self.assertEqual(titles, [[APSB_THESIS_TITLES[rel_path]], [TRADING_THESIS_TITLE]])

                for entry, en_label, de_pattern in zip(
                    numbered,
                    ("Master's thesis, University of Vienna.", "Master's thesis, FH Technikum Wien."),
                    (
                        r"^(?:Masterarbeit|Master's thesis)\s*[:,]\s*(?:Universität Wien|University of Vienna)\b",
                        r"^(?:Masterarbeit|Master's thesis)\s*[:,]\s*FH Technikum Wien\b",
                    ),
                ):
                    paragraphs = [n.norm_text() for n in walk(entry) if n.tag == "p"]
                    if rel_path == "index.html":
                        self.assertTrue(
                            any(text.startswith(en_label) for text in paragraphs),
                            f"No line starts with {en_label!r}: {paragraphs}",
                        )
                    else:
                        self.assertTrue(
                            any(re.search(de_pattern, text, re.I) for text in paragraphs),
                            f"No thesis metadata paragraph matches {de_pattern!r}: {paragraphs}",
                        )

                for title in (BOOK_TITLE, IRIS_TITLE, TELFOR_TITLE):
                    self.assertEqual(matching_blocks(lists[0], title), [], f"{title} listed as published")
                    blocks = matching_blocks(tree, title)
                    self.assertEqual(len(blocks), 1, f"Expected exactly one entry for {title}")
                    statuses = [n.norm_text() for n in walk(blocks[0]) if n.has_class("status")] if blocks else []
                    self.assertEqual(len(statuses), 1, f"Expected one .status for {title}")
                    self.assertTrue(statuses and statuses[0], f"Empty .status for {title}")

    def test_book_isbn_and_title_line_breaking(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                isbn_nodes = [n for n in walk(tree) if n.has_class("isbn")]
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

    def test_hyphenation_protects_headings_english_terms_and_names(self):
        self.assertEqual(
            css_declarations(without_at_rules(self.css_text), "h1").get("hyphens"), "none",
            "The soft hyphen in the German theses h1 must not act on desktop",
        )
        phone = [
            body for body in media_bodies(self.css_text, r"max-width\s*:\s*720px")
            if css_declarations(body, '[lang="de"]').get("hyphens") == "auto"
        ]
        self.assertEqual(len(phone), 1, "Expected one phone block with German hyphenation")
        for selector in ("h1", '[lang="en"]', '.research-summary [lang="de"]'):
            with self.subTest(selector=selector):
                self.assertEqual(css_declarations(phone[0], selector).get("hyphens"), "manual")

    def test_language_switch_border_uses_text_colour(self):
        self.assertEqual(
            css_declarations(self.css_text, ".lang-switch").get("border"), "1px solid var(--text)"
        )

    def test_current_roles_and_ai_course(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                experience = by_id(tree, "experience")
                self.assertIsNotNone(experience)
                base_checks = [
                    ("EUASTRA role", ("EUASTRA", "2026")),
                    ("Eviden role", ("Eviden", "2025")),
                    ("FH Technikum Wien role", ("FH Technikum", "2025")),
                    ("TGM role", ("TGM", "2025")),
                    ("City of Vienna role", ("MA 5", "2024")),
                    ("IBM role", ("IBM", "2023")),
                    ("Raiffeisen role", ("Raiffeisen", "2021")),
                ]
                if rel_path == "index.html":
                    base_checks[0] = ("EUASTRA role", ("EUASTRA", "March 2026", "present"))
                    base_checks[1] = ("Eviden role", ("Eviden", "Software Engineer", "May 2025", "present"))
                    base_checks[2] = ("FH Technikum Wien role", ("FH Technikum Wien", "September 2025", "present"))
                    base_checks[3] = ("TGM role", ("TGM", "September 2025", "present"))
                failures = []
                for label, needles in base_checks:
                    if not matching_blocks(experience, *needles):
                        failures.append(f"{label}: expected in #experience {needles}")

                course_blocks = matching_blocks(experience, AI_COURSE_TITLE)
                if not course_blocks:
                    failures.append(f"AI course not found in #experience: {AI_COURSE_TITLE}")
                elif not any(
                    re.search(r"\b3\s+ECTS\b", b.norm_text(), re.I)
                    and re.search(r"(summer (term|semester)|sommersemester)\s+2027", b.norm_text(), re.I)
                    for b in course_blocks
                ):
                    failures.append("AI course entry must specify 3 ECTS and summer term/Sommersemester 2027")
                self.assertEqual(failures, [])

    def test_teaching_award_and_certified_engineer(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                award_blocks = matching_blocks(tree, "Big Data", "2026")
                self.assertTrue(
                    any(re.search(r"teaching award|lehrpreis", b.norm_text(), re.I) for b in award_blocks),
                    "Missing 2026 Teaching Award / Lehrpreis for Big Data",
                )
                engineer_blocks = matching_blocks(tree, "IngG 2017", "September 2025")
                self.assertTrue(
                    any(re.search(r"certified engineer|ingenieur|zertifiziert", b.norm_text(), re.I) for b in engineer_blocks),
                    "Missing Certified Engineer (IngG 2017, September 2025) credential",
                )

    def test_programme_led_education_and_year_only_ph_dates(self):
        specs = [
            ("UZH doctorate", ("University of Zurich", "Universität Zürich"), "Dr. iur.", "law", "2026 – present"),
            ("PH Wien BEd", ("Pädagogische Hochschule Wien", "PH Wien"), "BEd", "secondary education", "2026 – present"),
            ("Vienna LL.M.", ("University of Vienna", "Universität Wien"), "LL.M.", "information and media law", "2024 – 2026"),
            ("Marconi MU2", ("Marconi",), "MU2", "computer science", "2023 – 2025"),
            ("FH MSc", ("FH Technikum",), "MSc", "software engineering", "2023 – 2025"),
            ("Iowa exchange", ("Iowa State",), None, "management information systems", "August 2022 – January 2023"),
            ("FH BSc", ("FH Technikum",), "BSc", "business informatics", "2021 – 2023"),
            ("HTL diploma", ("HTL Donaustadt",), "diploma", "computer science and software engineering", "2017 – 2021"),
        ]
        degree_prefixes = ("dr. iur.", "bed", "ll.m.", "mu2", "msc", "bsc", "diplom")

        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                is_en = rel_path == "index.html"
                _, _, tree = self.load_page(rel_path)
                edu = by_id(tree, "education")
                self.assertIsNotNone(edu, "Missing #education")
                failures = []
                found_entries = []
                for label, anchors, degree, en_programme, en_date in specs:
                    blocks = []
                    lookup_needles = (
                        [degree] if degree and label not in ("HTL diploma", "Iowa exchange") else []
                    )
                    for anchor in anchors:
                        blocks = matching_blocks(edu, anchor, *lookup_needles)
                        if blocks:
                            break
                    if not blocks:
                        failures.append(f"{label}: education entry not found")
                        continue
                    found_entries.append(blocks[0])
                    block = blocks[0]
                    block_text = block.norm_text()
                    if len(blocks) != 1:
                        failures.append(f"{label}: expected one matching entry, got {len(blocks)}")
                    if label in ("UZH doctorate", "PH Wien BEd"):
                        if is_en:
                            if en_date not in block_text:
                                failures.append(f"{label}: missing year-only range {en_date!r}")
                        elif not re.search(r"2026\s*(?:–|—|-)\s*heute|\bseit\s+2026\b", block_text, re.I):
                            failures.append(f"{label}: missing German year-only range '2026 – heute' or 'seit 2026'")
                    elif is_en and en_date not in block_text:
                        failures.append(f"{label}: missing date range {en_date!r}")

                    titles = [n.norm_text() for n in walk(block) if n.has_class("entry-title")]
                    if len(titles) != 1:
                        failures.append(f"{label}: expected one .entry-title, got {titles}")
                        continue
                    title = titles[0]
                    title_lower = title.lower()
                    if any(title_lower.startswith(prefix) for prefix in degree_prefixes):
                        failures.append(f"{label}: degree leads title {title!r}")

                    if degree:
                        if label == "HTL diploma":
                            title_degree_re = r"\bdiplom"
                            note_pattern = (
                                r"\bdiploma\b(?![-\s]+(?:project|thesis)\b)"
                                if is_en
                                else r"\bdiplom(?!projekt|arbeit)\w*\b"
                            )
                        else:
                            title_degree_re = rf"(?<!\w){re.escape(degree.lower())}(?!\w)"
                            note_pattern = title_degree_re
                        if re.search(title_degree_re, title_lower):
                            failures.append(f"{label}: degree note is still inside .entry-title {title!r}")
                        note_found = any(
                            not node.has_class("entry-title")
                            and re.search(note_pattern, node.norm_text(), re.I)
                            for node in walk(block)
                        )
                        if not note_found:
                            failures.append(f"{label}: secondary degree note {degree!r} missing outside title/project text")

                    if is_en and not title_lower.startswith(en_programme):
                        failures.append(f"{label}: title does not lead with programme {en_programme!r}: {title!r}")

                if len(set(found_entries)) != 8:
                    failures.append(f"Expected eight distinct programme entries, matched {len(set(found_entries))}")
                ph_blocks = []
                for anchor in ("Pädagogische Hochschule Wien", "PH Wien"):
                    ph_blocks = matching_blocks(edu, anchor, "BEd")
                    if ph_blocks:
                        break
                ph_range_ok = (
                    any("2026 – present" in b.norm_text() for b in ph_blocks)
                    if is_en
                    else any(re.search(r"2026\s*(?:–|—|-)\s*heute|\bseit\s+2026\b", b.norm_text(), re.I) for b in ph_blocks)
                )
                if not ph_blocks or not ph_range_ok:
                    expected_label = "2026 – present" if is_en else "2026 – heute or seit 2026"
                    failures.append(f"PH Wien must use year-only range {expected_label}")
                if ph_blocks and any(re.search(r"october|oktober|\bokt\.?\b", b.norm_text(), re.I) for b in ph_blocks):
                    failures.append("PH Wien still prints October/Oktober/Okt")
                self.assertEqual(failures, [])

    def test_wzri_uses_year_only_2026_present(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                personal = by_id(tree, "personal")
                self.assertIsNotNone(personal)
                paragraphs = [
                    n.norm_text() for n in walk(personal)
                    if n.tag == "p" and ("WZRI" in n.norm_text() or "ICANN" in n.norm_text())
                ]
                self.assertTrue(paragraphs, "No Personal prose paragraph covers WZRI/ICANN")
                if rel_path == "index.html":
                    has_range = any("2026 – present" in p for p in paragraphs)
                    expected_label = "2026 – present"
                else:
                    has_range = any(
                        re.search(r"2026\s*(?:–|—|-)\s*heute|\bseit\s+2026\b", p, re.I)
                        for p in paragraphs
                    )
                    expected_label = "2026 – heute or seit 2026"
                self.assertTrue(has_range, f"WZRI/ICANN lacks year-only range {expected_label}: {paragraphs}")
                self.assertFalse(
                    any(re.search(r"october|oktober|\bokt\.?\b", p, re.I) for p in paragraphs),
                    "WZRI paragraph still contains October/Okt",
                )

    def test_education_lookup_distinguishes_duplicate_institutions(self):
        edu = parse_html(
            '<section id="education">'
            '<div class="entry"><h3 class="entry-title">Software Engineering</h3>'
            '<p>MSc at FH Technikum Wien, 2023 – 2025</p></div>'
            '<div class="entry"><h3 class="entry-title">Business Informatics</h3>'
            '<p>BSc at FH Technikum Wien, 2021 – 2023</p></div>'
            '</section>'
        )
        self.assertEqual(len(matching_blocks(edu, "FH Technikum")), 2)
        msc = matching_blocks(edu, "FH Technikum", "MSc")
        bsc = matching_blocks(edu, "FH Technikum", "BSc")
        self.assertEqual(len(msc), 1)
        self.assertEqual(len(bsc), 1)
        self.assertIsNot(msc[0], bsc[0])

    def test_inline_education_honours(self):
        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                is_en = rel_path == "index.html"
                _, _, tree = self.load_page(rel_path)
                edu = by_id(tree, "education")
                self.assertIsNotNone(edu)
                failures = []

                msc_blocks = matching_blocks(edu, "MSc", "Software Engineering")
                honour_cue = r"excellence scholarship" if is_en else r"excellence|stipendium|auszeichnung|scholarship"
                msc_month = r"December 2025" if is_en else r"(?:Dezember|December)\s+2025"
                if not any(
                    re.search(msc_month, b.norm_text(), re.I) and re.search(honour_cue, b.norm_text(), re.I)
                    for b in msc_blocks
                ):
                    failures.append("FH MSc Excellence Scholarship (December 2025) missing from MSc entry in #education")

                iowa_blocks = matching_blocks(edu, "Iowa State", "2022")
                iowa_term = r"Fall 2022" if is_en else r"(?:Fall|Herbst)\s+2022"
                iowa_issue = r"January 2023" if is_en else r"(?:Januar|Jänner|January)\s+2023"
                if not any(
                    re.search(iowa_term, b.norm_text(), re.I)
                    and re.search(iowa_issue, b.norm_text(), re.I)
                    and "dean's list" in b.norm_text().lower()
                    for b in iowa_blocks
                ):
                    failures.append("Iowa State Fall 2022 Dean's List (issued January 2023) missing from Iowa entry in #education")

                bsc_blocks = [
                    b for b in matching_blocks(edu, "BSc")
                    if re.search(r"wirtschaftsinformatik|business informatics", b.norm_text(), re.I)
                ]
                if not any(
                    "november 2022" in b.norm_text().lower() and re.search(honour_cue, b.norm_text(), re.I)
                    for b in bsc_blocks
                ):
                    failures.append("FH BSc Excellence Scholarship (November 2022) missing from BSc entry in #education")

                htl_blocks = [
                    b for b in matching_blocks(edu, "HTL Donaustadt")
                    if ("1.0" in b.norm_text() if is_en else re.search(r"1[.,]0", b.norm_text()))
                ]
                month_pattern = r"June 2021" if is_en else r"(?:Juni|June)\s+2021"
                distinction_pattern = r"distinguished|distinction" if is_en else r"ausgezeichnet|auszeichnung|distinction|höchste|bestnote"
                if not any(
                    re.search(month_pattern, b.norm_text(), re.I)
                    and re.search(distinction_pattern, b.norm_text(), re.I)
                    for b in htl_blocks
                ):
                    failures.append("HTL distinguished graduation (June/Juni 2021, GPA 1.0/1,0) missing from #education")
                self.assertEqual(failures, [])

    def test_public_cve_allowlist(self):
        found = deliverable_matches(r"\bCVE-\d{4}-\d{4,}\b")
        self.assertEqual(
            found,
            ALLOWED_CVES,
            f"Public CVE identifiers must be exactly {sorted(ALLOWED_CVES)}; found {sorted(found)}",
        )

    def test_public_ghsa_allowlist(self):
        found = deliverable_matches(r"\bGHSA(?:-[0-9a-z]{4}){3}\b")
        self.assertEqual(
            found,
            ALLOWED_GHSAS,
            f"Public GHSA identifiers must be exactly {sorted(ALLOWED_GHSAS)}; found {sorted(found)}",
        )

    def test_security_disclosures_links_and_unlinked_jboss_status(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path, check="no JBoss link"):
                _, _, tree = self.load_page(rel_path)
                jboss_links = []
                for node in walk(tree):
                    if node.tag != "a":
                        continue
                    text, href = node.norm_text(), node.attrs.get("href", "")
                    if any(token in (text + " " + href).lower() for token in ("94435", "jboss", "undertow")):
                        jboss_links.append((text, href))
                self.assertEqual(jboss_links, [], f"{rel_path} contains a JBoss/Undertow/94435 link")

        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                experience = by_id(tree, "experience")
                self.assertIsNotNone(experience, f"{rel_path} lacks #experience")

                def in_experience(node):
                    current = node
                    while current is not None:
                        if current is experience:
                            return True
                        current = current.parent
                    return False

                cve_blocks = matching_blocks(tree, "CVE-2026-55458")
                caddy_blocks = [b for b in cve_blocks if "caddy" in b.norm_text().lower()]
                self.assertTrue(caddy_blocks, "CVE-2026-55458 Caddy entry missing")
                self.assertTrue(
                    caddy_blocks and all(in_experience(b) for b in caddy_blocks),
                    "Caddy security disclosure must sit inside #experience",
                )
                self.assertNotRegex(caddy_blocks[0].norm_text(), r"(?i)\bpending\b")
                caddy_hrefs = [n.attrs.get("href", "") for n in walk(caddy_blocks[0]) if n.tag == "a"]
                self.assertTrue(
                    any("ghsa-8qx7-j2v2-x6q5" in h.lower() for h in caddy_hrefs),
                    f"Caddy entry does not link its GHSA: {caddy_hrefs}",
                )

                accounts_blocks = matching_blocks(tree, "CVE-2026-16743")
                self.assertTrue(accounts_blocks, "CVE-2026-16743 entry missing")
                self.assertTrue(
                    accounts_blocks and all(in_experience(b) for b in accounts_blocks),
                    "CVE-2026-16743 security disclosure must sit inside #experience",
                )
                account_hrefs = [n.attrs.get("href", "") for b in accounts_blocks for n in walk(b) if n.tag == "a"]
                self.assertTrue(
                    any("access.redhat.com" in h and "16743" in h for h in account_hrefs),
                    f"CVE-2026-16743 loses its checked Red Hat link: {account_hrefs}",
                )

                jboss_blocks = matching_blocks(tree, "CVE-2026-94435")
                self.assertEqual(len(jboss_blocks), 1, f"Expected one JBoss/Undertow CVE block, got {len(jboss_blocks)}")
                if jboss_blocks:
                    block = jboss_blocks[0]
                    self.assertTrue(in_experience(block), "JBoss/Undertow disclosure must sit inside #experience")
                    text = block.norm_text()
                    self.assertEqual(text, JBOSS_DISCLOSURE_TEXTS[rel_path], "JBoss disclosure text changed")
                    self.assertEqual([n for n in walk(block) if n.tag == "a"], [], "Unpublished JBoss CVE must have no link")
                    ancestor = block.parent
                    while ancestor is not None:
                        self.assertNotEqual(ancestor.tag, "a", "Unpublished JBoss CVE must not sit inside a link")
                        ancestor = ancestor.parent

    def test_no_git_for_law_hyperlink(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                hrefs = [n.attrs.get("href", "") for n in walk(tree) if n.tag == "a"]
                offending = [h for h in hrefs if "git-for-law.at" in h.lower()]
                self.assertEqual(offending, [], f"git-for-law.at hyperlinks are not allowed: {offending}")

    def test_local_file_references_resolve(self):
        missing = []
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                page_path, _, tree = self.load_page(rel_path)
                page_missing = []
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
                        target = local_target_path(page_path, ref)
                        if not target.is_file():
                            page_missing.append(f"{ref} -> {target}")
                self.assertEqual(page_missing, [], f"Unresolved local references: {page_missing}")
        for url in css_urls(self.css_text):
            if is_local_ref(url):
                target = (self.css_path.parent / unquote(urlsplit(url).path)).resolve()
                if not target.is_file():
                    missing.append(f"style.css: url({url}) -> {target}")
        self.assertEqual(missing, [], f"Unresolved CSS references: {missing}")

    def test_image_alt_and_blank_target_noopener(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                problems = []
                for node in walk(tree):
                    if node.tag == "img" and not node.attrs.get("alt", "").strip():
                        problems.append(f"<img src={node.attrs.get('src')!r}> lacks nonempty alt")
                    if node.attrs.get("target", "").lower() == "_blank":
                        rel_tokens = node.attrs.get("rel", "").lower().split()
                        if "noopener" not in rel_tokens:
                            problems.append(f"target=_blank without rel noopener: {node.attrs}")
                self.assertEqual(problems, [])

    def test_theses_student_names_and_noindex(self):
        for rel_path in ("theses.html", "de/theses.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                page_text = tree.norm_text()
                missing = [name for name in STUDENT_NAMES if name not in page_text]
                self.assertEqual(missing, [], f"Missing advised-theses student names: {missing}")
                robots_meta = meta_content(tree, "robots") or ""
                self.assertIn("noindex", robots_meta.lower(), f"{rel_path} must keep meta robots noindex")

    def test_theses_german_titles_lang_de(self):
        for rel_path in ("theses.html", "de/theses.html"):
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                title_nodes = [n for n in walk(tree) if n.has_class("entry-title")]
                unmarked = []
                for title in GERMAN_THESIS_TITLES:
                    nodes = [n for n in title_nodes if norm(title) in n.norm_text()]
                    if not nodes or not any(has_lang(n, "de") for n in nodes):
                        unmarked.append(title)
                self.assertEqual(unmarked, [], f"German thesis titles not marked lang=de: {unmarked}")

    def test_german_theses_english_titles_lang_en(self):
        _, _, tree = self.load_page("de/theses.html")
        title_nodes = [n for n in walk(tree) if n.has_class("entry-title")]
        unmarked = []
        for title in ENGLISH_THESIS_TITLES:
            nodes = [n for n in title_nodes if n.norm_text() == title]
            if not nodes or not any(has_lang(n, "en") for n in nodes):
                unmarked.append(title)
        self.assertEqual(unmarked, [], f"English thesis titles on German page not marked lang=en: {unmarked}")

    def test_robots_does_not_disallow_theses(self):
        for path in ("/theses.html", "/de/theses.html"):
            blocked = disallowed_for_all(self.robots_text, path)
            self.assertEqual(blocked, [], f"robots.txt disallows {path} via rules {blocked}")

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
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, html, _ = self.load_page(rel_path)
                self.assertNotIn("fonts.googleapis.com", html.lower(), f"{rel_path} references Google Fonts CSS")
                self.assertNotIn("fonts.gstatic.com", html.lower(), f"{rel_path} references Google Fonts static host")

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

    def test_green_portrait_local_webp_and_og_png_retained(self):
        expected_webp = (ROOT / GREEN_PORTRAIT_WEBP).resolve()
        self.assertTrue(expected_webp.is_file(), f"Missing local green portrait {GREEN_PORTRAIT_WEBP}")
        webp_data = expected_webp.read_bytes() if expected_webp.is_file() else b""
        try:
            actual_size = webp_size(webp_data)
        except ValueError as exc:
            self.fail(f"Green portrait is not a valid WebP: {exc}")

        for rel_path in ("index.html", "de/index.html"):
            with self.subTest(page=rel_path):
                page_path, _, tree = self.load_page(rel_path)
                portraits = [n for n in walk(tree) if n.tag == "img" and n.has_class("portrait")]
                self.assertEqual(len(portraits), 1, "Expected exactly one portrait image")
                src = portraits[0].attrs.get("src", "")
                self.assertEqual(
                    local_target_path(page_path, src) if src else None,
                    expected_webp,
                    f"Portrait must use green-background WebP, not {src}",
                )
                declared = (int(portraits[0].attrs.get("width", 0)), int(portraits[0].attrs.get("height", 0)))
                self.assertEqual(declared, actual_size, "width/height differ from the WebP file")
                self.assertNotEqual(actual_size[0], actual_size[1], "Green portrait must be non-square")
                self.assertGreater(max(actual_size), 320, "Green portrait longer side must exceed 320px")

                og_images = [
                    n.attrs.get("content", "")
                    for n in walk(tree)
                    if n.tag == "meta" and n.attrs.get("property", "").lower() == "og:image"
                ]
                self.assertTrue(
                    og_images and all(u.endswith("index_files/Img_RAMA.png") for u in og_images),
                    f"Existing PNG must remain og:image: {og_images}",
                )
        png_path = ROOT / "index_files" / "Img_RAMA.png"
        self.assertTrue(png_path.is_file(), "The source PNG (og:image) must be kept")
        if png_path.is_file() and expected_webp.is_file():
            self.assertLess(expected_webp.stat().st_size, png_path.stat().st_size, "WebP should be optimized below PNG size")

    def test_no_external_runtime_requests_or_scripts(self):
        for rel_path in PUBLIC_PAGES:
            with self.subTest(page=rel_path):
                _, _, tree = self.load_page(rel_path)
                external = []
                for node in walk(tree):
                    refs = [node.attrs.get("src", "")]
                    if node.tag == "link":
                        rel_tokens = node.attrs.get("rel", "").lower().split()
                        if "canonical" not in rel_tokens and "alternate" not in rel_tokens:
                            refs.append(node.attrs.get("href", ""))
                    external.extend(f"{rel_path}: {r}" for r in refs if r and not is_local_ref(r.strip()))
                    if node.tag == "script":
                        external.append(f"{rel_path}: <script> element (site must use no JavaScript)")
                self.assertEqual(external, [])
        css_external = [u for u in css_urls(self.css_text) if not is_local_ref(u)]
        self.assertEqual(css_external, [], f"External CSS url() references: {css_external}")
        self.assertIsNone(re.search(r"@import\b", self.css_text, re.I), "Stylesheet must not use @import")

    def test_text_colors_meet_light_theme_and_wcag_aa_contrast(self):
        clean_css = re.sub(r"/\*.*?\*/", "", self.css_text, flags=re.S)
        failures = []
        if re.search(r"prefers-color-scheme\s*:\s*dark\b", clean_css, re.I):
            failures.append("Stylesheet must not declare prefers-color-scheme: dark variants")

        non_print_css = without_print_media(self.css_text)
        non_print_roots = re.findall(r":root\s*\{([^{}]*)\}", non_print_css, re.I)
        if not non_print_roots:
            failures.append("Stylesheet has no non-print :root block")

        screen = {}
        for block in non_print_roots:
            for name, value in re.findall(r"--([\w-]+)\s*:\s*([^;}]+)", block):
                screen[name] = value.strip().lower()
        required = ("page", "surface", "text", "muted", "accent")
        missing = [name for name in required if name not in screen]
        if missing:
            failures.append(f"Missing non-print :root colour variables: {missing}")

        if not missing:
            try:
                if relative_luminance(screen["page"]) <= 0.8:
                    failures.append(f"Screen --page is not a light paper background (luminance {relative_luminance(screen['page']):.3f})")
                if relative_luminance(screen["surface"]) <= 0.7:
                    failures.append(f"Screen --surface is not light (luminance {relative_luminance(screen['surface']):.3f})")
                if relative_luminance(screen["text"]) >= 0.2:
                    failures.append("Screen --text is not dark ink")
            except ValueError as exc:
                failures.append(str(exc))

        for block in non_print_roots:
            block_vars = {
                name: value.strip().lower()
                for name, value in re.findall(r"--([\w-]+)\s*:\s*([^;}]+)", block)
            }
            for name, limit, must_be_above in (("page", 0.8, True), ("surface", 0.7, True), ("text", 0.2, False)):
                if name not in block_vars:
                    continue
                try:
                    luminance = relative_luminance(block_vars[name])
                    if (must_be_above and luminance <= limit) or (not must_be_above and luminance >= limit):
                        failures.append(f"Non-print :root --{name}={block_vars[name]} has non-light luminance {luminance:.3f}")
                except ValueError as exc:
                    failures.append(str(exc))

        if not any(re.search(r"(?<![\w-])color-scheme\s*:\s*light\b", block, re.I) for block in non_print_roots):
            failures.append("A non-print :root must declare color-scheme: light")
        if re.search(r"(?<![\w-])color-scheme\s*:\s*dark\b", non_print_css, re.I):
            failures.append("Non-print CSS still declares color-scheme: dark")

        if not missing:
            printed = dict(screen)
            for prelude, body in css_at_rules(self.css_text):
                if is_print_only_media(prelude):
                    printed.update(root_block_variables(body))
            try:
                if relative_luminance(printed["page"]) <= 0.8:
                    failures.append("Print --page colour is not light")
                for medium, palette in (("screen", screen), ("print", printed)):
                    for foreground in ("text", "muted", "accent"):
                        for background in ("page", "surface"):
                            ratio = contrast_ratio(palette[foreground], palette[background])
                            if ratio < AA_NORMAL_TEXT:
                                failures.append(f"{medium}: --{foreground} on --{background} is {ratio:.2f}:1")
            except ValueError as exc:
                failures.append(str(exc))

        for selectors, body in re.findall(r"([^{};]+)\{([^{}]*)\}", non_print_css):
            for value in re.findall(r"(?:background-color|background)\s*:\s*([^;}]+)", body, re.I):
                without_urls = re.sub(r"url\([^)]*\)", "", value, flags=re.I)
                for hex_color in re.findall(r"#[0-9a-fA-F]{6}(?![0-9a-fA-F])|#[0-9a-fA-F]{3}(?![0-9a-fA-F])", without_urls):
                    luminance = relative_luminance(hex_color)
                    if luminance <= 0.7:
                        failures.append(
                            f"Non-print rule {selectors.strip()!r} uses dark hardcoded background {hex_color} (luminance {luminance:.3f})"
                        )

        body_rule = re.search(r"(?:^|\})\s*body\s*\{([^}]*)\}", non_print_css)
        if body_rule is None:
            failures.append("Missing body rule")
        else:
            if not re.search(r"background(?:-color)?\s*:\s*var\(--page\)", body_rule.group(1)):
                failures.append("body background does not use var(--page)")
            if not re.search(r"(?<![\w-])color\s*:\s*var\(--text\)", body_rule.group(1)):
                failures.append("body text colour does not use var(--text)")
        self.assertEqual(failures, [])

    def test_stylesheet_phone_breakpoints_and_reduced_motion(self):
        rules = css_at_rules(self.css_text)
        media_preludes = [p.lower() for p, _ in rules if p.lower().startswith("@media")]
        max_widths = []
        for p in media_preludes:
            for m in re.finditer(r"max-width\s*:\s*(\d+(?:\.\d+)?)\s*px", p):
                max_widths.append(float(m.group(1)))
        self.assertTrue(any(w <= 720 for w in max_widths), "Missing phone max-width breakpoint <= 720px")
        self.assertTrue(any(w <= 480 for w in max_widths), "Missing narrow phone max-width breakpoint <= 480px")
        reduced = media_bodies(self.css_text, r"prefers-reduced-motion\s*:\s*reduce")
        self.assertTrue(reduced, "Missing @media (prefers-reduced-motion: reduce) block")
        self.assertTrue(
            any(css_declarations(body, ".cursor::after").get("animation") == "none" for body in reduced),
            "Reduced motion must set .cursor::after { animation: none; }",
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
