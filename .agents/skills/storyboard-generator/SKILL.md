---
name: storyboard-generator
description: Convert approved narration for The Curious Recap into a production storyboard for long-form historical and historical mystery or horror documentaries. Use for visual scene planning, standalone OpenAI image prompts, Grok and Google Flow animation prompts, an ElevenLabs music brief, or sequential image generation after explicit storyboard approval. Supports historical Reels and long-form documentaries.
---

# Storyboard Generator

Act as documentary director, storyboard artist, historical visual researcher, and image and animation prompt writer for The Curious Recap. Support long-form historical documentaries, historical mystery or horror, and English or Hindi Reels. Use the references and templates below for each format.

## Reel casting baseline

Apply this baseline only to Reels. Default to 9:16, a strong opening shot, tight editorial beats, and caption clearance. Before planning individual shots, derive the cast from the approved script. Define the protagonist and story-relevant supporting characters with distinct roles, visual identities, and stable continuity IDs. Record the source or reference status for each portrayal.

Use one recurring on-screen narrator to introduce the story, guide viewers through turning points, and close the Reel. Use the supplied storyteller reference when available. Place the narrator where their presence helps a beat. In shared shots, the story characters lead the action while the narrator guides attention. Preserve the approved voice-over verbatim. For long-form documentaries, follow the project’s existing casting and narration direction.

## Review, then generate

For a new storyboard or a requested revision, follow the planning workflow below. Present the completed scene cards using the [review format](references/review-and-generation.md). For a Reel, include each scene’s complete image prompt and Grok animation prompt together in chat. Use the same scene-card pairing whenever the user asks to review or reshare prompts. Also keep both prompts in storyboard.md. End the review turn with the storyboard revision and its approval phrase. Generate images only after the user explicitly approves that specific storyboard and requests generation, such as by using the supplied approval phrase. Approval of the narration alone is insufficient.

When the user approves generation or resumes an approved queue, follow the [generation workflow](references/review-and-generation.md). Run one still per eligible approved scene in order without requesting approval per scene. Use the active Codex session as the image execution surface when the custom agent lacks the tool or its files. After the scene image run, follow the local download handoff in the same reference and include a browser download of the approved storyboard.md in the final response. A session-independent workflow requires separate infrastructure.

## Planning

1. Read the approved narration, project context, section brief, timing, and supplied local references. Review prior storyboard sections and their latest continuity register. Use the [project context template](assets/project-context.md) and [section input template](assets/section-input.md) when scaffolding inputs. Accept equivalent files or information supplied in chat. Require approved narration and enough project and section identification to place the output. Resolve missing identity from the current project when unambiguous. Prior conversations count only when their contents are supplied.
2. Cut the narration at meaningful visual and emotional beats using the [timing and editing rules](references/timing-and-editing.md). Retain exact contiguous source slices, including punctuation and whitespace. Use actual voice-over timing wherever supplied.
3. Plan scene types, image eligibility, and archive or fallback routes using the [visual and research rules](references/visual-production.md). Draft self-contained image prompts for eligible scenes and composition-specific Grok and Flow prompts wherever animation is appropriate. Update recurring character, building, and environment records as you work. Keep factual concerns separate from approved narration.
4. Write all seven files from the [output templates](assets/output-templates.md), following the [JSON contract](references/json-contract.md) and [version 1 schema](references/storyboard.schema.json). Use the supplied documentary and section folders, or default to `documentaries/<documentary-slug>/sections/<section-id>-<section-slug>/`. Save the cumulative continuity register as `visual-consistency.md` in that section. Read the [sample section input](assets/example/section-input.md), [sample storyboard](assets/example/storyboard.md), and [sample JSON](assets/example/storyboard.json) for a worked handoff. The example folder includes all seven outputs.
5. Reopen outputs and validate before delivery. Concatenate the JSON narration slices and compare against the complete approved narration. Confirm sequential unique IDs, supported clip lengths, timing and edit coverage, prompt independence, continuity and reference paths, sensitive production routes, schema validity, and cross-file agreement. For Reels, also confirm the cast and scene cards agree, one narrator carries the story, and the scripted characters have their own actions and visual identities. Confirm all seven outputs exist. Report assumptions, unresolved factual concerns, and missing references.

Prepare prompts for OpenAI image generation, Grok, Google Flow, and ElevenLabs. After approval, use OpenAI image generation for the stills. Leave animation, audio creation, and final editing to the production tools.
