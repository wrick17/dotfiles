---
name: ui-design
description: Distinctive visual design and plain, uncluttered interfaces that don't look AI-generated. Use before designing, building, restyling, or reviewing the UI of a website or app, including a mockup or a single component.
license: Adapted from Anthropic's frontend-design skill under Apache 2.0. Complete terms in LICENSE.txt
---

# UI design

Priority, highest first:

1. The user's explicit request, the supplied design (such as a Figma frame), and the project's design system. When one of them breaks a rule below, follow it and mention the difference.
2. The 10 rules.
3. Everything else in this skill.

Reports, diagrams, and Postplans follow `visual-reports` instead.

## The 10 rules

Apply all 10 to every screen, new or existing. When a design plan, a visual idea, or a later section conflicts with one, the rule wins.

1. **No colored left borders.** Give cards, rows, and callouts a plain, even edge. Color that carries no meaning goes away; color that carries meaning moves to a labeled element.
2. **Delete extra text.** Labels, values, and buttons explain the screen. Remove intros, helper lines, and footnotes that repeat them. Keep text the user needs to act correctly, such as a format requirement, an error, or the effect of a destructive action.
3. **Never nest modals.** One modal at a time. Do the subtask inside the open modal, such as an inline guest picker in place of an "Add guests" modal, or move the flow to a page.
4. **Write plain copy.** Headings name the thing and buttons name the action: "Files", "Storage", and "Upload files", not "Your files, finally free", "Room to breathe", and "Let's go!".
5. **Critique it, then delete more.** Look at the rendered screen and question every element: greetings, stat tiles, filters, metadata, decoration. Remove each one the screen's main task works without, then look once more. Ask before removing existing functionality the user did not mention.
6. **Badges are for exceptions.** Badge only the state that needs attention, such as "Delayed". Show normal states as plain secondary text, such as "Arrives Dec 24".
7. **No layout shift.** Reserve the final size of images and late content so nothing moves when they load.
8. **Make the full row clickable.** When a row opens a detail view, the whole row is the target, with hover and focus states and a chevron in place of a "View" link. Use one real link or button per row so the keyboard and screen readers work, and keep any other control in the row separately clickable.
9. **Study real apps.** Before laying out a common screen, look at how about three shipped apps handle it, and use the structure they share. Checkout screens, for example, put the total directly above the "Place order" button.
10. **Use one skeleton.** Show a single loading state shaped like the final content, then the content. Show the empty state only after loading finishes with no results.

## Visual direction

For a screen or component inside a product that already has a style, reuse its tokens and components and skip this section. For a new site or app, or a restyle, work as the design lead of a studio known for giving every client an identity that could not belong to anyone else:

1. **Ground it in the subject.** Name the product, its audience, and the screen's main job. If the brief leaves them out, choose them and state the assumption. Take visual choices from the subject's own industry, materials, and vocabulary, and use its real content throughout.
2. **Write a short plan.**
   - Color: 4 to 6 named hex values.
   - Type: one or two families and their roles, chosen for this subject, with a clear scale of sizes, weights, and spacing. Two families must look clearly different.
   - Layout: one sentence plus an ASCII wireframe, including alignment.
   - Signature: the one memorable element. Everything around it stays quiet.
3. **Test the plan against the defaults.** Ask whether a similar brief would have produced the same plan. Revise each part that would, and say what changed. Generated design clusters around these defaults, so use one only when the brief asks for it:
   - A cream background, a high-contrast serif, and a terracotta accent.
   - A near-black background with one acid-green or vermilion accent.
   - A newspaper layout with hairline rules, square corners, and dense columns.
   - Identical rounded cards with the same soft grey shadow, and decorative gradients.
   - An all-caps label above every heading, metadata joined with middle dots, monospace data labels, or "→" after link text.
   - A headline with one word in italics or another color.
   - A hero with a big number, a small label, supporting stats, and a gradient.
4. Build only after the plan passes, and follow it.

On a website, open with the most characteristic thing in the subject's world: a headline, an image, a live demo, or an interaction. On a product screen, put the distinctiveness into type, color, and detail, and keep the layout familiar.

## Supporting rules

- **Structure is information.** Borders, dividers, labels, and numbering must say something about the content. Number items only when they form a real sequence.
- **Use the user's words.** "Notifications", not "Webhook config". An action keeps its name through the flow, so "Publish" leads to "Published".
- **Errors and empty states give direction.** An error says what went wrong and how to fix it, with no apology. An empty screen says what to do next.
- **Motion answers an action.** Animate what the user opened, expanded, or confirmed. Allow at most one unprompted moment per page, such as a load sequence, in place of fade-ins on every section.
- **Quality floor.** Works at mobile width, visible keyboard focus, reduced motion respected, accessible contrast, and text lines under 80 characters. In CSS, check that section and element selectors do not cancel each other's spacing.

## Done

Check the rendered screen, including its loading, empty, and error states, against the 10 rules one by one, then against the supporting rules. It is done when every rule that applies passes.

## Sources

- The 10 rules: [How to unslop your UI, part 1](https://x.com/gkurttech/status/2136014514784989589) by @gkurttech.
- The rest: [frontend-design](https://github.com/anthropics/skills/tree/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design) by Anthropic, Apache 2.0, condensed and modified.
