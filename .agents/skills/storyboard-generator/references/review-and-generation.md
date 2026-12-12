# Storyboard review and image generation

## Present the storyboard for review

For Reels, present the script-derived cast and the single recurring on-screen narrator before the scene cards. Each Reel card identifies the characters shown and who leads the action. Where the narrator appears, describe how they guide the viewer through that beat.

Use one complete card per scene in storyboard.md. For a Reel, show every scene’s image prompt and Grok animation prompt together in chat under its scene ID, with the edit time range and Grok source duration labeled separately. Use the same pairing for a prompt reshare. Provide full copy-ready prompt text and make it readable directly in chat. For long-form reviews, show the cards in chat when practical. For a long script, give a scene index and the path to the full cards. Use this layout for the first fields, then include any remaining production details from the output template.

### S1-01 · Scene title

**Duration:** 15 sec | 01:06–01:21  
**Generated clip:** 15 sec, trim or hold as directed  
**Timing:** Actual or estimated

**Narration:**

Exact text from the approved script.

**Visual idea:** What the shot shows and why.

**Scene type:** Use the storyboard scene type.

**Image prompt:**

Complete standalone prompt, including aspect ratio and continuity details.

**Consistency note:** Identify recurring characters, sets, props and references.

**Grok animation prompt:**

Composition-specific Grok direction.

**Flow animation prompt:**

Composition-specific Flow direction.

**Editing overlay:** Text and placement for the editor, or none.

### Review checkpoint

- Save and validate the seven storyboard artifacts before review. Keep the existing JSON shape and the image-generation eligibility field.
- Freeze the reviewed version by hashing the exact storyboard.json bytes with SHA-256. Record the full hash and section path in review-state.json alongside the storyboard. Present the first 12 hex characters as the revision and ask the user to reply `Approve storyboard <revision> and generate images`. An equivalent explicit request for the displayed revision is valid when the target is unambiguous.
- Revising the storyboard changes the hash and invalidates its earlier approval. Confirm approval against the latest reviewed bytes before making image calls. Record the approved hash and explicitly excluded scene IDs, if any, in the review state. Treat any new request to change framing, content, or prompts as a revision for review. Approval of non-image tasks alone does not authorize the image queue.

## Run the approved queue in the active session

1. Read the approved storyboard.json and verify its hash against the review state. Build the queue in array order from scenes with `image_generation_eligible: true`, excluding user-specified IDs. List archival and footage skips in the manifest. Save assets in `images/<revision>/<scene_id>.<actual extension>` relative to the section folder.
2. Call the available image-generation tool once per queued scene, requesting one still. Await and verify the result before moving on. Send the approved standalone prompt and resolvable approved image references. For recurring subjects, reuse the earliest successful continuity image in the same revision if it depicts the same subject and no higher-priority approved reference exists. Preserve the approved composition and cite the reference used in the manifest. Never substitute an unrelated recent image. If an explicitly required reference is unavailable, mark that scene blocked and continue with independent scenes.
3. Save the bytes from the actual tool result. If the tool provides a file, copy it. If it returns an image data URL, write its decoded bytes using the available workspace tools in bounded chunks if needed. Verify the image opens, matches the requested orientation and aspect ratio, and has a nonempty file before marking it complete. If the tool can only display the result, return it and mark it displayed with no workspace file. Keep the session informed with occasional progress summaries. A tool yield is a wait state, not a failed generation.
4. Maintain `images/<revision>/manifest.json` after each scene with the full approval hash, scene ID, status, file path if saved, reference inputs and a concise error where applicable. Use statuses pending, running, saved, displayed, skipped, blocked or failed. On resume, verify and reuse saved files for that revision, and skip already delivered displayed images unless the user requests a replacement. Reconcile interrupted calls and any saved files before retrying. Retry a transient failure once if the tool clearly returned no image. When a call may already have completed, report the uncertain outcome instead of issuing a duplicate call. Continue through other scenes unless the environment or tool cannot run. Never use fabricated files or route around a tool safety rejection.
5. Report saved or displayed results, skips and failures, with the output location. Keep animation and music as prompts only. If image generation is unavailable in a custom worker, have the parent Codex session run the queue using its own image tools. If that session also lacks image generation, keep the approved queue ready and report the capability blocker.

## Local download handoff

- At the end of the approved scene-image run, including runs with skipped or failed scenes, deliver the approved section’s complete `storyboard.md` as a browser download for the user’s local computer. Keep the project copy and check that the download matches it byte for byte.
- Prefer the session’s native downloadable file output when available. In Cloud, if that output is unavailable, use a configured, owner-authenticated HTTP preview following Cloud Runtime guidance. Serve only the storyboard as an attachment with a descriptive `.md` filename. Verify the response bytes and attachment header before sharing the link. Keep it accessible for download and mention that it lasts while the Cloud session is running.
- If the worker cannot provide a download, pass the exact file path to the parent Codex session for delivery. If the parent also has no download capability, explain the blocker and provide the project path and any available client download action. The standard handoff should require no Terminal, Homebrew, or Codex CLI on the user’s computer.
