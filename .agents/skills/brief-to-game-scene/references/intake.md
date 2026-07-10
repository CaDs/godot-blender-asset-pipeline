# Intake and visual contract

Ask only what materially changes the artifact. Prefer one compact question set.

## Required contract

- Scene subject and purpose: playable environment, cinematic set, diorama,
  product stage, architectural visualization, or another use.
- Deliverable: image set, navigable scene, reusable assets, or all three.
- Genre/period/cultural vocabulary without invented defaults.
- Realism/stylization and named quality/finish target.
- Must-have subjects, readable actions, motifs, colors, materials, and weather.
- Avoidances: unwanted motifs, shapes, stereotypes, brands, text, or moods.
- Camera intent: player height/FOV, cinematic lens, orthographic, or user choice.
- Target platform, resolution, frame-rate floor, and approximate scene extent.
- Reference role for every supplied image.

## Material clarification triggers

Ask when any of these remain ambiguous and would change the build:

- The reference bar conflicts with the intended hardware or free-only budget.
- References disagree on style, period, palette, or composition.
- “Like X” could mean layout, mood, rendering quality, or direct likeness.
- The requested subject has real cultural or historical specificity that is not
  identified well enough to avoid a generic substitute.
- A rendered still and a traversable real-time scene would require materially
  different geometry or performance budgets.

Record reasonable minor assumptions instead of blocking. Never ask the user to
choose implementation details that the scene artist should decide.

## Freeze before authoring

Write a one-paragraph visual thesis covering structural logic, focal hierarchy,
materials, environmental history, and memorable silhouette. Freeze three or
more evidence cameras and two lighting states. Define success indicators and
banned failure modes in `request.json`.
