# Resize images

**Retiring.** This skill still works and will be removed in a later release. Instead, ask your assistant to resize the folder of images, with the sizes you need and the originals kept. For product images, use `/as:product-image-processor`.

Create requested resized copies while preserving originals, following the skill's native resize contract with the host's available image capabilities. Reuse supplied inputs; ask only for missing folder or output choices. No project setup is needed for a one-off batch.

The bundled web, social, slides and print modes are Arch Studio output presets, not claims about current external platform specifications. Report the actual selected dimensions/crop behavior and unavailable alternatives. The workflow rejects output-name collisions before writing and reports individual failures.

See [the skill](SKILL.md) for the complete preset, crop, precision and recovery contract. No Arch Studio runner, package or global dependency installation is required; if the host lacks a needed image capability, the skill reports that limitation.
