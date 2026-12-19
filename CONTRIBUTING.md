# Contribute to AAP

[Русский](CONTRIBUTING.ru.md) · [Research backlog](docs/ROADMAP.md) · [Development](docs/DEVELOPMENT.md)

1. Choose one behaviour. For a bug, describe the observable symptom, expected result and the smallest sequence that reproduces it. Reports in English and Russian are welcome.
2. Fork the repository on your preferred forge. Branch from `main`. Keep unrelated refactoring out of the change.
3. Add a regression test and run `python -B dev.py core`. Run the relevant full test locally if you have the required inputs. Use `--experimental` for changed builds. Never attach firmware images.
4. Send a pull request using the [checklist](.github/PULL_REQUEST_TEMPLATE.md). Record the tools, target, memory impact and test limitations. For UI changes update both language guides and relevant screenshots.
5. The maintainer reviews device-specific code, compatibility, evidence and attribution before merging. Link duplicate reviews across mirrors and preserve the original author when carrying a change across.

## Branches and releases

TX, RX, the emulator and the manuals share one permanent branch, `main`. A release tag such as [`tx012-rx003`](https://github.com/tlk888/fnirsi-lpm-10a-aap-custom-firmware/releases/tag/tx012-rx003) pins the exact pair, including the version of an unchanged device. Use the tag to reproduce a release.

Create one short-lived branch per task, for example `feat/poe-cursors`, `fix/tx-key-sound` or `docs/rx-label`. Keep both ends of a protocol change in the same pull request. Target `main` and update your branch if the base changes. Resolve review threads and wait for the `emulator` check to pass. The maintainer squash-merges the PR. GitHub then removes the merged branch in this repository.

## Contributions and attribution

Contribute only work you are authorized to submit under [Apache-2.0](LICENSE). By intentionally submitting a contribution for inclusion, you offer it on those terms in accordance with section 5, unless explicitly stated otherwise or a separate agreement applies. Other terms must be discussed before merge. You retain your copyright. No copyright assignment or separate CLA is requested. Respect any separate notices. Do not copy manufacturer code, disassembly dumps, proprietary assets or confidential work into a PR.

Never send personal data in a public issue. See [security reporting](SECURITY.md).
