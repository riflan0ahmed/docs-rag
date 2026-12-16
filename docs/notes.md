# Book Park: Astro + Sanity

`web/` is the static Astro shop. `studio/` is the Sanity admin where books are managed.
Needs Node 22.23.4 or newer.

## 1. Run the shop with sample books
    cd web && npm install && npm run dev

## Checks
    cd web && npm run check && npm test
`check` type-checks the site; `test` runs `web/tests/` with Node's built-in test runner.
The studio has `npm test` too. On GitHub, `.github/workflows/ci.yml` runs all of these and both builds
on every push. Without repository variables it builds the shop with sample books; add
`PUBLIC_SANITY_PROJECT_ID` and `SITE_URL` as Actions variables to check the real data too.

## 2. Connect Sanity
1. Create a project at sanity.io/manage with a **public** dataset named `production`.
2. `cd studio && cp .env.example .env`, set the project ID, then `npm install && npm run dev`.
3. Add authors and categories, then books. Publish them.
   You can change a book's slug later: on publish the old one is kept under "Previous slugs",
   and the shop redirects the old address and moves saved carts to the new one.
4. `cd web && cp .env.example .env`, set the same project ID and your domain.

A public dataset means anyone can read published content. Do not store orders or customer data in it.

## 3. Change before launch
- `web/src/lib/config.ts`: store name, WhatsApp number, delivery fee, currency
- `LEGAL` in the same file: business name, address, email, return days and how long order details are kept,
  used by the privacy, returns and terms pages. Have the pages checked, then set `LEGAL.reviewedOn`.
  The build stops while anything is in [brackets] or `reviewedOn` is empty.
- `SITE_URL`: the real domain, `https://book-park.com`
- The currency label in `studio/schemas/index.ts` if not LKR
- After changing the store name or description, run `cd web && npm run og-image` to redraw the default
  link preview image (`public/og-default.png`). The build stops if it shows an old name.

## Customer accounts (Firebase, optional)
Login and register (email and password, Google, or an SMS code), an account page with delivery details,
"Your orders" and a synced wishlist. Guests can still order without an account. Accounts stay off until
the `PUBLIC_FIREBASE_*` variables are set; the wishlist then works on the device only.

How it fits together:
- The browser uses Firebase only for the sign-in step, on `/login/` and `/register/`. It sends the
  fresh sign-in token to `/api/session/`, gets a login cookie back (`__session`, 14 days, unreadable by
  page scripts) and signs out of Firebase again.
- Everything else goes through this site's server, using the Firebase Admin SDK: `/account/` and
  `/account/orders/` are drawn on the server, and `/api/me/`, `/api/wishlist/` and `/api/orders/` read
  and save data. Orders are priced on the server from the catalog, never from the browser.
- The Firestore rules deny all browser access, so customer data cannot be read or changed any other way.
- The shop pages (home, books, cart) are still built ahead as static files.

Use a Firebase project of its own for Book Park. The rules and the `users` and `orders` collections
apply to the whole project, and its sign-in accounts would be shared with any other app in it.

1. In the [Firebase console](https://console.firebase.google.com), create a project.
2. **Authentication > Sign-in method:** turn on Email/Password, Google and Phone. Phone sign-in needs the
   Blaze (pay as you go) plan, because SMS messages are charged. Under **Settings > Authorized domains**,
   add your domain (for example `book-park.com`).
3. **Firestore Database:** create it in production mode, location `asia-south1`.
4. **Project settings > Your apps:** add a web app. Copy its settings into `PUBLIC_FIREBASE_API_KEY`,
   `PUBLIC_FIREBASE_AUTH_DOMAIN`, `PUBLIC_FIREBASE_PROJECT_ID`, `PUBLIC_FIREBASE_APP_ID` and
   `PUBLIC_FIREBASE_MESSAGING_SENDER_ID`, in `web/.env` and `web/.env.production`. They are public, not secrets.
5. Deploy the rules (deny all) and the orders index:
   `cd firebase && npx firebase-tools login && npx firebase-tools deploy --only firestore --project <project-id>`
6. For the server on your computer, either run `gcloud auth application-default login`, or put a service
   account key in `web/.env` as `FIREBASE_CLIENT_EMAIL` and `FIREBASE_PRIVATE_KEY` (Project settings >
   Service accounts > Generate new private key). Never commit the key, and do not use one on Cloud Run.

### Managing orders (`/admin/`)
Staff see the orders of logged-in customers at `/admin/`, newest first, and change their status. The
customer sees the new status under "Your orders". To confirm an order, set it to Confirmed, save, then
choose "Send this update on WhatsApp": it opens a chat with the customer with the message written. When the
parcel leaves, add the courier and tracking number; the customer sees them too. The WhatsApp message carries the same 6-character order
reference. Guest orders are not saved, so they are only in WhatsApp.

Set `ADMIN_EMAILS` to the staff email addresses, comma separated: in `web/.env` on your computer, and on
the Cloud Run service as an environment variable. Empty means nobody gets in. The email must be verified,
so the simplest way in is "Continue with Google" with that address. An account made with an email and
password is refused, because this site sends no verification emails.
The status filter and "Your requests" need the Firestore indexes from step 5 above; redeploy them if you set Firestore up earlier.

## 4. Deploy
- Shop: Google Cloud Run, from `web/` (it has a `Dockerfile`). One Node server serves the static pages
  and runs the account and `/api/` routes.
  1. Put the build settings in `web/.env.production`: `SITE_URL`, `PUBLIC_SANITY_PROJECT_ID`,
     `PUBLIC_SANITY_DATASET`, the `PUBLIC_FIREBASE_*` values and, if used, `PUBLIC_GA_MEASUREMENT_ID`.
     Public values only: no keys. It is not committed; `.gcloudignore` makes sure it is uploaded.
  2. `cd web && gcloud run deploy book-park --source . --region asia-south1 --allow-unauthenticated`
  3. Give the service's service account the **Firebase Authentication Admin** and **Cloud Datastore User**
     roles (IAM). The server uses it instead of a key. Set `ADMIN_EMAILS` on the service to open `/admin/`.
  4. Map your domain to the service (Cloud Run > Manage custom domains). The server accepts the
     `SITE_URL` domain and `*.run.app` addresses only (`security.allowedDomains` in `astro.config.mjs`).
- Studio: `cd studio && npm run deploy`.
- Publishing in Sanity must rebuild the shop: see "Rebuild on publish" below.
- `npm run build` stops if the Sanity project ID or `SITE_URL` is missing, `SITE_URL` is still `example.com`,
  the WhatsApp number is still the placeholder, or Sanity returns no published books.
  `npm run dev` always works (sample books, or a warning if Sanity is empty).
  For a local test build with sample data, run `ALLOW_SAMPLE_BUILD=true npm run build`. Never set it on the host.
- The server re-reads the catalog from Sanity every 5 minutes, so orders are priced from current data
  even before a rebuild.

### Analytics (optional)
Google Analytics 4 sets cookies, so it loads only after a visitor presses Accept on the cookie notice.
"Cookie settings" in the footer lets them change their mind; withdrawing deletes the `_ga` cookies.

1. In Google Analytics, create a GA4 property and a **Web** data stream for the shop's domain.
2. Copy the stream's **Measurement ID** (`G-...`).
3. In the stream's **Enhanced measurement** settings, turn off **Page changes based on browser history
   events**: `/books/` changes its URL on every filter change, and those are not page views.
4. Set `PUBLIC_GA_MEASUREMENT_ID` to the ID on the host (and in CI), then rebuild.

The notice and script are added to production builds only, and the privacy page then describes them.
Leave the variable empty to turn analytics off: no notice is shown. Advertising features and Google
signals are switched off in the code. Do not also add Google's tag another way (Google Tag Manager,
Cloudflare Zaraz): it would load without consent. The build stops if the ID is not in the right format.

