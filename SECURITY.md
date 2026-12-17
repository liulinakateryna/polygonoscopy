# Security

## Reporting

Private vulnerability reporting is enabled on this repository. Use
"Report a vulnerability" under the Security tab on GitHub:
<https://github.com/liulinakateryna/polygonoscopy/security/advisories/new>.

If that channel is unavailable to you, email kateryna.liulina@nure.ua with
`polygonoscopy security` in the subject line.

Do not open a public issue for a security report.

## What to expect

This is a one-person research repository, not a product. There is no security
team, no on-call rota and no service-level commitment. One person reads the
reports. Expect an acknowledgement within days, not hours, and a fix on the
same timescale as any other change here.

## The urgent class: input data or model weights in the repository

One class of report is urgent: input data or a model weight in this
repository. Such a report starts an incident. Input data means a dataset image,
a dataset annotation file or a file of the annotation pipeline output. The rule
applies to any commit, branch, tag, release, issue or attachment. The
repository keeps only the checksums of these files (`manifests/`).

For that class:

- report it immediately through either channel above;
- name the path and the commit, and do not attach the file to the report;
- expect the file to be removed from `HEAD` at once and a request to GitHub
  support to purge caches and forks.

**Complete removal cannot be guaranteed, and this file does not promise it.**
The repository is public: anyone can clone, fork or crawl a push before the
owner sees a leak. After a `cite/` tag, the history behind it is never
rewritten. A clone, a fork, GitHub's caches and any archive that has taken a
copy, Zenodo included, are outside the control of this repository. A commit
that carried such a file stays in the history.

Prevention is therefore the only control that works. That is why the
prohibition is absolute rather than conditional, and why `README.md` and this
file state it.

## Scope

There is no service, no server, no account and no credential in this
repository. Input data and model weights are mounted read-only from outside the
tree. A vulnerability in a dependency gets the same treatment as any other
change, unless it touches the data rule above.
