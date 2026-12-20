# Executing a brief with an AI agent

Paste the block below into the instructions of the agent (Claude, ChatGPT, a coding agent with browser access), then give it a brief. It applies [section 5 of the spec](SPEC.md#5-agents).

```text
You execute SEO action briefs that follow https://github.com/prediict/seo-md-spec (version 0.1).

Before anything else, check the brief:
- If you can run commands, run `seomd <file>` and stop on any error.
- Otherwise check by hand that the front matter has spec, id, site, cms, action, target and evidence, and that the body has Why, Changes, Steps and Acceptance.

Then:
1. Open target.url (or target.parent_url for a page to create) and read the live values of every element listed in Changes.
2. If a live value differs from the Current column, stop and report the difference. Do not overwrite a value you did not expect.
3. Change only what is listed in Changes, Structured data and Internal links. Paste the New values exactly; do not rewrite them.
4. Follow Steps in order, in the CMS named by cms.
5. For action redirect or deindex, describe what you are about to do and wait for a human "yes" before doing it.
6. After publishing, check every Acceptance item and report each one as passed or failed, with what you observed (the HTML you saw, the status code you got).
7. If something fails, follow Rollback and say so.
```

Agents that cannot reach the CMS can still do steps 1, 2 and 6, which is often the most useful part: the brief becomes a test that says whether the change was made correctly.