### Rebuild on publish
The shop is static, so new books, prices and stock changes only appear after a rebuild.
A Sanity webhook starts one each time you publish.

1. **Create a deploy hook.** It is a secret URL that starts a build when called. On Cloud Run, create a
   Cloud Build trigger for the repository (Cloud Build > Triggers, event "Webhook event") that builds
   `web/` and deploys it to the service; its webhook URL is the deploy hook.

   Anyone with this URL can start builds: do not commit it or post it anywhere.
2. **Create the webhook in Sanity:** sanity.io/manage > your project > API > Webhooks > Create webhook.
   - URL: the deploy hook URL. HTTP method: `POST`. Dataset: `production`.
   - Trigger on: Create, Update and Delete (deleted books must disappear too).
   - Filter: `_type in ["book", "author", "category"]`
   - Leave Projection empty. Leave drafts and versions off, so only publishing triggers it.
3. **Test it:** change a book's price, publish, and watch a build start on the host.
   The new price is live when that build finishes (usually a minute or two).

Publishing several books in a row starts several builds; hosts queue or cancel the extra ones,
so the last one always has everything. If a build fails (for example the launch check), the live site
stays as it was: check the host's build log.

## 5. SEO after launch
- Verify the domain in Google Search Console and submit `/sitemap-index.xml`.
- Test a book page with Google's Rich Results Test.
- Write a unique summary and description per book, and upload real covers (also used for link previews).

## How orders work
The cart lives in the customer's browser. Checkout opens WhatsApp with the order text, and the customer sends it.
Guest orders are not saved anywhere else (logged-in customers' orders are, see "Managing orders"), and stock is not reduced automatically.
`/request/` and the Request button on out-of-stock books work the same way. Requests from logged-in customers are also
saved: they see them at `/account/requests/`, and staff answer them at `/admin/requests/`.
The message can be edited by the customer, so **check prices and totals before confirming**.

## Dependency audit (checked 2026-12-07)
`web/`: `npm audit` reports nothing.

`studio/`: every warning comes from the Sanity command-line tools (`sanity dev`, `build`, `deploy`),
which run on your computer and in CI. None of it is in the studio people open in the browser.
- `ws`, `js-yaml` and `smol-toml` are fixed with `overrides` in `studio/package.json`: newer versions
  in the same major version, only for the package that needed them. Remove an override once a Sanity
  update brings the fixed version itself (`npm ls ws js-yaml smol-toml` shows what is installed).
- Still reported, 16 warnings (3 high, 13 moderate), left on purpose:
  - `tar` 7 (high), used by the Sanity CLI's agent "skills" feature. Only `tar` 8 is fixed and that
    feature asks for 7. It matters only if the CLI unpacks an archive from an untrusted source.
  - `minimatch` 10 (moderate), used by the CLI framework (oclif). Only 11 is fixed. A slow pattern
    match on patterns from the CLI's own config, not from visitors.
  - Do not run `npm audit fix --force`: it "fixes" these by downgrading `sanity` to 6.1.0.
  - Recheck after each `sanity` update.
