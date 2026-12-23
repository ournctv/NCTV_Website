# NCTV website — working notes

Static site for Nantucket Community Television. 35 HTML pages, no framework,
no build tooling beyond one Python script.

## How the site is built

`build.py` generates **every** `.html` file in this folder. `styles.css` and
`site.js` are edited by hand and loaded by all pages.

The nav bar and footer are **markup in every page**, emitted by `nav_html()`
and `footer_html()` in `build.py`. To add, rename or reorder a nav link, edit
the `NAV` list there, not `site.js` — which now only wires the behaviour, plus
one line that corrects the footer's copyright year if a visitor reads the page
in a later year than the one it was built in. Until 2026-10-28 `site.js` built
both with `innerHTML` on every page load.

The footer's three social marks (`FOOTER_SOCIAL`) carry the words **"Connect
with us:"** in front of them, added 2026-10-31 after Frank looked for the links
and did not see them. The label is a `<span class="footer__social-label">` in
the markup, not a CSS `::before`: generated content cannot be selected and some
screen readers skip it. `.footer__social` needs `align-items:center` — flex
items stretch by default, which leaves the words at the top of the 42px icons —
and `flex-wrap:wrap`, because label plus icons is about 290px against a phone
column that can be narrower. The icons keep their own `aria-label`s; "Connect
with us:" does not say which is which.

**X was added 2026-11-05** (`x.com/OurNCTV`, the same handle as the Facebook
and Instagram accounts), after Instagram. All three marks are inline 24x24
SVGs written into `FOOTER_SOCIAL` — nothing in `assets/`, so adding one is a
content change and `ASSET_VER` does not move. It needed no CSS: the row is a
`gap:12px` flex of 42px circles, and at 375px the label and all three still
share one line with no horizontal overflow. A fourth would be the one to
measure, since that is where the row starts needing its `flex-wrap`.

**Controls are unselectable, and the list of them is explicit.** Frank,
2026-10-31: clicking the Book Festival logo on the home page sometimes turned
the pointer into an I-beam and lost the click. **Nothing declares
`cursor:text`** — every control already computed `pointer`, so the cursor was
never the fault. A press that drifts a pixel or two stops being a click and
becomes a text selection, and over a logo `<img>` it can start an image drag
instead; the pointer changes mid-gesture either way. Safari begins both more
eagerly than Chromium, which is why it shows for Frank and not in the preview
pane. The rule at the foot of `styles.css` gives every control
`cursor:pointer`, `user-select:none` and `-webkit-user-select:none`, and every
linked image `-webkit-user-drag:none`.

Three things about it are load-bearing:

- **It is a list, not `a{...}`.** Body copy, the footer address and the
  `mailto:`/`tel:` links must stay selectable — people copy those. Adding a
  new kind of button means adding its class to the list; verify.py checks all
  24 selectors and also checks that no blanket `a`, `p`, `body` or `*` rule has
  crept in.
- **`.btn--static` is excluded** with `:not()`. It is the span reading "Email
  info@ournctv.org" on `create.html`, which exists to be read off the page.
- **`button:disabled{cursor:default}` is restated after the list.** The 2,243
  pending agenda buttons carry `.watch-episode__link`, which is in the list and
  sits later in the file, so without the guard they would take the hand.
  `.photo-grid__item` needs no guard — its own `cursor:zoom-in` already
  outranks the bare `button` selector.

`search.js` is hand-edited too, but loads only on `search.html`. Five more
files are **generated** by `build.py` alongside the pages — never edit them,
and never count them as pages:

| file | what it is |
|---|---|
| `search-index.js` | every video card on the site, for `search.html` |
| `sitemap.xml` | the 35 pages, for crawlers |
| `robots.txt` | points crawlers at the sitemap |
| `404.html` | shown for any address that does not exist |
| `CNAME` | the host out of `SITE_URL`, which binds the custom domain |

**Never edit the generated `.html` files.** Any change there is destroyed on the
next build. Edit `build.py`, then run:

```
python3 build.py
```

It prints "Wrote 5 other files" and then "Wrote 35 pages". `OUT` is derived
from the script's own location, so it always writes beside `build.py`.

## The header

Rebuilt on 2026-10-29 at Frank's request: *"delete the header above the
navigation bar ... make the navigation bar have an attractive background
colour ... make the font and the logo larger ... keep the search bar where it
is. However, justify all the other menu items over to the left, next to the
logo."* Five things changed together, and they are load-bearing on each other.

**The status strip is gone.** The mono "ON AIR / Nantucket, MA / TV Channels"
band that sat above the nav is deleted outright, markup and CSS. It also took
a latent bug with it: the mobile drawer is `position:fixed` and opened at a
fixed offset from the top of the window, which was right once the page had
scrolled but overlapped the nav by the strip's height while it was still at
the top.

**The bar is dark now** -- `--nav-bg`, the same `#0C1826` as the footer, so the
page is bookended. It used to be the page's own background at 86% with a blur
over it, which barely read as a band and leaned on the strip above it for the
header to have any weight. **Re-theming it is that one token plus `--nav-ink`**
for the link colour; nothing else hard-codes either.

**The links sit against the logo and the search box is pushed to the far
end.** Before, `.nav__menu` took `margin-left:auto` and the whole group --
links and box together -- travelled right as a block. Now the menu takes
`flex:1 1 auto` and the *box* takes the auto margin. The box keeps its
`position:relative;left:calc(var(--gut) - 20px)` outdent, which is what puts
it 20px from the window edge rather than at the gutter; it is an offset and
not a margin so it never moves the links beside it.

**The logo and the type both scale with the window.** The logo was a flat
44px and is now `clamp(48px,4.1vw,62px)`; the links were
`clamp(1rem,1.25vw,1.28rem)` and are now `clamp(1.04rem,1.42vw,1.44rem)`.
62px is the logo's ceiling because `nctv-nav-lockup-white.webp` is 124px tall
and every image here draws at half the pixels it carries -- raise the ceiling
and you must re-export the asset.

**The wordmark is `assets/nctv-nav-lockup-white.webp`** -- play button to the
left of the type, which is the arrangement Frank supplied on 2026-10-29. It
arrives as black artwork on transparency and is recoloured: every pixel that
is not the green play button becomes white, alpha kept, which is
`g - max(r,b) > 30` picking the green out. The black original is in
`image-originals/`. **The tag carries a `?v=` now** -- it had none, so the two
swaps so far only got away with it by changing the filename; a third swap
under the same name would have been served from Safari's cache. `_NAV_LOGO`
near the `NAV` list builds the tag.

**The drawer starts at 1200px, not 1100px.** The band between those two was
always the tight one: it had a rule of its own robbing the header of its
gutter to buy forty pixels. A bigger logo and bigger type make it unwinnable
rather than tight, so the hamburger starts there and that rule is deleted.

Measured on 2026-10-29 at 1201, 1280, 1440 and 1920: no horizontal overflow,
the logo never below 2x density, the search box exactly 20px clear at every
width, and 60px of slack between the last link and the box at the tightest
desktop width. **That slack is the budget.** Anything else added to the
header comes out of it, so measure at 1201px and at 1920px, not at one width.
The nav still spans the window rather than keeping to the 1200px column, for
the same reason it always did.

The drawer carries the bar's colour down the page, so the dropdown inside it
drops its paper background and its links take `--nav-ink`. On the desktop bar
the dropdown stays a light card -- that still reads well against the dark.

## The hero's three channel buttons

`index.html` only. "Click to Watch:" and three white cards linking to Civic
TV, Nantucket Life and Sports Connection, wrapped in `.hero__chips` inside
`.hero__watch`.

**The three logos are nowhere near the same shape** &mdash; 370x370, 500x425
and 720x209, so their aspect ratios are 1:1, 1.18:1 and **3.45:1**. Drawn at
the desktop's 90px logo height they measure 108, 124 and 318px against a
335px column at 375px, so on a phone they used to stack **three deep**, 348px
of hero spent on three buttons.

**Below 620px the row is `nowrap` and the chips are left to SHRINK**, which
is what put all three on one line (Frank, 2026-12-18). Flex shrinks items in
proportion to their flex-basis, and each chip's basis is its own logo's
natural width, so the three settle proportional to their aspect ratios and
the logos land at one height &mdash; measured **50.3px each at 375px,
spread 0.00**, and 40.6px at 320px.

**Nothing here encodes those ratios, and that is the point.** A logo height
computed from them &mdash; `(100vw - 92px) / 5.621` &mdash; was the obvious
alternative and is a number that goes silently wrong the next time an asset
is re-exported at another shape. The shrink re-solves itself.

Four things it depends on, none optional:

- **The base rule's `max-height:90px` must survive into the phone rule.** It
  is what makes each chip's basis its logo's *aspect ratio* rather than its
  *file's pixel width*. Clearing it to `none` was tried: the shrink then
  followed 370 / 500 / 720 and the logos came out **66, 76 and 37px** tall
  instead of level.
- **`min-width:0` on the chip**, or its default `min-width:auto` floors it at
  its own content width and nothing shrinks at all.
- **`max-width:100%` and `height:auto` on the image**, so the logo follows
  the chip down instead of overflowing it.
- **`height:auto` on the chip**, since the desktop's fixed 108px would leave
  a 50px logo floating in a 108px card.

**Above 620px `.hero__chips` is `display:contents`**, so the chips are again
direct flex items of `.hero__watch` and the desktop is exactly what it was
before the wrapper existed. Making it a real flex row at all widths was tried
and is **not** equivalent: between about 621 and 780px the block then wraps as
one unit and pushes the label onto a line of its own, at widths where it used
to sit beside the first two logos. Frank asked for a phone change only.

Measured at 320, 375, 619, 621, 1024 and 1440: one row below the breakpoint
with no horizontal overflow, and above it the original 108px cards with 90px
logos and the label inline.

## The logo cards, and why their hover is loud

The nonprofit grid (`.partner`, 15 tiles on **two** pages -- Nonprofit Videos
and the home page), the four Initiative Fund logos under it (`.partner
.cfn-fund`) and the Foundation's own mark (`.cfn-funds__mark`) are all links
whose entire content is a logo. Nothing else on the card says so. Frank raised
it on 2026-10-30 -- *"users won't know the logos are clickable"* -- and asked
for a hover that clearly shows the logo being selected, so the state is
deliberately strong: the card springs up 8px and grows to 1.04, a 3px green
ring draws itself around it, the paper warms to a 10% green, and the logo
steps to 1.09. One rule covers all three families.

Four things to keep:

- **The leading `a` in `a.partner:hover` is load-bearing, not decoration.**
  These tiles carry `data-reveal`, and `[data-reveal].in{transform:none}` near
  the foot of the stylesheet has the same specificity as a bare
  `.partner:hover`, so it won on source order. The old 4px lift had therefore
  **never run** -- the shadow and the logo scale did, which is why it looked
  merely weak rather than broken. Measured in the browser on 2026-10-30:
  `transform` computed to `none` while hovered. Check a hover rule that sits
  above that block by reading the computed transform, not by looking at it.
- **The ring is a box-shadow, not a thicker border**, so a selected card
  cannot reflow the grid around it. It also follows the card's own 16px
  radius, which an `outline` does not.
- **Keyboard focus keeps the real `outline`** and drops the box-shadow ring,
  so the two never double up. An outline survives forced-colours mode where a
  box-shadow is dropped. The rule also puts back `border-radius:16px`, because
  the global `:focus-visible` squares its target to 4px -- written for the
  small round controls, wrong on a card.
- **A scaled card needs `position:relative` and `z-index:2`** or its neighbour
  can paint over the growing edge. At 1440 the rightmost tile grows from 1256
  to 1260 against a 1200px column in a 1440px window, so nothing overflows;
  re-check that if the scale goes up.

The site's `prefers-reduced-motion` block kills every animation and transition
outright, so the ring and the tint still appear for a visitor who asks for
less motion -- just without the spring. That is the right trade: the
affordance is the point, the motion is the delivery.

A hover state does nothing on a touch screen. If the logos need to read as
clickable there too, that is a separate, persistent affordance -- not this.

## Services: two pages behind one nav item

`create.html` was a single top-level nav link reading **Free Services** until
2026-10-30, when Frank added the paid side of the work beside it. The nav item
is now a **Services** dropdown over `create.html` (Free Services) and
`services-professional.html` (Professional Services). The free page kept its
own file name, so every existing link to it, the "Become a member" button on
the home page included, still resolves.

The nav machinery needed nothing: `NAV` already takes a `children` list, and
`nav_html()` marks the parent current when any child is the page being built.
**The header's width budget went up, not down** -- "Services" plus a chevron
is narrower than "Free Services" was, so the slack at 1201px measured 75px
where the note above records 60. The search box still clears the window edge
by exactly 20px at 1201 and at 1920.

The new page is Frank's copy word for word, including his terminal
punctuation, which some list items carry and some do not. `SERVICES_PRO` is
the list **in his order**, which is his emphasis -- do not sort it the way the
partner sections are sorted.

**Two source-order traps were hit writing this page and the logo hover, both
the same shape.** A single-class rule cannot override another single-class
rule that sits further down this stylesheet, however specific it reads:
`.svc-head{margin-bottom:...}` lost to `.section__head{margin-bottom:...}`
silently, giving 56px where 20 was wanted. The fix is to qualify --
`.section__head.svc-head` -- rather than to move the rule, since moving it
only works until the next edit. **Read the computed value in a browser** when
a rule near the top of the file is meant to beat one near the bottom.

## Search

`search.html` searches every video on the site by title and by description.

`build_search_index()` in `build.py` runs **after** the pages are built and
reads them back: every `<article class="watch-episode">` on every page becomes
one record, `[youtube id, title, description, page index]`. It is written to
`search-index.js` as one assignment to `window.NCTV_SEARCH` — a plain script,
not JSON fetched at runtime, because the site has to work from `file://`. It is
about 2.1 MB, which is why only `search.html` loads it. Its `?v=` is a hash of
its own contents, not `ASSET_VER`, so a changed archive busts its own cache.

There are no placeholder partner pages left. All twenty have real
`.watch-episode` listings and are indexed; the Rossini Club was the last one,
built out on 2026-10-25. A page that shows `.video` cards titled "Video 1"
again would be a regression, not a page awaiting content.

`search.js` ranks the records. Two behaviours worth knowing before changing it:
a multi-word query returns only the videos matching **every** word (the best
available number of words, if none match all), and results are deduplicated by
YouTube id, because the NHA page cross-lists about forty of its talks under two
playlists on purpose.

**Everything on the page shares one global scope**, so `search.js` is wrapped in
an IIFE. It declared a bare `const PAGE` once and collided with a `PAGE` that
`site.js` declared at the time, which killed the whole script. `site.js` no
longer declares one, but the hazard is the shared scope, not that name.

## Cache busting — ASSET_VER

`ASSET_VER` near the top of `build.py` is appended to CSS, JS and image URLs as
`?v=NNN`. The site owner views the site in Safari, which caches aggressively.

**Bump it when you change `styles.css`, `site.js`, or any file in `assets/`.**
Do *not* bump it for changes that only affect generated HTML (text, titles,
descriptions) — the HTML isn't cached by that mechanism, so bumping is noise.

Read its current value from `build.py` — it changes several times in a working
session, so a number written here goes stale immediately.

## The site's address, and what a shared link looks like

`SITE_URL` near the top of `build.py` is the one place the live address is
written down: `https://www.ournctv.org`, which is what the homepage promo
announces. Every absolute URL on the site is derived from it — the
`rel="canonical"` link in each `<head>`, the Open Graph tags, `sitemap.xml`
and `robots.txt`. **If the site ends up on a different address, change that
one string.** Nothing else hard-codes it. `page_url()` turns a page name into
its address; `index.html` resolves to the bare root, so `/` and
`/index.html` never compete as two addresses for one page.

`META_DESC`, a few lines below it, holds the sentence Google prints under the
page title, one per page. **A page with no entry stops the build** — the
check sits just above the write loop and names the page. That is deliberate:
until 2026-10-28 all 33 pages then on the site shared one sentence, which made the Shorts Fest
page and the Civic TV page read identically in a search listing. The 20
partner pages are filled from `_PARTNER_ORGS` rather than written out
one by one.

The picture a shared link shows — on Facebook, Instagram, iMessage, WhatsApp
and X — is `assets/og-card.jpg`, built by `tools/og-card.py` from the
homepage hero photo at 1200x630 with the white NCTV mark over a scrim. It is
the one JPEG on a site that is otherwise WebP, because some scrapers still do
not read WebP. Re-run that script if the hero photo changes.

`404.html` is deliberately **not** in `files`: it is not part of the
navigation and does not belong in the sitemap, and GitHub Pages picks it up by
name. Because it is served for any missing address, including a deep one like
`/civic/2026/march`, every link in it is rewritten to start from the top of
the site after `shell()` builds it. An assertion fails the build if a relative
URL survives.

"The top of the site" is `BASE_PATH`, derived from `SITE_URL` — `/` at a
domain root, `/Test-Website/` for a GitHub Pages project site served from
under a repository name. **Set `SITE_URL` and the 404 page follows.** The 35
normal pages need nothing: they link to each other relatively and work at
either depth. Switching between a staging address and the live one is that one
line plus a rebuild, and the change is output-neutral at the live address.

`CNAME` comes off the same string. GitHub Pages reads a file of that name at
the top of the repository and serves the site under the host it holds; with
the file missing, the custom domain in the repository's settings switches
itself off and the live address answers 404. Deploying is copying this folder,
so **the build writes it** rather than leaving one hand-made copy to survive
being copied over — `_cname()` beside `_base_path()` takes the host out of
`SITE_URL`, one line, no scheme and no path.

It writes nothing for an address that is not a custom domain, and **never
deletes a CNAME that is already there**: a `*.github.io` host is what Pages
serves from anyway, and a project site under a repository name cannot carry
one at all, since the file claims a whole domain. So a rebuild at a staging
address leaves the live file alone instead of switching the domain off. The
`print` counts the list, so it says 4 or 5 according to what was actually
written.

## Keyboard and screen-reader basics

Two things every page carries, both emitted by `shell()`:

- A **skip link** — the first thing the Tab key reaches, letting a keyboard
  visitor jump the nine nav links and the search box. It lands on the first
  element of the page body, which `shell()` gives `id="main" tabindex="-1"`.
  The `tabindex` is what actually moves the keyboard: without it the page
  scrolls but focus stays in the nav.
- **A placeholder control is `disabled`**, not merely dimmed. The pending
  "Meeting Agenda" buttons are the case to remember: `videos-civic.html`
  carries 2,243 of them, and until 2026-10-28 they were focusable buttons
  that announced as actionable and did nothing. Dimming a control in CSS does
  not take it out of the tab order.

## Banner videos

Three pages carry a looping video banner: the home page, Shorts Fest and New
Moon Fest. All three are **Vimeo background embeds**, named in `build.py` as
`BANNER_VIDEO` (home) and the first argument of `video_hero()` (the other
two). The value is a Vimeo id and its private hash, `"<id>:<hash>"` -- the two
halves of a Vimeo share link.

`background=1` gives autoplay, muted, looped, and **no player controls at
all**. `dnt=1` asks Vimeo not to track the visitor. Vimeo also serves the
video, so none of it rides on our own bandwidth -- which is why the
self-hosted files were removed again.

**Do not move these back to YouTube.** Its player paints a transport strip
over the banner -- a pause button, a mute button, and prev/next whenever the
embed is set to loop -- for roughly the first four seconds of *every* load.
`controls=0` does not suppress it, `youtube-nocookie` behaves the same, and
nothing on our side can cover it, because it is drawn inside the cross-origin
iframe, dead-centre, where it cannot even be cropped out. Frame.io is worse
still: its share links are review pages with permanent controls and a
timecode, and a Frame.io staffer has said embedding is unsupported and may
break at any time.

Two details the embed needs:

- **It letterboxes.** An iframe has no `object-fit`, so `styles.css` oversizes
  it past the hero on whichever axis is short and lets `.hero__media` clip it.
  The `cqw`/`cqh` rule measures the hero box itself and is what actually runs;
  the `vw`/`vh` pair above it is a fallback that assumes a viewport-sized hero,
  true of the home banner but not the shorter event ones.
- **The photo holds until real frames arrive**, via Vimeo's own postMessage
  protocol (`addEventListener` / `play`), used directly so we need not fetch
  `player.js` for one event. Subscribe on the player's `ready`, never on the
  iframe's `load`: load fires first (about 130ms against 160ms), and the
  player silently discards a method call that arrives before it is ready.

### The banner that played perfectly inside a 0x0 iframe

Read this before touching `_HERO_SCRIPT`. It cost a full day, most of it spent
on confident wrong answers.

**Symptom.** In Safari, the first banner page of a session played. Every
banner page after it did not, including returning to one that had just worked.
Quitting Safari reset it. Chromium never reproduced it.

**Cause.** Safari refuses a renderer to an iframe inserted while a freshly
navigated page is still settling. The frame still loads and its contents still
run -- the Vimeo player reported `ready`, then `play`, then an advancing
`currentTime` with `paused=false` and a real `videoWidth` -- but the element
computes to `width:0;height:0` with `display:block`, `visibility:visible`,
`opacity:1`, `isConnected:true` and one client rect. An inline pixel width set
on it is simply discarded. A frame in that state never recovers, however it is
restyled.

It is not specific to Vimeo, to cross-origin content or to video. The proof
was a control frame: a plain same-origin `about:blank` iframe, hard-coded to
120x80, created on the same page at the same moment, which also measured 0x0.

**Fix.** `build()` loads the player, then looks again 1200ms later. If the
frame still has no box it is torn down and rebuilt from scratch, up to four
times, backing off 1200 / 2000 / 3000 / 4000ms. In practice the first retry
succeeds and the video appears about 3.2 seconds in; on an unaffected page
there is no retry at all and it appears in under a second.

That costs one discarded player load per retry, and an attempt was made to
avoid it by measuring the frame before setting `src`. **It does not work, so
do not try it again.** A just-appended iframe measures 0x0 in WebKit whether
or not it is going to get a renderer, because layout is deferred, so the check
reported failure on every page -- including ones that were about to play
perfectly -- and twelve rapid retries chased a phantom. A `requestAnimationFrame`
would be the obvious next idea; the window here lasts seconds, not frames.
The only reliable test is to look a while later, which is what this does.

**Also keep:** `show()` reveals only a player that occupies space (`boxed()`).
The player's own word is not evidence that anything is on screen, and trading
a good photo for a box with no pixels in it is worse than not playing at all.
With that in place the worst case is a still photo, which is a fine banner.

**Dead ends, recorded so nobody pays for them twice.** A stale cached script;
Safari's autoplay policy; the per-site Auto-Play setting; decoders retained by
the back/forward cache; a content blocker hiding the frame (ruled out in a
private window); and container query units. That last one is why the cover
crop is computed in JS now -- `container-type:size` on `.hero__video` with
`cqw`/`cqh` on the iframe was suspected and removed, and the bug survived it
unchanged. The JS sizing is kept because it is deterministic and rests on no
feature support, not because the units were at fault.

**The lesson worth keeping:** a health check that only asks the player how it
is doing will report a healthy player in an invisible box. Measure the
geometry. The readout that solved this printed the element's own computed
width beside the inline width we had set, and the answer was visible in one
line after a day of asking the wrong questions.

### Releasing the player on navigation

`_HERO_SCRIPT` is a `build()` / `teardown()` pair that releases the player on
`pagehide` and rebuilds on a `pageshow` with `event.persisted`. This was
written as a fix for the bug above and did not fix it; instrumentation later
confirmed teardown had been running correctly all along. It is kept because it
is right in its own right: Safari holds a navigated-away page whole in its
back/forward cache, player included, and a background video is worth giving
back. The structure also carries the `ResizeObserver` disconnect and the retry
bookkeeping. `teardown()` blanks `frame.src` before removing the node, and
`pagehide` strips `is-playing` so a restored page shows its photo while the
new player boots.

### The fallback photos are the videos' own first frames

Each banner's fallback is a still of the first frame of that banner's video,
so the photo and the video's opening frame are the same picture and the
cross-fade into playback is invisible. Before this they were unrelated stills,
and the home page cut from a bright daylight exterior to a night aerial, which
read as a fault rather than a transition.

