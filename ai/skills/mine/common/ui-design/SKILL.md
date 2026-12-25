---
name: ui-design
description: Distinctive visual design and plain, uncluttered interfaces that don't look AI-generated. Use before designing, building, restyling, reviewing, or cleaning up ("deslop") the UI of a website or app, including a mockup or a single component, and before creating an HTML report, diagram, or other rendered visual.
license: Adapted from Anthropic's frontend-design skill under Apache 2.0. Complete terms in LICENSE.txt
---

# UI design

Priority, highest first:

1. The user's explicit request, the supplied design (such as a Figma frame), and the project's design system. When one of them breaks a rule below, follow it and mention the difference.
2. The 10 rules.
3. Everything else in this skill.

Reports, diagrams, and Postplans also follow `visual-reports`, which decides their structure, page width, palette, and themes. The rules here about modals, rows, loading, controls, and navigation apply to them only when they are interactive.

To clean up an existing screen, check it against each section, fix every violation, then apply rule 5.

## The 10 rules

Apply all 10 to every screen, new or existing. When a design plan, a visual idea, or a later section conflicts with one, the rule wins.

1. **No colored left borders.** Give cards, rows, and callouts a plain, even edge. Color that carries no meaning goes away; color that carries meaning moves to a labeled element.
2. **Delete extra text.** Labels, values, and buttons explain the screen. Remove intros, helper lines, and footnotes that repeat them. Keep text the user needs to act correctly, such as a format requirement, an error, or the effect of a destructive action.
3. **Never nest modals.** One modal at a time. Do the subtask inside the open modal, such as an inline guest picker in place of an "Add guests" modal, or move the flow to a page.
4. **Write plain copy.** Headings name the thing and buttons name the action: "Files", "Storage", and "Upload files", not "Your files, finally free", "Room to breathe", and "Let's go!".
5. **Critique it, then delete more.** Look at the rendered screen and question every element: greetings, stat tiles, filters, metadata, decoration. Remove each one the screen's main task works without, then look once more, all before showing it. Ask before removing existing functionality the user did not mention.
6. **Badges are for exceptions.** Badge only the state that needs attention, such as "Delayed". Show normal states as plain secondary text, such as "Arrives Dec 24".
7. **No layout shift.** Reserve the final size of images and late content so nothing moves when they load. Hover and selected states keep the same size and font weight.
8. **Make the full row clickable.** When a row opens a detail view, the whole row is the target, with hover and focus states and a chevron in place of a "View" link, so the cue shows before hover. Use one real link or button per row so the keyboard and screen readers work, and keep any other control in the row separately clickable.
9. **Study real apps.** Before laying out a common screen, look at how about three shipped apps handle it, and use the structure they share. Checkout screens, for example, put the total directly above the "Place order" button. Use a connected design-research tool when there is one.
10. **Use one skeleton.** Show a single loading state shaped like the final content, then the content. Show the empty state only after loading finishes with no results.

## Visual direction

For a screen or component inside a product that already has a style, or a small inline visual, reuse the existing tokens and components and skip this section. For a new site, app, or report, or a restyle, work as the design lead of a studio known for giving every client an identity that could not belong to anyone else:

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
   - Identical rounded cards with the same soft grey shadow.
   - Decorative gradients, glows, pulsing dots, or sparkle icons.
   - A headline with one word in italics or another color.
   - A hero with a big number, a small label, supporting stats, and a gradient.
4. **Offer a choice on a large redesign.** Preview about three structurally different options as HTML and wait for the user to pick one. Figma stays read-only.
5. Build only after the plan passes, and follow it.

On a website, open with the most characteristic thing in the subject's world: a headline, an image, a live demo, or an interaction. On a product screen, put the distinctiveness into type, color, and detail, and keep the layout familiar.

## Supporting rules

### Text

- **Use the user's words.** "Notifications", not "Webhook config". One term per concept on every screen. An action keeps its name through the flow, so "Publish" leads to "Published".
- **Say each fact once per page.** A form field gets one visible label, plus an error or a format requirement when needed.
- **Move helpful but secondary explanations into a tooltip** that also opens by keyboard and touch.
- **Set labels plainly.** Sentence case, with no small label above a heading and no "01, 02" numbering. Number items only when they form a real sequence.
- **Separate items with layout.** Spacing or columns replace middle dots, pipes, and "→" after link text.
- **Show only real data.** Use the actual product or real numbers in place of invented metrics and testimonials. Mark sample data as sample.
- **Errors and empty states give direction.** An error says what went wrong and how to fix it, with no apology. An empty state says what the user gains and offers the action that fills it. Hide a section that does not apply to this user.

### Visual weight

- **One dominant element and one filled primary button per view.** Build hierarchy with size and weight first, then color.
- **Color carries meaning**: an action, a state, or the brand.
- **Fewest borders possible, never one bordered box inside another.** Separate groups with space: small gaps inside a group, larger gaps between groups. Every remaining border or divider says something about the content.
- **Keep a count, timestamp, or KPI tile only when the user acts on it.**
- **Icons come from one set and match their meaning**, in place of emojis. Show the logo for a brand or integration, with its name as accessible text.
- **Monospace is for machine text**: code, commands, and IDs.
- **Charts use straight lines and square marks**, and show isolated points.
- **Promotion is an exception.** An upsell may use color, repeat its button, and appear before the user can act on it. Locked features stay visible.

### Layout and behavior

- **Put each control next to what it changes.** Sibling controls share one size, and each section keeps one alignment.
- **Keep the main content above the fold on a 14-inch laptop.**
- **Use the project's page container and its full width** before wrapping or truncating. Cap the width of short forms, standalone cards, and long reading text, which stays under 80 characters a line.
- **Pad the parent**, not each child.
- **Show the summary first**, and cap long lists with "Show more".
- **Keep tabs and filters in the URL** so a view survives a refresh and can be shared.
- **Style or hide default scrollbars on inner lists**, and keep it clear that they scroll.
- **Motion answers an action.** Animate what the user opened, expanded, or confirmed. Allow at most one unprompted moment per page, such as a load sequence, in place of fade-ins on every section.

### Code

- **Reuse the existing component.** Apply a shared change to sibling pages that are in scope, and name the ones that are not.
- **Removing UI includes removing the code only it used.**
- **Quality floor.** Works at mobile width, visible keyboard focus, reduced motion respected, and accessible contrast. In CSS, check that section and element selectors do not cancel each other's spacing.

## Done

Check the rendered result, including any loading, empty, and error states, against the 10 rules one by one, then against the supporting rules. It is done when every rule that applies passes.

## Sources

- The 10 rules: [How to unslop your UI, part 1](https://x.com/gkurttech/status/2136014514784989589) by @gkurttech.
- Visual direction and some supporting rules: [frontend-design](https://github.com/anthropics/skills/tree/41bbe19d1a1a7eaab5e7bb9050a417e5c6cffc8f/skills/frontend-design) by Anthropic, Apache 2.0, condensed and modified.
- Most supporting rules: ideas from [deslop-ui](https://github.com/gwevans/skills/blob/bccaa78faec6bbc4ea8eb2b726323bed6b570739/skills/deslop-ui/SKILL.md) by gwevans, restated because that repo has no license.
