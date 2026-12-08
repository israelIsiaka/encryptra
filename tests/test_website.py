"""The website's Content-Security-Policy lets only the page's own scripts run, listed by their hash.

Edit a <script> in docs/index.html and this test fails with the new policy to paste into the page."""

import base64
import hashlib
import re
from pathlib import Path

PAGE = Path(__file__).parent.parent / "docs" / "index.html"


def expected_policy(html: str) -> str:
    hashes = " ".join(f"'sha256-{base64.b64encode(hashlib.sha256(s.encode()).digest()).decode()}'"
                      for s in re.findall(r"<script>(.*?)</script>", html, re.S))
    return ("default-src 'self'; script-src " + hashes + "; style-src 'self' 'unsafe-inline'; "
            "img-src 'self' data:; media-src 'self'; connect-src https://api.github.com; "
            "object-src 'none'; base-uri 'none'; form-action 'none'")


def test_page_policy_lists_every_script():
    html = PAGE.read_text(encoding="utf-8")
    found = re.search(r'<meta http-equiv="Content-Security-Policy" content="([^"]*)">', html)
    assert found, "docs/index.html has no Content-Security-Policy"
    assert found.group(1) == expected_policy(html), "Put this in the page's CSP meta tag:\n" + expected_policy(html)
    assert html.index("Content-Security-Policy") < html.index("<script>"), "the policy must come before any script"
    assert not re.search(r"<script[^>]+src=|\son[a-z]+=", html), "scripts from other sites and onclick= are blocked"
