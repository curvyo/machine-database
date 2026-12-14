# Contributing

Thank you for adding a machine or fixing a value. The steps are in the [README](README.md#add-a-machine);
the entry format and the source rules are in [SCHEMA.md](SCHEMA.md). This page covers the terms.

## Your contribution is public domain

This database is dedicated to the public domain under [CC0 1.0 Universal](LICENSE), and so is every
contribution. By opening a pull request you agree that your contribution is released under CC0 1.0: you
waive all copyright and related rights in it (including the EU database right), as far as the law allows.
Where a waiver is not possible, CC0's fallback licence gives everyone an unconditional, irrevocable
permission to use it.

No contributor licence agreement or copyright assignment is needed: CC0 gives everyone, us included,
everything an assignment would, and it is the same for every user. (In some countries, Germany among them,
copyright cannot be assigned at all; CC0 works there too.)

## Sign off every commit

Every commit carries a `Signed-off-by` line with your name and the e-mail of the commit's author:

```text
Signed-off-by: Your Name <you@example.com>
```

`git commit -s` adds it. With it you certify the Developer Certificate of Origin 1.1 below: that you have
the right to submit the contribution under this project's licence, CC0 1.0. CI checks the line on every
pull request. If you forgot it:

```sh
git rebase --signoff origin/main
git push --force-with-lease
```

## Sources, not copies

Values are facts taken from vendor documents, each with its source. Don't copy machine lists from other
programs' installed files, and never add manuals, LightBurn profiles or other vendor files to the
repository. Link to them instead. Values from other open projects may help you find a source, but they
are never the source.

## Developer Certificate of Origin 1.1

```text
Developer Certificate of Origin
Version 1.1

Copyright (C) 2004, 2006 The Linux Foundation and its contributors.

Everyone is permitted to copy and distribute verbatim copies of this
license document, but changing it is not allowed.


Developer's Certificate of Origin 1.1

By making a contribution to this project, I certify that:

(a) The contribution was created in whole or in part by me and I
    have the right to submit it under the open source license
    indicated in the file; or

(b) The contribution is based upon previous work that, to the best
    of my knowledge, is covered under an appropriate open source
    license and I have the right under that license to submit that
    work with modifications, whether created in whole or in part
    by me, under the same open source license (unless I am
    permitted to submit under a different license), as indicated
    in the file; or

(c) The contribution was provided directly to me by some other
    person who certified (a), (b) or (c) and I have not modified
    it.

(d) I understand and agree that this project and the contribution
    are public and that a record of the contribution (including all
    personal information I submit with it, including my sign-off) is
    maintained indefinitely and may be redistributed consistent with
    this project or the open source license(s) involved.
```
