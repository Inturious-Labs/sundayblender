#!/Users/zire/.venvs/tsb/bin/python
"""
Final audit for Sunday Blender article before git push.
Checks HTML output, RSS feeds, and Twitter card metadata.

Usage: Run from within the article folder (content/posts/YYYY/MMDD/)
       tsb-audit-final
"""

import sys
import re
import shutil
import subprocess
import tempfile
from pathlib import Path
from datetime import datetime

# Colors for terminal output
RED = '\033[0;31m'
GREEN = '\033[0;32m'
YELLOW = '\033[1;33m'
BLUE = '\033[0;34m'
NC = '\033[0m'


def get_repo_root():
    """Find the repo root by looking for hugo.toml."""
    cwd = Path.cwd()
    for parent in [cwd] + list(cwd.parents):
        if (parent / "hugo.toml").exists():
            return parent
    return None


def build_site(repo_root):
    """Build the site into a throwaway directory with --buildFuture.

    public/ is only a fallback, because two of its usual states make this audit
    report failures that are not real:

    - An issue is dated the coming Sunday, and Hugo drops future-dated pages
      unless --buildFuture is passed. A plain `hugo` run leaves public/index.xml
      without the very article being audited, so the RSS check cries wolf.
    - `--minify` strips quotes from attribute values (name=twitter:card,
      rel=canonical), so the HTML checks parse tags below instead of matching
      fixed quoted strings.

    Returns the build directory, or None when Hugo is missing or fails.
    """
    hugo = shutil.which("hugo")
    if not hugo:
        return None

    build_dir = Path(tempfile.mkdtemp(prefix="tsb-audit-"))
    try:
        result = subprocess.run(
            [hugo, "--buildFuture", "--quiet", "--destination", str(build_dir)],
            cwd=str(repo_root), capture_output=True, text=True, timeout=600,
        )
    except (subprocess.TimeoutExpired, OSError):
        shutil.rmtree(build_dir, ignore_errors=True)
        return None

    if result.returncode != 0:
        shutil.rmtree(build_dir, ignore_errors=True)
        return None
    return build_dir


# Attributes are read per tag rather than matched as fixed strings, so values
# may be quoted, single-quoted, or bare the way Hugo's --minify leaves them.
_TAG_RE = re.compile(
    r'<(meta|link)\b((?:\s+[\w:-]+=(?:"[^"]*"|\'[^\']*\'|[^\s">]+))*)', re.IGNORECASE)
_ATTR_RE = re.compile(r'([\w:-]+)=(?:"([^"]*)"|\'([^\']*)\'|([^\s">]+))')


def _tags(content, kind):
    """Yield {attr: value} for every <meta> or <link> tag in content."""
    for match in _TAG_RE.finditer(content):
        if match.group(1).lower() != kind:
            continue
        attrs = {}
        for attr in _ATTR_RE.finditer(match.group(2)):
            value = next((group for group in attr.groups()[1:] if group is not None), "")
            attrs.setdefault(attr.group(1).lower(), value)
        yield attrs


def meta_content(content, name):
    """The content= of the <meta> whose name or property is `name`, else None."""
    for attrs in _tags(content, "meta"):
        if attrs.get("name") == name or attrs.get("property") == name:
            return attrs.get("content")
    return None


def link_href(content, rel):
    """The href= of the <link> whose rel is `rel`, else None."""
    for attrs in _tags(content, "link"):
        if attrs.get("rel") == rel:
            return attrs.get("href")
    return None


def parse_frontmatter(content):
    """Parse frontmatter from markdown content."""
    if not content.startswith('---'):
        return None
    parts = content.split('---', 2)
    if len(parts) < 3:
        return None
    return parts[1]


def extract_field(frontmatter, field):
    """Extract a field value from frontmatter."""
    pattern = rf'^{field}:\s*["\']?(.*?)["\']?\s*$'
    match = re.search(pattern, frontmatter, re.MULTILINE)
    if match:
        return match.group(1).strip()
    return ""


def check_seo_length(frontmatter, errors, warnings, passed):
    """Check title and description length for SEO."""
    title = extract_field(frontmatter, 'title')
    description = extract_field(frontmatter, 'description')

    if title:
        if len(title) > 70:
            errors.append(f"Title exceeds 70 chars ({len(title)} chars)")
        else:
            passed.append(f"Title length OK ({len(title)}/70 chars)")
    else:
        errors.append("Title not found in frontmatter")

    if description:
        if len(description) > 155:
            errors.append(f"Meta description exceeds 155 chars ({len(description)} chars)")
        else:
            passed.append(f"Meta description length OK ({len(description)}/155 chars)")
    else:
        warnings.append("Description not found in frontmatter")


