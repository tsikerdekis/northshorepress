# bloomstead.northshorepress.co — what is done and what you must finish

Done 2026-11-21. The site lives in `C:\Users\tsike\Desktop\northshorepress` (Jekyll, GitHub Pages,
`github.com/tsikerdekis/northshorepress`).

## What is built and LIVE

| URL | What |
|---|---|
| `https://northshorepress.co/bloomstead/` | Coming-soon page (key art + one HUD-free render) |
| `https://northshorepress.co/bloomstead/terms/` | Terms of Service |
| `https://northshorepress.co/bloomstead/refund/` | Refund Policy |
| `https://northshorepress.co/bloomstead/privacy/` | Forwards to the canonical privacy policy |
| `https://northshorepress.co/privacy-policy-bloomstead/` | The privacy policy (now discloses Paddle) |
| Products grid on `northshorepress.co` | Bloomstead tile added |

All verified live (HTTP 200) after the GitHub Pages deploy.

## The subdomain still answers 502 — this is the one thing left

Diagnosed, not guessed:

- DNS **already** resolves: `bloomstead.northshorepress.co` → Cloudflare (`104.21.55.184`, `172.67.172.30`).
- The GitHub Pages origin **serves the path fine**: `https://tsikerdekis.github.io/northshorepress/bloomstead/` → **200**.
- Requesting the Pages origin with the subdomain Host header → **502**.
- So something in front of the origin (the Cloudflare setup that already fronts `security.northshorepress.co`)
  does not have a route for this hostname. `security.northshorepress.co` returns 200, so that hostname IS mapped;
  `bloomstead...` is not.

**Fix, in the Cloudflare dashboard (only you can):** Workers & Pages → the Pages project for this site →
**Custom domains** → *Set up a custom domain* → `bloomstead.northshorepress.co`. That both maps the hostname on the
origin and manages the DNS record, which is the supported way and avoids the current mismatch.

If you would rather keep a Worker in front, add a route for `bloomstead.northshorepress.co/*` that points at the
same Pages origin. A plain CNAME to `tsikerdekis.github.io` will **not** work on its own: GitHub Pages answers a
custom domain that is not configured for the project with a 404/502, which is exactly what a 502 here means.

## Why the pages are also at northshorepress.co/bloomstead/

They work today, at the main domain, with no dashboard work. That is deliberate: Paddle's domain review only needs
**one approved domain**, and `northshorepress.co` is the one to submit if the subdomain is not ready in time.
Submit the subdomain too once it answers.

## Paddle domain review checklist (what a reviewer looks for)

- [x] Product description and key features — on `/bloomstead/`
- [x] Pricing — the coin packs are named and priced in the Terms and Refund policy; **there is no dedicated pricing
      page**, so add one before submitting if the reviewer asks (a screenshot is acceptable per Paddle's own FAQ)
- [x] Terms & Conditions — reachable from the footer of every page
- [x] Refund Policy — same
- [x] Privacy Policy — same
- [x] Legal name inside the Terms — "Northshore Press LLC"
- [x] HTTPS — yes
- [ ] **Paddle's answer on selling game coins** (their AUP lists "virtual currency or stored value" under prohibited
      financial services; the domain-review FAQ separately expects games selling currency and asks to confirm you own
      and operate the game). Declare the coin packs in the verification flow and get it in writing.

## Deliberate restraint

The page gives away **no mechanics**: no scoring, no card list, no map names, no round length. There are two images
and both are scenery - the hero key art and a render of a second map, neither with a HUD, scoreboard or player name
in it. The old Play screenshot was removed on purpose: it showed scores, player names, card names and terrain chips.
