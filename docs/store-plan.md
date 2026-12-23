# Store plan: outfits, cars and payments

What is built now (no money involved), what a paid store needs, and the creator outfit.

## Built now

- **Store** in the pause menu (`blender/real_store.js`). Tabs: Outfits, Cars and Fireworks. The camera turns to face you while it is open.
- **Free outfits** (6, label "Dusk Basics"): Original, Monsoon, Chowpatty, Night Shift, Marigold, Sea Face. Tap to wear. Kept on the device and sent to other players with your profile, so they see it.
- **Premium outfits** (4, made-up luxury labels): Noir Quilt by Maison Kaali, Velvet Tide by Velour Saagar, Ivory Pinstripe by Noor Atelier, Emerald Hour by Kajal & Co. You can try them on while the store is open; nobody can wear them yet.
- **Cars tab**: X1 and X3 free, X2 premium.
- **Prices** (placeholders until Sahil decides): Noir Quilt ₹99, X2 ₹199, Rocket ₹49, Golden Rain ₹79, New Year Show ₹149. Set in `server/worker.js` (`PRICES`) and `blender/real_store.js` (`LIST`).
- **Creator outfits** (3, only the creator): Night Regent, Ember Sovereign, Black Throne. A hero suit on its own body (fair, clean-shaven): armour plates, glowing seams, a made-up chest emblem, gloves and boots; a slim glowing visor across the eyes; a cloth cape that hangs, swings and streams out behind in flight. See below.

Pictures: `docs/store/outfits-free.png`, `outfits-premium.png`, `outfits-creator.png` (drawn with `blender/fit_shots.js`).

No real brand names, logos, monograms or signature prints (no checks, stripes or monogram patterns that belong to a fashion house). Labels are invented. Keep it that way in the paid store: a paid item that copies a real brand invites a legal notice.

## Keeping it fair

Everything sold is looks only: clothes, cars that drive the same as free ones, maybe emotes later. Nothing that makes anyone stronger, faster or harder to hit. Every free outfit and free car stays free.

## Payments: which provider

| Option | Fee | Fits because | Catch |
|---|---|---|---|
| **Razorpay** (recommended first) | 2% + 18% GST on the fee, no setup or yearly fee ([pricing](https://razorpay.com/pricing)) | UPI, cards, net banking; easy for an Indian sole proprietor | You handle GST yourself; international cards need separate approval |
| Cashfree or PayU | Around the same as Razorpay | Same kind of Indian gateway | Same |
| Stripe India | n/a | | New Indian accounts are invite only ([Stripe](https://support.stripe.com/questions/stripe-accounts-are-invite-only-in-india)) |
| Xsolla (game web shops) | Quote on request | Made for games: a web shop, many countries, handles tax as the seller | Bigger cut than a gateway; check their quote |

Suggested start: Razorpay for players in India (UPI matters most). Add a game-focused merchant of record like Xsolla only if many players pay from abroad.

### What you would need to sign up (Razorpay)

- PAN, a bank account in your name, address proof, and a website with: what you sell, prices, refund policy, terms, privacy policy, contact details. They review the site before going live.
- GST registration is needed once turnover passes the limit, or earlier if the gateway asks; check with a CA.
- Payment keys go in the server only (never in the page).

Nothing has been signed up for, and no keys are in the code.

## How purchases stay tied to a player

1. Turn on sign-in (Supabase with Google or Discord, already wired; waits on your switches). Only signed-in players can buy, so a purchase survives a new phone or browser.
2. Add an `owned` table in Supabase: user id, item id, payment id, time. Readable by that user; written only by the server.
3. Buying: the page asks the server for an order, the player pays on Razorpay's checkout, Razorpay calls the server back (webhook), the server checks the signature and writes the row in `owned`.
4. The room server (`server/worker.js`) already checks who is signed in. It would also read `owned`, and only pass a premium outfit or car id for players who own it, the same way it guards the creator outfits now. So nobody can fake premium items for others to see.
5. Prices in rupees on the store cards; refunds by hand at first.

## Turning payments on (built, off until these are set)

The code is in place: the store shows prices and a Buy button to signed-in players, guests get "Sign in to buy". The room server
(`server/worker.js`, `/pay/...`) makes each Razorpay order at its own price, checks Razorpay's signature, and records the item in
Supabase. Until the four secrets below exist, the store says "go on sale soon" as before.

1. **Sign-in on** (Supabase Google and Discord switches). Payments need it.
2. **Supabase:** SQL Editor → paste `server/supabase.sql` → Run (adds the `owned` table).
3. **Razorpay account** (test mode works before KYC): Dashboard → Account & Settings → API Keys → generate **test** keys.
4. **Secrets**, in `server/`, one at a time (each asks for the value):
   - `npx wrangler secret put RZP_KEY_ID` (starts `rzp_test_`, later `rzp_live_`)
   - `npx wrangler secret put RZP_KEY_SECRET`
   - `npx wrangler secret put SB_SERVICE_KEY` (Supabase → Project Settings → API Keys → service_role / secret key; server only, never the page)
   - `npx wrangler secret put RZP_WEBHOOK_SECRET` (any long random string; the same one goes in step 5)
5. **Webhook:** Razorpay Dashboard → Webhooks → Add: URL `https://mumbai-dusk-rooms.zrfrw7zkgh.workers.dev/pay/hook`, events
   `payment.captured` and `order.paid`, secret from step 4. This records a purchase even if the player closes the page mid-payment.
6. **Deploy the server:** `npx wrangler deploy`.
7. **Test** with Razorpay's test card or the test UPI id `success@razorpay`: buy, check the outfit stays after a reload and on
   another device, and that other players see it.
8. **Go live:** after Razorpay approves the site, swap in the `rzp_live_` keys (step 4) and add the webhook again in live mode.

Prices: `PRICES` at the top of `server/worker.js`, in paise (9900 = ₹99). The page reads them from the server.

## Creator outfit (only you)

The room server decides who the creator is, not the page, so typing something in the address bar can't unlock it. Other players see the cape on you only after the server agrees.

Two ways, either works:

- **Now, before sign-in:** make a long random key (32 characters or more) and keep it private.
  1. In `server/`, run `npx wrangler secret put CREATOR_KEY` and paste the key.
  2. Deploy the server: `cd server && npx wrangler deploy`.
  3. Open the game once on each of your devices with `#creator=YOUR-KEY` at the end of the address. Because it comes after `#`, it never reaches the web host or its logs. The page saves it in that browser and removes it from the address bar at once.
  4. Open Store: a "Creator" section shows up. Pick a version.
- **Later, with sign-in on:** put your Supabase user id in `server/wrangler.toml` as `CREATOR_UID`, deploy, and you're the creator on any device where you sign in.

To remove the key from a browser, open the game with `#creator=` (empty).
