import re


def b_to_strong(html: str) -> str:
    html = html.replace("<b>", "<strong>")
    html = html.replace("<b ", "<strong ")
    return html.replace("</b>", "</strong>")


def lists_to_tna_lists(html: str) -> str:
    """
    Converts generic HTML lists to TNA-specific lists by adding appropriate classes.
    """
    html = html.replace("<ul>", '<ul class="tna-ul">')
    # html = re.sub(r'<ul( class="([^"]*)")?>', r'<ul class="tna-ul \g<2>">', html)
    return html.replace("<ol>", '<ol class="tna-ol">')


def strip_wagtail_attributes(html: str) -> str:
    """
    Strips Wagtail-specific attributes from the HTML.
    """
    return re.sub(r' data-block-key="([^"]*)"', "", html)


def replace_line_breaks(html: str) -> str:
    """
    Replaces various line break representations with a consistent <br> tag.
    """
    html = html.replace("\r\n", "<br>")
    html = html.replace("<br/>", "<br>")
    return html.replace("<br />", "<br>")


def add_rel_to_external_links(html: str) -> str:
    """
    Adds rel="noreferrer nofollow noopener" to external links.
    """
    return re.sub(
        r'<a href="(?!https:\/\/(www|discovery|webarchive)\.nationalarchives\.gov\.uk\/)',
        '<a rel="noreferrer nofollow noopener" href="',
        html,
    )


def replace_footnotes(html: str) -> str:
    """
    Replaces <footnote> elements with TNA-specific footnote markup.
    """
    return re.sub(
        r'<footnote[^>]*id="([\w\d\-]+)"[^>]*>\s*\[([\w\d]+)\]\s*</footnote>',
        r'<sup data-footnoteid="\g<1>"><a href="#footnote-\g<1>" class="tna-footnote" title="Footnote \g<2>">[\g<2>]</a></sup>',
        html,
    )


def tna_html(html: str) -> str | None:
    """
    Converts generic HTML to TNA-specific HTML by applying various transformations.

    See individual transformation functions for more details.
    """
    if not html:
        return html
    html = lists_to_tna_lists(html)
    html = b_to_strong(html)
    html = replace_line_breaks(html)
    html = strip_wagtail_attributes(html)
    html = replace_footnotes(html)
    return add_rel_to_external_links(html)
