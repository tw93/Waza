# Long-form Article Mode

Multiple headings or images alone do not authorize restructuring.

Read the whole article to distinguish useful explanation from repeated conclusions, table re-reads and generic endings. Preserve the strongest version of a supported point. Do not assume a long article is padded or set a target fraction to delete.

Workflow:

1. **Map first, read-only.** Before editing anything, read the whole article and list every `##` section, table, list, and image. Flag three structural problems that in-place paragraph polish cannot see: cross-section repetition (the same checklist, judgment list, or core claim in 2+ sections; keep the most complete one and cut or one-line the rest), table or figure re-reading (prose that walks the rows of the adjacent table or relists a figure's items, or a line that predicts the figure such as "this diagram makes it clearer"; keep only what the table or figure cannot give: milestones, examples, judgment, why), and whole redundant sections or paragraphs. The test is whether the reader loses a fact found nowhere else. Exception: a paragraph right after an image is not repetition, since readers never see alt text; if removing it leaves the image unexplained, keep it. Keep image-creation details only when they are part of the story.
2. **Test the paragraph's contribution.** Experience, emotion, personal conviction, qualifications and explanations can all carry a paragraph. Lack of a new fact or source is not grounds for cutting it. Check whether an edit loses the author's stance or emotional intensity, as well as factual meaning. A shorter, more neutral draft can be a worse one.
3. **Respect the editing scope.** Read-only requests get proposed change-points. Explicit rewrite requests authorize edits within that scope; do not ask again for routine sentence cuts. Name whole-paragraph cuts in the diff summary, and ask before deleting a section or reorganizing headings unless that structural work was requested.
4. **Then line-level de-AI**, section by section, using the relevant language references. For mirrors, check both meaning and native rhythm.
5. **Return the requested artifact.** For repository edits, preserve frontmatter, code, media, links and substantive explanations, run the site's build, and report the scoped diff. A pasted-text rewrite returns the prose. Run the Punctuation Gate on edited prose without changing technical examples to satisfy a style rule.

Do not single-pass rewrite a long article: it silently overwrites the author's hand-tuned phrasing and cannot be reviewed as a diff. For Chinese articles, `write-zh.md` holds the line-level patterns.
