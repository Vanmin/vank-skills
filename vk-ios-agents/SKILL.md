---
name: vk-ios-agents
description: Coordinate multi-skill iOS features, SwiftUI implementation, design integration and device verification. Use for staged iOS delivery or independent iOS workstreams.
---

# Coordinate iOS delivery

Load [the shared contract](../shared/vk-core-contract.md). For a single
localized fix, use [vk-work](../vk-work/SKILL.md) with the
[Swift checks](../vk-work/references/swift/README.md). For a coordinated
feature, use the same implementation and delivery workflow once across
the participating tasks.

## Plan from available inputs

1. Identify the target, scheme, supported OS, SwiftUI or UIKit conventions,
   navigation, state ownership and existing tests. Map the requested behavior
   to visible states and user actions.
2. Use supplied designs, screenshots or repository components. Ask for
   missing design input only if fidelity depends on it. A logic or
   accessibility fix can proceed without a Figma link.
3. Consult the [coordination matrix](references/orchestration-matrix.md)
   for matching capabilities. Check which tools and skills are installed.
   Use native project tools where possible. Report any required comparison
   or runtime check that remains unavailable.

## Implement and integrate

- Define the shared model, actions, loading, error and empty states before
  dividing work. Keep a single owner for shared APIs and project settings.
- Work sequentially when tasks edit the same model, view or project file.
  Only delegate when authorized and available. For independent changes,
  follow [coordination rules](../vk-work/references/long-running.md).
- Verify the integrated feature. For UI work compare against the available
  reference and check interaction, navigation, Dynamic Type, focus order,
  accessible labels and reduced motion where applicable. For state changes
  check cancellation, stale responses, repeated navigation and cleanup.
- Use the repository's build and test commands on an available destination.
  Distinguish a source inspection, simulator run and physical-device check.
  Do not claim VoiceOver or device verification from a build alone.

## Handoff

Follow the shared result contract with a summary card. Report the implemented
states, actual build target and destination, checks, missing evidence and
remaining dependencies. Link the same requirement and checkpoint. Keep
additional coordination notes in `./vk/ios-agents/` only for a reusable
decision or handoff. Apply shared hygiene for accidentally staged records
with `git restore --staged -- vk/`.