| page | fallback | video |
|---|---|---|
| index.html | `hero-fallback-home.webp` | night sports field |
| events-shorts-fest.html | `hero-fallback-shorts.webp` | tall ship in the harbor |
| events-new-moon-fest.html | `hero-fallback-newmoon.webp` | Siasconset Casino exterior |

**Replace a banner video and the fallback has to be re-extracted with it**, or
the banner jumps on every load. How they were made: fetch the player config
from `player.vimeo.com` with a `Referer`, read `request.files.hls.cdns`, pick
the highest-resolution rendition from the master playlist, and pull frame one
with ffmpeg (`imageio_ffmpeg` supplies the binary; there is no system ffmpeg).
`-ss` before `-i` is what works on these streams -- input seeking past the
first segment fails, so use output seeking for anything later. Then 1920 wide,
WebP, quality 88. yt-dlp does not work on these.

Two things that have to stay in step for the trick to work:

- `.hero__fallback` must keep `object-position:center`. The iframe is centred
  by its own transform, so any bias on the photo makes the two disagree. It
  was `center 38%` while the fallback was an unrelated photo of the building.
- The fallback's aspect ratio should match the video's. Both are rendered
  cover into the same box; equal ratios mean equal framing.

Both festival videos used to carry baked-in letterbox bars -- 177px on Shorts
Fest, 150px at the top on New Moon -- and that was the documented reason not
to make either banner taller: at `min(86vh,760px)` the cover crop scales to
fit the width and shows the video's full height, bars and all.

All three banner videos were replaced across 2026-10-30 and 10-31 and **none
of the replacements has them**, measured at five points through each run,
which is what made it safe to raise both festival banners to the home hero's
height:

| page | video | id | master in Frank's Drive |
|---|---|---|---|
| Home | *Website Splash* | `1241589049:76cd5a88fc` | `~/My Drive/Website/Website Splash/Export/Website Splash.mp4` |
| New Moon | *New Moon Fest Highlights_Final* | `1241568900:0350ef0ccc` | `~/My Drive/Website/NMF/New Moon Fest Highlights_Final.mp4` |
| Shorts Fest | *Shorts Fest Hero_Final* | `1241561028:9873c01443` | `~/My Drive/Website/Shorts Fest/Shorts Fest Hero_Final.mp4` |

**Match the master to the upload before extracting from it.** The Website
Splash folder held two plausible files; the one Frank uploaded was identified
by duration, read off the player's own `<video>` element (100.625s against the
master's 100.63s, the other candidate 100.17s), then confirmed by comparing a
32x18 luminance grid of the opening frame -- mean delta 5.47, which is what an
HLS re-encode of a dark scene costs. Guessing by filename alone would have
shipped a still from the wrong cut, and it would have looked fine.

**The home fallback is a night scene, and its sky row maxes at 21.** The
`< 24` dark-row test the other two fallbacks use calls that a letterbox bar.
`verify.py` tests the home one against `< 6` instead -- a real bar is encoded
black and survives q88 at 0-3 -- with a comment saying not to tidy the
threshold up to match. See "A dark banner is not a broken banner" below.

**All three fallbacks carry `?v={ASSET_VER}`.** The home one did not until
2026-10-31, which went unnoticed only because the file had never been
replaced; the moment it was, a returning visitor would have kept the old photo
behind the new video and watched it jump on play. `video_hero()` now appends
the version too, and `verify.py` checks all three.

**Check a replacement video for bars before raising a banner**; `verify.py`
checks the shipped fallback's top and bottom row, which catches it after the
fact. Both fallbacks came from their master's frame one directly rather than
off the HLS stream -- easier, and first-generation, whenever Frank still has
the file. He also exports a `* Hero Still.png` beside each master; they match
frame one to within a rounding error.

### The banners carry the festival's title card

`hero_title_card()` beside `video_hero()` lays a logo and two sentences over
the footage, and `video_hero(overlay=...)` renders it with the scrim. Both
event pages use it; it replaced the intro band that used to sit under each
banner, so a page says its lead and standfirst once. Those
`*_intro_section()` functions are still in `build.py`, unused, with their
rules in `styles.css`; restoring either is one line in that page's body, and
each sponsor band's tight top padding is scoped to `.X-intro + .X-sponsors`
so it comes back with it.

The two logos need opposite treatment, which is why the artwork is a
parameter. New Moon's canoe mark is one flat ink at `#084C6E` and would vanish
into the footage, so it ships as `newmoon-logo-white.webp` beside the blue
one -- made by keeping the alpha channel and replacing the colour, on the
2034px original before scaling, so the antialiased edges resample as white
rather than as blue gone pale. Shorts Fest's clapperboard is multi-colour on
its own near-black board and already reads on dark; there is no white cut of
it to make. Sizes differ too (`--card-logo`): the canoe is wide and low, the
clapperboard nearly square.

The standfirst is deliberately **not** given `.hero__sub`'s clamp, whose 1rem
floor would set it at 16px on a phone. It is the page's introduction, the same
words that sat at a flat 20px in the band, so its floor is 1.15rem.

### A dark banner is not a broken banner

Chasing the above, a lot of time went into the home video looking black. It is
not. `Webpage Splash 3` is a 100-second montage that opens on a night-time
aerial of a football field: mean luminance about 40/255 over its first 16
seconds, and 7/255 at the 16-second mark. `.hero__scrim` then lays navy over it
at 55% opacity at the top and 82% at the bottom, which brings the banner to
roughly 26-31/255. The fallback it cross-faded from, `front-door.webp`, was a
bright daylight exterior. That is no longer the case -- the fallbacks are the
videos' own first frames now, and `front-door.webp` has been deleted; only
`tools/og-card.py` still wants that photo, and it reads the original. Bright photo to near-black video reads as a failure
even when every part of the mechanism is working. Measure the footage before
instrumenting the page.

### Why the reveal timer is armed, then disarmed

`_HERO_SCRIPT` sets `var timer = setTimeout(show, 8000)` and clears it the
moment `ready` arrives. That shape matters, and the obvious simplification --
"just reveal on a timer" -- is the bug it replaced.

It used to be `setTimeout(show, 2000)` with no clear, so the photo came down
after two seconds whether or not a single frame had painted. None of these
videos has a progressive file; they are **HLS only**, so a first frame costs
the player bundle, a master playlist, a media playlist and a media segment.
Measured here on a warm cache, `ready` landed at 140-153ms but `play` at
717ms, 1003ms and 1000ms -- already half the old budget with everything
going right. A cold cache, a thin connection, Safari's per-site **Auto-Play**
set to "Never" (and `localhost` is its own site, so it can differ from the
live domain), Low Power Mode, or a blocker on `player.vimeo.com` all pushed
past 2s, and the page threw away a good photo to show an empty black iframe.

So: `ready` is proof the player is talking to us. Once it arrives, the timer
goes and we wait for the real `play` however long it takes -- a video that
never plays simply keeps its photo. The timer now exists only for a player
that never says anything at all, which is why 8s is affordable; the thing it
is racing is a fallback photo, not a blank box.

Two ordering rules inside that handler, both load-bearing:

- `clearTimeout(timer)` sits **after** the subscribe `postMessage` and
  **inside** the same `try`. If the subscribe throws, `play` will never come,
  and the timer has to still be armed to rescue it.
- Nothing but `play`/`playing` may call `show()` once the timer is cleared.
  Add another reveal path and the old bug comes back by the back door.

`prefers-reduced-motion` returns before any of this and keeps the photo, by
design. A banner showing a still photo is not a fault; a banner showing black
is.

`shell()` derives each page's preconnects from its own body -- Vimeo's two
hosts when the page holds a player embed, `img.youtube.com` when it holds a
thumbnail -- so the hosts can never drift from what the page actually loads,
and a page that uses neither pays for neither. Fonts are on every page and
stay in the markup. Do not hand-list a host here again: the previous pair
pointed at `www.youtube.com` and `i.ytimg.com`, and neither was ever fetched.

Two things live outside the repo and can bite: the Vimeo plan has to keep
`background=1` available, and each video's "where can this be embedded"
setting has to allow the live domain.

The second one did bite, on 2026-10-31: *Shorts Fest Hero_Final* played on
vimeo.com but refused to embed, and the banner showed Vimeo's "Because of its
privacy settings, this video cannot be played here" through the reveal timer
-- an error page is still a boxed iframe, so the 8s backstop shows it. Frank
changed the setting and nothing in the repo moved. **Diagnose it with oEmbed
before touching any code**, because a wrong id and a blocked embed look the
same on the page:

    https://vimeo.com/api/oembed.json?url=https%3A%2F%2Fvimeo.com%2F<id>%2F<hash>

Full JSON means the id and hash are right and the video is embeddable; 403
means it is not, and the fix is on Vimeo. Compare against a banner that does
work -- they are all on the same account, so a difference is the per-video
setting. A share link copied out of Vimeo carries `?share=copy&fl=..&fe=..`;
that is the share dialog's own tracking, not part of the address, and the
page's `og:video:url` shows the real one.

Self-hosted MP4 banners were built and measured first, then removed when
Vimeo was chosen; `tools/hero-video.py` went with them. The source videos are
in the owner's Drive, outside the repo. If self-hosting is ever wanted
again, the encode settings that worked are in Claude's project memory
(`handoff/memory/hero-video-sources-and-ffmpeg.md`).

## Sports: SPORTS_VIDEOS is not only games

`SPORT_SEASONS` holds the Fall/Winter/Spring button rows; `SPORTS_VIDEOS` holds
the cards behind each button, keyed by sport then school year. Two things in
there will mislead you if you skim:

**The second field of a `SPORT_SEASONS` entry is dead data.** It is a YouTube
playlist URL, `sport_buttons()` unpacks it as `url`, and it is never emitted
anywhere. Cross Country and Golf carry `""` because no playlist exists for
them. Don't go hunting for one, and don't assume a missing URL is a bug.

**Every list reads newest at the top, oldest at the bottom** --
`SPORTS_VIDEOS[sport]["School Yr NN-NN"]`, one year panel per sport, the same
rule the Civic and School pages use. Frank, 2026-12-17: *"Each video list on the
Sports Connection page should be ordered from newest (top) to oldest (bottom).
The only exceptions are the spotlights which should always appear at the top."*

**A game still to come is dated by its scheduled date and sorts with
everything else**, so the next fixture sits above the game last played. The
order lives in the data here, unlike the Civic page, where the renderer
reverses it.

**This replaced a two-part scheme, and the replacement was deliberate.** From
2026-12-07 a season read as the archive newest-first and *then* the games still
to come oldest-first, so a scheduled game sat below the game just played and
Frank's worked example ran `Dec 21 · Dec 18 · Dec 28 · Jan 6 · ...`. He saw
the December 19th hockey game sitting under the December 12th one and asked for
plain newest-first. He was shown first what that does to his own example --
the same season now reads `Feb 12 · Feb 7 · ... · Dec 21 · Dec 18`, the
furthest-away game leading -- and chose it anyway. **Do not restore the old
scheme from a stale comment or an older backup**; this is his third position on
the question and a return to his 2026-11-05 one.

**So healing a card is now only flipping `upcoming` to `False`.** The card does
not move, because its date never changed. Under the old scheme it had to be
lifted into the archive as well, and that second half no longer exists.

The date comes in five forms -- `September 14, 2026`, `Nov. 7 2024` with no
comma, `12/28/2021`, `12/22/22`, and one Girls Soccer card reading
`27 de septiembre de 2025` -- so read the title, not the shape you expect.
`verify.py`'s `sports-dates-ordered` reads the built page and names both cards
when two are the wrong way round. `card_order()` lost its `forward_marker`
branch the same day, so one function now serves all three pages.

**A card whose title has no date is dated by `SPORT_CARD_DATES`.** 27 of them
exist -- the 22-23 Basketball, Hockey and Lacrosse runs, where the title is
often just `Whalers Boys Varsity Lacrosse`. Until 2026-11-05 nothing could
place such a card and it kept whatever position it landed in; Frank's rule now
is the **streaming date**, or the posting date when the video was never a
stream. The table sits under `SPORTS_VIDEOS` in build.py, renders nothing, and
holds yt-dlp's `release_date` with `upload_date` as the fallback.

Use `release_date`, not `upload_date`: those games began in the evening
Eastern, so their UTC `upload_date` is the next day and would date every one of
them a day late. All 27 were already in the right place under the new rule, so
adding it moved no cards.

`verify.py` **fails** on an undated card that is missing from the table, which
is the point -- a card with no date anywhere has no position the rule can
derive, and silently leaving it where it fell is what the table replaces. The
Civic page has the same arrangement in `CIVIC_CARD_DATES`.

