# Tech Debt & Open Work Register — BRASSLIGHT

> Last updated 2026-12-23. Items are ordered by priority within each group.

## Must fix before Early Access / launch

| ID | Item | Why it exists | Owner | Effort |
|----|------|---------------|-------|--------|
| TD-01 | **First open in the Unity editor**: the Unity layer is compile-checked against 2021.3 reference assemblies plus verified stubs, but has never run in Unity 6.3. Expect small fixes (shader keywords, material setup, IMGUI scaling). | No Unity editor in the authoring environment | unity-specialist | S |
| TD-02 | **Art review**: a complete animated set exists (`Assets/Art/Sprites`, built by `tools/art`). Open: owner's quality decision, human polish of leaders and bosses, real 3D environment kits | Made by code, never reviewed by an artist | art-director, technical-artist | L (optional) |
| TD-03 | **Listening pass**: a complete score and 27 effects exist (`Assets/Art/Audio`, built by `tools/audio`). They were only checked by measurement, never by ear | No audio output in the authoring environment | owner, audio-director | S |
| TD-04 | **UI**: IMGUI HUD/menus (`Hud*.cs`) → UI Toolkit implementation with proper fonts, icons and accessibility (text scaling, colour-blind options) | Fast, input-agnostic first version | unity-ui-specialist, ux-designer | L |
| TD-05 | **Device performance pass**: 500 enemies + DOF/bloom on Steam Deck and low-end Android (ADR-0002 validation criteria) | Needs real hardware | performance-analyst, mobile-platform-programmer | M |
| TD-06 | **Steam Deck verification pass**: glyphs per controller, text size at 1280×800, suspend/resume | Needs hardware | qa-lead, steam-publishing-specialist | S |
| TD-07 | **iOS privacy manifest & Game Center / iCloud**: `IPlatformServices` has only Offline + Steam backends | Store accounts not yet created | ios-publishing-specialist | M |
| TD-08 | **Google Play Games (optional)**: achievements / saved games backend | Optional for premium launch | android-publishing-specialist | M |
| TD-10 | **Shipping path**: Unity build or packaged web build (ADR-0003). The web path still lacks Steam achievements/cloud, an iOS shell and signed release packages | Owner decision | owner, technical-director | S (decision) |
| TD-09 | **Application identifier** placeholder `com.yourname.brasslight` | Owner's handle unknown | owner | XS |

## Design content (1.0 scope from the concept)

| ID | Item | Status |
|----|------|--------|
| C-01 | Gadget **evolutions** + crew/structure **synergies** | ✅ 6 evolutions (max level + partner passive); synergies "Charged" (Lightning Mast → chain attacks) and "Overclocked" (Steam Turret → +50 % attack speed) |
| C-02 | Leaders 4–6 | ✅ 6 leaders with their own animated sprites |
| C-03 | Bestiary | ✅ Screen + save tracking (seen / recruited); lore texts in EN/DE/FR |
| C-04 | Boss attack patterns | ✅ Every boss has its own pattern (`horde-and-progression.md` 3.6) |
| C-05 | Ranged enemies | ✅ 4 shooter types across the worlds |
| C-06 | Languages | ✅ EN, DE, FR (CI checks key parity), including enemy names; German and French need a native read-through |
| C-07 | Unique visuals per evolution (currently same sprite with glow) | Open (art) |
| C-08 | Balance pass with real players (bot numbers in `horde-and-progression.md` section 8; target: first win after ~5–8 runs) | Open (`/balance-check`, playtests) |

## Known simplifications in the simulation

- Companions attack with a generic melee/zap; per-species attack patterns (C-01/C-05) would add identity.
- Structures share one destructible-HP model; mine fields are indestructible by design.
- Enemy separation checks at most 20 neighbours for performance; dense clumps can overlap slightly.
