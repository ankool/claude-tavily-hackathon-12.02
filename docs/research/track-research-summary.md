# Track research summary (Detroit), 2026-12-12

Source: three `tavily_research` (pro) runs, one per track. This file is a condensed digest, not the full reports. Figures come from vendor pages, news and aggregators, so re-verify before they appear in the PRD or the demo. Track 3 was not checked against the full source list.

Tracks and problem areas: `docs/hackathon/raw/tracks.jpeg` and `docs/hackathon/raw/track-list.jpeg`.

## Track 1: City Hall Decoded

**Landscape.** Resident chatbots (Citibot, Polimorphic, Granicus), council summarizers (Council Data Project, no Detroit instance), AI plan review (GreenLite). Detroit's BSEED (permitting department) only started writing an AI policy for FY2027. Cautionary case: NYC MyCity gave confident illegal advice and was shut down in Feb 2026.

**Pain.**
- BSEED is ~60% of Ombudsman cases.
- Detroit closed its 311 call center in 2012 (no single front door).
- Improve Detroit (SeeClickFix) backlog is up. BSEED reported 17% of complaints answered in under 10 days.
- Open permit data only starts in 2019, while 90% of homes predate 1980.
- Permit timelines conflict by source (published ~5 business days residential vs reported 6-10 weeks).

**Data.**
- Usable: eLAPS property lookup, data.detroitmi.gov (ArcGIS Hub: Blight Violations, Improve Detroit, DLBA Owned Properties), Legistar Web API.
- Hard: Municode is a single-page app with no official API.
- Unverified: Detroit's Legistar client slug (no live call yet).

**Best idea.** Address-anchored triage: "what is on record here and who owns this problem", reading structured sources only, every record linked.

## Track 2: Main Street

**Landscape.**
- Formation tools (ZenBusiness, LegalZoom, doola) stop at state level.
- Permit tools (PermitFlow, GreenLite, Tyler, Clariti) sell to contractors or cities.
- Detroit's OpenCounter portal is a fixed questionnaire.
- Competitor tools (Placer.ai, BrightLocal) are costly or narrow.
- No Detroit AI pilot for small-business permitting found.

**Gap.** A cited, deadline-aware guide across the LARA, Treasury, BSEED, Health and DEGC seam.

**Pain.**
- Activity-specific licenses; a patio restaurant took 10 months, 13 inspections, $4,300.
- 2025 reform: 34 license types cut, term now 2 years, provisional license. Older handouts are stale.
- Special land use runs ~40+30+30 days plus appeal window.
- Health plan review up to 30 business days.
- Five-person concierge team is overwhelmed.
- State layer: LARA annual statement (Feb 15), Treasury sales tax, UIA, Detroit withholding.
- Grants: Motor City Match, Cash Track, TechTown, others (open status unconfirmed).

**Data.**
- Keyless: permits.detroitmi.gov, detroitmi.gov pages, LARA search, MLCC licence search, Parcels, Restaurant Inspections, DEGC, TechTown.
- Blocked or risky: Google and Yelp forbid storing reviews, Reddit and Nextdoor block crawlers, no API for LARA or eLAPS, Census needs a key.

**Ideas.**
1. "Can I open here?" zoning and permit pre-check.
2. Licence and renewal calendar (ICS file with a citation per line).
3. Competitor and gap map.

## Track 3: Ready for Anything

**Landscape.** Single-hazard or platform-scale tools: Watch Duty, Genasys Protect, Citizen, Nextdoor Alerts, Google Crisis Resilience. Detroit's "Emily" is a neighborhood-services call bot (two districts), and Detroit Alerts 365 is a CodeRED notification system. Nothing combines DTE outages, NWS, AirNow, closures, boil-water advisories and 211 in one multilingual Detroit tool.

