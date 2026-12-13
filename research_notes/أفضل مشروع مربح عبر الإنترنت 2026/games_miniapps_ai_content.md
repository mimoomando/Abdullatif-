# Lightweight Games / Telegram Mini Apps and AI "Faceless" Content Channels as Solo Online Businesses for an Arabic-Speaking Python Developer (2026-2027)

Method note: Research was done on 2026-12-13 with web search only. Direct page fetches failed because these hosts are outside the session's network allowlist: dev.to, poki.com, support.google.com, dynamoi.com and gameworldobserver.com. So most findings below rely on search-result summaries of the cited pages. Treat exact figures as "as reported by the source", not as verified from the full page. Vendor and marketing sources are labeled.

## 1. Telegram Mini Apps: user numbers, monetization, the post-tap-to-earn market, and Stars rules

### Takeaway
Telegram is huge: more than 1B MAU (March 2025), and it reported 500M+ monthly Mini App users in mid-2024. But Mini App activity fell sharply after the 2024 tap-to-earn bubble. A third-party estimate puts it at about 150-190M MAU by mid-2025. For a non-crypto developer, the viable revenue routes in 2026 are Stars in-app purchases (required for digital goods), rewarded and interstitial ads through third-party networks (Adsgram, Monetag and others), and Stars affiliate programs for growth. The net take per Star is low (about $0.013 per Star, unofficial), withdrawal has a 21-day hold, and payouts go through Fragment/TON. No reliable public per-developer revenue figures exist for non-crypto Mini App games.

