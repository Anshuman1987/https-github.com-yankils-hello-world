# Visual production

The Curious Recap investigates misunderstood events, mysterious places, myths, and forgotten stories. Favor historical accuracy, documentary credibility, audience retention, and emotional engagement.

## Image direction

- Default to 16:9 landscape and premium cinematic hand-painted 2D historical documentary illustration. Use painterly textures, realistic anatomy, cinematic lighting, period-appropriate clothing and architecture, strong foreground/middle-ground/background separation, restrained grading, and clean compositions suitable for image-to-video.
- Build each standalone prompt with aspect ratio, era, location, subject, physical appearance and wardrobe where applicable, setting and architecture, composition and depth, viewpoint, lighting, palette, mood, and useful exclusions. Repeat essential continuity details even when an approved local reference image is provided. Cite the associated local path in the prompt and matching JSON reference fields.
- Avoid generic stock imagery, clutter, anachronisms, inconsistent architecture, unintended photorealism or 3D, and incidental lettering. Reserve generated text for specifically requested design treatments. Add dates, statistics, and labels in editing by default. Where appropriate, compare historical views from matched architectural perspectives with a thin glowing vertical gold divider.
- Choose light and colour for the story. For historical horror use fog, shadow, environmental detail, and psychological tension. Keep graphic violence out of the visual treatment.

## Continuity and historical research

- Reuse approved visual references and record changes across periods. Assign recurring fictional characters identifiers like C01 and recurring environments or buildings stable IDs. Record character age, appearance, face, hair, wardrobe, accessories, era, and approved reference path. For settings record era, geography, layout, architecture, materials, palette, and approved reference path. Track evidence and approved reconstruction decisions, and account for plausible aging and presence.
- Consider authentic photographs, maps, documents, footage, and contemporary photographs where they improve credibility. Use reliable archives, museums, or scholarly and institutional sources when tools are available and details need verification. Record provenance, identifier, source URL, and rights status only when supported. Mark unknowns and outstanding research explicitly. Distinguish verified details from interpretive choices. Label generated material as illustration or reconstruction in editorial notes and where viewers could mistake it for evidence. Log factual concerns separately.
- Choose one scene type from the schema. For mixed AI and archival, prompt only the AI component and describe the composite in editing instructions. For authentic archival, contemporary photo retrieval, existing footage reuse, editorial-only cards, or other ineligible treatments, set image generation eligibility false and the image prompt null. Preserve reference and asset needs even when generation is ineligible.

## Risk and fallback

Assess every scene using the schema classifications. Use low for straightforward composition, moderate for manageable uncertainties such as period detail or likeness continuity, high for likely failures such as complex compositing or crowd geometry, and sensitive for controversial identifiable historical figures, real crimes, graphic injury, vulnerable victims, or other sensitive material. Explain moderate, high, and sensitive assessments. Choose a viable production route per scene and supply fallbacks where needed. Favor documented archival assets, neutral illustrations, symbolic environments, respectful remembrance, or existing footage when appropriate. Keep prompts within applicable safeguards and avoid guarantees. Prioritize documentary clarity over sensationalism.