**Pain.**
- Aug 2023 flood: 89,872 FEMA registrations.
- Heat: fewer than 60% of households have AC (12% have none per a U-M report); a June 2026 heat wave filled shelters.
- DTE: July 2026 storms knocked out 300k+ customers, and medical-device households had slipping restoration estimates.
- Water mains: Feb 2025 failure, boil-water advisories need ~48 hours to lift.
- Language access gaps in city emergency posts.

**Data.**
- NWS API (cache, back off on 429)
- AirNow (500/hour/key)
- DTE ArcGIS outage MapServer (no documented terms)
- MiDrive (no public API)
- City closure PDFs
- Michigan 211 (partner API)
- IPAWS (registration)
- GLWA (no API)
- PowerOutage.us (terms prohibit scraping)

**Ideas.**
1. "Detroit Ready Now" cited neighborhood briefing with translations.
2. Outage and heat care navigator for medical-device or older-adult households.
3. Closure and advisory trip check.

## Comparison for a one-day, Claude + Tavily demo

| | Track 1 | Track 2 | Track 3 |
|---|---|---|---|
| Clarity of market gap | Medium (many 311 bots) | **High** | High |
| Fit for Tavily search/extract | Medium (needs structured APIs) | **High** (keyless pages) | Medium (mostly APIs, PDFs) |
| Live-demo reliability | Medium | **High** (mostly static pages) | Low-medium (needs fixtures) |
| Demo "wow" | Medium | Medium | **High** |
| Wrong-answer risk | High (legal) | High (legal) | Highest (life-safety) |

**Provisional recommendation:** Track 2, merging demos 1 and 2 ("open a business in Detroit": address and use case in, permit checklist, fees, timeline and renewal calendar out, every line cited). Runner-up: Track 3 demo 1 if the team wants a more visual demo and accepts cached fixtures.

## Open verification items
- Live-test Detroit's Legistar slug; check Municode, OpenCounter and LARA page fetchability with `tavily_extract`.
- Confirm current Detroit license term and fee pages (2025 reform).
- Confirm grant windows are open.

## Non-crowded niche scan (5 Tavily searches, 2026-12-12)

Caveat: five searches. An empty result means "none surfaced", not "none exist".

| Niche | Track | Crowded? | Evidence |
|---|---|---|---|
| Detroit property tax relief navigator (HOPE exemption, Wayne County PAYS, Gilbert-funded relief, poverty exemption, assessment appeal) | 1 | No AI tool surfaced; only city pages, a phone line, realtor blogs | Detroit News: 92% of 173k homes reviewed were overtaxed by ~$3,800 on average; PAYS helped ~18k owners; 13k+ people assisted per year; HOPE is the gateway to PAYS and the Gilbert program |
| Multilingual (Arabic, Bangla, Spanish) licence navigator for immigrant-owned small businesses | 2 | Generic LegalZoom/ZenBusiness/Nav content only; nothing Detroit-specific or multilingual | Detroit's own language-access gaps documented in Track 3 research |
| Personalised outage and heat plan for medical-device and older-adult households | 3 | Generic guides (PreparedStates, Ready.gov); personalised heat warnings only in Australian pilots | No national list of utility medical-needs registrations; HHS emPOWER exists at community level |
| Mobile food vendor / street vendor navigator | 2 | Unclear: only other cities' official pages surfaced, no Detroit result | Not evidence either way |
| Tenant repair / code enforcement helper | 1 | Crowded with generic content sites for other cities; Detroit not searched | Needs a Detroit-specific search before judging |

Conflicts to resolve before building:
- HOPE deadline for 2026 was Nov 6, 2026 (already passed). The tool must handle "deadline passed, what is next" (Board of Review sessions Feb/July/Dec, 2027 HOPE window unconfirmed).
- HOPE income limits conflict: city page says proof of income of $40,000 or less; a realtor blog lists tiers from $21,597 (full exemption, one person) to $42,114 (10%). Use only the official source.
- Detroit licence reform date and term conflict: Nav says 34 license types dropped in 2021; Track 2 research says 2025 reform with a 2-year term; a video says annual $150-$300. Verify on detroitmi.gov.