### Cited Findings
**Users / market size**
- Telegram announced it passed 1 billion monthly active users in March 2025 — [The Block](https://www.theblock.co/post/348630/telegram-surpasses-1-billion-monthly-active-users)
- Telegram said more than 500M users interact with Mini Apps monthly (June 2024; company-reported) — [Telegram blog: Mini App Bar, Paid Media](https://www.telegram.org/blog/mini-app-bar-paid-media-and-more/kk?setln=en)
- PropellerAds (ad network, a vendor source) says Mini App monthly reach peaked at 1.44B in September 2024, then declined and stabilized at about 150-190M MAU by mid-2025. This may use a different measurement from Telegram's 500M figure, so the two are not directly comparable — [PropellerAds blog](https://propellerads.com/blog/?p=54748)
- The TON Foundation's claim of 100M MAU across TON-linked Mini Apps includes off-chain activity (press release, promotional) — [Bitcoinist press release](https://bitcoinist.com/ton-mini-apps-pass-100m-monthly-active-users-on-telegram/)

**The tap-to-earn collapse (context only)**
- Hamster Kombat's user base fell from about 300M to about 41M by early November 2024, an 86% decline (Protos data via Cryptonews/Cointelegraph) — [Cointelegraph](https://cointelegraph.com/news/hamster-kombat-decline-telegram-game-competition-rise-of-paws); [Cryptonews](https://cryptonews.com/news/hamster-kombat-loses-users-as-paws-mini-app-gains-ground/)
- Causes cited: repetitive gameplay, diluted rewards after the airdrop (more than half of surveyed users were dissatisfied with their allocations), bans, and competition from newer Mini Apps such as PAWS — [Cointelegraph](https://cointelegraph.com/news/hamster-kombat-decline-telegram-game-competition-rise-of-paws); [Forklog](https://forklog.com/en/hamster-kombat-loses-nearly-260-million-players-post-listing/)
- Notcoin's token dropped about 74% (valuation from more than $2.5B to about $770M, 2024). Notcoin's creator reportedly said he does not believe in a perpetual tap-to-earn profit model — [Invezz, Oct 2024](https://invezz.com/news/2024/10/02/hamster-kombat-catizen-dogs-notcoin-face-a-rude-awakening/); [crypto.news](https://crypto.news/red-alert-for-hamster-kombat-as-avacoin-notcoin-pixelverse-tokens-dive-post-airdrop/)
- A 2026 guide claims "95% of new [earn] games don't pay out" (anecdotal, low reliability) — [starsearn.com guide](https://starsearn.com/guides/telegram-mini-apps-best-2026)

**What earns in 2025-2026**
- FindMini.app's top-grossing Mini App chart (snapshot of Nov 29, 2026): almost half are games, crypto apps come second, and Telegram utility services third (directory site, not audited revenue) — [FindMini.app Stars FAQ](https://www.findmini.app/read/telegram-stars-faq/)
- Telegram rules require digital goods and services sold in bots and Mini Apps to be paid in Stars. A common model is Mini App games selling power-ups or extra lives for Stars — [Omisoft blog (dev agency)](https://omisoft.net/blog/how-to-monetize-telegram-mini-app/); [Telegram Stars blog](https://telegram.org/blog/Telegram-Stars)
- An unsourced agency estimate puts in-app purchases at 30-40% of revenue for hybrid (ads plus IAP) Mini App games — [Omisoft blog](https://omisoft.net/blog/how-to-monetize-telegram-mini-app/)
- In 2025 Telegram reportedly saw about 450M daily users, with Mini Apps cited as a growth driver for brokers. This is crypto/finance-slanted coverage — [Finance Magnates via TradingView](https://www.tradingview.com/news/financemagnates:92ce6e9e3094b:0-telegram-reaches-450m-daily-users-33-interact-with-crypto-brokers-see-growth-via-mini-apps/)

**Ads in Mini Apps**
- Adsgram, launched with TON Foundation backing, pays Mini App developers for ads (originally in TON) — [Cointelegraph](https://cointelegraph.com/news/telegram-adsgram-launch-devs-earn-ton-ads)
- Adsgram's own blog (vendor) lists rewarded video, rewarded posts, interstitials and task ads; weekly payouts with a $5 minimum; CPM pricing that depends on conversions — [Adsgram blog](https://adsgram.ai/blog/adsgram/adsgram-and-hilltopads-for-publishers-formats-requirements-and-payouts); [Adsgram vs Monetag (vendor)](https://adsgram.ai/blog/adsgram/adsgram-vs-monetag-which-platform-is-better-for-telegram-mini-app-monetization)
- A Russian agency reports +57% Adsgram revenue from changing ad placement and cutting impressions from 3 to 2 per session (single case) — [kod.ru review](https://kod.ru/obzor-adsgram-ai-monetizatsiya-telegram-mini-apps)
- No published Adsgram or Monetag eCPM benchmarks were found. Competitor RichAds cites CPC "from $0.015" for push-style Mini App ads (a vendor figure, and not Adsgram's) — [RichAds blog](https://richads.com/blog/5-best-adsgram-alternatives-to-consider/)
- Telegram's official 50% ad revenue share applies to **channel owners** (public channels with at least 1,000 subscribers), paid in TON, announced March 2024. No official evidence was found of an equivalent ad revenue share for bot or Mini App owners. Bots appear on the advertiser side of the Telegram Ad Platform — [Telegram blog: Sharing Revenue with Channel Owners](https://telegram.org/blog/monetization-for-channels?setln=en); [The Block](https://www.theblock.co/amp/post/279566/telegram-introduces-ad-revenue-sharing-with-5050-split-using-only-toncoin-in-nearly-100-countries)

**Stars economics and withdrawal**
- Official: Stars can be withdrawn 21 days after they are earned, through Fragment — [Telegram blog](https://telegram.org/blog/star-messages-gateway-2-0-and-more/ko?setln=en)
- Official ToS for content creators: Star balance rewards are withdrawable after 21 days. Telegram outsources reward processing to Fragment, a non-custodial platform run by Fragment Corp. The revenue share "is subject to change at any time without notice" at Telegram's discretion — [Telegram ToS for Content Creators](https://telegram.org/tos/content-creator-rewards?setln=ar)
- Official API: the USD sell rate of Stars is exposed as the `stars_usd_sell_rate_x1000` config parameter, so check the live value — [core.telegram.org Stars API](https://core.telegram.org/api/stars)
- Unofficial figures: about $0.013 per Star net to the developer; 1,000-Star minimum withdrawal; payout in TON, then converted on an exchange; one example of a $2.40 user purchase yielding about $1.30 to the developer; a claimed "~70% net share", which could not be verified on Telegram's site — [dev.to developer post](https://dev.to/__747bb5a1521/i-built-a-paid-telegram-bot-heres-what-telegram-stars-actually-pay-3fo); [dev.to TON adoption](https://dev.to/ton-adoption/monetizing-telegram-mini-apps-stars-revenue-and-ton-payments-24fk); [Stars economics 2026 article](https://ai-news-9hr.pages.dev/news/2026-06-15/dab361088b31)
- Official: Stars affiliate programs let Mini App developers set a commission (in permille) and a duration, paying referrers a share of the Stars that referred users spend. This is a built-in growth lever — [core.telegram.org Affiliate programs](https://core.telegram.org/api/bots/referrals); [Telegram tour](https://telegram.org/tour/affiliate-programs?setln=en)

### Inferences
- Most of the gap between the user's price and the developer's take comes from app-store fees when users buy Stars inside iOS or Android apps. Net per Star is about half of retail.
- The 21-day hold, TON-only payout and Fragment intermediary add friction and some FX/crypto exposure. Converting TON to fiat in Arab countries can be harder, depending on local banking rules. This is a real operational risk even for a "non-crypto" business.
- The developer already builds Telegram bots and knows Python (backend). The Mini App frontend is HTML/JS, so the incremental skill gap is small. This is the lowest-friction entry of all the options.
- Post-2024 users are skeptical of "earn" games. Durable Mini Apps are likely real casual games (puzzle, word, trivia) and utilities that charge Stars for value, not for promised tokens.
- Arabic is a large Telegram language community, but no data was found on Arabic Mini App usage specifically.

### Gaps
- No verified revenue figures for any non-crypto Mini App game (indie or otherwise) in 2025-2026.
- No Adsgram, Monetag or Telegram Ad eCPM data for Mini App traffic, and none for MENA or Arabic users.
- No official Telegram statement of Mini App MAU for 2025-2026.
- Official minimum withdrawal and exact Stars-to-USD rate not confirmed. Use the `stars_usd_sell_rate_x1000` config.
- Could not confirm whether Telegram launched an official ad revenue share for Mini Apps or bots in 2025-2026.

## 2. HTML5 / web and mobile casual games: monetization, MENA eCPM, indie success, Arabic word games

### Takeaway
Web portals are large: Poki says it has 100M+ monthly players. But revenue splits are negotiated and mostly unpublished. The one published split is GameDistribution's 33%. Survey data shows insufficient revenue is a top developer complaint. MENA ad rates are well below US/tier-1 rates, with large spread between Gulf states (Saudi, UAE) and Egypt. Arabic Wordle clones (e.g., AlWird, 2022) went viral regionally, but no recent traction or revenue data exists. The niche is proven for attention, unproven for income.

### Cited Findings
- Poki says it has more than 100M monthly active players in 2026, up from 10M in 2020 (platform self-report) — [Poki report announcement](https://poki.com/blog/web-gaming-report-announcement-2026); [GameDeveloper press release](https://www.gamedeveloper.com/press-release/new-study-reveals-the-growth-engagement-discoverability-and-value-driving-web-gaming-to-outperform-gaming-giants-and-social-media)
- Poki's 2026 State of Web Gaming survey (commissioned by Poki, run by Atomik Research; 2,000 gamers and 400 developers, UK/US, May 2026): 36% of developers cite insufficient revenue as the biggest barrier to web gaming, and 36% cite insufficient audience. 53% plan to port mobile games to browser within 12 months — [PocketGamer.biz](https://www.pocketgamer.biz/report-53-plan-to-port-mobile-games-to-browser-in-next-12-months/); [GameDev Reports newsletter (notes the Poki affiliation)](https://gamedevreports.substack.com/p/poki-web-gaming-perceptions-in-2026)
- Poki and CrazyGames do not publish a standard revenue-share percentage. Terms are negotiated per title. Third-party claims (unverified): Poki 100% on developer-referred traffic and 50/50 on Poki traffic; CrazyGames 60% of ads and 70% of IAP under 2026 jam terms. CrazyGames pays monthly through Tipalti with a EUR 100 minimum. GameDistribution publishes 33% of net revenue with a EUR 100 threshold — [Playgama blog (competitor portal)](https://playgama.com/blog/business-faqs/poki-vs-crazygames-vs-gamedistribution-revenue-share/); [Cinevva CrazyGames guide](https://app.cinevva.com/guides/publish-game-crazygames); [Cinevva Poki guide](https://app.cinevva.com/guides/publish-game-poki)
- Mobile ad eCPM in Saudi Arabia (older data, 2023): iOS rewarded about $15.12 and Android rewarded about $4.07; iOS interstitial about $8.26 and Android interstitial about $3.78 (March 2023) — [PocketGamer.biz](https://www.pocketgamer.biz/mobile-ecpms-grow-by-20-percent-this-march-2023-in-mature-markets)
- Saudi iOS interstitial eCPM was $7.61 in December 2022, up from $4.45 in January 2022 (older data) — [Appodeal 2023 report via GameDev Reports](https://gamedevreports.substack.com/p/appodeal-yearly-ecpm-report-2023)
- Middle East region-wide (2021-2022, older data): rewarded video about $1.19 and Android interstitial about $1.04 eCPM — [Adpumb](https://adpumb.com/?p=8266); [Udonis](https://www.blog.udonis.co/mobile-marketing/mobile-apps/ecpms)
- Appodeal Q4 2024 describes Middle East & Africa as lower-eCPM, volume-driven markets. TopOn H1 2025 reports Android casual-game interstitial and rewarded eCPMs down year over year — [Appodeal Q4 2024 PDF](https://appodeal.com/wp-content/uploads/2025/03/Quarterly_Mobile_eCPM_Report_-_Q4_2024.pdf); [TopOn 2025 H1 report](https://mores.toponad.com/reports/TopOn%20Global%20Mobile%20Games%20Monetization%20Report%20_%202025%20H1.pdf)
- Playwire (ad-tech vendor, Sept 2025) gives global AdMob ranges of about $2.50-5.00 interstitial and $8-18 rewarded video, with no methodology given — [Playwire](https://www.playwire.com/blog/admob-ecpm-benchmarks-what-publishers-should-expect)
- AlWird, an Arabic Wordle clone built from an open-source Wordle clone by a Syrian and an Egyptian engineer, went viral on Twitter in February 2022 and trended in Lebanon. It gives 8 guesses instead of 6 — [The National](https://www.thenationalnews.com/arts-culture/2022/02/01/alwird-theres-now-an-arabic-version-of-the-viral-game-wordle); [Arab News](https://arab.news/25cxm); [The National: diaspora Arabs](https://www.thenationalnews.com/lifestyle/2022/02/03/arabs-outside-the-middle-east-reconnect-to-roots-through-arabic-wordle)
- Newer Arabic word-guess apps exist on the App Store, such as "خمن الكلمة" and "وردل - كلمة عربية", but no download or revenue data was found — [App Store listing](https://apps.apple.com/app/id6747994326); [mwm.ai listing](https://mwm.ai/apps/app/6762071774)

### Inferences
- Wordle-style games are cheap to build (days, not months). The original AlWird was a fork of an open-source clone. That makes them low-capital experiments, but also trivially cloned, so there is no moat beyond content quality, daily habit and community.
- Gulf users (Saudi, UAE, Kuwait, Qatar) monetize several times better than Egypt, the Levant or the Maghreb. An Arabic game's revenue depends heavily on its country mix.
- Web portals bring their own traffic, which helps a developer with no marketing budget, but splits are opaque. Expect portal approval and visibility to be the bottleneck.
- Web portals mostly serve Western audiences. An Arabic-language game probably gets little portal traffic. Telegram or self-hosting with Arabic social distribution may fit better.

### Gaps
- No 2025-2026 AdMob or web eCPM for Saudi, UAE or Egypt from a primary source. AdMob's in-account "Trends and benchmarks" is the authoritative place to check.
- No indie success-rate statistics (e.g., % of web games that earn more than $1k) were found from reliable sources.
- No current traction data for any Arabic word or quiz game.

## 3. Faceless AI YouTube / TikTok: YPP requirements, inauthentic-content policy, Arabic RPM, TikTok availability, timelines

### Takeaway
The YPP entry bar is reachable: 500 subscribers plus 3,000 watch hours or 3M Shorts views for the lower tier. But YouTube's "inauthentic content" policy (renamed July 2025, clarified July 2026) demonetizes whole channels for templated, mass-produced or repetitive AI content. In January 2026 enforcement terminated big channels. Faceless creators report collateral damage. Arabic RPMs are low: measured Saudi creator RPM is about $0.69 per 1,000 views per Dynamoi, and Egypt is roughly $0.30-2. TikTok's video Creator Rewards Program could not be confirmed for any Arab country. High policy risk combined with low RPM makes AI-faceless Arabic content the weakest risk/reward option.

### Cited Findings
**YPP thresholds**
- Current lower tier: 500 subscribers, 3 public uploads in the past 90 days, and either 3,000 watch hours (12 months) or 3M Shorts views (90 days). Full ad revenue share needs 1,000 subscribers plus 4,000 hours or 10M Shorts views. Review takes about a month — [YouTube Partner Program page](https://www.youtube.com/creators/partner-program); [YouTube Help: YPP overview](https://support.google.com/youtube/answer/72851?hl=en-GB); [YouTube blog](https://blog.youtube/news-and-events/youtube-monetization-qualified-watch-hours-shorts-views/)

**Policy**
- July 2025: YouTube renamed "repetitious content" to "inauthentic content", covering mass-produced and repetitive content. Its examples include template-like videos and narrated stories or slideshows with only superficial differences. Enforcement applies channel-wide — [TechCrunch, July 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows); [Search Engine Journal](https://searchenginejournal.com/youtube-targets-mass-produced-content-in-monetization-update/550337/); [YouTube Help: channel monetization policies](https://support.google.com/youtube/answer/1311392?hl=en)
- January 2026: YouTube terminated or wiped 16 channels with about 35M subscribers and 4.7B lifetime views under the inauthentic content policy — [The Next Web, June 2026](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage); [PiunikaWeb, Jan 2026](https://piunikaweb.com/2026/01/12/youtube-inauthentic-content-policy-enforcement-reports/)
- July 2026: YouTube clarified three non-monetizable categories: generic or repetitive content, unsatisfying or off-putting content, and AI personas discussing sensitive topics. YouTube says the rules have not changed. TechCrunch frames it as a broader update — [Tubefilter](https://www.tubefilter.com/2026-07-13/youtube-inauthentic-content-monetization-policy-update/); [TechCrunch, July 2026](https://techcrunch.com/2026/07/20/youtube-clarifies-policies-around-ai-slop-and-upsetting-videos/)
- Faceless (human) creators report being demonetized as collateral damage. Lost-income claims include one creator's $40k from December earnings. A vendor blog says a 588k-subscriber Bible-story channel earning about $30k/month was fully demonetized — [Hollywood Reporter](https://www.hollywoodreporter.com/business/digital/faceless-creators-youtube-ai-damage-1236617586/); [Fliki blog (AI video vendor)](https://fliki.ai/blog/youtube-ai-demonetization)
- YouTube permits AI tools. It targets repetitive, low-effort or misleading content, not AI itself — [TechRepublic](https://techrepublic.com/article/news-youtube-ai-video-monetization-rules); [vidIQ (tool vendor)](https://vidiq.com/blog/post/youtube-ai-monetization/)

**Arabic / MENA RPM and CPM**
- Dynamoi (measured on channels connected to its service, Nov 2025-Oct 2026): Saudi creator RPM about $0.69 per 1,000 views, ranked 46th of 87 markets, against a market average of $1.12. Monthly values fell from about $1.76 (Nov 2025) to $0.85 (Apr 2026) — [Dynamoi Saudi RPM](https://dynamoi.com/fr/data/youtube-adsense-rpm/sa)
- AIR Media-Tech (MCN, 2025) gives conflicting CPM lists: one has UAE $3.87, Qatar $2.27 and Saudi $2.00; another has Saudi $0.99, UAE $1.93 and Egypt $0.34 — [AIR: LATAM/MENA/SEA](https://air.io/en/growing-your-youtube-audience-in-latam-mena-sea); [AIR: top languages 2025](https://air.io/en/audience-growth/top-languages-to-localize-your-youtube-content-in-2025)
- Fluxnote (vendor guide, unclear method) claims Saudi CPM $4-18 and RPM $3-6/8, UAE RPM $4-8 and Egypt RPM about $0.80. Its CPM and RPM figures are internally inconsistent — [Fluxnote](https://fluxnote.io/guides/youtube-middle-east-rpm-2026)

**TikTok**
- TikTok's 2024 Effect Creator Rewards expansion (for AR effects, not videos) includes Saudi Arabia among 53 regions — [Search Engine Land](https://searchengineland.com/tiktok-expands-effect-creator-rewards-438353); [TechCrunch, Mar 2024](https://techcrunch.com/2024/03/12/tiktok-letting-creators-more-countries-get-rewarded-effects/amp/)
- For the video Creator Rewards Program, third-party lists conflict: one includes Saudi and UAE, others list about 8 countries (US, UK, DE, FR, IT, BR, MX and similar) with no Arab country. No official TikTok confirmation was found for any Arab country — [Lilach Bullock](https://www.lilachbullock.com/monetize-tiktok-in-saudi-arabia/); [SocialRails](https://socialrails.com/blog/tiktok-creator-fund-eligible-countries); [Toptal](https://www.toptal.com/creator/post/how-to-join-the-tiktok-creator-rewards-program)

### Inferences
- Rough math: at about $0.7-2 RPM, 1M monthly Arabic views yields about $700-2,000/month. Reaching 1M monthly views typically takes many months, and YPP review adds about a month. Realistic time to first ad dollar is probably 4-12+ months, with high variance. This is an inference, not a sourced benchmark.
- Shorts RPM is generally far below long-form, which makes Arabic Shorts-only faceless channels especially weak earners.
- Channel-wide demonetization means one templated series can zero out all income. An automation-heavy pipeline, the natural approach for a Python developer, is exactly what the policy targets.
- If TikTok's video Creator Rewards is unavailable in Arab countries, TikTok income for Arab residents is limited to LIVE gifts, brand deals and affiliate links.
- Faceless channels can still serve as a free distribution funnel for one's own Telegram bot, Mini App or game, rather than as a direct ad business.

### Gaps
- No official YouTube RPM by language. Arabic-language RPM differs from Saudi-geo RPM, and no reliable split was found.
- No dataset on what share of faceless or AI channels got demonetized.
- No official TikTok list for Creator Rewards countries could be fetched.

## 4. Comparative risk/reward for a solo Python/Telegram-bot developer with low capital

### Takeaway
On the evidence: (1) a Telegram Mini App or bot casual game, e.g. Arabic word or quiz, monetized with Stars IAP plus rewarded ads, has the best fit and the lowest capital and skill gap, but uncertain revenue. (2) Web/HTML5 portal games are similar in cost and reuse the same codebase, but portals are Western-skewed and splits are opaque. (3) Faceless AI Arabic YouTube/TikTok has low startup cost but the highest platform-policy risk and low Arabic RPM. It is best used as a marketing channel, not a primary business.

### Cited Findings
- Stars are mandatory for digital goods in Telegram. Net about $0.013/Star (unofficial), 21-day hold — [Telegram Stars blog](https://telegram.org/blog/Telegram-Stars); [core.telegram.org Stars](https://core.telegram.org/api/stars)
- Mini App activity is down roughly 85-90% from its 2024 peak (vendor estimate), but games are still about half of the top-grossing Mini Apps (directory snapshot, Nov 2026) — [PropellerAds](https://propellerads.com/blog/?p=54748); [FindMini.app](https://www.findmini.app/read/telegram-stars-faq/)
- Web-game developers rank insufficient revenue (36%) as their top barrier (Poki-commissioned survey) — [PocketGamer.biz](https://www.pocketgamer.biz/report-53-plan-to-port-mobile-games-to-browser-in-next-12-months/)
- YouTube channel-wide demonetization for templated or mass-produced content, with large terminations in January 2026 — [The Next Web](https://thenextweb.com/news/youtube-ai-slop-crackdown-faceless-creators-collateral-damage); [TechCrunch 2025](https://techcrunch.com/2025/07/09/youtube-prepares-crackdown-on-mass-produced-and-repetitive-videos-as-concern-over-ai-slop-grows)
- Saudi creator RPM about $0.69 (measured sample) — [Dynamoi](https://dynamoi.com/fr/data/youtube-adsense-rpm/sa)

### Inferences
- **Startup capital:** All three can start for under about $100-300: hosting or VPS, a domain, and AI voice or tool subscriptions for video. Telegram Mini Apps need no app-store fee. iOS/Android publishing adds $99/yr (Apple) and a one-time $25 (Google). Store fees are general knowledge, not sourced here.
- **Time to first revenue:** Telegram Stars or ads can earn from day one with any traffic, but cash-out is 21+ days later. Web portals take submission review plus a EUR 100 payout threshold. YouTube needs YPP thresholds plus about a month of review, likely months.
- **Main risks:** Telegram: platform/ToS changes ("share subject to change without notice"), TON payout friction, user distrust after tap-to-earn. Web: opaque splits, low Arabic portal traffic, easy cloning. YouTube AI: channel-wide demonetization, low Arabic RPM, unconfirmed TikTok rewards in MENA.
- **Arabic angle:** Arabic-first casual content (word puzzles, Islamic or general-knowledge quizzes, dialect games) faces less competition than English, but monetizes at lower ad rates. IAP and Stars purchases are less sensitive to geo-CPM than ads, which favors Stars-based monetization for Gulf users.
- A combined strategy looks most robust: build one HTML5 game, ship it as a Telegram Mini App (Stars plus Adsgram) and on a web portal or own site, and use original (not templated) Arabic Shorts/TikTok as free acquisition.

### Gaps
- No real-world revenue postmortems from Arabic-language Telegram Mini App or web game developers were found.
- No reliable conversion-rate data (paying users / MAU) for Telegram Mini App games.
- Reddit r/gamedev and r/TelegramBots postmortems could not be fetched in this session.
