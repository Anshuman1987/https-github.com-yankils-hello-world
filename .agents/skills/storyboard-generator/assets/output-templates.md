# Section output templates

Write every file in the section folder. Use the same scene order, IDs, and prompt wording across Markdown and JSON. Fill in each field and use “N/A” for an inapplicable Markdown field.

## storyboard.md

- Documentary, section number and title, aspect ratio, style
- Section narration duration, timing source and timecode basis
- Assumptions, unresolved factual concerns and missing references
- For Reels, a cast list before the scene cards with character ID, name or role, distinct visual details, and portrayal reference status. Identify the single recurring on-screen narrator and summarize how they carry the story.

Repeat under `## <Scene ID> · <Title>`:

- Recommended clip duration
- Narration duration and timing status
- Start and end timecodes when available
- Exact narration in a literal block
- Visual idea and scene type
- Generation risk, reason, image eligibility, and production route
- Standalone image prompt and local reference paths
- Character consistency
- For Reels, the cast present, who drives the scene action, and the narrator’s function where present
- Environment and architectural consistency
- Grok animation prompt
- Google Flow animation prompt
- Editing and transition instructions
- Text overlays
- Archival reference requirements and evidence status
- Alternative treatment or fallback

For Reel review and prompt reshares, place the complete **Image prompt** and **Grok animation prompt** together under each scene ID in chat. State the edit time range and Grok source duration separately. Match the prompts and durations in the storyboard files.

## storyboard.json

Use the [schema](../references/storyboard.schema.json) and [contract](../references/json-contract.md).

## grok-prompts.md and flow-prompts.md

Use the platform name and section as heading. Repeat a heading for each scene ID and title. Give the clip duration and its platform prompt, or state the editorial route if the prompt is null.

## elevenlabs-music.md

Include one prompt with planned approximate duration, mood, instrumentation, energy, tempo direction, emotional progression, transition cues, and space for narration.

## generation-risk-report.md

For each scene list ID, risk classification, rationale where applicable, image eligibility, production route, and any fallback. Record sensitive handling, archival verification or rights still pending, unresolved factual concerns, and missing references.

## visual-consistency.md

Record the project and section. Carry forward recurring subjects using their established IDs. For characters record age, physical and facial details, hair, clothing, accessories, era, approved reference image path and its status. For settings record period, location, layout, architectural details, materials, palette, approved reference image path and its status. Note approved variants, relevant source evidence, and changes for future sections. For Reels, carry forward the narrator and script-derived cast under their individual IDs.
