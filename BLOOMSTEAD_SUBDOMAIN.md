# bloomstead.northshorepress.co — how the subdomain serves the site

Done and live 2026-11-21. The Worker itself lives in the Bloomstead repo (`tools/cloudflare-bloomstead-site.js`
and `tools/wrangler.toml`), because it is deployed with `npx wrangler` from a terminal next to the other tooling.

## The answer to "how do we point the subdomain at northshorepress.co/bloomstead/"

**A Cloudflare Worker route.** It maps

```
https://bloomstead.northshorepress.co/<anything>
        ->  https://northshorepress.co/bloomstead/<anything>
```

### Why not the obvious approaches

| Approach | Why it does not work |
|---|---|
| DNS CNAME → `tsikerdekis.github.io` | GitHub Pages answers **"Site not found"**. Pages allows **one custom domain per repository**, and the repo's CNAME is already `northshorepress.co`, so it does not claim this hostname. That was the original 404. |
| A second GitHub Pages repo for the subdomain | Needs a **second copy** of the page, Terms, Refund Policy and Privacy Policy — two legal pages that silently drift apart. |
| Redirect to the apex path | Works, but the address bar changes and Paddle's domain review only ever sees one domain. A route serves the content *at* the subdomain. |

A Workers route is matched at Cloudflare's edge **before** the DNS origin is contacted, so where the record points
stops mattering — which is why the subdomain can be pointed anywhere sensible and still serve the page.

### The detail that makes it work

The site uses **relative** asset paths, so the browser resolves them at every depth:

```
/                  -> /bloomstead/                page
/cover.png         -> /bloomstead/cover.png       key art
/terms/            -> /bloomstead/terms/          Terms
/terms/../refund/  -> /bloomstead/refund/         footer link (the browser normalises "..")
```

No rewrite table is needed, and a page added under `bloomstead/` later works immediately with no Worker change.

### Guard rails in the Worker

- Answers only `Host: bloomstead.northshorepress.co`; anything else on the route is a 404.
- Forwards only `accept`, `accept-language`, `user-agent`. Copying the incoming `Host` would make Pages pick a site
  by that name and 404 again.
- An **already-prefixed** path (`/bloomstead/...`) gets a **301** to the apex path, so an old bookmark cannot become
  `/bloomstead/bloomstead/`.
- A 404 from the origin is passed through with `cache-control: no-store`, so a page added later is not left stuck
  missing.

## Proof

`python tests/site_subdomain_check.py` in the Bloomstead repo — **24 checks, all pass**: the mapping against the
live origin, then the live subdomain (page, Terms, Refund, Privacy, the three images, a missing path staying 404,
and the redirect guard). The page was also opened in a browser and looked at; it renders from the subdomain with
every image loaded.

**Two test gotchas worth keeping.** northshorepress.co's bot mitigation rejects Python's default user agent with a
403 on *every* path, which looks exactly like a broken mapping — the test sends a browser user agent. And hammering
GitHub Pages trips its rate limit (503), which is a property of the test, not of the mapping — it retries.

## Which hostname is which

| Hostname | What it is |
|---|---|
| `northshorepress.co` | Studio site (GitHub Pages, apex). |
| `northshorepress.co/bloomstead/` | The same Bloomstead pages; the canonical copy lives here. |
| `bloomstead.northshorepress.co` | **The Bloomstead page**, via the Worker. Its DNS record is not the origin. |
| `bloomstead-dev.northshorepress.co` | The **shared test game server** on the beelink (Tunnel → `localhost:7777`). |
| `bloomstead-server.northshorepress.co` | The **production** game server, to be created on the `northshorepress-gcp` tunnel when production deploys. Deliberately not created yet. |
| `api.northshorepress.co` / `apidev.northshorepress.co` | Account API: production (GCP tunnel) and dev (beelink tunnel). |

## Paddle domain review

`https://bloomstead.northshorepress.co/` now satisfies the parts the site controls: product description and key
features, Terms, Refund Policy and Privacy Policy reachable from every footer, the legal name inside the Terms,
HTTPS. Still missing: **a pricing page** (Paddle's FAQ accepts a screenshot).

## Redeploying

```bash
cd <Bloomstead>/tools
npx wrangler deploy                     # `npx wrangler login` once
python ../tests/site_subdomain_check.py # verify
```

## History, so nobody repeats it

Earlier I told the owner to fix this by adding the hostname as a **GitHub Pages custom domain**. That was wrong
twice over: Pages allows one custom domain per repo (so it would have taken `northshorepress.co` down), and the
502 on `bloomstead.northshorepress.co` at the time was not Pages at all — it was the **beelink tunnel** route
pointing at `localhost:7788`, where nothing listened. That route has been reverted to its original state
(`:7788`), since the beelink is the *test* server, not production.
