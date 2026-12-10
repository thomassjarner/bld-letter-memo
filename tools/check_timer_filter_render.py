"""Check that the timer filter checkboxes are painted, not just in the accessibility tree.

Run against a locally served English web build: python tools/check_timer_filter_render.py URL
Requires Playwright, Chromium and Pillow for this check only.
"""
import argparse
from io import BytesIO
from PIL import Image
from playwright.sync_api import expect, sync_playwright


def check_paint(page, control):
    expect(control).to_be_in_viewport()
    # Flutter may replace a semantics node between frames, so capture the
    # canvas at its location instead of asking the node to scroll and repaint.
    im = Image.open(BytesIO(page.screenshot(clip=control.bounding_box()))).convert('RGB')
    im = im.crop((2, 2, im.width - 2, im.height - 2))
    colors = im.getcolors(im.width * im.height)
    _, background = max(colors)
    ink = sum(n for n, rgb in colors if max(abs(x-y) for x,y in zip(rgb, background)) > 40)
    assert ink >= 16, 'Checkbox exists but its label and check mark are not painted'


def check(context, url, width, height):
    page = context.new_page()
    page.goto(url, wait_until='domcontentloaded')
    page.locator('flt-semantics-placeholder').first.dispatch_event('click', timeout=30000)
    page.get_by_role('button', name='Timer', exact=True).first.click(timeout=60000)
    page.set_viewport_size(dict(width=width, height=height))
    page.get_by_role('button', name='Scramble case filters').first.click()
    panel = page.get_by_role('alertdialog')
    for kind in ('Corners', 'Edges'):
        if kind == 'Edges':
            panel.get_by_role('button', name=kind, exact=True).click()
            expect(panel.get_by_role('checkbox', name='U/E', exact=True)).to_be_visible()
        for label in ('New', 'Learning', 'Learned'):
            check_paint(page, panel.get_by_role('checkbox', name=label, exact=True))
    new = panel.get_by_role('checkbox', name='New', exact=True)
    new.click()
    expect(new).to_be_checked()
    panel.get_by_role('button', name='Cancel', exact=True).click()
    expect(panel).not_to_be_visible()
    print(f'{width} × {height}: corner and edge filter controls are visible')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('url', help='Local web build to test')
    parser.add_argument('--chromium', help='Use an existing Chromium executable')
    args = parser.parse_args()
    with sync_playwright() as pw:
        web = pw.chromium.launch(executable_path=args.chromium)
        for width, height in ((1280,800),(360,740)):
            with web.new_context(viewport=dict(width=1280,height=800), reduced_motion='reduce') as context:
                check(context, args.url,width,height)
        web.close()