def check_slug_length(frontmatter, errors, warnings, passed):
    """Check slug length for SEO (max 60 chars)."""
    slug = extract_field(frontmatter, 'slug')
    if slug:
        if len(slug) > 60:
            errors.append(f"Slug exceeds 60 chars ({len(slug)} chars)")
        else:
            passed.append(f"Slug length OK ({len(slug)}/60 chars)")
    else:
        errors.append("Slug not found in frontmatter")


def check_hero_alt_text(frontmatter, errors, warnings, passed):
    """Check hero image has alt text."""
    # Look for featured_image_alt or images_alt in frontmatter
    alt_match = re.search(r'featured_image_alt:\s*["\']?(.+?)["\']?\s*$', frontmatter, re.MULTILINE)
    if alt_match and alt_match.group(1).strip():
        passed.append("Hero image alt text is set")
    else:
        warnings.append("Hero image alt text not set (add featured_image_alt field)")


def check_html_seo(html_path, errors, warnings, passed):
    """Check canonical URL, og:title/description lengths, and H1 count in HTML."""
    if not html_path.exists():
        return

    content = html_path.read_text()

    # Check canonical URL
    if link_href(content, 'canonical'):
        passed.append("Canonical URL is set")
    else:
        errors.append("Canonical URL not found")

    # Check og:title length (max 60 chars)
    og_title = meta_content(content, 'og:title')
    if og_title is not None:
        if len(og_title) > 60:
            warnings.append(f"og:title exceeds 60 chars ({len(og_title)} chars)")
        else:
            passed.append(f"og:title length OK ({len(og_title)}/60 chars)")
    else:
        warnings.append("og:title meta tag not found")

    # Check og:description length (max 200 chars)
    og_desc = meta_content(content, 'og:description')
    if og_desc is not None:
        if len(og_desc) > 200:
            warnings.append(f"og:description exceeds 200 chars ({len(og_desc)} chars)")
        else:
            passed.append(f"og:description length OK ({len(og_desc)}/200 chars)")
    else:
        warnings.append("og:description meta tag not found")

    # Check H1 count (should be exactly 1)
    h1_matches = re.findall(r'<h1[^>]*>', content)
    if len(h1_matches) == 0:
        warnings.append("No H1 tag found (consider adding one for SEO)")
    elif len(h1_matches) > 1:
        warnings.append(f"Multiple H1 tags found ({len(h1_matches)}) - should be exactly 1")
    else:
        passed.append("H1 tag count OK (1)")


# A link to an issue page: either absolute on our domain, or site-relative
# right after "](" or "href=". Other sites' /p/ paths (e.g. Substack) don't match.
ISSUE_LINK_RE = re.compile(
    r'(?:https?://weekly\.sundayblender\.com|(?<=\]\()|(?<=href=")|(?<=href=\'))'
    r'/p/[A-Za-z0-9_-]+/?(?![\w./-])'
)


def check_issue_link_slashes(content, errors, warnings, passed):
    """Check every link to an issue page ends with '/'.

    /p/slug and /p/slug/ are the same page; the slash form is the canonical
    one, and the other only reaches it through a redirect.
    """
    links = 0
    for line_no, line in enumerate(content.splitlines(), 1):
        for match in ISSUE_LINK_RE.finditer(line):
            links += 1
            url = match.group(0)
            if not url.endswith('/'):
                errors.append(f"Line {line_no}: issue link missing trailing slash: {url} → {url}/")
    if links and not any("issue link missing trailing slash" in e for e in errors):
        passed.append(f"All {links} issue links end with a trailing slash")


def check_draft_status(frontmatter, errors, warnings, passed):
    """Check draft is set to false."""
    draft_match = re.search(r'^draft:\s*(true|false)', frontmatter, re.MULTILINE)
    if draft_match:
        if draft_match.group(1) == 'true':
            errors.append("draft is still 'true' - change to 'false' before publishing")
        else:
            passed.append("draft is set to 'false'")
    else:
        warnings.append("draft field not found in frontmatter")