**The two Spotlight features are the one exception, and they are NOT in the
table.** They carry no date by rule rather than by omission (see "A Spotlight
carries no date" below), so there is no date to put there -- and putting one
there anyway, to quiet the checker, is the wrong fix: the table renders
nothing, but a date in it is still a date this site associates with the video,
and the next reader takes it for a fact. `card_order(undated_ok=...)` skips
them instead, and `sports-spotlight-undated` fails if either is ever added to
`SPORT_CARD_DATES`.

**An upcoming game leads with a sentence and then reads like any other
card.** Frank asked for this on 2026-11-10. `SPORT_UPCOMING` -- "This game is
upcoming." -- sits at the top of the description, then `<br><br>`, then the
preview NSC posted with the scheduled stream: records, the last meeting
between the two teams, the venue and the start time. Those previews are
substantial, 500 to 1,400 characters, and they **used to be** the reason to put
a card up weeks early. Until that date the renderer showed the sentence *instead
of* the description and the entry stored `""`, so the preview never reached the
page.

Three things about how it is built:

- **The sentence lives in `sport_desc()`, never in the data.** The entry holds
  the YouTube description and nothing else; the flag decides whether the
  sentence is prepended. So **healing a card is flipping `True` to `False`** --
  the sentence goes, the description stays, and no description is ever
  rewritten. Pasting the sentence into a description literal would strand it
  there forever, past the game, past the flag; `verify.py` fails on that.
- **It is one paragraph, in one `<p class="watch-episode__desc">`.** The gap is
  the `<br><br>` the multi-block descriptions already use, so this needed no
  CSS and `ASSET_VER` did not move.
- **The sentence-only fallback is still there**, for an upcoming card whose
  stream has no description on YouTube yet. Nothing uses it; `verify.py` fails
  if anything does, which is the signal to go and pull the description.

`verify.py`'s **`sports-upcoming-lead`** guards four things: the sentence leads
rather than trails, every upcoming card has a description under it, the number
of cards showing the sentence equals the number of `upcoming=True` flags in
`SPORTS_VIDEOS`, and the sentence appears in no description literal and on no
other page. It reads the sentence out of `build.py` rather than hardcoding it,
so rewording `SPORT_UPCOMING` cannot quietly mute the check.

**An upcoming card lives on the page for at most a week.** Frank's rule of
2026-12-11: the page shows an upcoming game only while it falls within **7
calendar days** of an Update_SC run -- the run's own date through the end of the
seventh day, so a game late on the seventh day is in. Calendar days rather than
a strict 168 hours was his choice, so that a game does not drop off because a
run happened at 12:20 rather than at 17:00.

This **reversed the "weeks early" practice above**, and reversed it knowingly:
31 of the 34 upcoming cards came off the page that day, taking their previews
with them until each game is a week out. Their tuples are archived verbatim in
`handoff/REMOVED-2026-12-11-sports-beyond-7-days.md`, so a card returns in one
paste rather than by re-fetching a description that has not changed.

`verify.py`'s **`sports-upcoming-window`** enforces it, and two things about it
are worth knowing before touching it. **It is the only time-dependent check in
the file** -- its verdict can change with the date while the repository stands
still. And **it tests the forward edge only**: a scheduled card can only move
*toward* the window as days pass, so the forward edge never fires just because
nobody has run Update_SC, whereas a past-dated card still flagged upcoming is
the ordinary state of an un-refreshed site between a game and the next sweep.
Failing on that would block builds that have nothing to do with Sports. It dates
a card from the **title**, the only date the repo holds, which is why its failure
message says to read the stream's `release_date` before acting.

**Not every card is a game.** Cross Country and Golf (added 2026-10-30) hold
*Spotlight* features — NSC's profiles of the teams it cannot carry on a live
broadcast. They have no opponent in the title, no `vs.`, and no Instagram
highlight reel, so `civic_card` greys their Highlight button out. That is
correct, not a gap to fill. `SPORT_UPCOMING` still says "This game is
upcoming", which would read oddly on a Spotlight; nothing uses it there yet.

**A Spotlight carries no date finer than its school year.** Frank's rule of
2026-11-21: *"The golf and cross country videos are a new format of video.
They are a 'Spotlight' format. Please do not associate any date more specific
than a school year with a 'Spotlight' video."* Both titles printed the single
competition they were filmed at -- October 6 and October 5, 2026 -- and both
now end at `Spotlight`. The school-year panel the card sits in is as precise
as the site goes, so no date is added back in words either; the panel already
says `School Yr 26-27` and a title repeating it would be redundant.

Three things follow, and `sports-spotlight-undated` enforces all three:

- **It is a rule about a kind of video, not about two ids.** The test is the
  word *Spotlight* in the title, so a third one needs no edit to `verify.py`.
  **There are five now** -- Cross Country, Varsity Golf, Varsity Boys Ice
  Hockey since 2026-12-12, Varsity Girls Basketball since 2026-12-16 and
  Varsity Boys Basketball since 2026-12-17. Frank confirmed on 2026-11-21 that
  the first two were the only ones, so that line held for three weeks; not one
  of the three that followed needed an edit to `verify.py`, which is the
  predicate working as designed. The count also sets
  the Sports title-sweep's steady state, which is why that figure moves on its
  own.
  The three `Nantucket by Design: Spotlight on ...` talks on
  `partner-nha.html` are an unrelated NHA series and are not on this page,
  which is why the bare word is specific enough -- but it is also why the
  predicate is only ever applied to the Sports page.
- **NSC's own retitle is not followed.** The channel renamed both to
  `NSC Whalers Spotlight: <sport> - Fall 2026`, and a season is finer than a
  school year, so that form breaks this rule. The hockey one arrived as
  `NSC Whalers Spotlight: Varsity Boys Ice Hockey - Winter 2026-27`, the same
  shape with a different season. The site keeps its own
  `Nantucket Whalers <sport> Spotlight` wording. Expect every one of them to
  show up as a title mismatch in each Update_SC title sweep from now on; that
  is the rule working, not a drift to repair.
- **An undated Spotlight goes at the TOP of its panel, above the fixtures.**
  Frank, 2026-12-12: *"Since it doesn't have a specific game date, please make
  it the top hockey video for the 2026-2027 school year."* That is what makes
  it safe for `sports-dates-ordered` to skip a Spotlight -- a card that is
  first cannot be out of order, however the dated cards beneath it run.

  This **replaced** "skipping is only safe while each sits alone in its
  panel", which was a placeholder for a decision nobody had needed to make:
  Cross Country and Golf hold one card each, so the question never arose until
  a Spotlight landed in Boys Hockey 26-27 beside a dated game. The check now
  enforces the position instead of forbidding the company, and fails with
  *"sits below a dated card"* -- proved by moving the card down and watching it
  fail, then restoring it.

**Still carrying dates, deliberately: the two premiere `NEWS` cards.** Both
say which competition was filmed -- "its 10/5/26 competition against Nauset
Regional High School", "their 10/6/26 meet with Falmouth High School" -- in
Frank's own words, and both expired off the carousel in mid-November. Those
sentences are where the titles' dates came from in the first place. They were
left alone and flagged rather than edited, under the usual rule about Frank's
copy; raise it with him rather than rewriting them.

**Choosing a sport opens its most recent school year.** Asked for on
2026-11-03. `autoOpenNewestYear()` in `site.js` runs at the end of the
sport-button handler: it finds the sport panel's own enabled `.year-btn`s and
clicks the one with the greatest `data-year`. Every sport gets this, so the
games are on screen after one click rather than two.

This replaced `autoOpenLoneYear()`, which fired only when a sport had exactly
one year — true of Cross Country and Golf alone, leaving the other thirteen
sports a click short.

Four things about it are load-bearing:

- **It reads `data-year`; it names no sports and counts nothing.** The greatest
  label wins. `sport_year_picker()` emits `sorted(...)`, so that is also the
  last button today, but reading the attribute means reordering that loop
  cannot quietly break the feature. Every label is `School Yr NN-NN`, so a
  string compare is a date compare — only a century rollover would need
  rethinking.
- **Disabled buttons do not count.** A greyed year has nothing behind it. The
  spring sports are the live case: Lacrosse, Softball and Baseball stop at
  25-26 until their 26-27 seasons are played, and the newest year they really
  have is the right one to open.
- **It clicks the button instead of setting the classes.** The year picker's
  handler unhides the panel and starts the reels, and a separate listener on
  `.year-btn` re-measures the descriptions. Styling the button by hand here
  would skip both, and the clamp is the one that would rot quietly — a
  description has no measurable height until its panel is showing.
- **It runs after the panels loop, never inside it.** `startReels` skips
  anything still inside a `[hidden]` ancestor, so the sport panel has to be
  visible before the year beneath it is opened.

It bails out if any year in that picker is already showing, which means the
panel never closed: clicking then would either toggle the open year shut or
discard a year the reader had chosen. Hiding a sport panel runs `clearPicks`
over its year buttons, so a reopened sport always starts with none active and
the newest year opens again.

The year button still toggles, so pressing the open year collapses it and
leaves the sport showing an empty picker. That is the pre-existing
`yearpick--toggle` behavior, not something the auto-open introduced.

**Resolved: the card that pointed at the wrong game.** `SJEJ-n9dEzw` sat in
Volleyball 26-27 titled *"vs Monomoy Sharks - October 21, 2026"* while the
video is *"vs Nauset Warriors - October 28, 2026"*. On Frank's instruction
(2026-10-30) the card was repointed at the Nauset game: YouTube's title, its
description verbatim, `upcoming` cleared. There is no Monomoy volleyball
fixture in 26-27 — the only one on the channel is `lFVVlYevKH0` from **25-26**
(Sept 29, 2025), which is correctly titled and still plays — so the Oct 21
card had almost certainly been built from the published schedule and never
reconciled after the fixture changed.

The lesson worth keeping: **a card made from a schedule is a claim, not a
record.** Update_SC step 4 only resolves ids, so it cannot catch a card whose
id is alive but whose *title* describes a different game. That mismatch is
only visible by reading the video's own title against the card's, which is why
step 1 resolves every link before wiring it up. No Highlight reel exists for
the Nauset game — the newest reel on the grid post-dates it — so its Highlight
button is correctly greyed.

**Stale `upcoming` flags and dead links are swept, not fixed by hand.**
Update_SC step 4 (added 2026-10-30) walks every card flagged `upcoming=True`
and resolves each id: one that has aired gets its flag flipped and YouTube's
description pulled in, and one whose video no longer resolves gets **deleted**,
because a dead embed promises a game nobody can watch. Three cards went on the
first sweep — `LxD6pzjhw7s` (Girls Soccer vs. Archbishop Williams) and the two
`POSTPONED` cards, `hvuN8XTDi_w` and `lveKgp1EPOk`. Their exact tuples are
archived in the session scratchpad.

Two traps are already paid for, so don't rediscover them:

- **Availability comes from `yt-dlp`, never from oEmbed.** YouTube's oEmbed
  endpoint returns **401 on public 2021-22 live streams** — six of them in this
  file. Deleting on an oEmbed failure would have taken out six working cards.
- **The title's date is not evidence.** `txPt6UGEmeY` was titled *"Girls Soccer
  vs. St. John Paul II Lions - October 20, 2026"* and flagged upcoming, and
  YouTube says the stream begins **two days from Oct 30** — NSC moved it and
  left the old date in the title. A "past date plus upcoming flag" rule would
  delete a game that has not happened yet. The video's status decides.

**But a stale date is still a bug, and the card now gets re-dated.** Frank
found that one on 2026-10-31, eleven days after its printed date had gone by.
Update_SC step 4 used to leave a still-scheduled card *completely* alone, title
included, which is how it survived. The amended rule splits the two things the
sweep was conflating:

- **The flag and the description stay** — the game has not happened, so
  `upcoming` stays `True` and the description is left as it is. Since
  2026-11-10 that description is the stream's YouTube preview rather than `""`;
  the sweep does not refresh it, because the sweep exists to fix dates and dead
  links and the separate description comparison already covers the text. **NSC
  does edit a description after the fact** — `KOzcu1XNaJk` went from 826 to 831
  views inside its bracketed note, found on 2026-12-14 — so do not read this as
  a promise that the text is frozen.
- **The date is re-synced.** yt-dlp's **`release_date`** is the scheduled start
  and is authoritative for an `is_upcoming` video. Compare it with the date in
  the card's title on every sweep and rewrite the title when they differ. Keep
  the site's typography — `&rsquo;` against YouTube's straight apostrophe is
  not a mismatch.
- **Pass `--ignore-no-formats-error`** to `yt-dlp --dump-json`, or the dump
  fails whole on *"This live event will begin in N days"* and `release_date`
  never comes back. That flag is the whole reason the date was unreadable
  before.
- **Only for scheduled streams.** An aired video's upload date and game date
  can legitimately differ, so those disagreements stay flagged for Frank, not
  fixed. `txPt6UGEmeY` now reads **November 2, 2026**; the 2026-10-31 sweep
  checked all 28 upcoming cards and the other 27 already matched.

**A Spotlight's facts come off the home page, not off YouTube.** Both premiered
as `NEWS` cards first, and those cards carry the opponent, the venue and the
date of the competition filmed. **The date is no longer one of the facts the
card takes from them** -- as of 2026-11-21 a Spotlight prints none, per the
rule above -- but the opponent and the venue still come from there. The
YouTube descriptions give the coach and the
season record and name neither a date nor an opponent, so both sources are
needed and neither is sufficient. The two disagree on one spelling: the news
card says **Gardner Farm**, YouTube says "Gardner Farms". The site's own wording
won; it is unresolved.

**Coaches are named, student athletes are not.** Sam Herrick (golf) is burned
into the video as an on-screen lower third, so that spelling is confirmed by the
footage itself. Matt Phipps (cross country) comes only from NCTV's own YouTube
description — better than captions, but not corroborated. The cross country
thumbnail's lower third names the runner being interviewed; she stays out, under
the usual rule. See the naming rules in the video-description notes.

### The Student Crew graphics

`CREW_YEARS` in `build.py` holds one graphic per school year — `(year, file,
alt)` — behind the same year buttons the archive above it uses. A year listed
with an empty filename renders a note instead of an empty panel, so a year can
be reserved before its artwork exists. 25-26 is seven crew members on one
2000x1200 card; 26-27 is **six since 2026-12-20**, on a 2000x1200 card of its
own. It was four on a 2000x661 card until that day, when Frank replaced it —
Ava and Leslie joined the four who were already on it.

**The source is Frank's own PNG, not the chat attachment.** Both years are
exported to `~/My Drive/Website/Sports/Sports Student Crew/`, as
`Student Crew <year>_2.png`. The file he attaches to the message is a WebP the
app re-encoded from it, so encoding from the attachment is a second lossy pass
for nothing. Look in that folder first and match it to the attachment by
downscaled pixel distance — 0.59 mean per channel on the 26-27 swap, which is
what one WebP pass costs.

**Frank's export MAY carry the artwork at the top of a 2000x1200 canvas and
leave the rest transparent**, so a year with fewer people can arrive with a
tall empty tail — 539 blank rows on the four-person 26-27 one. **Measure the
alpha before cropping, and do not assume either way**: the six-person
replacement fills the whole canvas and needed no crop at all, and cropping to
the alpha bbox is a no-op on it rather than a mistake. Keep the alpha: the
card's corners are rounded and transparent, and a crop that loses it paints
them black.

**Encode at q88.** The density that comes out follows the artwork and is not a
target to hit: the seven-person card lands at 0.0913 bytes/px and the
six-person one at 0.0796, at the same quality and with the same fidelity
(mean per-channel error 1.52 against the PNG either way). The compression
method is not the explanation — method 4 and method 6 differ by 3% here. A
card that compresses lighter than its neighbour is a flatter picture, not an
under-encode.

**Both cards render at 1.87x on a 1440px window** — 1072px wide from a 2000px
file — which is under the site's 2x rule and is a known, accepted shortfall
rather than something a swap introduced. It is 5.97x at 375px. Check it after
a swap only to confirm the number has not got worse.

**PAVLIN IS SPELLED WITH A V.** The brush face these graphics are lettered in
draws a V that reads as a U, so both years' artwork appears to say PAULIN. It
does not. On 2026-12-18 the alt text was "corrected" to match what the picture
seemed to say and Frank put it back: *"His name is Pavlin. The font on the
graphic just makes it look like Paulin."* **Do not re-derive these names from
the pictures** — the usual alt-text discipline of checking the text against the
full-size frame is what produced the error here, because the frame is the thing
that is misleading.

The alt text does name the crew, unlike the photo-gallery rule that keeps
people generic. That is deliberate and it is the placard principle: the
graphic is NCTV's own published statement of who these students are, with the
names lettered into it, so reproducing them is reading a caption rather than
identifying a face.

## The film-strip banners — cropped, not scaled

Four pages carry a still image rather than a video banner: Civic TV, and
Sports Connection, Nantucket Life and Nonprofit Videos since 2026-10-30. All
four use the same artwork template and the same mechanism, so **keep
`civic_banner()`, `sports_banner()`, `nl_banner()` and `np_banner()` in step**
— and the two CSS rules under each. The
artwork is a strip of film holding five photo frames at 4.66:1, and `width:100%`
on a shape that wide collapses it: at 375px the strip rendered **80px tall** and
nothing inside the frames survived. The fix is a `<picture>` in `civic_banner()`
that drops whole frames off the right as the screen narrows, spending width the
phone hasn't got to buy back height it has.

```
  under 460px   Gov_Banner-xs    840x429   2 frames   1.96:1   375px -> 192 tall
  460 - 759     Gov_Banner-sm   1231x429   3 frames   2.87:1
  760 - 1099    Gov_Banner-md   1621x429   4 frames   3.78:1
  1100 and up   Gov_Banner      2000x429   5 frames   4.66:1   1440px -> 309 tall
```

Rendered height stays between 160 and 309px at every width from 320 up, where
before it ran from 80.

**Don't hand-pick the crop widths, and don't write them down.**
`tools/crop-banner.py` finds the strip colour, the photo band and the gutters
by looking at whatever is in `assets/`, derives the widths from them, writes
all three crops, and then fails if `civic_banner()` disagrees with what it just
wrote. Run it; read what it prints.

That is not caution for its own sake. The artwork was replaced **four times**
on 2026-10-30. The second swap changed the strip from `#444` to black and moved
one crop width (1232 → 1233); the fourth moved **all three**, and the sliver
with them, while looking all but identical to the third. Numbers typed in by
hand would have cut those banners in the wrong places and still produced files
that looked entirely normal. So would a gutter detector that knew what shade
the strip was.

**The strip is `#0D1826`, which is `--nav-bg` to within a rounding error.** The
match is unenforced — the banner is a picture, so no token reaches inside it —
so `verify.py` reads both and fails if they drift apart. Recolour the nav and
you will be told, rather than finding out by eye later.

**The sprocket holes are transparent, not painted white**, as of the fourth
version. They show whatever sits behind the banner, which is `--fog`, so they
read as soft grey. Two things follow. `.civic-banner` must never take a
background of its own, or the holes change colour with it. And every crop has
to keep its alpha: Pillow will drop it on a re-encode it does not expect, and a
crop that lost it paints those holes **black**. `verify.py` checks both.

**`.civic-banner` carries `padding-top:2px`**, asked for once the strip matched
the nav and the two ran together, set at 5px and trimmed to 2px the same day.
It is a hairline on purpose; don't round it up. Padding rather than margin so
it cannot collapse, and the band shows `--fog` — the same colour as the holes,
so it reads as part of the perforation instead of a rule under the nav.

**Replace the artwork and you must re-run that tool**, exactly as replacing a
banner video means re-extracting its fallback frame. Nothing about the markup
or the file sizes would look wrong if you didn't; the crops would just be
slices of a banner nobody uses any more. `verify.py` catches that too, by
sampling each crop against the master now in `assets/` and failing if they
diverge — so run it after any swap.

A crop never ends on a gutter. The master doesn't either: it runs ~54px into a
sixth frame, so the strip reads as continuing past the edge of the page, and
every crop carries the same sliver so all four sizes end the same way.

Two smaller traps that cost real time:

- **`width`/`height` belong on the `<source>` tags, not just the `<img>`.**
  They aren't a size — the CSS still does the sizing — they hand the browser
  the aspect ratio of whichever source it picks. Put them only on the `<img>`
  and every width reserves that file's 1.97:1 box, so the desktop page lurches
  as the real banner lands.
- **Source order is load-bearing.** A `<picture>` takes the *first* `<source>`
  whose media matches, so they run widest-first and the `<img>` is last.
  Reorder them and every screen gets the 2-frame crop.

One alt text covers all four, because `<picture>` has no per-source alt. It
describes the whole artwork rather than the two frames a phone shows: a screen
reader user then gets the same account of the strip at every width, which is
the more useful of the two readings.

### The other three strips

Frank replaced Sports Connection, Nantucket Life and Nonprofit Videos on
2026-10-30, each time asking for it to be formatted like the Civic one, so all
three are: `<picture>`, four crops, the same three breakpoints, the same two
CSS rules (`padding-top:2px` on the section and `picture{display:block}` under
it), one alt for all four sizes.

```
                    Sports   NL     Nonprofit
  under 460px   -xs    840    846    840    375px -> ~191 tall
  460 - 759     -sm   1230   1235   1231
  760 - 1099    -md   1621   1620   1621
  1100 and up   master              2000    1440px -> 309 tall
```

**The four banners' widths differ by a few pixels and that is fine.** Each
states its own in its own markup, `verify.py` reads the rest off the files, and
the only hard rule is that a crop must be at least as wide as the band it
serves — which is checked. Nantucket Life's frames are not all one width (378,
359, 363, 367 against Civic's steady 390), so its cuts land where its own
gutters are.

**`tools/crop-banner.py` takes the banner as an argument now** — no argument
means Gov_Banner, as the Civic notes above say, and `Sports_Banner`,
`nl-banner` or `nonprofit-banner` cuts the others. Nothing else changed about
the cutting; the Civic crops come out byte-identical to the hand-checked ones
after every edit made to that tool, which is the regression worth re-running.

Five things these swaps taught, all of them general:

- **Both new strips open mid-picture, where Civic opens on a 9px margin.** So
  the cuts are counted *back from the right*, one whole frame at a time,
  rather than forward from the start. Counted forward the banners disagree
  about what "four frames" means and the widest Sports crop comes out 2000px —
  no crop at all. It also means the two new banners' crops hold one fewer
  whole frame than the Civic ones at the same width, which is correct, not a
  miscut.
- **One pixel is not a safe sample for the strip colour.** `measure()` read
  `px[w//2, 2]` and got `(17,24,37)` at 191 alpha on the Sports artwork,
  against a strip that is really `(13,24,38)`. It happened to survive the 45-wide
  tolerance; a sample that landed on something bright would have inverted the
  whole measurement. It takes the commonest fully opaque colour across the top
  rows now, and `verify.py` reads it the same way.
- **An export can arrive flattened, and nothing about it looks wrong.** The
  Nonprofit banner's first version came as RGB with no alpha channel at all,
  its sprocket holes filled pure white instead of cut out, and a 1px line of
  (222,228,235) across row 0 where the others have a transparent row. On the
  page that is bright white perforation beside three banners whose holes are
  `--fog`. Frank sent a properly cut-out replacement within the hour, so what
  is in `assets/` is his file byte for byte and no repair is applied to it —
  but the repair exists for the next one. `tools/banner-unflatten.py` puts a
  flattened strip back: a filled hole is *white over strip*, so how far a
  pixel has travelled from the strip colour toward white is its coverage, and
  alpha is the inverse of that — which reproduces the antialiased edges a
  threshold would jag. It touches nothing inside the photo band, nor within
  8px of it, because a light photo bleeds a pixel or two past the boundary;
  without that margin rows 81 and 344-345 came out at alpha 38, a faint light
  speckle drawn along every frame edge. It got that artwork to 30 holes a band
  and 9.1% transparent against the siblings' 8.8-9.1%, which is how you check
  it worked. **Say that the holes are wrong rather than only fixing them** —
  the artwork is Frank's, and he had a correct export to hand.
- **A stray bright line at the very edge broke the band detection.** That
  flattened row 0 is 89% off-strip, so `rows[0]` put the photo band's top at 0, which
  pulled the gutter scan up through the sprocket holes and lost two of the
  five gutters — and the crop widths that came out of it, 1611/1221/820, were
  plausible enough to ship. `measure()` takes the **longest run** of photo
  rows now, not the first to the last. One pixel at the edge is never the
  photo band.
- **The old Sports banner had no `?v=`.** It was one flat 1920x411 image with
  `alt="Nantucket Sports Connection"`, duplicating the page's own `<h1>`, and
  the new file has the same name — so without the version query Safari would
  have served the old one from cache forever. The same trap the nav logo hit.
  The Nantucket Life and Nonprofit banners already carried one, which is the
  only reason those swaps did not need the same repair. **Every one of these
  is an `assets/` change, so `ASSET_VER` moves**: 397 to 398 to 399 to 400,
  and to 401 for the Nonprofit banner's second version.

`verify.py` runs the whole banner block over all four pages from one list, so
a check written for any of them covers the others. Every superseded banner and
its source is in `image-originals/superseded/` — `Sports_Banner-old.*`,
`nl-banner-old.*` and `nonprofit-banner-old.*`, beside the Civic pair —
plus `nonprofit-banner-filmstrip-flattened.webp`, the first film-strip
version, named the way the three superseded Gov_Banner revisions are. Nothing
was deleted.

**Check a CSS rule by its selector list, not by searching the stylesheet for
it.** The four banners share their rules now, so `.nl-banner{padding-top:2px}`
is nowhere in the file while `.nl-banner,.np-banner{padding-top:2px}` is — and
that string *contains* `.np-banner{padding-top:2px}`, so a substring test
passed one class by accident while failing the other. `verify.py` splits the
rules and matches the selector exactly, stripping comments first, or the
paragraph above a rule is read as part of its selector list.

## Latest NCTV News — the home page carousel

Added 2026-10-30, replacing the "Around the Island" month calendar, which was
scaffolding: twelve month buttons over twelve grids of six empty camera icons,
and not one real photograph in any of them. `MONTHS`, `calendar_block()`, the
`.calendar__*` / `.photo-ph` / `.head-row` / `.head-seagull` rules and
`initCalendar()` all went with it. `assets/seagull-camera.webp` is now
unreferenced; it was left in place rather than deleted.

The section sits below Featured Video (Frank moved the video back above it on
2026-10-30, having first asked for the reel on top) and shows one card at a
time, centred on the page: a large dated polaroid graphic, with the card before it and the
card after it shown small on either side, its paragraph centred underneath,
then a back arrow, a pause button and a forward arrow, centred under the
card and above the paragraph. It turns itself over every **fifteen** seconds — twelve when Frank asked for the
reel on 2026-10-30, fifteen since he asked on 2026-11-12. The interval is
`NEWS_INTERVAL_MS`, written into `data-newsreel-ms`, so changing it is an HTML
change and nothing in site.js or the stylesheet moves with it; site.js keeps a
7000 fallback for a reel built without the attribute, and that fallback is
where the stale "seven seconds" in these notes came from.

**The big card is a link**, to wherever its own paragraph's first "click here"
goes. build.py reads that address back out of the copy rather than keeping a
second copy of it, so changing the link in a paragraph moves the card with it.
The Island Cup paragraph has two links and takes the first, the live
broadcast, not the documentary. The Chris Morris paragraph has none, so that
card is a plain picture and does not lift under the pointer.

Above the section's own label is the **mailing-list sentence**, pointing at
Frank's Constant Contact sign-up page (`NEWS_SIGNUP_URL`). Frank asked on
2026-10-30 for it to be set exactly like the "Do You Have A Story?" notice on
the Shorts Fest page, so `.newsreel__signup` is **added to that rule's own
selectors** rather than given a copy of its declarations: green Space Mono at
20px, spanning the page, upright. Restyle one and the other follows, which is
the point. Everything `.newsreel__signup` keeps for itself is the gap down to
the section label.

The paragraph is set at **1.4rem, the same size as the section headings** --
the one over the partner logos, for instance -- and runs the full page column
rather than a narrow measure (Frank, 2026-10-30). The eyebrow above it uses
`.section__head--tight`: the standard gap under a section head is sized for a
label plus a sentence, and left a hole above the first card.

The two small cards are **one `<img>` each**, whose `src` site.js moves along
with the big card -- not six more copies of the markup. Both files are already
in the browser from the track, so the swap is instant. A mouse can click them
to go that way; they carry `tabindex="-1"` and `aria-hidden="true"`, so the
keyboard and a screen reader get the arrows instead of being offered the same
move twice. They drop away below 900px, where three cards cannot share the
row and still leave the middle one readable.

### Four fields that override the ordinary card

A `NEWS` entry normally needs `img`, `date`, `alt` and `body`, and the fourteen-day
rule and the list order do the rest. Four fields change that, and the
holiday-closure card of 2026-12-20 carries all four.

- **`pin=True` means FIRST, and it means no age test.** Frank: *"please pin it
  so that it remains the first update that appears on the homepage."* Position
  would otherwise just be the entry's place in `NEWS`, so a card he added the
  next day with a newer date would displace it and the pin would quietly stop
  doing the thing it was set for. `news_live()` sorts pinned cards to the front
  with a **stable** sort, so everything unpinned keeps the list's own order.
- **`until=` is for the closure card and nothing else.** Frank's standing rule,
  2026-12-23: *"Please keep all polaroid updates on their two week timeline
  except for the NCTV closure polaroid update; that has a special removal
  date."* So **the fourteen-day rule is the answer for an ordinary card**, even
  one whose subject plainly finishes sooner. The Christmas programming card of
  12/23/26 advertises broadcasts that end on 12/27 and still carries no `until=`
  &mdash; it was offered one and he declined it. Do not add the field to a card
  because its content has expired; that judgement is his, and the default is the
  timeline. There is exactly **one** card with `until=` today, and it is
  `news-holiday-closure.webp`.

- **`until="MM/DD/YY"` is the day the card comes off, and it BEATS `pin`.**
  Without it a pinned card never expires at all &mdash; that is what pinning
  means &mdash; so **a pin with no `until` is a card nobody will remember to
  take down**, and `verify.py` fails on one. The card is gone **on** that date,
  not after it: *"On 1/3/27 starts, please remove this update."*
- **`nodate=True` drops the date from the head of the paragraph.** Frank:
  *"please do not show a date as the first text in this description. This
  breaks protocol. Please keep the posting date hidden."* **`date=` is still
  required and still carries the real day** &mdash; it is what orders the list
  and what `news-dates-descending` reads. `nodate=` governs the paragraph only.

- **`nolink=True` keeps the picture a plain picture.** The card normally links
  to wherever the **first** `href` in its own paragraph goes, which is read
  back out of the copy rather than stored twice. That is right for a card whose
  copy is about one video and wrong for a notice that happens to mention two:
  on the holiday card the picture would have sent a reader from *the office is
  shut* to a basketball broadcast. Frank asked for it off. The paragraph's own
  links are untouched, and with no `<a>` around it the picture also loses the
  hover lift and the pointer cursor, which is the honest signal.

### A card's copy is ONE paragraph, so a list is `<br>` lines

The 12/23/26 Christmas programming card is the first whose copy Frank supplied
as a bulleted list -- seven programmes in broadcast order, each with its own
link. It is rendered as `<br>`-separated lines inside the single paragraph, and
that is deliberate rather than lazy.

`news_section()` emits `'<p>' + lead + item["body"] + '</p>'`. A `<ul>` in there
is closed **out** of the paragraph by the parser, which would put the list
outside the `<p>` the CSS targets: `.newsreel__copy` styles `p` alone, so the
list would fall back to browser defaults -- left-aligned bullets with an indent,
inside a block that is `text-align:center`. Centred text with a left-aligned
bulleted list in the middle of it is the worst of both. Lines keep the broadcast
order, which is the part that carries meaning, and keep the centring.

**The order is Frank's and is not alphabetical or chronological** -- it is the
order the programmes air. Do not re-sort it.

**The gap under the reel was cut by 75% on 2026-12-23.** Frank: *"Can you
reduce the white space between the bottom of the most recent polaroid update
(about the Christmas programming) and the FEATURED video section? Please reduce
it by 75%"*. `.section.home-news` now sets its own `padding-bottom` instead of
inheriting the generic `.section` value, and `ASSET_VER` was bumped with it
because `styles.css` changed. Measured at the Christmas card: **80px to 19px**
at 1024px wide, **~50px to 12px** at 375px. The floor is 18px rather than a
literal quarter of 56px because the old clamp was already pinned to its minimum
on a phone, where a 14px floor over-cut to 84%.

**One card sets the copy height for all of them.** Every `.newsreel__copy` sits
in the same grid cell (`grid-area:1/1`), so the cell is as tall as the tallest
copy. This card needs 592px at desktop width where the next longest needs 407px,
so the whole reel's copy area grew by 185px and the short cards carry that as
white space under their text. **That is a different gap from the section
padding above, and much the larger one**: measured across the nine live cards
after the 75% cut, the Christmas card's gap to the Featured section is 19px
while the shortest cards' is 462px. Shrinking `.home-news` padding further will
not touch that, because the space is inside the grid cell; the only things that
would are a shorter long card or a stage whose height follows the current
slide, and a height that changes as the reel rotates is why it was not built
that way.

**Frank was offered that change on 2026-12-23 and declined it: _"Leave it."_**
So the uneven gap is accepted, not outstanding. The reel keeps one cell sized to
the tallest copy, and a short card sits well above the Featured section. **Do
not re-propose sizing the stage to the current slide**, and do not reach for it
as a side effect of some other newsreel work &mdash; the measurements that
make it look like a defect are above, and he has seen them. On a 375px phone it is 1,257px against the Colby
card's 1,183px, so the same change costs 74px there. That is the price of a long
card, and it is worth knowing before adding another one.

**`until=` is enforced in two places, and both are needed** &mdash; the same
arrangement the fundraiser block uses, for the same reason. `news_live()` drops
the card at **build** time, which covers an ordinary day. `initNewsExpiry()` in
`site.js` removes it in the **browser** from a page that was built earlier,
which is what actually fires here: the holiday card is due off on 1/3/27 and
**the office is shut until 1/4**, so there is no build on the day it is meant
to go.

That function runs **before `initNewsreel()`**, which reads its slides and
copies out of the DOM &mdash; so by the time the reel is wired the card is
simply not there and every index, label and peek describes what is really
left. It restates the `N of M` labels and promotes a new `is-current`, because
both were baked in by `build.py` against the longer list. Doing any of this
after the reel is wired would mean re-indexing a running carousel instead.

**A pinned card that has passed its `until` day is a normal state, not a
fault.** The build drops it and the entry keeps `pin=True` until Frank takes it
out, so `verify.py`'s "pinned card is first" assertion only applies while the
card is still on the page. It was written the other way first and would have
failed every build from 1/3/27 onward.

**To add an item, put it at the top of `NEWS` in build.py.** The list is in
newest-first order by the date printed on the graphic itself, and everything
else counts itself from the list: the `n of N` labels and which card loads
eagerly. Nothing in site.js or styles.css needs touching.

Each item carries that printed date in `date=`, and the paragraph opens with
it. verify.py parses those six dates and fails if the list is not in
descending order, so the rule is enforced rather than just written down here.
Read the date off the card before typing it: in that brush face a 9 is easy to
take for a 7, which is how the golf card spent a day in the wrong place.

Three things about it that are easy to undo by accident:

- **The cards are stacked in one grid cell** (`grid-area:1/1`), not hidden one
  at a time. That is what makes the box as tall as the longest card, so the
  page below it does not jump every fifteen seconds. Swap it for `display:none`
  and the whole page starts hopping. The cost is paid the other way: on every
  card but the longest there is empty space between the text and the arrows,
  most noticeable at phone width, where the longest card runs five lines and
  the rest run three. That is the trade, and the still page is worth it.
- **A card that is not showing is `visibility:hidden`, not just transparent.**
  Opacity alone would leave every card's links in the tab order and in a
  screen reader, all but the current one invisible.
- **The middle column of the stage is `minmax(0,520px)`, not `auto`.** An
  auto column asks the image for its max-content width, gets the file's
  1080px, takes the whole row, and leaves the two small cards at zero width.
- **The first card carries `is-current` from build.py**, not from site.js. With
  JavaScript off the section is that one card and its paragraph, rather than
  an empty box the height of the tallest.

The clock stops while the pointer is over the section, while the keyboard is
inside it, and while the tab is in the background. Anything the visitor does —
an arrow — restarts the fifteen seconds from that card, so the card
they asked for gets a full turn rather than the tail of the one already
running. A visitor who has asked for reduced motion gets no automatic advance
at all; the arrows are how they get through the set.

### The pause button

Added 2026-12-18 at Frank's request, as a fourth control after the forward
arrow. It is a `.newsreel__arrow` like the other two, so the circle, the hover
lift and the focus ring are theirs and cannot drift; only the icon differs.

**The reel plays on load, and only a press changes that** (Frank, 2026-12-18:
*"an explicit press should be required to start a pause or return to the play
setting ... The default upon loading should be that the slideshow plays."*).
So `paused` starts `false`, the markup ships `aria-pressed="false"` with the
pause label, and **nothing persists the state** — site.js has no storage at
all, so a reload returns a visitor who paused to a playing reel. The build-time
markup and the runtime default have to agree, and `verify.py`'s
`newsreel-plays-on-load` is what holds them together.

**The flag it sets has to be separate from the timer.** `stop()` and `start()`
already existed for the hover, focus and tab-visibility holds, and every one of
those calls `start()` when its hold ends — so pausing by calling `stop()` alone
would be undone the moment the pointer left the section. `paused` is checked
inside `start()`, beside the reduced-motion `still`, which is the one place all
four paths run through. Proved by pausing, firing `mouseleave`, `focusout` and
`visibilitychange`, and watching the card sit still for 16.5 seconds against a
15-second interval.

**The arrows and dots keep working while paused**, and do not resume the clock:
stepping through by hand is not a request to start it again. `go()` calls
`start()`, which falls straight through on the flag.

**Pressing play starts the clock immediately**, even though the pointer is
still over the button and the hover hold would otherwise keep it stopped. An
explicit press is the visitor saying what they want, and a play button that
visibly does nothing is worse than the small inconsistency.

**Both icons ship in the button and CSS picks one off `aria-pressed`**, so the
attribute a screen reader reads is the same thing that draws the state and the
two cannot disagree. site.js swaps the `aria-label` with it — "Pause the
slideshow" / "Play the slideshow" — rather than leaving one label and relying
on the pressed state alone. The icons are **filled** where the chevron is
stroked: two 2.2px-stroked bars read as four hairlines at 22px.

Under `prefers-reduced-motion` site.js **hides the button outright**, there
being nothing to pause — and that needs **two** CSS rules, both of which were
missing at first and neither of which announces itself:

- **`.newsreel__arrow--play[hidden]{display:none}`.** `.newsreel__arrow`
  declares `display:grid`, and an author `display` beats the browser's own
  `[hidden]{display:none}`, so setting the attribute did nothing at all and
  the button sat there doing nothing for exactly the visitor it was meant to
  spare. **Any element given a `display` in this stylesheet needs this line
  before `.hidden` will work on it.**
  Hiding it is now all that is needed: with three symmetric buttons, the two
  arrows left behind still centre on the card by themselves (measured 0.0 off
  at 1024 with the pause hidden).

### The dots came off, and two rules went with them

Frank, 2026-12-18: *"please delete the tiny circles that represent each
individual polaroid update."* `.newsreel__dots`, `.newsreel__dot`, their
`is-current` / `aria-current` wiring in `site.js` and the `data-newsreel-to`
buttons in `build.py` are all gone. **Position is still announced** — each
slide carries its own `aria-roledescription="slide" aria-label="N of M"`, so a
screen reader still says where the reader is; the dots were a second, visual
copy of that, not the only one.

**Two rules existed solely to serve them and were deleted in the same pass.**
Neither is worth reinventing, so they are recorded here rather than in the
stylesheet they have left:

- **`flex-wrap` on `.newsreel__controls`**, a backstop because the dots row
  grew with the number of live cards: at 375px the row was 335px in a 335px
  column with seven cards, so an eighth would have run off the screen.
  Three fixed buttons cannot grow, so there is nothing left to wrap.
- **A `::before` counterweight**, an empty 52px flex item. Four items — two
  arrows, the dots and the pause — were asymmetric about the dots, which put
  them 39px left of the card's own centre line. Three equal buttons are
  symmetric, so centring the row now centres the buttons, and the
  counterweight and both of its media queries are gone.

### The controls sit between the card and the paragraph

Frank, 2026-12-18, asked for the three buttons *"centered under the active
polaroid update (above the descriptions)"* on the desktop and the pause button
the same way on a phone. **The move is in the markup, not in CSS** —
`news_section()` emits `{controls}` before `<ul class="newsreel__copies">` —
so the keyboard reaches the arrows straight after the card instead of after a
thousand pixels of copy, which a CSS `order` would not have fixed.

**A gap under the card that looks too big is usually the artwork.** Three of
the 21 news graphics are band-style rather than full-bleed polaroids and carry
a transparent tail inside their 1080x1300 canvas — 20% on
`news-hockey-foxborough`, which is live, and on `news-soccer-playoff-medfield`
and `news-football-south-shore`, which have both expired off the carousel and
are named here only as measurements — against 0.2% on the other eighteen. On a band
card that reads as about 80px of extra air at 375px. The layout gap is a flat
24px above the button and 26px below it, measured; **do not tune it against
whichever card happens to be first**, because the same number would then be
wrong on the eighteen full-bleed ones.

### The phone layout — arrows on the card, pause under it

Frank, 2026-12-18: *"For mobile devices only, would you please place the left
button to the left side of the displayed polaroid and the right button to the
right? The pause/play button should be below and not require scrolling to see
it."* Below 620px the arrows move onto the card's left and right edges and the
dots and pause come up directly beneath it, above the paragraph.

**The reason is vertical, and the number is worth knowing.** The paragraphs are
set at 1.4rem and the cards are stacked in one grid cell, so the copy block is
as tall as the LONGEST card — **1,183px at 375px wide**, not the "five lines"
the note above records from when the cards were shorter. That put the controls
more than 1,300px below the card: on a phone you scrolled past a wall of text
to reach the arrows, and the pause button was nowhere near the thing it pauses.

**`.newsreel__controls` takes `display:contents`**, so its four children become
grid items of `.newsreel` itself and can be placed one by one. No markup
changed and the desktop row is untouched. Three things depend on that:

- **The row's own `gap` and `margin-top` stop applying**, so the pause button
  carries its own `margin-top:24px`.
- **The arrows share the stage's grid cell** rather than being positioned over
  it, so they centre on the card's own height whatever that is, and they come
  after it in the DOM so they paint on top without a `z-index` fight.

**The arrows overlay the card, and that is the trade.** They keep 52px, which
is the touch target; the card is only 335px wide at 375px, so putting them
beside it would mean shrinking the polaroid to about 215px. What makes a
paper-coloured button read against the polaroid's own white frame is the
**shadow**, not the 1px sand border — drop it and they disappear at the edges.

**The pause button is centred by the track sizing, not by a margin.** It sits
in the `auto` middle column of the `1fr auto 1fr` grid, so it keeps the card's
own centre line whatever the arrows are; a margin would have to be re-derived
the moment a button changed width. Measured at 375x812 and at 320x667, the
smallest phone worth testing: no horizontal overflow, the button dead centre
on the card at both, and its bottom edge **413px below the top of the card**
at 320 — comfortably on screen without scrolling, which was the request.

The podcast card's link is a second short URL for the **same** Google
appointment schedule `BOOK_PODCAST` on the Create page points at: both
`calendar.app.google/uscVAZHWcLDqj9ot6` and `.../TzZCpJUT8cxB6bBd6` redirect
to the one "NCTV Podcast Slot" schedule. They are left as Frank supplied them.

The graphics are 1080x1300 **RGBA** WebP at quality 88, the full size of
Frank's originals in `../image-originals/news-*-original.webp`, and the card is
drawn at 520px so there are two pixels of image per pixel of screen. Enlarging
the card past 520px means going back to Frank for bigger originals, not scaling
these up.

**The polaroids are cut out of their background** -- transparent corners and a
slightly ragged edge, about 11px of clear margin all round. So they are saved
RGBA, never flattened to RGB, and their shadow is a `filter: drop-shadow`, not
a `box-shadow`: a box shadow draws a hard rectangle in the clear corners. The
versions they replaced, which were opaque white rectangles, are in
`../image-originals/superseded/`.

Every link in the copy was resolved
before it went in. The two in the Island Cup card are deliberately different
addresses: the first is the scheduled live broadcast, the second the
documentary.

## The equipment fundraising campaign — and how it ends

Added 2026-12-14 at Frank's request. It sits on the home page between the
mailing-list sign-up sentence and the "Latest NCTV News" label: a photograph of
the old camcorder beside the gimbal replacing it, the title spanning the card,
the summary and donation sentence beside the photo, a progress bar, and the
donors' names under it.

**It is rendered inside `news_section()`, not beside it.** That is what keeps it
directly under the sign-up sentence, and `news_section()` has **two** return
paths — the ordinary one and the one taken when no news card is live — so
`fundraiser_section()` is called on both. Drop it into the home page body
instead and it lands below the carousel.

The copy is Frank's, including the postal address — **`9 Bayberry Court`, not
`9A`**, which he corrected the same day — and **`Insta360`**, which replaced his
own first `Insta 360 Luna`. `FUNDRAISER_RAISED` and `FUNDRAISER_GOAL` are plain
integers and the bar's width is computed from them, so **raising the total is
one integer and nothing else** — not the bar, not the sentence under it, not
the `aria-valuenow` or the `aria-valuetext`, all of which are derived. **Read
both figures from `build.py`**; the raised total has moved three times already
and a number written here goes stale the next time Frank banks a cheque.

### The block stopped asking for money on 2026-12-23

Frank took off the two paragraphs that began *"To donate with a credit card"*
and ended with the postal address. The campaign has met its goal, so the block
thanks people rather than soliciting them. `FUNDRAISER_DONATE_URL` and
`FUNDRAISER_PAYEE` went with the markup, and so did `.fundraiser__give`,
`.fundraiser__address`, and `.fundraiser__give a` where it was a fourth member
of the two shared link selectors up by `.newsreel__signup`. **None of it was
left as dead styling** &mdash; a selector naming a class no page emits survives
for years and then misleads whoever greps for it.

**The Donate item in the nav bar is untouched** and still live on all 36 pages.
This removal was the fundraiser's own copy of the ask, not the site's.

Two things to carry if a later campaign brings the ask back:

- **The Stripe address was read out of `NAV`, never written a second time.**
  `FUNDRAISER_DONATE_URL` picked it back out with a `next(...)` over that list,
  which also raised rather than emitting a dead string if the nav item ever
  went. A hand-typed second copy is what briefly put the donate link on all 36
  pages. Rebuild it that way.
- **The postal address is 9 Bayberry Court, no A.**

**It also exposed a latent layout bug, which is the part worth remembering.**
`.fundraiser__img` had a 560px basis tuned on 2026-12-14 so the copy beside it
finished level with the picture &mdash; and the copy ended in the postal
address. Take 180px of text out and two things broke at once:

- **In the row**, above 1041px, the copy came up about 140px short of the photo
  and all of it fell into one hole between the last paragraph and the progress
  bar. Fixed with `align-items:center` on `.fundraiser__top`, in a
  `min-width:1041px` query. **It must stay scoped there**: the same rule is
  shared with the stacked layout, where the cross axis is horizontal and
  `center` would centre the copy *across* the card instead of down it.
- **Stacked**, at 1040px and below, `.fundraiser__intro` kept `flex:1 1 380px`
  &mdash; and once the direction turns to column **that 380px is a height**. It
  had been harmless since the day it was written only because the copy was long
  enough to fill it. With three paragraphs it is about 200px, and the other 180
  showed as a hole. Fixed with `flex:0 0 auto` in the stacked query, beside the
  same reset `.fundraiser__img` already had.

The general lesson: **a flex basis tuned against one column's content is a
measurement that silently expires when the content changes**, and in a
container that changes direction it stops even meaning the same axis.

### It used to remove itself on 1 January 2027. The campaign succeeded first

**All of that machinery is gone as of 2026-12-23 and this section is the record
of it**, because the arrangement was deliberate and a future reader finding its
remains should know it was retired rather than lost.

What it was: Frank, 2026-12-14, *"On January 1st, please automatically remove
the entire fundraising section."* It ran on two halves, both needed. The build
half had `fundraiser_section()` return `""` once `fundraiser_days_left() <= 0`,
so a build on or after the deadline emitted nothing. The browser half had
`initFundraiserDeadline()` in `site.js` strip the block out of a page that had
been *built earlier*, which is the ordinary case on a site nobody rebuilds
daily — without it the page would have sat at "0 Days Left" until the next
deploy. The title itself was a countdown: `build.py` wrote a number into
`<span class="fundraiser__count" data-countdown-to="2027-01-01">` and the
browser corrected it on load, both sides counting in New York time, comparing
two UTC midnights so a DST boundary could not shift the count by a day.

**Why it went.** The campaign hit its goal, and Frank replaced the title with
*"Goal Achieved! NCTV's Equipment Fundraising Campaign Is a Success"* &mdash;
then trimmed it **twice more the same day**, at his own request: first dropping
`NCTV's`, then `Campaign`. What `FUNDRAISER_TITLE` holds now is **"Goal
Achieved! Equipment Fundraising Is a Success"**, and the longer wordings
survive only as quotations in this file and in `DECISIONS.md`, where they are
history rather than the current title. The shorter it got the better it set:
it is one line from 768px up, and three clean lines at 375px with no overflow.

A success notice has the opposite need from a countdown: his own copy tells
people the cameras can be booked **from 1/3/27**, which is after the date the
block used to delete itself on. Left alone, the thank-you would have vanished
two days before the thing it promises.

**So the block now stays until Frank says otherwise. Taking it down is a
request, not a date** — there is no longer anything that will do it on its own,
and nobody should assume there is.

**What came out, and why it was all one removal:** `FUNDRAISER_DEADLINE`,
`fundraiser_days_left()`, `fundraiser_title_html()`, `FUNDRAISER_TITLE_TAIL`,
the `zoneinfo` import that existed only for that New-York-midnight sum, and
`fundraiser_section()`'s early return. `FUNDRAISER_TITLE` is a flat string in
their place.

**`site.js` was not touched, and does not need to be.**
`initFundraiserDeadline()` opens by looking up
`.fundraiser__count[data-countdown-to]` and returns at once when it is absent.
The title no longer emits that span, so the browser half is disarmed by the
`build.py` change alone. The function is left in place rather than deleted:
it is inert, and it is the thing to restore first if a future campaign wants a
countdown again.

### The goal burst

Frank, 2026-12-23: *"put some activity marks or sparks at the end of the
progress bar to show that it reached its destination."*

**It is drawn only when `raised >= goal`**, off the same two integers as the
fill, so it cannot congratulate a campaign that is still short and it stops
being drawn if the goal is ever raised above the total. It is `aria-hidden`:
the sentence under the bar and the track's `aria-valuetext` already say the
goal was reached, and a screen reader should not also hear a row of decorative
stars.

**It sits outside the bar, and it did not start there.** The first version was
small and white inside the fill's rounded cap; Frank asked the same day to
*"make the sparks bigger and be placed outside the progress bar"*. Moving it
out flipped two of its three decisions, which is why they are written down:

- **It cannot live inside `.fundraiser__track`.** The track is
  `overflow:hidden` — that is what gives the fill its rounded cap — and it
  sliced the burst in half. Hence `.fundraiser__bar`, a wrapper that is the
  flex child instead, with the burst positioned against it. **This held in both
  versions** and is the reason the wrapper exists at all.
- **The rays are green again now that they are outside.** Inside the cap they
  had to be white: `#2C8A43` on `#71C26D` is too close to read and came out
  looking like a smudge on the bar. Out on the page's `--fog` the reverse is
  true and white would vanish, so they are `--green-deep`. **The colour follows
  the backdrop, not taste** — move the burst again and it changes again.
- **The resting opacity is the visible value, not zero.** The stylesheet's
  global `prefers-reduced-motion` block ends `animation:none !important`, so a
  burst hidden in its base rule and revealed by keyframes would be **invisible
  to a reader who asks for less motion**, and to one with JavaScript off. The
  base is visible and the keyframes start from 0 with `both`, which holds that
  first frame through the delay. This is also why the pop animates **opacity
  and scale on the parent `<span>`**, not on the rays: each ray already carries
  its own `rotate()+translateY()`, and an animation touching transform would
  throw that away and stack all eight in the middle.

**It went through a larger version and came back, and the shape you see is the
earlier one.** Asked to make it *"even bigger and more prominent ... above and
below the end of the bar itself"*, it grew to a 32&times;52 taller-than-wide fan
reaching 15px above and below the bar. Frank then asked for **the previous
shape and size back, keeping only the flash that had arrived with it**. So the
geometry is the earlier one restored and the animation is not &mdash; that
mixture is deliberate, not an oversight, and the stylesheet says so where
someone might otherwise "tidy" it.

Two findings from the larger attempt are worth keeping, because they decide
what is possible if the question comes round again:

- **The burst can grow up and down almost freely; sideways it cannot.** The row
  is only as tall as the 22px track and the burst is absolutely positioned, so
  vertical growth moves nothing. Sideways it is boxed in between the bar and
  the `$3,900` label, whose flex gap closes to 10px on a phone, so every pixel
  of width comes straight out of the bar.
- **A taller fan collides with the sentence below.** At 15px of reach the
  lowest ray crossed the `$3,900 raised` line on a phone, which is why
  `.fundraiser__raised` briefly carried a 20px top margin instead of 10.

**It is half a ring now, and it sits on the bar's end.** Frank, 2026-12-23:
*"delete the 3, left-most sparks of the burst and move it flush with the end of
the progress bar."* It was eight rays evenly round a circle, centred 20px clear
of the bar.

**Five rays**, fanning from straight up, through right, to straight down, so it
reads as sparks thrown *off* the end rather than a ring sitting beside it. They
keep their original numbering and turns &mdash; 6, 7 and 8 were simply deleted
&mdash; so the remaining four gaps are still `.125turn` apart and the shape is
a true half of what it was. Long on the cardinals, short on the diagonals;
with five that falls out as long/short/long/short/long, symmetric about the
horizontal.

**Which three were the left-most was settled by measuring the rendered page**,
not by reading the rotations. The fan is written in turns and it is easy to
count the wrong way round; the measurement named 6, 7 and 8, and deleting any
other three would have left a shape that still pointed back over the bar.

**The count is load-bearing.** The long/short split is `nth-child` odd/even and
nothing else, so adding or removing one `<i>` in `build.py` silently reshuffles
which rays are long. The number lives in two places that must agree: the
`"<i></i>" * 5` in `fundraiser_section()` and the five `nth-child` rules here.

**Flush is an equality, not a position.** `.fundraiser__spark`'s `right` equals
`.fundraiser__bar`'s `padding-right` &mdash; both 24px &mdash; and because an
absolutely positioned child is placed against its containing block's *padding*
box, that equality puts the zero-sized burst box precisely on the track's right
edge, where the fill's rounded cap reaches furthest. **Change either number
alone and the burst drifts off the end.**

**The strip came down from 42px to 24px with the move**, and the bar got the
other 18px of its length back &mdash; worth having on a phone, where the track
went from 157px to 175px. 24 is measured: with the centre on the bar's edge
rather than 20px clear of it, the furthest thing to the right is the upper
scattered dot at 19px, leaving 5px before the flex gap starts. Checked at 1280,
1024 and 375; flush at all three, clearing the `$3,900` label by 17&ndash;21px
and the sentence below by 6px.

### The flash

Frank: *"make them flash along with the progress bar."* **One cycle drives
both** — same 1.8s duration, same 3.13s delay, same easing on
`.fundraiser__fill` and on `.fundraiser__spark`, so they are in lockstep rather
than merely both moving. Sampled over a full cycle, the bar's brightness and
the burst's opacity peak and trough together.

It starts after the pop finishes, so the sequence is **fill, pop, then the
steady pulse** — three stages that do not overlap.

**The bar's flash is `brightness` AND `saturate`, not brightness alone.**
Brightness on its own walks `#71C26D` toward white and the peak reads as the
bar *fading* rather than lighting up, which is the opposite of a flash. The
saturation lift keeps the green green while it brightens. A glow would have
been the other option and is not available: `.fundraiser__track` is
`overflow:hidden`, so a `box-shadow` on the fill is clipped.

**All five rays flash in unison.** They used to twinkle on eight staggered
offsets, which is gone &mdash; a stagger reads as shimmer, and he asked for a
flash. **There were eight rays when that stagger was written**; the three
left-pointing ones came off later the same day, and the flash never cared how
many there are, since it animates the `.fundraiser__spark` wrapper rather than
the individual `<i>` children.

**It is opacity only, with no scale pulse.** The larger burst had one. At the
present size it would push the lowest ray from 6.5px below the bar to 8.6px,
against the 10px that separates the bar from the `$3,900 raised` sentence —
about a pixel of clearance on a phone. Flashing without moving also matches the
bar, which brightens without changing size, and it keeps *"the previous shape
and size"* literally true at every moment rather than only at rest. **Put a
scale back and `.fundraiser__raised`'s margin has to grow with it.**

**On the rate.** 1.8s is about 0.55 flashes a second, far under the three-a-
second threshold at which flashing content becomes a seizure risk, and it is a
brightness swing rather than on/off over a small area. The global
`prefers-reduced-motion` block at the foot of the stylesheet ends
`animation:none !important`, which stops both halves outright — that is the
real accommodation, and it leaves the rays at their resting opacity and the bar
at its normal green, since the filter exists only inside the keyframes.

**The timing is the point of it.** The fill takes `.18s` of delay plus `1.15s`
of travel, so the burst waits `1.33s` and only then pops — it reads as a
consequence of the bar landing rather than as decoration that was always there.
Each ray then breathes on its own offset, which is what stops it looking like a
frozen asterisk.

### The lettering, and which of the two headings tilts

The campaign title and the donors heading share one cartoon face — Fraunces 700
at `"opsz" 144`, charcoal `#1F242B` with a hard grey drop shadow — through **one
selector list**, `.fundraiser__title,.fundraiser__donors-head`. Restyle one and
the other follows, which is the point.

**The tilt is on the donors heading alone.** Frank asked for the title *"completely
level"*, and the rotation moved onto the heading rather than being cancelled on
the title. The same angle reads differently on the two: a short stack in a narrow
column looks hand-placed, a line running the full width of the card looks like it
has slipped.

**The donors heading's size is a clamp, not a measured fit.** Frank asked for it
to fill the white space below it, and that column's height follows how many
donors there are — a figure tuned to thirteen names would be wrong at fourteen.

**The title spans the whole card**, outside `.fundraiser__intro`, so the copy
beside the photograph starts higher: *"I don't like how [the address] extends
below the picture."*

### The photo is 560px against a 1120px file

Exactly 2x, which is the site's rule for every image. **Change one and you must
change the other** — `FUNDRAISER_IMG_W, FUNDRAISER_IMG_H = 1120, 756`, rendered
at `max-width:560px`. The original is 1600x1080 in `../image-originals/`, so a
larger render is available without going back to Frank.

Three traps were hit getting the row to behave, all of them general to flex:

- **An image flex item's default `min-width:auto` floors it at its own rendered
  width.** At 860px the photo refused to shrink below 560 and crushed the copy
  to a 138px column 1,037px tall. `min-width:0` releases it; both columns carry
  it.
- **Flex-basis decides who yields, and the shrink factor sets the rate.** The
  photo is `flex:0 2 560px` and the copy `flex:1 1 380px`, so the photo gives
  way at twice the rate. With the copy at a 300px basis against the photo's 560
  it was crushed to 287px at a 1000px window.
- **A stacked photo still needs its cap.** Below the breakpoint the row becomes
  a column, and without `max-width:560px` the photo filled the whole column —
  812px from a 1120px file, 1.38x density, breaking the 2x rule. It keeps the
  cap and takes `margin-inline:auto`.

**The breakpoint is 1040px**, raised from 760 because the full-width title left
less room beside the photo than the old layout did. Measured at 1041, 1120,
1440, 1920, 960 and 375: no horizontal overflow, the address never below the
photo on desktop, density 2.00 from 1440 up.

### The donor chips

Tilted pill stickers in **five** colours with an emoji each, `--c1` to `--c5`.
**Five, not six**: six over a three-column flow locked into vertical stripes, and
the colour dropped was a blue that read as a link. Each chip's text contrast is
measured against **its own tint**, never against the card behind it.

**They jiggle on hover** (Frank, 2026-12-14), and the stylesheet used to record
that they deliberately had *no* hover state, nothing in that list being
clickable. That reasoning now governs the **shape** of the effect rather than its
absence: movement only, no colour change, no underline, no cursor change, so it
reads as a sticker being bumped rather than a link. The comment was rewritten —
a note left contradicting the code is worse than no note.

**`donor-jiggle` rebuilds each chip's own `--tilt` with `calc()` at every
keyframe.** A keyframe that sets a bare `rotate(...)` throws the per-chip tilt
away and the sticker snaps upright for the length of the animation. It is also
behind `@media (hover:hover)`, since a hover does nothing on a touch screen.

### The progress bar fills on scroll, not on load

Frank asked for it to animate "when the page loads". **It animates when it comes
into view instead**, via `.fundraiser.in` and the existing `[data-reveal]`
observer, and he was told why: at a 900px viewport the bar sits 632px below the
fold, so an on-load animation would finish before anyone could see it.

Two details worth keeping:

- **`@keyframes fundraiser-fill` has only a `from`.** The browser uses the
  element's own underlying value as the implicit final frame, so the bar
  animates from 0 to the inline `width:NN.NN%` **without the stylesheet knowing
  the number**. The percentage appears nowhere in `styles.css`, and it must
  not — that is what lets the total change without touching the CSS.
- **It animates `width`, not `transform:scaleX`.** The bar's caps are fully
  rounded, and scaleX squashes the cap into a flat ellipse for the length of the
  animation.

**The bar lands a fraction short of its own inline width** — measured 75.09%
against an inline 75.26% when the total was $2,935. That is a 1.3px rounding
the bar showed before any animation existed, not a defect of this one, and it
scales with whatever the figures are.

The site's `prefers-reduced-motion` block carries
`*,*::before,*::after{animation:none!important}`, so the jiggle and the bar fill
are dropped for a visitor who asks for less motion with no extra work here, and
`initReveal()` adds `.in` up front in that case so the bar is simply drawn full.

## Clickable sponsor logos

Four banners carry them now. Two mechanisms, both laid over ONE flat image, both
positioned in the artwork's own pixels so the overlay rescales with the picture:

| where | helper | shape |
|---|---|---|
| Shorts Fest top banner | `disc_sponsor_links()` | centre + radius |
| Nantucket Life sponsor banner | `disc_sponsor_links()` | centre + radius |
| The 2026 Shorts Fest sponsor flyer | `box_sponsor_links()` | rectangle |

**Two of these came off on 2026-12-15** -- the New Moon Fest top banner and the
New Moon 2026 sponsor flyer -- when that page's sponsor section was rebuilt as
the tiered wall described under "The 2026 sponsor wall" below. Their helpers,
their hotspot tables and their artwork are all still in place and uncalled, so
the count here moves without anything being deleted. The paragraphs below
describing both still hold for the Shorts Fest pair and for the measuring
discipline; they are the record of how the New Moon ones were built.

A disc hotspot is a **square** box in artwork pixels, because that is what makes
`border-radius:50%` trace a circle instead of an ellipse. `verify.py` asserts
the squareness for every one of them.

**Measure the boxes off the artwork; never by eye.** For the Nantucket Life
banner (added 2026-10-31) the field is a blue gradient at saturation 135-170
and both seals are drawn in neutral ink at saturation 0, so thresholding on
saturation separates them in one pass. Watch for a logo arriving as **more
than one component**: the NHA seal comes back as the white ring outside its
black band plus the white centre inside it, and the two have to be unioned
before the bounding box means anything. The Chamber's is a single disc.

**Then check the numbers against the picture, not against themselves.**
`verify.py` walks 36 points round each shipped circle and requires ink at
`0.95r` and field at `1.08r`. That is the check that fails when the banner is
redrawn — a hotspot that has slid off its logo is still perfectly valid markup
and still passes every structural test.

The Nantucket Life banner takes **no `data-reveal`** on its `.sponsor-map`
wrapper, unlike the two festival ones: it has always been painted with the
page, and adding one would fade it in.

Both of its addresses were loaded on 2026-10-31 before going in — `nha.org`
answers "Home - Nantucket Historical Association", `www.nantucketchamber.org`
"Home - Nantucket Island Chamber of Commerce". Probe, do not assume: a 200 can
still be a parked lander.

## The FilmFreeway Gold button

Three of them: two on the New Moon Fest page (Frank, 2026-10-30) and the
home page's 11/1/26 carousel card (2026-10-31). Each replaced a "click here"
link, and each reads "...click this button:" followed by the card. **No full
stop after it** -- a period against the button reads as a stray mark.

- **One artwork, `assets/filmfreeway-gold.webp`**, shipped at 420x60 for a
  210x30 box. Frank has supplied the same 1669x248 PNG twice; check
  `../image-originals/` before encoding a new one, because a second copy of
  the same lockup drifts the moment one of them is re-exported.
- **`a.ff-btn` must stay after `.news-list a` and `.nmf-rules__submit a` in
  `styles.css`, and must keep its `a`.** Those two rules dress a link for
  words -- an underline in one, a green border-bottom and 1px of bottom
  padding in the other -- and are (0,1,1). A bare `.ff-btn` is (0,1,0) and
  loses to them, which draws a green line under the card and shoves it off
  centre. Equal specificity plus later position is the whole mechanism.
- **All three go to `filmfreeway.com/NEWMoonFest`.** The two on the New Moon
  Fest page pointed at `filmfreeway.com/dashboard` -- a visitor's own
  FilmFreeway account -- from 2026-10-30, which was what Frank asked for at
  the time; he moved them to the festival page on 2026-10-31 once the home
  card went in. The constant that held the `/dashboard` value is gone, not
  kept as a second name. `verify.py` now holds all three to ONE address and
  asserts no `/dashboard` link survives anywhere.
- **`NEWS` is built thousands of lines above `NMF_SUBMIT_URL`**, so the home
  card carries `NMF_SUBMIT_URL_LITERAL` declared beside `NEWS` instead. Same
  constraint as `PAGE_ONLY_PARTNERS`. Change one and change the other.
- **The card's picture is a link too**, and `news_section()` takes its href by
  reading the first `href="..."` out of the copy. Putting a button in the copy
  silently moves the picture's link with it, which here is what you want --
  but a button pointing somewhere else would drag the picture along.

## Page types

- **Standard pages** (home, staff, contact, classes, create, professional
  services) — built inline.
- **Channel pages** — Civic TV, Nantucket Life, Sports Connection.
- **Event pages** — Shorts Fest, New Moon Fest. Hand-built custom layouts;
  read the functions before editing.
- **Partner pages** — 20 in all: 15 with a tile in the grid (`PARTNERS`)
  and 5 reached only from elsewhere (`PAGE_ONLY_PARTNERS`, which is where the
  Community Foundation's four Initiative Funds sit).
  - **Every one of them is custom now.** All twenty are listed in
    `CUSTOM_PARTNER_PAGES` and built by `custom_partner_page()` further down
    the file, so the generic partner loop below that set has nothing left to
    build. It is kept for the next partner added tile-first. `video_page()`
    itself is still live — Civic TV and Sports Connection use it.
  - Entries in `PAGE_ONLY_PARTNERS` must be **string literals**: that list sits
    thousands of lines above where `CFN_PAGE` and the rest are defined.
  - **The logo grid is drawn alphabetically**, by the same `label_key()` the
    section headings use, so the order the list is written in does not matter
    (Frank, 2026-10-25). `partner_buttons()` does the sorting, and the home
    page draws the same grid, so both pages agree. The Community Foundation's
    four Initiative Fund logos, in the section below the grid, are sorted the
    same way by `cfn_funds_section()`.
  - **Both pages show all twenty.** The home page drew only the 15-tile grid
    until 2026-10-31, so the Foundation and its four funds appeared on the
    Nonprofit Videos page alone; it now draws `cfn_funds_section()` too. Two
    things that shape how:
    - It goes **inside** the `section--paper` block, after that section's
      `.wrap` closes -- the same shape the hub page uses. `.cfn-funds` brings
      its own `.wrap` and sets no background, so dropped between the two paper
      sections it reads as a fog-coloured stripe.
    - `cfn_funds_section(lazy=)` mirrors `partner_buttons(lazy=)`: lazy on the
      home page, where it is five screens down, eager on the hub, where it is
      the content.
    `verify.py` checks the PAGES, not the tiles -- it lists `partner-*.html`
    off disk and asserts every one is reachable from a logo on both pages. A
    fund added to `CFN_FUNDS` with no page, or a page with no logo, fails
    there; a tile count would not notice either.
- **School Videos** (`videos-school.html`) — one page covering several
  organizations. See "School Videos page specifics" below.
- **Live TV** (`videos-live.html`) — the embedded broadcast player. See
  "Live TV" below.

### Meeting titles

Every recorded-meeting title leads with its date in the School Committee's form:
abbreviated month with a period (May takes none), the day with its ordinal
suffix, then the year and the body, and no dash between them —
`Sep. 15th, 2026 School Committee`. The 2,732 Civic TV titles were converted to
this from `September 15, 2026 - School Committee` at the site owner's request.

Nothing in build.py parses these dates: a civic card's quarter comes from the
third element of its tuple in `CIVIC_BOARDS`, and the agendas and descriptions
are keyed by video id, so the format is display only as far as the build goes.
`verify.py` does read them, to check that each list runs newest-first, so a
date typed into a title wrongly is now a build failure rather than only a
wrong-looking card — it also supplies each thumbnail's
`alt` text. Dates written inside an agenda or a description are the meeting
posting's own wording and are left long.

**Two boards have no quarter row.** Public Forums never had one. Annual/Special
Town Meeting lost its on 2026-10-27 at Frank's request: the meeting sits once a
year over two or three evenings, so every year drew four quarter buttons with
three greyed out. `CIVIC_NO_QUARTERS` in `build.py` names those boards and
`civic_board_picker()` puts the cards straight under the year, keeping their
agenda and warrant buttons. The month is still stored in every tuple — keep
filling it in, since a board can be taken back out of that set.

**Meetings are stored oldest-first and drawn newest-first.** `civic_year_cards()`
and `civic_forum_cards()` reverse the list as they render, so a quarter or a
forum year reads newest at the top; every list on the School Videos page does
the same through `programs_section(..., newest_first=True)`. The reversal is deliberately
at render time and not in the data, which keeps the storage order stable while
the page order is derived from it. The hairline still falls between cards,
since `rule=(i != last)` is applied after the reversal.

**Place a new meeting by its date, which usually means appending.** A meeting
is normally the newest in its year, so the end of the list is where it goes --
and because the list is drawn in reverse, that puts it at the top of its
quarter. But appending is a *position*, not a date: append a meeting posted
late, or a backfilled re-upload, and it lands above meetings that happened
after it. Appending a January meeting in December tops the Jan-Mar panel above
March. So insert at the position the date gives it, and append when that
position is the end. `verify.py` fails the build on either mistake, which is
the backstop, not the rule.

`verify.py` checks the order from the BUILT page and never from
`CIVIC_BOARDS`: measuring the literal reports every list as backwards when the
page is perfectly right, which is a mistake that has already been made once.

**A card whose title has no readable date is dated by `CIVIC_CARD_DATES`**,
which sits under `CIVIC_FORUMS` and renders nothing. Six cards need it: four
Public Forums, one video that was never streamed, and the Article 12 info
session. The rule, Frank's from 2026-11-05, is the **streaming date**, or the
posting date when the video was never a stream, and `verify.py` fails on an
undated card missing from the table. All six were already in the right place,
so adding it moved nothing.

A title that does carry a date still wins over the table. `ymII7Vgyx04` is
cross-listed as an undated Public Forum and as "Feb. 2nd, 2019 Nantucket: 2030
& Beyond" under Select Board 2019; one entry places the first and the title
places the second.

Two rows are worth not "simplifying". `rr8dnFrxNCY` prints its date as
`7 18 18`, which the date reader cannot parse, and its upload is a week after
the meeting -- taking the upload date files it above the Jul. 23rd forum.
`Wcgd7v_Kvsk` was an evening stream, so its UTC upload lands the next day and
would date it May 1st instead of Apr. 30th. Both are enforced by the check,
not just written here.

**A board opens on its newest year and newest quarter.** Frank asked for this
on 2026-11-05: clicking a board name used to open the board and stop there,
leaving both rows unselected until he picked a year himself. `restoreYear()`
and `restoreQuarter()` in site.js now fall back to `newestPick()` whenever the
remembered choice cannot be honoured — on the first board of a session, when
nothing is remembered, and on a board whose archive does not reach the
remembered year or whose newest year lacks the remembered quarter.

The remembering still comes first and is unchanged: pick 2019 Jul-Sep on one
board and the next board that has it still opens there. The fallback never
writes to `civicPick` and never goes through `.click()`, so a quarter nobody
chose cannot overwrite the one they did — the boards in between open on their
own newest and the reader's choice comes back afterwards. Annual/Special Town
Meeting and Public Forums have no quarter row at all, so they stop after the
year.

The year and quarter buttons are not reversed — they stay oldest-left, by
request. Nantucket Government 101 is not a meeting list and keeps its own
order.

### A Civic TV description stops at 2,800 characters

Frank's rule of 2026-12-18. **No description on `videos-civic.html` may run
past 2,800 characters**, and `verify.py`'s `civic-desc-ceiling` fails the build
on one that does.

**Annual and Special Town Meeting are exempt**, by his own instruction: those
cards carry the Town's warrant and action summary in the document overlay
rather than a description written here, so their length is not ours to set.
They hold no `CIVIC_DESCRIPTIONS` entry at all today — the exemption exists so
that adding one later does not fail a build.

Three things about it:

- **The exemption is by video id, read out of `CIVIC_BOARDS`, never by title.**
  "Town Meeting" also appears in two Finance Committee titles (the 2022 info
  session and technical amendments) and three Public Forum ones, so matching
  the phrase would exempt five cards the ceiling does govern. Proved by
  padding `U8OzJKiZ5tE` past the ceiling and watching it fail.
- **The check measures the BUILT page, not `CIVIC_DESCRIPTIONS`.** The literal
  is not the whole description — the HDC entries are `HDC_SUMMARY_PREFIX +
  "..."` and gain their lead at build time, which is also why
  `ast.literal_eval` cannot read that dict — and the rendered paragraph is what
  a reader gets.
- **The clamp is not a substitute.** Every description is cut to ten lines
  behind "Click to See More", so an overlong one looks exactly like a correct
  one on the page. That is why this is a check and not a note.

What prompted it: the December 16, 2026 Select Board card. The County
Commissioners and the Select Board were posted for one sitting, 3h15m, with a
whole FY2028 budget presentation in it, and the description came out at 5,443
characters against a page whose previous longest was 2,825. Four descriptions
were over the line when the rule went in and all four were trimmed; the
longest on the page now is that one, at 2,798.

**A long meeting is not a licence to run long.** Compress — the county
business to a few sentences, the routine votes to one each — and spend the
room on what the meeting was actually about.

### Adding another custom partner page

`custom_partner_page()` takes a logo, mission text, website phrase, and a list
of `(section label, videos)` groups. ~10 lines. Add the page to
`_PARTNER_ORGS` as well, or the description check at the foot of `build.py`
stops the build. `videos` is one of four shapes:

- a flat list of `(video_id, title, description)` — Dreamland, Linda Loring
- a dict of `{year: [(video_id, title, description), ...]}` — Atheneum,
  Book Festival
- a `Subgroups([...])` list of `(label, videos)` pairs — no page uses it now
- a `Picker([...])` list of `(label, videos)` pairs — NHA

The dict form renders a row of year buttons (oldest left, newest right) with one
year's videos visible at a time, driven by `initYearPicker()` in `site.js`. A
year may be listed with an empty list to reserve its button before the videos
exist; the picker opens on the newest year that actually has any.

`Subgroups` nests one more level of accordions inside a section instead of
listing video cards. It nests arbitrarily deep, and `program_group()` styles
every level past the first with `dl-group--sub` (indented, one size down). The
NHA's two Browse lists were its only users until they became `Picker`s, so it
is live but unused — keep it for the next section that wants nested rows.

`Picker` holds the same `(label, videos)` pairs but draws the children as a
wrapping row of buttons over a single panel rather than a column of accordion
rows — see "NHA page specifics" below. Reach for it when a section has enough
children that a stack reads as a list to scroll past rather than a set of
choices to pick from. Nothing is open on load, and a second click on the open
button shuts it. A child may itself be any of the four shapes, so a `Picker`
panel can hold a year picker of its own; `initYearPicker()` scopes its buttons
and panels to one picker's own level so the two do not fight, and the
`.yearpick--labels` rules use child combinators for the same reason.

A group may carry a third element, `(label, videos, intro)`: a note set once at
the top of that section. It exists for text that would otherwise repeat on
every card inside it -- the Arts Council closes all four Emergence episodes
with the same paragraph about the series, so the paragraph is the section's
note and the cards carry only what differs. Prefer this to deleting a partner's
own wording.

**Section order is alphabetical and enforced in code.** `custom_partner_page()`
sorts the groups it is given by `label_key()`, so the order they are written in
does not matter and a section added later cannot land out of order (Frank,
2026-10-25 -- "Halloween Parade" had arrived after "Talk of the Town" on the
Chamber page). `label_key()` strips markup and entities, ignores leading
punctuation so `&rsquo;Sconset` files under S, ignores a leading "The" so
"The Cranberry Bogs" files under C, and case-folds. Only "The" is dropped --
no section starts with "A" or "An", and guessing at articles that are not
there would file a future section where nobody looks for it. Digits sort
before letters, so "50th Anniversary Video" leads the Land & Water Council
page. Only the top-level sections are sorted -- the children inside a
`Picker` or `Subgroups` keep their list order, some of them being
chronological.

A final `collapsible=False` argument renders the groups permanently open, with
a plain heading in place of the click-to-toggle summary. The Book Festival
archive uses it; nothing else does.

An empty group list is fine: `programs_section()` renders nothing at all rather
than a bare "Programs" heading over empty space, so a page can go up with its
banner and mission before any videos exist. The Civic League page is the
current example.

## Film panels — the two festival pages

A film is a `(button_title, slug, detail)` tuple. `SHORTS_2026` holds the
Shorts Fest 2026 Official Selection; `NMF_2024` / `NMF_2025` / `NMF_2026` hold
the New Moon Fest selections. `movie_panel_html()` builds one panel from the
`detail` dict and is shared by both, which is why it is defined above the
Shorts Fest page rather than beside the New Moon lists where it started.

`detail` is `None` until the film's content arrives. It needs **all three** of
`poster`, `meta` and `synopsis` or it raises, so a film without them gets a
short "coming soon" panel instead — never a button that does nothing when it
is clicked. `quotes`, `credits`, `directed` and `title` are optional;
`title` overrides the button's label when the two differ.

The two pages differ in one way only: New Moon wraps its lists in a year
picker, Shorts Fest does not, because its other years live in the Awards,
Festival Photos and Watch Past Films sections. Both rely on
`initMoviePicker()`, which scopes on `.pastsel__movies` and the panels beside
it — **those two `<div>`s have to stay siblings.**

### Links in a synopsis

Allowed, and Zubbies is the precedent (2026-10-29): Frank supplied the film's
own site and asked for it. Same markup as every other outbound link on the
site, `target="_blank" rel="noopener"`, written straight into the synopsis
string. **Probe the domain before linking it** — a 200 is not enough, check
the page is what it claims to be, the way [[auction-partner-links]] does.

### Where the credits go

**Always below the poster, on both pages.** The block is a third child of
`.movie-panel` — `.movie-credits-wrap`, a row of its own under the poster and
the synopsis — for every film with credits, however few. Frank settled this
on 2026-10-28, Shorts Fest first and then New Moon. A long list beside the
poster had pushed the poster far up the page; putting *every* list there is
what makes the panels read the same whether a film has five credits or
fifteen.

There is no "beside the poster" branch any more. If one is ever wanted again,
it is a second parent for `inner` in `movie_panel_html()`, not a CSS change.

**How many columns** is the separate question, and `CREDITS_COLUMNS_FROM = 8`
answers it: eight or more **lines**, or a `None` in the list, and the wrapper
takes the `--cols` modifier. Lines, not entries — `credit_lines()` estimates
them at `CREDITS_LINE_CHARS = 40` to the line, which is the measured capacity
of the 341px single column at 18.4px. Stick Shadow Path is why: seven credits
but eleven lines, because `Special Thanks: Anne Kuszpa, Nantucket Party
Rentals, 97.7 ACK FM & Chip Webster Architecture` is one entry and three
lines. Counting entries left it in a single column 354px tall, taller than
Put on a Sweater's sixteen credits set in three. Without it the list sets in one column at the
width the first column would have had, starting at the poster's left edge.
Two columns of two names with a third of the panel of air between them reads
as a mistake; and left to run the whole panel, a short list would be one
1072px line with 800px of air after it, out of line with the columned panels
above and below.

**The column count steps with the room, in two stages:** two columns from a
640px block, three from 960px, and the three-column gap drops to a flat 24px
where the two-column one is `clamp(24px,3vw,46px)`. That 18px is not cosmetic
— at the wider gap three columns across the 1072px panel leave 329px each,
and `Director of Photography: Greg Shephard` wraps at 329px but not at 341.
If the credits font size changes, re-measure both thresholds.

Only `.movie-credits-wrap` carries `container-type`, so the `@container`
rules that turn the columns on cannot match a short list — there is nothing
to re-check in the CSS when the threshold moves.

A credit that is itself a whole cast list (`Starring:` + twelve names, 203
characters on Essex Girls) sets as one six-line block that `break-inside`
keeps together, so the balancer leaves that column short. That is the right
trade: splitting a cast list down a column gap is worse than a ragged edge.

Two things to leave alone. Each credit is its own `<span>` with
`break-inside:avoid`, which is what stops a credit that wraps from being split
down the middle of the column gap. And the columns **must** stay behind a
query of some kind: a `None` in the list emits a *forced*
`break-before:column`, and a forced break makes a second column even where
only one fits, which put the cast off the side of a phone screen.

A `None` is not a credit. It means "start the second column here", which is
how the crew and the cast land in a column each instead of wherever the
browser's balancing happened to fall.

### The poster

```
python3 tools/film-poster.py SOURCE SLUG [--pad]
        [--16x9 [--left|--right] [--top|--bottom]]
```

writes `assets/SLUG-poster.webp` and keeps the supplied file in
`image-originals/`. 920px wide, because every image here is encoded at twice
its rendered width and the Shorts Fest poster renders at most 460px.

**The two pages render the poster at different sizes.** New Moon's are
portrait one-sheets and keep the shared `clamp(220px,26vw,300px)`; Shorts Fest
sends 16:9 frame grabs, which read as a thumbnail at that width, so
`.shorts-selection .movie-poster` overrides it to `clamp(280px,40vw,460px)`.
The New Moon files are only 527-600px wide, so widening the shared rule would
upscale them -- that is why the override is scoped rather than global.

Frank sends these as frame grabs, letterboxed inside a 4:3 or square frame.
**The bars are not pure black** — 27/255 on the first one — so detection has
to compare each line against the outermost line, not against black, and it
still lands a few pixels inside the picture, which stretched a face by 0.7%.
The tool squares a nearly-16:9 crop up to exactly 16:9 for that reason.

**`--pad` is the opposite, and a title card usually needs it.** A card that
arrives trimmed to its own text — Stick Shadow Path came as 1406x388, words
on black — would be *cropped tighter still* by the default path, to the
bounding box of the lettering. `--pad` instead fills the short axis out to
16:9 in the border colour, putting the card back the size it was in the film.
It asserts the corner really is black first, because the fill is black.

**`--16x9` forces the centred exact-16:9 crop** that `snap()` otherwise
applies only within 3%. Use it when Frank says a poster is 16:9 and the file
is not: Stick Shadow Path's arrived 640x416 (1.538:1) and lost 28px off the
top and bottom.

**`--left` / `--right` take that crop from one edge instead of the middle**,
for a frame whose title sits off to one side. The One Star Weekend is
2000x900 with its title running to x=1892; centred, the crop ends at x=1800
and cuts the word in half, so it is built `--16x9 --right`. **Measure where
the title ends before choosing** — threshold the bright pixels and read the
bounding box, the same discipline as [[sponsor-flyer-image-map]].

**Threshold on the lettering's colour, not on brightness**, when anything
else in the frame is bright. No Matter What is cream type over open ocean,
and a plain `>230` threshold returned x=54..1998 — it was measuring the
whitecaps. Keying on the cream instead (`g - b > 25`) gave the real extent,
x=138..1878, and the difference is between thinking the title touches the
edge and knowing it clears by 109px.

**`--top` / `--bottom` do the same on the vertical axis**, for a 4:3
photograph whose subject is not in the middle of the frame. The Keeper
arrived 1446x1088 and loses 275 rows: the lighthouse lamp's burst runs
y=150..230, so a centred crop starts at y=137 and shaves the halo, while the
bottom 188 rows are unlit foreground at a mean brightness of 0.4. It is built
`--16x9 --top`, which keeps the whole sky and throws away only the black.
Measure the same way — mean brightness per band of rows, and the extent of
the near-peak pixels — rather than guessing which end is expendable. The two
axes are independent, so one of each may be given.

**The output is never wider than the source**, and the tool prints a warning
with the density it achieved when it has to fall short. Act on it — ask for a
larger original. Asking worked on 2026-10-28: Stick Shadow Path's first file
was 640x416 and would have shipped at 1.39x, and Frank had a 2000x1124 frame.
Say plainly that the poster will look soft and what size would fix it.

**Which attachment is the poster is not always obvious.** Frank sent six
images for Stick Shadow Path: a title card, four credit cards and a photo.
The *title card* was one of the credit screenshots and the photo was the
poster — the opposite of the guess made here. When more than one attachment
could be the poster, ask rather than infer; a title card that names the film
is not automatically the poster.

A
genuinely portrait poster is nowhere near the ratio and is left alone.

Posters are landscape here and portrait on the New Moon page. That is fine;
`.movie-panel` is a flex row and takes either.

### The meta line

**The two pages use different formats**, and that is deliberate.

- **New Moon Fest:** `GENRE / DURATION / LANGUAGE / ORIGIN`, all caps, e.g.
  `STOP MOTION ANIMATION / 45 SECONDS / ENGLISH / NANTUCKET`. The films come
  from around the world, so language and country tell a reader something.
- **Shorts Fest:** `GENRE / DURATION` only. Frank cut `/ ENGLISH / NANTUCKET`
  from Put on a Sweater on 2026-10-28. Every film in the selection is
  Nantucket and in English — the submission rules require the film to be
  created on or inspired by the island — so the two fields said the same
  thing on every panel. Follow this for the remaining films; do not re-add
  them.

Frank supplies genre and runtime.

### The sponsor banners and flyers

**Shorts Fest carries one**, straight under the page's intro and the full width
of the column: `assets/shorts-top-sponsors.webp`, added 2026-10-30 at Frank's
request and modelled on the New Moon one. **New Moon's came off on 2026-12-15**
for the tiered wall; `assets/2026-top-sponsors.webp` is still in `assets/` and
`nmf_sponsor_links()` still defined, so it is one line to put back. They render identically -- 1072 x
241 at a 1440px window -- because both sit in a `.sponsor-map` inside a
`.wrap` and their sections take `padding-top:12px` under an intro whose bottom
padding is 14px. **That 12/14 pair is the placement**; change one page's and
the two stop matching.

**A banner is one image with invisible links laid over it.** The logos are
discs, so a hotspot is a CENTRE and a RADIUS in the artwork's own pixels, not
a rectangle -- that keeps the box square, which is what makes
`border-radius:50%` trace a circle instead of an ellipse -- and
`disc_sponsor_links(art, links)` turns both into percentages, so the overlay
rescales with the image. The sports page keeps its own `sponsor_map()`, which
takes rectangles, because one of its logos is a rounded box rather than a disc.

**Measure the discs off the artwork; do not eyeball them.** Threshold the
white away from the coloured field, label the connected components and keep
the big round ones -- the caption is white too, so it labels as a crowd of
small components you drop by size. Then check twice: draw the circles back
onto the artwork and look at it, and probe points around each edge, inside and
out, confirming white within and field without. The two Shorts Fest discs came
out 382px across on a 2000x450 banner, 72 of 72 probes correct.

**A recolour is not a redraw.** The Shorts Fest banner was recoloured twice
on 2026-10-30, blue to pale teal to a deeper teal. Every time, both discs
re-measured to the same centres and radii within half a pixel and all 144 edge
probes passed on the stored figures, so the hotspots stood unchanged -- and
the re-measurement is what proved it. Re-measure anyway; that is how you find
out which kind of change it was.

**Measure the caption's contrast off the rendered pixels when a field
changes.** The banner's white caption read 3.82:1 on the original blue,
**1.71:1** on the pale teal and **2.29:1** on the deeper one -- 2.14:1 at the
lighter end of its gradient -- against the 3:1 WCAG asks for large text, and
4.5:1 at phone width, where the caption drops below the large-text size. The
artwork is Frank's, so every reading is reported rather than acted on -- give
him the number and the size of the fix, and let him choose. On 2026-10-30 he
took 15% off the gradient teal, then replaced the whole thing with a **flat**
teal, `#0297B2`, which reads **3.46:1** everywhere. A flat field is the easy
case: there is no light corner to fall short in.

`assets/shorts-top-sponsors.webp` is a **straight encode** of the file in
`image-originals/` again. It was not, for one revision --
`tools/banner-darken.py` had been applied to it -- and that tool is still
there for the next field that needs it:

```
python3 tools/banner-darken.py SRC DST --by 15 --keep CX,CY,R --keep CX,CY,R
```

Two things it does that matter if it is ever used again. **Each `--keep` disc
is left exactly alone**, because a sponsor's own red or navy is not ours to
shift; only the field outside them moves. And outside those discs the amount
is **weighted by how white the pixel is**, so a white caption keeps its white,
the field behind it darkens, and the two meet through the type's own
antialiasing instead of leaving a halo -- check that by reading mean
brightness in rings at r+2, +5, +12 and +30 outside each disc. Its FIELD_MAX
and TEXT_MIN are measured off one artwork; re-read them for another.

**A sponsor whose site cannot be confirmed gets no hotspot.** Probe the
domain, do not search for it, and read the page -- a 200 can be a parked
lander. The Arts Council's URL was already on its own partner page; the Boys
&amp; Girls Club's was probed on 2026-10-30.

These are top-tier banners, so they load **eagerly**. Only the second sports
banner, at the foot of its page, passes `lazy=True`.

**The Shorts Fest page closes with a 2026 Sponsors flyer**, under an eyebrow
and a one-line `<h2>`: `assets/2026-shorts-sponsor-flyer.webp`, added
2026-10-30. The New Moon page closed with `assets/2026-nmf-sponsor-flyer.webp`
the same way until 2026-12-15, and that file and `nmf_flyer_links()` are both
still here. A flyer's logos are rectangles rather than discs, so they go
through `box_sponsor_links(art, links)` and take `.sponsor-map__box`.

**Measure a flyer's boxes, do not eyeball them** -- the Shorts one holds ten
logos and the New Moon one thirty-five. Threshold the flat background away
(read its colour from pixel 8,8), downscale, dilate so the pieces of one logo
join, label the components, undo the dilation and pad each box by about 8px.
Then check three ways: no two padded boxes overlap, no box's own 1px frame
touches ink (a box that crops its mark fails this), and the boxes drawn back
onto the flyer look right. **A cluster is not always one sponsor** -- the red
N and Nantucket Current sit either side of a hairline on the Shorts flyer and
are two links, with the hairline in neither.

**The hover treatment follows the artwork, not the class.** `.sponsor-map__box`
washes white and rings white, which is right on the New Moon flyer's navy and
invisible on the Shorts flyer's cream, so `.shorts-flyer` inverts both to
navy. Check a new flyer's background before reusing either.

**The margin goes on the wrapper, not the image** -- the hotspots are
positioned against the wrapper, so a margin on the image slides the picture
out from under them. `margin-inline:auto` on `.sponsor-flyer` is what centres
one.

On a phone a flyer is about 335px wide, which puts the smallest hotspot near
20px. Both pages are like that; it is the trade a single-image sponsor wall
makes, not a Shorts Fest bug.

The Shorts Fest flyer's head carries a `<p>` under its `<h2>` -- Frank's
wording of 2026-10-30, which is a thanks line plus an invitation to sponsor,
ending in an address. It is the only link in any `.section__head` on the site,
and `a{color:inherit}` meant a bare mailto there looked like plain text, so
`.section__head p a` now takes the same green underline the address further up
that page has. Watch for that if a link lands in another section head.

**The Shorts Fest page runs tight from the banner into the notice** -- the
banner section takes no bottom padding and `.shorts-notice` 24px of top, by
Frank's request on 2026-10-30. It had been 58+37. The Encore Screenings
graphic is capped at 960px and centred in the 1072px column, asked for in the
same breath; `.encore-img-link` carries the auto margin, the image inside it
is `width:100%`.

## The 2026 sponsor wall — New Moon Fest

Frank rebuilt this section on 2026-12-15. Everything that stood in it came out
-- the six-disc top-sponsor banner, the "With Gratitude to the Sponsors Who
Power this Movement" subtitle and the additional-support slideshow -- leaving
the **2026 Sponsors** title over two subsections: **Business Sponsors**, six
tiers of logo cards, and **Individual Donors**, five tiers of names.
`nmf_sponsors2026_section()` draws the whole thing.

**Nothing was deleted to do it.** `nmf_sponsor_links()`, `nmf_flyer_links()` and
`nmf_aux_sponsors()` are all still defined and simply no longer called, the way
the `*_intro_section()` functions are kept; so is `assets/2026-top-sponsors.webp`,
which the banner needs, and the 29 slideshow assets. Putting any of them back is
one line in that function.

**The 35 URLs are not new.** Every one is lifted from `NMF_FLYER_LINKS`, where
each was probed and read one by one -- same sponsors, same sites -- so none was
re-confirmed here and none should be re-typed. Frank's 35 names matched that
list exactly, one for one.

**The logos are Frank's own files**, from `~/My Drive/Website/NMF/Sponsor
Logos`. He attached 36 over two messages; every attachment was matched back to
that folder by downscaled-pixel distance (0.00-0.17 against a next-best of 12 or
more), so the assets are encoded from the folder first-generation rather than
from the attachments. Copies are in `image-originals/nmf-sponsor-logos/`.

### Two measured things decide how a logo is dressed

Neither was eyeballed, and the measurements are why the wall reads evenly.

**Shape.** The card is a circle when the logo's **trimmed** bounding box is
within 1.4:1 of square, a rounded rectangle otherwise -- 12 circles and 23
rectangles. Trimmed, because several sit on a much larger transparent canvas
(Optimize HR is 3847x923 inside its file) and the untrimmed ratio describes the
canvas, not the mark. A rectangle's width is `min(max(ratio,1.5),2.6)`, so a
wide lockup gets a wider card instead of shrinking to fit a fixed one, and the
bound stops Sheltair's 9.83:1 from taking the whole row.

**How big the logo is drawn inside a circle.** Not the inscribed **square**,
which is only correct at 1:1 and shrinks every other logo for no reason. It is
the largest box of that logo's own ratio that fits the circle --
`lh = 1/sqrt(1+ratio^2)`, `lw = ratio*lh` -- so Harborside's portrait lockup is
drawn 0.789 of the card tall where the square rule gave it 0.68.

**Five logos are discs themselves**, and Frank asked for their own border to
meet the card's -- a circle inscribed in a circle needs no inset. **Four of them
are drawn flush at `lw = lh = 1`**: Siasconset Casino, the Inquirer and Mirror,
White Elephant and Nantucket Looms, each measuring a solid ring of ink around
0.99 of its bounding box. **Probe at a single radius and you will miss Nantucket
Looms**, whose ring is thin enough that 0.95 falls inside it. Cisco Brewers is
the fifth and is **not** flush: its boundary is a ring of *letters* rather than a
drawn rule, so it measures only 42%, and Frank asked for it to come in slightly.
It sits at .94, which also takes its letter tips back inside the card -- at 1
they reached 1.011 of the radius.

**Harborside Advisors is in Frank's six and cannot be flush.** It is a ring with
the mast breaking out of the top and the wordmark sitting *below* the ring.
Scale it until the ring meets the card and the wordmark leaves the white
entirely, so it gets the inscribed-rectangle rule instead.

**Card colour.** Three logos are white ink on transparency and would disappear
on a white card. They were found by flood-filling the near-white pixels inwards
from the border: white the fill **reaches** is exposed ink, white it cannot
reach is enclosed by coloured ink and is safe. That distinction is the whole
test, and a plain "how white is this logo" count gets it wrong in **both**
directions -- the Inquirer seal, the White Elephant roundel and Pixel Perfect
are 27-73% near-white and need nothing. `NMF_SPONSOR_CARD_BG` holds the three,
keyed by slug so the main table stays one shape for all 35. Copper Rose and ACK
Gift Bags take their colour from Frank's own "Logos_no trans" exports; Donna
Elle has no such export, so `#2A4463` is a choice.

**A dark card cannot also contrast with the page**, whose sky is `#02162A` --
`#2A4463` is 1.83:1 against it. That is why every card carries a ring and a
shadow: on the 32 white cards they are decoration, on these three they are what
makes the card an object rather than a hole. **Do not take the ring off.**

### Two legacy captions, not one flag

A sponsor tuple's fourth field is `False`, `True`, or a caption of its own.
`True` prints **Original Legacy**, which 21 of the 35 cards carry; a string is
printed as given. **The two titles are different things** -- `NMF_LEGACY_NOTE`,
which is Frank's own wording at the foot of the section, says Original Legacy
is the three-year commitment made at the festival's inception and **Legacy**
the same commitment made at any time since. So this is a second caption, not a
second flag, and a card that earns the plain title gets the string rather than
a `True` that would misstate when the commitment was made.

The Copper Rose and Shorepoint Advisory Group are the first two, both in
Crescent Moon (Frank, 2026-12-18). Nothing in CSS knew about the wording --
`.spon-legacy` sets the mono face, the caps and the colour and says nothing
about length -- so this needed no stylesheet change and `ASSET_VER` did not
move. Measured at 375, 1024 and 1440: one line everywhere, and on a visual row
the short caption keeps the same baseline as the long ones, because the
centring margin makes every card reserve `--spon-h` whatever its own height is.

### Everything scales from three numbers per tier

`.spon-tier--X` sets `--spon-h` (card height), `--spon-title` (the tier name)
and `font-size`; the Original Legacy badge is `.68em` of the last. So
"progressively smaller as you move from NEW Moon to Wolf Moon" is **six lines
and nothing else**.

**Measure the ladder by card AREA, not by height.** The heights alone ran
220/190/165/140/120/104 and looked perfectly graded written down, while the page
put the largest cards in Half Moon -- 41,810px² mean against Full Moon's 21,382.
Full Moon happens to hold three circles, and a circle covers π/4 of its box
where a rectangle covers 1.5 to 2.6 **times** its height, so Half Moon's widest
card was 364px against Full Moon's 165. Frank saw it. The heights are now solved
so the mean area descends -- measured at the 1440px maximum, **38.0k, 28.4k,
21.4k, 12.4k, 8.0k, 6.7k** -- so **change a height and re-run that arithmetic**
rather than eyeballing the column. Those are circle area at `π/4·H²` and
rectangle at `(.75H)²·factor`; recomputing them is six lines of Python and is
how the two stale figures in the `styles.css` comment were caught on 2026-12-16.

**A rectangle is shorter than the circles beside it.** Frank: *"25% smaller than
the radius of the circles ... in their same tiers"*, read as 25% off the
circles' size -- `.75` of `--spon-h`. Taken strictly as the **radius** it would
be `.375`, and that was built and measured first: it puts Sheltair's wordmark at
seven pixels tall and leaves a 100px circle towering over 37px rectangles. It
was raised with him rather than shipped, and it is one number here if he wants
it after all. Only Half, Crescent and Wolf have rectangles -- the top three
tiers are all circles, so the rule is a no-op above Half Moon.

**The centring margin is deliberately on both sides.** Half the shortfall above
and half below makes the rectangle's own centre line meet the circles', and
makes its card reserve exactly `--spon-h` of column whatever its height is, so
every Original Legacy caption in a row still sits on one line. A single top
margin, or `align-items:center` on the row, would centre the cards and stagger
the captions.

**The whole section is centred.** It was left-justified for part of 2026-12-15
at Frank's request and he reversed it the same day, so **do not "restore" the
left alignment** from a note in a backup. `.spon-item`'s `align-items:center` is
also what answers his other request that day -- a logo narrower than its own
"Original Legacy" caption sits centred on that text -- so the card needs no
margin of its own. `--spon-h`'s clamp reaches its maximum at 1440px, the width
the assets were encoded for: every logo is exactly 2x there and denser below it,
never thinner.

### The donor side

`NMF_DONOR_GROUPS` is a list of `(heading, [(amount, [names])])`. There is **one
heading over all five tiers** -- it was two until Frank asked for "Star
Contributors" to be removed, and that heading had carried "Up to $499" alone.
The structure is still a list of **groups** rather than a flat list of tiers,
because the renderer counts the type ladder across groups and a second heading
may come back.

**The asterisk is gone from both the heading and the note** (Frank,
2026-12-18). It was a footnote marker pairing the two, which is why it sat at
the end of one and the start of the other, and with a single heading left there
was nothing for it to disambiguate -- the note already names the title it
explains. He asked first for it to move to the front of the heading, then to
come off entirely; **do not restore it** from the pattern, and note that the
business-donor note beside it never carried one.

Three things that are easy to undo:

- **A couple given as a couple is ONE entry, not two.** The renderer joins a
  tier's names with commas, so "Suellen Ward &amp; John Copenhaver" has to stay
  a single string or the page lists them separately. **Both couples on the wall
  are joined with an ampersand.** That one read "and" until Frank changed it on
  2026-12-18, the day after "Lisa &amp; Michael Getter" went in with "&" -- so
  the two forms that briefly sat side by side are not a precedent for mixing
  them. The Civic TV agendas spell the Getters "Michael &amp; Lisa Getter";
  that is the Town's own posting, reproduced verbatim as always, and is not a
  third form to reconcile.
- **A tier's names are in Frank's order, not sorted.** The $5,000 tier reads
  alphabetically by chance and the $500 one does not read alphabetically at
  all, so there is no rule to restore -- a name added to a tier goes on the
  end unless he says where.
- **`rank` counts every rung, rendered or not.** An empty tier renders nothing
  at all rather than a heading over empty space, and still consumes its rung so
  the sizes below it do not shift up.

**Both notes are Frank's wording**, with only the typography normalised -- he
opened each with a closing curly quote and the site's quotes are entities --
and, in the donor one, the leading asterisk he asked to have removed. They
are italicised in CSS and **not** wrapped in `<em>`, which would give a screen
reader vocal stress for a whole paragraph; same reason book titles on the Book
Festival page are `<cite>`.

**The eyebrow is an `<h2>`**, not the usual `<span>`, so the two subsection
names can be `<h3>` and the tier names `<h4>` without skipping a level. That
puts it on `.section__head h2` -- the *subtitle* rule -- so `.nmf-sponsors2026`
joins the `margin-top:0` list beside `.nmf-team` and `.nmf-women`, which are
there for exactly this reason.

## Featured Videos, and the "Watch Now" collapsible

`NMF_FEATURED` holds thirteen videos and `nmf_featured_videos_section()` draws
them, below the photo gallery and above the sponsor wall. The cards are
`nl_episode()` -- the Nantucket Life shape, a thumbnail with the title, the
description and a "Click Here to Watch" link out -- rather than embedded
players, so they match the rest of the site's video listings.

**Every title and description here is Frank's own copy, not YouTube's, so do not
refresh this list from the channel as a batch.** Most of the card titles are the
site's own wording and deliberately do not match the channel's: "NMF 2025
Highlight Reel" is "This is NEW Moon Fest - Nantucket Empowering Women (2025)"
there, "New Moon Wild Woman" is "Wild Woman - ...", "Safe Place Spanish" is "A
Safe Place PSA (ESPANOL)", and the two Taylon poems are "CAVE WOMAN by Taylon
The Poet" and "ROE V. WADE by Taylon The Poet". **Expect all of those as title
mismatches in any sweep**, the way the Sports Spotlights are. Every id was
resolved against the channel before it went in.

**Two cards were replaced, not edited**, on 2026-12-15, and the distinction
matters because the two cases are different:

- *Show Us What You Got* was `CWHZPs2DYXA` and is now `iwlZkhcj7EY` -- the
  **same film posted twice** on the channel, found by its identical 183-second
  runtime and thumbnails one bit of a 256-bit dHash apart.
- *More than Cookies* was `8H5-0YZWyN8` and is now `OvL5PWLz_TA`, which is a
  genuinely **different** video (thumbnails 111 bits apart) carrying the old
  card's description, which Frank re-sent for it.

Neither retired id is used anywhere else on the site.

**The Safe Place card is bilingual, Spanish first**, and the two halves are one
paragraph split by the `<br><br>` the multi-block descriptions already use. The
Spanish carries `lang="es"` so a screen reader switches voice for it -- the
whole point of the card is that it reaches Spanish speakers, and an English
synthesiser reading it aloud would defeat that. Accented letters go in
**literally** here, as they do in the film panels; it is the *punctuation* that
is written as entities on this site.

### Why the collapsible needed no new code

Frank asked on 2026-12-15 for the section to sit behind the subtitle **"Watch
Now"**. It is a `<details class="pastsel__year dl-group nmf-sub">` -- the exact
shape the other six New Moon sections use -- so it reads like its neighbours and
needed no new CSS and no new JavaScript.

**Two things come free with those exact classes, and both break if a bare
`<details>` is used instead:**

- **`dl-group` is what `site.js` listens on** to re-run `clampDescriptions()`
  when the section opens. A description has no measurable height inside a closed
  `<details>`, so without it no card here would ever get its "Click to See More".
- **`nmf-sub` drops the top and bottom borders** the pastsel rows carry and
  aligns the summary marker.

**The eyebrow is an `<h2>`** for the same reason the sponsor wall's is: every
card title in the section is an `<h3>`. That puts `.nmf-featured` on the
`margin-top:0` list too.

The thumbnails keep `loading="lazy"`, which now means they are not fetched at
all until the reader opens the section -- thirteen fewer requests on a page
load, and correct either way.

## Notable Nantucket Women — New Moon Fest

Twenty-five women, one at a time. `NOTABLE_WOMEN` in `build.py` holds them;
`nmf_women_section()` draws the section. It is the **second-to-last** section
of the page, **above** "Our Team" — it was built below it on 2026-11-08 and
Frank swapped the two the same day, so the page ends on the festival's own
people. The two are siblings in `newmoon_body` and neither depends on the
order; swapping them back is swapping those two lines. "Our Team" is itself
the heading Frank renamed from "Meet the Team" that day.

The section is **the auction section's shape** — eyebrow, one collapsible, and
everything behind it — except that the summary is the subtitle Frank wrote,
"Meet these Legendary Nantucketers", instead of "Learn More". Expanding it
shows the introduction, then a picker of twenty-five name buttons.

**The introduction has its own size and its own last line.** It shares
`.auction-note`'s margin, serif face, measure and colour, but not its
font-size: Frank asked for it a size smaller on 2026-11-08, so `.wih-intro` has
its own rule in the type scale at `clamp(1.2rem,1.47vw,1.36rem)` — the
`.news-sign` rung, one step under the auction note, not a new number. The
closing sentence ("To learn more about these notable Nantucket women, please
click the buttons below.") is Frank's wording and is part of `NMF_WOMEN_INTRO`,
not markup, so it travels with the paragraph.

`NMF_WOMEN_INTRO` is a **list, one string to a paragraph** — two of them since
Frank asked on 2026-11-08 for the Stevens quotation to begin a new paragraph.
The renderer writes one `<p class="wih-intro">` each, and `.wih-intro`'s own
bottom margin is the gap between them, so there is no rule for this and another
break is another string in the list.

**No JavaScript was written for it.** The picker is `.yearpick
.yearpick--toggle .yearpick--labels` exactly as the NHA's "Browse by Topic" is:
`--labels` puts the names in the sans face and lets them wrap as a block,
`--toggle` is what shuts a woman's panel when her own button is clicked again,
and `data-year` holds a slug here the way it holds a topic name there.
`initYearPicker()` already carried both branches. The buttons also take this
page's gold active state for free, that rule being written against `.year-btn`.

**Nothing is open on load** — no `is-active`, every panel `hidden` — so the
reader opens the section and sees the choices. The awards and auction pickers
on the same page both open on a chosen year, so this is one copy-and-paste
away from being undone; `verify.py` checks it.

**The eyebrow is an `<h2>`**, like Our Team's and for the same reason: each
woman's name is an `<h3>`. That means it matches `.section__head h2`, the
*subtitle* rule, and picks up its `margin-top:12px` — so `.nmf-women` is on
that `margin-top:0` selector list beside `.nmf-team`, and on the tight
`margin-bottom` list with the other collapsible-subtitle sections.

**The portraits are drawn at `WIH_SCALE` times their own pixel size** — 1.25
since Frank asked for a quarter more on 2026-11-08. They were cropped out of
the PDF he supplied — a print of the festival's own "About: Women in History"
page — and are about 155x196, which is **all that file carries**: the PDF holds
1112px-wide bitmaps of the printed page, so re-rendering it at any DPI enlarges
the same pixels. That quarter is therefore an **upscale**, and it softens them.
He was told before it was done.

The scaling is on the `<img>` and nowhere else. The WebP files keep their own
pixels, so the assets stay as sharp as they ever were and going back to 1:1 is
one constant. `.wih-portrait` still sets **no `width` at all** — these are
nineteen different sizes and one width would flatten them to the same picture —
and `verify.py` still fails on a `width` in that rule. It also now checks each
`<img>` asks for exactly `WIH_SCALE` × the file, which catches both a tag that
drifts off the constant and a file re-encoded larger to meet it. If larger
originals ever arrive — the credits give the NHA's accession number for sixteen
of them — replace the files, set `WIH_SCALE` back to 1, and nothing else moves.

Six women have no portrait on the source page, seven carry no image credit, and
the Monaghan sisters are one entry with two portraits. All three are rendered
away rather than left as empty furniture, which is why `images` is a list.

**The copy is the source page's, word for word, and nothing was retyped.** The
bios come out of the PDF's text layer joined line by line; the literal was
proved by running it back through the interpreter and comparing every field,
the check the re-wrapping notes exist for. Only typography changed: the source
mixes straight and curly quotes, and those are the site's entities here, the
same conversion a YouTube description's straight apostrophe gets.

**Its own errors were flagged, then corrected when Frank asked** — ten were
raised on 2026-11-08 and he said to fix them, so nine are fixed: "attach
Autopscot's village" → attack, a quotation that closed on a right single
quote, an unclosed quotation in Abiah's entry, Elliza → Eliza, Talcahhuano →
Talcahuano, Azubah Cast → Cash, "attached racial discrimination" → attacked,
"Jewitt was made and honorary" → "Jewett was made an honorary", and "on
hundred ten years old" → "one hundred ten". The comment above `NOTABLE_WOMEN`
lists each one.

**Eunice Ross keeps "seventeen-year-old"** — that flag was **withdrawn**. The
NHA's own description of `yDFnxSufBQU`, on this site, reads seventeen-year-old
as well, and the sources behind it agree; the doubtful figure is the 1824
birth year in the heading, and Frank said on 2026-11-08 to leave that alone
too.

**Reverend Baker has no date on *By the Sea*.** "In 1838, she published" was
impossible (born 1846, minister from 1880), and no catalogue gives a year, so
Frank's answer was to take the date out rather than guess. The sentence now
begins "She published a volume of her collected poems". A year, if one ever
surfaces, goes back there.

**The introduction says Stevens.** Frank pasted that paragraph himself, so
"Travel writer William Oliver **Stephens**" was flagged rather than changed;
he asked for it on 2026-11-08. William Oliver Stevens wrote *Nantucket: The
Far-Away Island*, and partner-nha.html spells him Stevens in the same
quotation.

**Kezia Folger Coffin is dated 1723–1798, and that disagrees with
`partner-nha.html`** — which says 1772–1798, in the description of the 2018
Whaling Museum talk (`7KqRYdWzfk0`), the only dated mention of her on that
page. On 2026-11-08 Frank first made partner-nha.html the authority and the
heading read 1772–1798 briefly; shown what that date implies, he reversed it
the same day. **The conflict is known, settled and deliberate** — do not
"correct" this heading to match the other page, and do not re-raise it as a
discrepancy. What settled it: 1772 would put her at four years old at the
Declaration, seven during the 1779 smuggling her own entry describes, and
twenty-six at her death, against 9 December 1723 in the Quaker birth records,
the Maria Mitchell Association and the genealogies. The NHA's figure sits in a
YouTube description, which this site reproduces verbatim, so it is not ours to
edit here — correcting it would mean correcting it on YouTube, and that is
Frank's to do.

The order is the source page's too: roughly by birth year with four entries
out of sequence, which is a curated order rather than a sorting mistake.

**Six panels link to the film the site already has about that woman.**
`WOMEN_FILMS` in `build.py` keys them by slug — Wonoma, Susan Veeder, Eunice
Ross and the Monaghan sisters from the NHA's "Extraordinary Nantucket Woman"
series, plus Phebe Coffin Hanaford and Clara Parker. Every one is on
`partner-nha.html` and nowhere else. The link goes where that page's own cards
go — `youtu.be`, `target="_blank" rel="noopener"` — because no card there
carries an `id`, so there is nothing nearer to point at. One film to a woman,
the one that is about her; the rest of the candidates (a second Ross and a
second Veeder film, four more Monaghan films about Greater Light, the
Boston-Higginbotham House dig, and the 2018 Whaling Museum talk that covers
fifteen of these women at once) were raised with Frank, not added.
`verify.py` checks each link is a `youtu.be` id in a new tab and is still
listed on `partner-nha.html`.

## Live TV

`videos-live.html` embeds NCTV's own broadcast stream. Until 2026-10-29 the
Watch menu sent people out to TelVue, the vendor that carries the stream --
its header, its search box, its Home / Videos / Series / Playlists row, NCTV's
channel some way down somebody else's page. Frank asked for the player on our
own page instead.

The player is TelVue's and it is still TelVue serving the video; nothing is
hosted here. Three things about it are worth knowing:

- **`showtabssearch=false` is the whole trick.** It drops the vendor's own
  chrome and leaves the player by itself. `autostart=true` is what the old
  link carried, so the page behaves as the destination did; the browser's
  autoplay policy still has the last word, and the iframe's `allow` list says
  `autoplay` so the policy is the only thing deciding.
- **There are two channels, and the old link only reached one.** Playlist
  1706 holds a stream per channel -- 257 is Civic 8, 1048 is HD 1072 -- and
  the outside link opened Civic 8 with HD 1072 behind a tab on the vendor's
  site. Both are buttons on the page now.
- **One iframe, re-pointed.** `initLiveChannels()` in `site.js` swaps its
  `src`. A frame each would open both streams and keep pulling the one nobody
  is watching. The frame is written out with the first channel's address
  already in it, so the page plays with no JavaScript at all.

TelVue sends no `X-Frame-Options` and no `frame-ancestors`, checked
2026-10-29, which is why it frames at all. If that ever changes the page goes
blank rather than degrading -- the note under the player links the stream on
TelVue directly, which is the way out.

## Festival photo galleries

`SHORTS_PHOTOS` maps a year to a list of `("stem", "alt text")`, and
`photo_gallery_section()` builds the year picker and the masonry grid from it.
A year whose list is empty renders as a **disabled, dashed button** with a
title explaining the photos are not online yet — so adding a year is adding
its list, nothing else. As of 2026-10-30 every Shorts Fest year is live:
2023 has 74 photos, 2024 has 64, 2025 has 45 and 2026 has 77. 2025 was the
last dashed button, opened from 71 files sent in four batches and then cut
back by Frank from a numbered contact sheet of the whole year.

**Children.** Two 2025 frames were published and then withdrawn because they
show a young child; Frank's rule is that no picture of her goes on the site,
and his standing instruction is to **ask before withdrawing any photo of a
child** rather than deciding it yourself. Withdrawn files move to
`image-originals/withdrawn/`, never to the trash, and their stem numbers are
retired, not reused — so a year's stems can have deliberate holes in them.
An ordinary editorial cut works the same way but goes to
`image-originals/removed/`; keep the two folders apart, because one records a
rule and the other records a preference. When Frank is choosing which frames
to keep, send him a numbered contact sheet of the whole year rather than a
list of descriptions — he picks by eye, and the numbers are what he answers
with.
Check every new batch frame by frame, at full size, before encoding it.

### Encoding

```
python3 tools/gallery-photo.py SOURCE STEM
```

writes `assets/STEM.webp` and `assets/STEM-lg.webp` and keeps the supplied
file as `image-originals/STEM-original.<ext>`.

**Thumbnail 700px wide, large copy 1800px on its long edge, quality 84.**
These are not a fresh choice — they are what the 2026 set already is, and
the quality was recovered by re-encoding `nsf2026-01-original.jpg` across the
range until the byte count matched the file in `assets/`. A year encoded at a
different quality is visible against the others at full screen.

The thumbnail is a flat **width**, not a long edge, because the masonry lays
out in columns: width is the dimension that has to agree between photos and
height is free. The large copy is the long edge instead, so a portrait and a
landscape open at the same area rather than the same width.

**The thumbnails have to exist before `build.py` runs.**
`photo_gallery_section()` opens each one and writes its real pixel size into
the `<img>`; a lazy image with no `width`/`height` is 0px tall, so the whole
grid collapses into the viewport and every photo loads at once.

### The credit line

`SHORTS_PHOTO_CREDITS[year]` is a `(who, url)` pair and `photo_credit()`
renders it as *"Photos by X. For prints, click here."*, with only **click
here** linked. It appears above the grid and again in the lightbox caption.
Every festival year so far is Charity Grace Photography. Her site answers
curl with a Cloudflare 403 "Just a moment…" page — open it in the browser
pane before concluding a link is dead.

**Opening a new year is two edits, and the second one fails silently.** Filling
`SHORTS_PHOTOS[year]` turns the dashed button live on its own, so the gallery
looks finished while `photo_credit()` returns `""` for a year missing from
`SHORTS_PHOTO_CREDITS` -- no error, no warning, just no credit line above the
grid or in the lightbox. Frank has asked for the photographer's tag on every
batch, so **add the credit entry in the same pass and then confirm the line
renders**, rather than trusting the build.

**Scope any patch to these dicts.** The New Moon gallery keeps its own
`(who, url)` dict whose Charity Grace lines are byte-identical to the Shorts
Fest ones, so a global search-and-replace on a credit line matches twice and a
`count == 1` assertion fails -- which is the assertion doing its job. Match the
enclosing `SHORTS_PHOTO_CREDITS = {...}` block first, then edit inside it.

### Near-identical frames

Frank asks for duplicates dropped, and the shoots are burst photography, so
there are always some. **Rank them with a measurement**: a 256-bit dHash
plus an aHash over every pair. The 2024 set's first batch had two corridor
frames 26 bits apart and nothing else closer than 148 — a gap that wide
makes the decision for you.

**But the gap is not always there, and then the hash is the wrong tool.**
The second 2024 batch ran 38, 41, 58, 63, 90, 98, 110, 127, 140 with nothing
separating “same frame” from “same subject”: seven of its seventeen were a
podium burst where the unchanging stage and screen dominate the hash and only
the speaker's expression changes. Two frames of the same audience watching
two *different* films scored 38 for the same reason — the dark room is most
of the picture, so a low distance there means the camera did not move, not
that the photograph is the same. When the distances form a continuum, rank
with the hash and then **look at the frames and cut by eye**, and say in the
reply that the cut was a judgement rather than a measurement. Report every
drop with its distance either way, so Frank can reverse one in a word.

**Check the alt text against the full-size frame, not the thumbnail.** Six of
the sixteen 2024 descriptions were wrong when checked at 1100px — "a
volunteer handing ballots" was a conversation, the "ballot table" was the
check-in desk. Alt text is read aloud; a guess about what is happening in a
picture is worse than a plain description of it. Keep them generic and
**name nobody**, the way [[never-add-tags-unasked]] keeps names out
elsewhere — the 2024 badges are legible at full size, which is exactly why
this matters.

**A printed placard is a source; a lanyard is not.** Alt text names nobody by
default, but Frank agreed on 2026-10-29 that the panel photos are different:
the festival sets a printed card on each chair -- JOHN COPENHAVER, FILMMAKER
and so on -- and a sign the audience was meant to read is the festival's own
statement of who that is, not an inference. So **name the person when a
placard in the frame names them, and keep everyone else generic**, including
anyone identified only by a lanyard or a badge that had to be zoomed into.
That line is the whole rule; do not widen it to faces recognised from another
photograph.

**An award certificate held up in the frame is the same kind of source, and a
better one.** The sixth 2024 batch put both 2024 certificates in front of the
camera: "BEST NEW FILMMAKER / John Eboli / for Nantucket Cribz" and "AUDIENCE
AWARD / Oscar Waldman & Sam Billings / for Azure Odyssey", each readable after
a crop and a brightness lift, one of them upside down in the winner's hands and
needing a 180-degree rotation. That is the festival writing down who won what,
inside the photograph, so it names people exactly as a chair placard does --
and it names the *film* too, which a placard does not. Both readings matched
this repo's own `AWARDS["2024"]`, which is the corroboration to look for before
writing a name. **Where the certificate is in frame but the handwriting is not
legible, name nobody**: nsf2024-62 shows an AUDIENCE AWARD certificate and
stays generic, because reading the names off a *different* photograph is the
face-matching this rule exists to prevent. A certificate that names two people
without saying which is which names them both and assigns neither.

**Cross-check every new batch against the photos already published, before
encoding.** The sixth 2024 batch of fourteen held nine distinct pictures, and
three of those nine were already on the page -- they scored 1, 1 and 0 against
nsf2024-58, -59 and -60. Five more were second renditions of five others in the
same batch, at distances 0 and 1. Re-sends are normal and cost nothing to
detect; encoding them silently puts the same photograph on the page twice,
which no later check would catch, because two copies of one picture are two
valid entries. Run the new files against `image-originals/` first, every time.

**A stem number is not a display position.** Stems are numbered in arrival
order; the page shows `SHORTS_PHOTOS` in *list* order, and the 2024 list is
chronological -- lobby, audience, panel, awards. When a late batch brings a
lobby photo in after the award photos, put the entry where it belongs in the
list and leave its stem alone. Renumbering to close the gap means renaming two
files per photo and rewriting every entry below it, for nothing a visitor can
see. Leave a comment saying so, or the next person will "fix" it.


## Production credits

Most of the archive is NCTV's own work. A video made by an outside production
company carries that maker's credit **under its thumbnail** -- the site owner
calls these "tags" (the YP tag, the SP tag, the NM tag, the TN tag).

> **Never add a tag that was not asked for.** Standing rule, 2026-10-25: no NM,
> YP, SP or TN tag goes on a video unless the site owner names that video and
> that tag. Who made a video is a claim about someone else's work, and YouTube text,
> channel ownership and a run of similar videos are not evidence. When a video
> looks like it should carry one, say so and leave the card alone.

This is the settled placement, agreed 2026-10-25. It does not vary by company:

```
Video created by:  [mark]
click for website
```

Two right-aligned lines of mono text ending flush on the mark's left edge, the
square mark beside them at two text lines tall, the whole block right-justified
so the mark's right edge meets the thumbnail's. An inline version inside the
description was tried first and dropped.

Not every tag has all four parts. `credit_block(name, logo, url)` builds the
full one; a maker with no website loses the "click for website" line and nothing
in its block is clickable. `NM_CREDIT` is wording alone, `TN_CREDIT` is wording
plus mark. All of them use `.video-credit`, which is what puts a block under the
thumbnail at the right edge in the same face and size.

`credit_block(name, logo, url)` near `ASSET_VER` builds every one of them, and
`VIDEO_CREDITS` maps YouTube id -> block. A new video is one line; a new company
is a logo plus two. Keyed by id rather than set on the video's tuple, so a credit
follows its video onto every page that lists it -- several are cross-listed.

Four things to keep:

- **Only "click for website" is the link.** Not the wording above it, not the
  mark. The link needs its `aria-label` and the mark needs the company name as
  its `alt`, because the name appears nowhere else in the block.
- **Logos are 96px square WebP** in `assets/`, 2x the 46px they render at, with
  the original in `image-originals/`. A new logo means bumping `ASSET_VER`.
- **Remove any production credit already written into the description**, or the
  card says it twice. "60 Years of Conservation" carried "Produced by Dan
  Driscoll and September Productions" from the Foundation's own YouTube text.
- **Check YouTube's own description before crediting a video.** The same card
  was first going to be credited to the wrong company; the YouTube text caught
  it.

### The NM tag

Novation Media's is the one credit set by rule rather than one video at a time:
the NHA videos **posted to YouTube in 2024 or later** carry "Edited by Novation
Media" (Frank, 2026-10-25). The rule describes how the list was built; it is
not standing permission to extend it. `NM_VIDEOS` is a closed list of 77 ids,
and a newer NHA video does not join it without being asked for -- see the
standing rule above. It is the same block with the two parts it
has no use for removed -- there is no mark and no site, so no "click for
website" line -- and `NM_CREDIT` reuses `.video-credit` so the placement, face
and size match the other two exactly.

`NM_VIDEOS` near `ASSET_VER` holds the 77 ids, grouped by year, and is folded
into `VIDEO_CREDITS` after the hand-set entries so a video that names its own
production company keeps that block instead.

Two things to keep:

- **The cutoff is the upload date, not the event year.** The NHA's year buttons
  follow the event, so a 2023 lecture posted in 2024 is tagged and filed under
  2023. That is correct, not a bug. If asked to extend the list, read the dates
  off YouTube (`yt-dlp --print "%(id)s|%(upload_date)s"`) rather than guessing.
- **A video that names a different maker on its own card is left out.** Three
  are: the two "Nantucket About Town" episodes print "Edited by Andrew Daume"
  in their own description text, and `8NRGe4SHOcs` is Ric Burns's film. Flag
  cases like these rather than letting the date rule decide them.

### The TN tag

Nantucket Government 101 on the Civic TV page is the Town's own series, so every
video in it carries "Created by the Town of Nantucket's / Communications Office"
beside the Town seal, with nothing clickable -- the Town has no site the block
sends anyone to. It is the second rule-based tag, and the only one set off a
list rather than off ids: `VIDEO_CREDITS.update({vid: TN_CREDIT for vid, *_ in
GOVT101})` sits directly under `GOVT101`, so a department added there is
credited without a second edit. That is deliberate (the site owner was told);
it is the section's defining property, not a guess about someone else's work.

Two things it changed, both worth knowing before touching the Civic TV page:

- **Government 101 cards are `nl_episode()`, not `civic_card()`.** A tag is
  drawn by `nl_episode()`, which also puts the watch link under the description
  rather than under the thumbnail, which is where the tag goes. The site owner
  asked for exactly that layout on 2026-10-25, pointing at the Golf Club
  Foundation page. The section no longer carries the note that used to sit above
  its cards.
- **`AWARD_COLORS`, `trophy()` and `nl_episode()` now live beside
  `VIDEO_CREDITS`** near the top of the file. They were defined around line
  27400, but `videos_pages` is assembled around line 26480 and Government 101
  calls `nl_episode()` while it is being built, so the definitions had to come
  first. Nothing else moved and no other page's output changed.

## A document on a card — the Town Meeting warrants

A civic card normally offers its posted agenda, which the button swaps for the
description in place. Five cards offer a whole document instead — both
sittings of the 2025 Annual Town Meeting, both of the 2026, and the November
4, 2025 Special Town Meeting — whose buttons read **Warrant** and open that
meeting's warrant in an overlay (`initDocModal()` in `site.js`, `.docmodal` in
`styles.css`). In place would push every meeting below them off the screen;
the 2025 Annual alone is 104 articles and 70,000 words. Frank asked for 2026,
then 2025, then the Special on 2026-10-27; he explicitly did not want the PDFs
hosted. **A card can carry more than one**, and all five do: a second
button, **Summary**, opens the Town's list of how each article was disposed
of and by what vote. It is a six-document, ten-button page now, so neither
count is a check on the other.

`CIVIC_DOCS` in `build.py` maps a video id to a list of `(button label,
overlay heading, body html)`, and `civic_card()` checks it before it checks
`CIVIC_AGENDAS`, writing one button per entry in the order given. **Where the
button goes is a second decision.** A heading listed in `CIVIC_DOC_NOTES` is
written under the title instead, led by the line that dictionary gives it
(`.watch-episode__note`) — the summary reads *"To see the vote results,
please click this button:"*, which is Frank's wording. Everything else sits
in the actions row beside the watch link, which is `flex-wrap` and takes a
second button without crowding. The note is a `<p>` of its own and not a
`.watch-episode__desc`, so it is never clamped and never reaches the search
index. **The bodies are not in the cards.** `civic_doc_store()` emits each distinct document once,
hidden, at the foot of the Civic TV page, and each button names one with
`data-doc`; cards sharing a heading share the copy, because one warrant
governs every sitting of its meeting. A copy per card put the 2025 warrant
into the page twice at half a megabyte each. Nothing is fetched, so it works
offline, and nothing reaches the search index, which reads
`.watch-episode__desc` only. The three warrants and three summaries add
about 0.8 MB to `videos-civic.html`, which is 5.4 MB now.

The overlay **moves** the document into itself and hands it back on close, so
the page holds one copy and an in-page search never finds a sentence twice.

Six things about the warrant text itself:

- **It is extracted, never retyped, and the tool reads scans as well as
  born-digital files.** `tools/warrant-to-html.py` reads the PDF and writes
  the literal in the exact form `build.py` holds. Another year is one run of
  that tool plus one line in `CIVIC_DOCS` per sitting. **Check which kind of
  PDF it is**, because a scan is marked up a different way: the Special Town
  Meeting warrant is a photocopy — thirteen page images with an OCR layer
  under them and not one drawable rectangle in the file — so the
  box-and-hairline test below finds nothing. `scanned()` catches that case
  (no drawings anywhere, an image on every page) and `Shading` renders the
  page grey at 3x and takes the median of each character's own column
  instead, so the highlighting still comes out as `<ins>`. What cannot come
  out is `<del>`: on a scan a rule through a word is just more ink. **How
  good the copy is decides whether any of that works.** The first copy Frank
  had measured 245-253 under highlighted lines against 253-255 under plain
  ones, which overlap; the motions edition he sent later separates at 212
  against 255. `TM_WARRANT_STM_2025` is regenerated with
  `tools/stm-2025-warrant.py` rather than with the tool directly — that
  wrapper exists for one block, the Use Chart, whose twenty district names are
  set sideways down twenty narrow columns and arrive as a hundred loose
  fragments.
- **Two warrants are enough to show how much the typesetting varies.** The
  tool finds the running footer rather than assuming a band — 2026's sits in
  the bottom 44pt, 2025's reaches 68pt up — and it has to tell a highlight
  from the rest of the page furniture. 2025 draws its tables as filled
  rectangles: 1,828 black slivers a point wide for the borders and 530 white
  blocks the width of a column for the cells. **A highlight is a box with a
  real colour, lighter than black and darker than white.** Taking every box
  of about line height, which is what the first version did, marked 52 runs
  of the 2026 warrant as new language that the PDF does not highlight.
- **The Town marks bylaw edits by drawing rectangles, not by styling text** —
  a grey box behind new language, a hairline through language to be struck.
  Any ordinary text extraction loses both and welds the old wording to the
  new; "as measured by the exterior interior faces of the exterior walls" is
  one real line. The tool tests every character against its page's rectangles
  and emits `<del>` and `<ins>`. Every zoning article tells the reader that
  new language is highlighted and deleted language struck through, so the CSS
  has to keep looking like that.
- **A line break is not a word break, and not a tag break either.** The
  warrants hyphenate across lines, so joining the lines with a space wrote
  "non- substantive" and "Short- Term" into all three of them. `knit()` drops
  the space after a hyphen that follows a letter or digit — but not after
  the Massachusetts drafting idiom "words:- select" — and closes the
  `</ins><ins>` seam at each line end, which had been striping the highlights
  into bars.
- **A summary is not a warrant and is not read the same way.** The Town
  publishes its action summary as plain text, so there is nothing to measure
  and nothing to mark up. `tools/action-summary.py` turns it into a
  `TM_SUMMARY_*` literal: the lead, a `<p>` per paragraph of it, then one
  `<p>` per article with the title in `<strong>` and the result after it. It
  rewords nothing — the only repairs are the ones copying out of a PDF asks
  for, a vote rejoined across a page break and a space dropped before a colon
  or a period — and it refuses to run unless the articles number from 1
  without a gap and every one states a result. **Where a title ends is told,
  not guessed**, because the Town set all three meetings differently:
  `--split call` (the default) ends it where the call state begins, which is
  both Annual Town Meetings, and `--split line` gives the title the line to
  itself with the vote underneath, which is the 2025 Special. Guess wrong and
  a title swallows its vote or breaks mid-sentence, so read a new summary's
  output before shipping it. **An article with no call state at all is the
  Town's omission, not a parse failure** — 2025's Article 87 has none — and
  `call` then ends the title at its first sentence and says so on stderr.
- **The stored blocks carry no straight quotes of either kind.** They are
  single-quoted Python literals holding double-quoted class attributes, so the
  tool turns every `'` into `&rsquo;` and every `"` into `&ldquo;`/`&rdquo;`.
  The tool refuses to print a literal that does not rebuild its HTML byte for
  byte.

## Tables in a posted agenda

**Check every agenda for a table before storing it.** CivicClerk serves each
agenda two ways, and `CIVIC_AGENDAS` is built from the plain-text rendition,
which is fine until the agenda carries a table. Then it flattens the table into
one run-together list item **with the columns interleaved** -- wherever a cell
wraps to a second line, that line is emitted wherever it physically fell, which
drops it inside the neighboring cell:

```
35 Select Board for Zoning Map Change: RC-2 to CMI or CTEC - 43 Nobadeer
Planning Board Farm Road
```

is really article 35, sponsored by *Select Board for Planning Board*, to make a
*Zoning Map Change: RC-2 to CMI or CTEC - 43 Nobadeer Farm Road*. The words are
out of order, so splitting the stored string cannot repair it -- a regex just
produces tidy-looking rows holding the wrong text. **Read the PDF instead.**

`tools/agenda-tables.py` does it, and the tables are ruled, so it is geometry
rather than guesswork: vertical rules at x=95.6/145.0/235.0/561.4 and a
horizontal rule every ~25.3pt, the same in the 2025 and 2026 templates.

```
python3 tools/agenda-tables.py --scan                            # who is affected
python3 tools/agenda-tables.py --board "Finance Committee" --year 2026
python3 tools/agenda-tables.py --board "Finance Committee" --year 2026 --apply
```

Without `--apply` it prints the rebuilt entries to paste. With it, it writes
them and leaves `build.py.bak-agenda-tables`. **It is a content change, so
`ASSET_VER` must not move** -- the output is a nested `<ol>`, the vocabulary
`CIVIC_AGENDAS` already uses, and the stylesheet already draws level two
lower-alpha. 18 agendas and 188 article rows went through it on 2026-10-27/28;
no stored agenda holds a flattened table now.

Four things it handles that are not obvious:

- **A date can carry several postings, and CivicClerk labels Agenda Packets
  `type: Agenda` too.** March 4, 2025 offered a 2-page agenda and a 145-page
  packet; February 20 had four postings. Scoring the candidates against the
  stored text picks the *packet*, which contains the agenda plus everything
  else, so the script scores only to rule out the unrelated and then takes the
  shortest survivor.
- **A cell that overflows its ruled row gets its own ruled row**, with an empty
  Article cell -- `['', 'al', '']` is the tail of "et al". Those fold into the
  row above. Five of the eight 2026 agendas needed it and none of the ten 2025
  ones did, so a clean run proves nothing about the next.
- **A leading article number can be eaten as a list marker.** Where a row began
  a line, whatever built the stored HTML read the number as an ordered-list
  marker and consumed it. Both shapes are real: February 5, 2026 opened a
  spurious nested `<ol>` mid-table and lost article 1's number; March 10, 2026
  started a new sibling `<li>`, lost article 8's number, and that stray item
  then swallowed the real agenda item 8, "Committee Reports". So a rebuild can
  *gain* content. Each gain is declared in `RECOVERED` and asserted on rather
  than absorbed into a total -- on March 10 the arithmetic nets to zero, which
  is exactly how a real change hides.
- **The table can run past its own list item**, so the script walks forward
  until every cell token is accounted for. Replacing only the header's own item
  would leave half a table behind.

What makes it safe to run unattended is the token check: every word of every
extracted cell must already be in the stored text, allowing for the one literal
"Article" the template adds per row and the four scrambled header words it
drops. Passing proves the rebuild is a re-ordering of the posting and not a
paraphrase. It compares alphanumeric tokens only -- a raw word comparison trips
over the added dashes and brackets, and over `Owner&rsquo;s` in the stored text
against `Owner's` in the PDF. Replaying both runs through the script reproduces
the hand-made result byte for byte.

**An unfamiliar table header is reported, not rendered.** The row format --
`Article 8 &ndash; Appropriation: ... (Select Board)`, description first and
sponsor in brackets -- is Frank's choice for the one header seen so far. A
table with different columns stops and asks.

**Leave the postings' own inconsistencies alone.** The same petitioner appears
as both `Stephen Maury et al` and `Stephen Maury, et al` across agendas, and one
description carries literal asterisks (`*aka Van Gilder Avenue*`). House rule is
the posting's own capitalization and punctuation, so all of it stays.

**And do not put a genuine one to Frank either.** He has no way to amend a
CivicClerk document, so a real Town typo is reproduced verbatim, noted here if it
could mislead a later reader, and not raised with him. Flagging is for things he
can decide.

**But first make sure it IS an oddity.** On 2026-12-12 the 14 December Planning
Board posting was flagged for listing minutes from *January 5, 2026* -- eleven
months earlier -- and it turned out to be nothing at all. All three dates on that
Minutes list are real Planning Board meetings: Nov. 16 2026 (`EDVCixMtteg`),
Apr. 30 2026 (in CivicClerk, never filmed, so no card) and Jan. 5 2026
(`6j0nNUWiXBA`, a Special Meeting, and one of the parked items). A board
approving old minutes is an ordinary **backlog**.

Two lookups would have settled it before it was ever reported -- the board's own
list in `CIVIC_BOARDS`, then CivicClerk for meetings that were never filmed.
**Do both before calling anything in a posting anomalous.** A date you have not
researched is not an anomaly; it is a date you have not researched.

## Staff & Board page

Both rosters are `person_card()` over `STAFF` and `BOARD`, two lists of dicts
near the top of `staff_body`. A dict is `name`, an optional `role`, an optional
`email` and an optional `bio` (a list of paragraphs, which becomes the Read bio
disclosure). The monogram is derived from the name, so nothing has to be typed
twice.

**These two lists are the one place on the site that is plain text, not
entities.** `_esc()` escapes `&`, `<` and `>` and nothing else, so a role is
written `Creative Director & Editor` with a literal ampersand and a bio uses
straight apostrophes. Everywhere else in `build.py` the copy carries
`&rsquo;`, `&mdash;` and `&amp;` already escaped. Paste `&amp;` into a role
here and the page shows `&amp;`.

**A row is one column at every width** (Frank, 2026-10-30). It used to be 288px
for the name and role with the bio beside them, which gave a job title a 288px
measure and broke the long ones over three lines -- "SPORTS / BROADCAST /
HOST/PRODUCER". Stacking it also puts Read bio under the title rather than
beside it, which is what Frank asked for.

**Name and email share one line** (Frank, 2026-10-31), in `.person__line`:
`align-items:baseline`, so the two sit on one baseline rather than the address
floating in the middle of the name's line box, and `flex-wrap:wrap`, so a pair
too wide for the row drops the address under the name instead of overflowing.
The email's old `margin:14px 0 0` went with the position that needed it.

**The address is set in the name's own rule**, asked for the same day: same
face, same size. It is written as a shared selector list --
`.person__name,.person__email{...}` in both the base rule and the 20px type
scale -- rather than a second rule holding the same numbers, so resizing the
name carries the address with it. **Colour is the only thing separating them
now**: the name is `--ink`, the address `--ink-soft`. Change that and the two
become indistinguishable.

**A `|` divides them** (Frank, 2026-10-31): `.person__sep`, emitted by
`person_card()` inside the `{email}` string so it exists only where there is
an address to divide from -- a person with no email gets no bar hanging off
the end of their name. It carries `aria-hidden="true"`, being decoration
between two things a reader can already see are separate, and it is in the
shared size rule with the name and the address so its cap height matches
theirs exactly. Its colour is `--sand`, the token the row hairlines use, so it
reads as the same family of rule rather than as a third piece of text.

**Under 760px the row stacks outright** -- `flex-direction:column` and the bar
`display:none` -- rather than being left to `flex-wrap`. Wrapping would strand
the bar at the head of the address's own line, and it would strand at a
different width for every name: with the sizes matched the pair is wide, and
"JohnCarl McGrady" plus his address is the first to break. Stacking at a fixed
breakpoint makes it one behaviour instead of ten. Between about 660 and 760px
the longest pair would still have fitted on one line; that is the cost of the
fixed breakpoint and it is deliberate.

**The two group labels are `<h2 class="eyebrow">`, not spans.** The page had no
`<h2>` at all between the `<h1>` and the names once the titles came off on
2026-10-30, so the groups were visual only. Converting them meant stating
`line-height:1.65` on `.section__head .eyebrow`: `h1,h2,h3,h4` set 1.05, and the
dot is pinned with `calc(.825em - 5.5px)`, which is half of a 1.65 line box.
Without the pin the dot rides up off the cap line of **every** section title on
the site, not just these two. It is a no-op for the spans, which inherited 1.65
from `body` anyway -- the home page's three heads measure identically either
way. Convert another eyebrow to a heading and nothing more is needed.

**`BOARD` is the two officers, then the other eight A-Z by surname** (Frank,
2026-10-31): Dan Driscoll (President & Clerk), John Copenhaver (Treasurer),
then Burkhart to Soeder. It was sorted straight through earlier the same day,
which buried the officers mid-list; this is the correction. **Do not re-sort
the list as a whole** -- a script that does will look like it is tidying up and
will move the officers back down. A new member goes into the A-Z run below
them, keyed on the last whitespace-separated word of the name.

## Atheneum page specifics

`ATHENEUM_SERIES` holds video IDs grouped by series then year.
`ATHENEUM_TITLES` maps video ID → `(title, description)`. All 66 videos are
populated. Any ID missing from `ATHENEUM_TITLES` falls back to a generated
"<series> <year>" label, so new videos can be added IDs-first and captioned later.

Title patterns, normalized per section — match them when adding videos:

| Section | Pattern |
|---|---|
| Geschke Lectures | `<Year> Geschke Lecture Series: <Speaker>, <Talk title>` |
| Dance Festival | `<Year> Nantucket Dance Festival <Event type>` |
| Summer Forum | `<Year> Nantucket Annual Summer Forum` |
| Constance Laibe Hays | `<Year> Constance Laibe Hays Memorial Lecture: <Speaker>` |
| One Book One Island | varied by design — genuinely different event types |

Where a title carried a date that appears nowhere else, the date was moved to
the head of the description as its own line (e.g. "July 30, 2018").

## Book Festival page specifics

`BOOKFEST_YEARS` maps year → list of `(id, title, description)`: 2017, 2018,
2019, 2022, 2023, 2024, 2025, 2026 — 183 videos. There is no 2020 or 2021
button because there was no festival those years. Built with
`collapsible=False`, so the archive is one static heading rather than a
toggle.

Two conventions to keep when adding videos:

- **Titles carry no year or festival prefix.** The videos arrived with six
  different ones ("NBF 2017:", "2022 BookFest -", "BookFest 2024:"); they were
  all stripped, since the year is already on the button above the card. Promo
  clips, whose whole title was the festival's name, became "Festival Promo".
- **Book titles are wrapped in `<cite>`**, which `styles.css` renders italic.
  `<cite>` rather than `<em>` because a screen reader gives `<em>` vocal
  stress, which is wrong for a title. Periodicals and films on that page are
  not yet marked up.

Descriptions were written from the videos' auto-captions, two sentences each.
Videos with no transcript, and all montage/promo clips, have none by request.

## NHA page specifics

The largest page on the site: 675 cards in a two-level accordion under
"Programs". The top level is All Lectures, Nantucket Documentaries, Historic
Films, and two `Picker` parents — "Browse by Topic" (16 children) and
"Browse by NHA Program" (9) — whose children are drawn as rows of buttons
(Frank, 2026-10-25) and are alphabetical. Three of those buttons open a panel
holding a year picker, so this is the one page where a `.yearpick` sits inside
a `.yearpick`. Two sort cases
worth knowing: &rsquo;Sconset files under S, the leading apostrophe being
punctuation rather than a letter, and the four `Symposium:` playlists sort
together under S, then by what follows the colon.

Not every NHA playlist is on the page. Webinars, Special Events and
Fundraisers, and About the NHA were excluded by request, not overlooked.

Things that were decided deliberately and should not be "fixed" without asking:

- **Dead videos are left out.** Private and unavailable IDs in the NHA's
  playlists are skipped rather than linked; the NHA clears them on their own
  account.
- **Vertical videos are left out.** Shorts are dropped by comparing yt-dlp's
  `width` and `height` — `fetch-video.py --meta FILE` writes both.
- **Cross-listed videos stay.** ~38 videos appear in two sections because the
  NHA files them in two playlists. This is intentional.
- **Historic Films is ordered by when the footage was shot, not by upload
  date, and is not grouped by year.** 41 of its 44 videos were uploaded in
  2011-2012 when the collection was digitized, so upload dates sort it into
  noise and year buttons would put nearly everything under two labels. The
  list runs 1920s to 1976 by shooting date, read from the titles and
  descriptions. See the comment above `NHA_FILMS` in `build.py` before
  re-sorting it — a naive "earliest year in the description" scan gets six
  entries wrong.

## School Videos page specifics

The only page that introduces more than one organization. The hero is the
district; each school below it gets an `org_banner()` — the same shape as a
page hero but shorter, flatter and with no visible title, since the school's
name is already in its logo. A visually hidden `<h2>` keeps the heading for
screen readers and the document outline. Each school's
`programs_section(..., heading=None)` drops the "Programs" head so it is not
repeated three times down the page.

`NPS_COMMITTEE` is keyed by **school year**, July to June, as strings
("School Yr 25-26") rather than the integer years every other section uses.
`program_group()` sorts and renders dict keys as-is, so string keys need no
code change.

**Every list on this page reads newest-first.** All three of them --
`NPS_COMMITTEE`, `WHALER_WORD` and `CPS_PULSE` -- are stored oldest-first and
rendered through `programs_section(..., newest_first=True)`, so the END of a
list is the TOP of its panel. Frank asked for this on 2026-11-05. Until then
only the School Committee list was reversed; Whaler Word and The CPS Pulse ran
**Episode 1 at the top**, which read naturally for a numbered series. He was
told that flipping them makes the episode runs count down -- Episode 34 first,
Episode 1 last -- and asked for it anyway, so the whole site now follows one
rule. Do not revert either list to episode order.

`newest_first` is passed per CALL and applies to every group in it, so the two
edits also reversed Graduation, Senior Awards and 8th Grade Promotion. Those
hold exactly one card per year panel, so it changed nothing for them -- but a
second card added to any of those panels now sorts newest-first too.

**Place a new card by its date, which usually means appending**, exactly as on
the Civic page. `verify.py`'s `school-dates-descending` checks all 18 dated
lists from the built page and fails the build if one runs backwards, including
if a `newest_first=True` is ever dropped.

**Flagged, not fixed: two CPS Pulse cards are both "Episode 25"** --
Apr. 11th and Mar. 28th 2025. The dates are right and the page order is right;
the numbering is NSC's own in the YouTube titles, and that 17-card year is a
partial run with real gaps anyway (36, 35, 34, 31, 30, 29, 26, 25, 25, ...),
so the duplicate is the only thing out of place. Left as posted.

Deliberate, and not to be "fixed":

- **Meetings that have not happened yet are excluded.** The playlist carries
  scheduled premieres months ahead; they are filtered on yt-dlp's
  `live_status == is_upcoming`.
- **Only the two most recent school years have descriptions.** These meetings
  run two to four hours each, and 145 older ones are deliberately blank rather
  than thin. The descriptions YouTube holds are the same boilerplate paragraph
  with a dead Zoom registration link on every meeting, so they were not kept.
- **Meetings are filed by the date in their own title**, not the upload date.
  One title is wrong at the source — "2/4/29" went up in February 2020 — and is
  corrected to 2020-02-04.

## Fetching video metadata

`tools/fetch-video.py` pulls titles and descriptions from YouTube via `yt-dlp`
and prints them in this file's house format — HTML entities already escaped,
wrapped to 100 columns. Paste the output straight into `build.py`.

Use it instead of copying text off a YouTube page. It removes the entire class
of damage described under "Text pasted from YouTube arrives damaged" below.

```
python3 tools/fetch-video.py ID [ID ...]                 # flat (id, title, desc) lists
python3 tools/fetch-video.py --format atheneum ID ...    # ATHENEUM_TITLES dict entries
python3 tools/fetch-video.py --playlist URL              # a whole channel or playlist
```

Three flags worth knowing: `--paras 1` keeps only the first paragraph (YouTube
descriptions usually trail off into boilerplate), `--strip-urls` drops bare
links, and `--meta FILE` writes `id<TAB>year<TAB>width<TAB>height` rows
alongside the output. `--meta` is how vertical videos and upload years are
found — `height > width` means a Short. Progress goes to stderr, so
`> out.txt` captures clean output only.

**Requires `yt-dlp`**, found at `~/.local/bin/yt-dlp` or anywhere on `PATH`
(override with `--ytdlp PATH`). It is not bundled; install the official binary
from <https://github.com/yt-dlp/yt-dlp/releases> if it's missing.

Three things to watch:

- **Playlists can list the same video several times.** The 2019 playlist had 65
  entries for 28 videos. Deduplicate before building a year, or the page repeats
  cards. `--playlist` does not deduplicate.
- **A video with no YouTube description yields `""`**, marked with an inline
  `# TODO` comment and listed on stderr. Several descriptions in `build.py` were
  written by hand and do not exist on YouTube — pasting over them loses real
  copy. Check the TODO lines before committing.
- **It fixes mechanical damage only.** A misspelled surname or a wrong book
  title still needs a human read. Proofread the output.

## Gotchas learned the hard way

**HTML inside a label breaks attributes.** The Summer Forum section label
contains a `<span>` for the co-sponsor note. Interpolating that into an
`aria-label` closed the attribute early and dumped markup onto the page as
visible text. `program_group()` strips tags with `re.sub(r"<[^>]+>", "", label)`
before using a label in an attribute. Do the same anywhere else.

**Text pasted from YouTube arrives damaged.** Recurring problems, all seen in
real copy: mojibake (`Ã ` for `à`, `â€™` for `'`) from UTF-8 read as cp1252;
quotes that open single and close double; YouTube redirect wrappers around links
(`youtube.com/redirect?event=video_description&redir_token=...`); timestamp links
wrapped around times like "9:30"; doubled spaces; invisible characters such as a
zero-width joiner at the end of a title (one real 2025 Book Festival title ends
in one) — they display as nothing but leave stray bytes in the HTML. Always read
pasted metadata before committing it — several real errors (a misspelled surname,
a missing verb, a wrong book title) were caught this way.

Don't paste by hand if you can avoid it — `tools/fetch-video.py` pulls the text
straight from YouTube already cleaned and escaped. See "Fetching video metadata"
above. (The mojibake is cp1252, not Latin-1: `â€™` contains `€`, which Latin-1
can't encode, so a Latin-1 round-trip repairs nothing.)

**YouTube thumbnails, and why `onerror` doesn't work.** `nl_episode()` falls
back to `img.youtube.com/vi/<id>/maxresdefault.jpg` when no local thumbnail is
given. Older uploads have no `maxresdefault`, and YouTube answers those with a
404 whose *body* is a valid 120x90 grey placeholder — so the browser decodes it
and fires `load`, not `error`, and an `onerror` handler never runs.
`initThumbFallback()` in `site.js` detects the placeholder by its width and
swaps in `hqdefault`, which always exists. This is automatic; nothing to do
when adding videos. Nantucket Life uses local thumbnails in `assets/`.

**Measuring anything inside a closed `<details>` returns zero.** The ten-line
description clamp (`clampDescriptions()` in `site.js`, "Click to See More")
can't tell whether text overflows until its section is actually visible, so it
re-runs on `<details>` toggle and on board-, year- and quarter-button clicks.
The Civic TV page needs all three: most of its cards sit three pickers deep
(two for the boards in `CIVIC_NO_QUARTERS`) and have no measurable height until
the innermost panel is showing. Anything else
that measures rendered height needs the same treatment. When checking this in a
browser pane, give the pane a real width first — a zero-width viewport reports
every description as overflowing.

**`yt-dlp --print` does not interpret `\t`.** `--print "%(id)s\t%(width)s"`
writes a literal backslash-t, not a tab, so `awk -F'\t'` sees one field and
silently reports nothing. This cost two debugging sessions: once parsing a
playlist list, once scanning for vertical videos, where it reported 0 of 13.
Use `fetch-video.py --meta` instead, which writes real tabs.

**`yt-dlp` inside a `while read` loop eats the loop's input.** It reads stdin,
so the loop consumes its own list and runs once. Redirect it: `yt-dlp ... </dev/null`.

**English captions are often under `en-orig`, not `en`.** On videos with
multiple audio tracks, YouTube names the original-language auto-captions
`en-orig` and publishes a plain `en` that is a *machine translation* of it.
`--sub-lang en` can miss the real track entirely and report a video as having
no captions when it has a half-megabyte transcript. Worse, when `en` does
download it reads like a bad translation — one School Committee meeting came
through calling a school "the Impedance school". Ask for both, original first:

```
yt-dlp --write-auto-subs --sub-lang "en-orig,en" --sub-format vtt ...
```

Check with `--list-subs` before concluding a video has no transcript; four
School Committee meetings were wrongly recorded as caption-less this way.

**Then pick the file by name, not by size.** Downloading both leaves two files
and the choice still has to be made. On 2026-10-11 a selection of `ls -S | head
-1` took the larger file, which for one video was the translation, and it
reached the point of being read before the giveaways showed up — "Office of
City Administration", "the Health Board", "a hardship discharge procedure",
"Congratulations" for hello. The site owner's rule since: **always `en-orig`,
never `en`.** The one exception is a video that has only `en` and no `en-orig`
— there the `en` track is the original recognition, not a translation.

**Use HTML entities** in titles and descriptions: `&amp;` `&rsquo;` `&ldquo;`
`&rdquo;` `&ndash;` `&mdash;` `&hellip;`. Unescaped `&` can break the page.

## Verifying a change

After rebuilding, it's worth checking:

- every referenced `assets/...` file exists
- every internal `href="*.html"` resolves
- no duplicate video IDs where they'd be unintended (note that a description
  can legitimately contain a `youtu.be/` link to another video — match on the
  card's own `watch-episode__link`, not on any URL in the page)
- the page parses (`html.parser.HTMLParser().feed(...)`)
- the build is idempotent: run it twice, compare `md5 -q` of a page
- the card count didn't change when it shouldn't have — reorganizing sections
  should move cards, never drop them

Note that a page can pass all of these and still render wrong — the `aria-label`
bug above did. **Look at the actual page in a browser.**

## Previewing

Open `index.html` directly in Safari (`file://` works — no server needed; no
module scripts, no `fetch()`, no absolute paths). Hard refresh with
**Cmd+Option+E, then reload**.

Stay online when previewing: fonts come from Google Fonts and some thumbnails
from YouTube.

For a closer match to production: `python3 -m http.server 8000`, then
`http://localhost:8000`.