def check_twitter_card(html_path, errors, warnings, passed):
    """Check Twitter card meta tags in HTML."""
    if not html_path.exists():
        errors.append(f"HTML file not found: {html_path}")
        return

    content = html_path.read_text()

    # Check for twitter:card meta tag
    card_type = meta_content(content, 'twitter:card')
    if card_type is not None:
        if card_type != 'summary_large_image':
            warnings.append(f"Twitter card is '{card_type}', expected 'summary_large_image'")
        else:
            passed.append("Twitter card is 'summary_large_image'")
    else:
        errors.append("Twitter card meta tag not found")

    # Check for twitter:image meta tag
    image_url = meta_content(content, 'twitter:image')
    if image_url is not None:
        if not image_url or image_url == '':
            errors.append("Twitter image URL is empty")
        else:
            passed.append("Twitter image URL is set")
    else:
        errors.append("Twitter image meta tag not found")

    # Check og:image as well
    if meta_content(content, 'og:image') is None:
        warnings.append("og:image meta tag not found")
    else:
        passed.append("og:image meta tag is set")


def check_main_rss(html_root, slug, date_str, errors, warnings, passed):
    """Check main RSS feed includes the article."""
    rss_path = html_root / "index.xml"

    if not rss_path.exists():
        errors.append("Main RSS feed (index.xml) not found - run 'hugo' first")
        return

    content = rss_path.read_text()

    # Check if the article slug appears in the RSS
    if slug and slug not in content:
        errors.append(f"Article '{slug}' not found in main RSS feed")
    else:
        passed.append("Article found in main RSS feed")
        # Also check the date
        if date_str and date_str in content:
            passed.append("Article date found in RSS feed")
        else:
            warnings.append("Article date not found in RSS - may be expected if date format differs")


def check_pdf_exists(cwd, date_str, errors, warnings, passed):
    """Check PDF file exists."""
    pdf_files = list(cwd.glob("*.pdf"))
    if not pdf_files:
        errors.append("No PDF file found in article folder")
    else:
        passed.append(f"PDF file found: {pdf_files[0].name}")


def check_mp3_exists(cwd, date_str, errors, warnings, passed):
    """Check MP3 file exists."""
    mp3_filename = f"{date_str}-podcast.mp3"
    mp3_path = cwd / mp3_filename

    if not mp3_path.exists():
        errors.append(f"MP3 file not found: {mp3_filename}")
    else:
        passed.append(f"MP3 file found: {mp3_filename}")


def check_media_archived(cwd, date_str, errors, warnings, passed):
    """Check the issue's PDF, MP3, and MP4 are archived on Crestfall."""
    sys.path.insert(0, str(Path(__file__).resolve().parent))
    import archive_media as am

    media = am.media_for(cwd, date_str)
    local = {path.name: path.stat().st_size for path in media.values() if path}
    if len(local) < len(media):
        missing = [kind for kind, path in media.items() if path is None]
        errors.append(f"Can't archive yet - missing {', '.join(missing)} (see tsb-archive-media)")
        return

    result = am.ssh(f"cd '{am.NAS_ROOT}/{date_str}' 2>/dev/null && stat -c '%s %n' *")
    if result.returncode == 255:
        warnings.append(f"Couldn't reach {am.NAS_HOST} to confirm the media archive")
        return
    remote = {}
    for line in result.stdout.splitlines():
        size, _, name = line.partition(" ")
        remote[name] = int(size)
    not_archived = [name for name, size in local.items() if remote.get(name) != size]
    if not_archived:
        errors.append(f"Media not archived on {am.NAS_HOST}: {', '.join(not_archived)} - run tsb-archive-media")
    else:
        passed.append(f"PDF, MP3, and MP4 archived on {am.NAS_HOST}")


def check_podcast_frontmatter(frontmatter, errors, warnings, passed):
    """Check podcast section in frontmatter is properly configured."""
    if 'podcast:' not in frontmatter:
        errors.append("podcast section not found in frontmatter")
        return

    # Check enabled
    enabled_match = re.search(r'enabled:\s*(true|false)', frontmatter)
    if enabled_match:
        if enabled_match.group(1) != 'true':
            errors.append("podcast.enabled is not 'true'")
        else:
            passed.append("podcast.enabled is 'true'")
    else:
        errors.append("podcast.enabled field not found")

    # Check duration
    duration_match = re.search(r'duration:\s*(\d+)', frontmatter)
    if duration_match:
        duration = int(duration_match.group(1))
        if duration == 0:
            errors.append("podcast.duration is 0 - run tsb-make-podcast")
        else:
            passed.append(f"podcast.duration is set ({duration}s)")
    else:
        errors.append("podcast.duration not found")

    # Check filesize
    filesize_match = re.search(r'filesize:\s*(\d+)', frontmatter)
    if filesize_match:
        filesize = int(filesize_match.group(1))
        if filesize == 0:
            errors.append("podcast.filesize is 0 - run tsb-make-podcast")
        else:
            passed.append(f"podcast.filesize is set ({filesize} bytes)")
    else:
        errors.append("podcast.filesize not found")


def check_hero_image_in_html(html_path, errors, warnings, passed):
    """Check hero image is properly displayed in HTML."""
    if not html_path.exists():
        return

    content = html_path.read_text()

    # Check for hero image
    if 'hero.jpeg' not in content and 'hero.jpg' not in content:
        warnings.append("Hero image reference not found in HTML")
    else:
        passed.append("Hero image found in HTML")


def main():
    cwd = Path.cwd()
    index_file = cwd / "index.md"

    print(f"{BLUE}🔍 Sunday Blender Final Audit{NC}")
    print(f"{BLUE}{'━' * 40}{NC}")
    print()

    # Check index.md exists
    if not index_file.exists():
        print(f"{RED}❌ Error: index.md not found{NC}")
        sys.exit(1)

    # Read and parse frontmatter
    content = index_file.read_text()
    frontmatter = parse_frontmatter(content)

    if not frontmatter:
        print(f"{RED}❌ Error: Could not parse frontmatter{NC}")
        sys.exit(1)

    # Extract fields
    date_str = extract_field(frontmatter, 'date')
    slug = extract_field(frontmatter, 'slug')

    print(f"{BLUE}Article: {slug}{NC}")
    print(f"{BLUE}Date: {date_str}{NC}")
    print()

    # Find repo root and HTML file
    repo_root = get_repo_root()
    if not repo_root:
        print(f"{RED}❌ Error: Could not find repo root{NC}")
        sys.exit(1)

    # Build a private copy so nothing below depends on how public/ happens to
    # have been built last (see build_site).
    build_dir = build_site(repo_root)
    html_root = build_dir or repo_root / "public"

    if build_dir:
        print(f"{BLUE}Build: {NC}fresh 'hugo --buildFuture' (public/ deliberately ignored)")
    else:
        print(f"{YELLOW}Build: {NC}Hugo unavailable, auditing the existing public/ instead")
    print()

    html_path = html_root / "p" / slug / "index.html"

    errors = []
    warnings = []
    passed = []

    if not build_dir:
        warnings.append(
            "Hugo did not run, so public/ was audited as found - it may be stale, "
            "minified, or missing a future-dated article"
        )

    # Run all checks
    check_seo_length(frontmatter, errors, warnings, passed)
    check_slug_length(frontmatter, errors, warnings, passed)
    check_hero_alt_text(frontmatter, errors, warnings, passed)
    check_draft_status(frontmatter, errors, warnings, passed)
    check_issue_link_slashes(content, errors, warnings, passed)
    check_pdf_exists(cwd, date_str, errors, warnings, passed)
    check_mp3_exists(cwd, date_str, errors, warnings, passed)
    check_media_archived(cwd, date_str, errors, warnings, passed)
    check_podcast_frontmatter(frontmatter, errors, warnings, passed)
    if html_path.exists():
        check_twitter_card(html_path, errors, warnings, passed)
        check_html_seo(html_path, errors, warnings, passed)
        check_hero_image_in_html(html_path, errors, warnings, passed)
    else:
        errors.append(
            f"No built page for '{slug}' in the "
            f"{'fresh --buildFuture build' if build_dir else 'public/ build'} - "
            f"set draft: false and check the issue date is not skipped as future-dated"
        )
    check_main_rss(html_root, slug, date_str, errors, warnings, passed)

    if build_dir:
        shutil.rmtree(build_dir, ignore_errors=True)

    # Print results - passed checks first
    if passed:
        print(f"{GREEN}Passed ({len(passed)}):{NC}")
        for item in passed:
            print(f"  {GREEN}✓{NC} {item}")
        print()

    if errors:
        print(f"{RED}Errors ({len(errors)}):{NC}")
        for error in errors:
            print(f"  {RED}✗{NC} {error}")
        print()

    if warnings:
        print(f"{YELLOW}Warnings ({len(warnings)}):{NC}")
        for warning in warnings:
            print(f"  {YELLOW}⚠{NC} {warning}")
        print()

    if not errors and not warnings:
        print(f"{GREEN}✓ All checks passed! Ready for git push.{NC}")
        return True
    elif not errors:
        print(f"{GREEN}✓ No errors. Review warnings, then proceed with git push.{NC}")
        return True
    else:
        print(f"{RED}✗ Please fix errors before git push{NC}")
        return False


if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
