# Questions
If you are having problems using the APIs or have a question about IBM Cloud services,
please ask a question at
[Stack Overflow](http://stackoverflow.com/questions/ask?tags=ibm-cloud).

# Issues
If you encounter an issue with the project, you are welcome to submit a
[bug report](https://github.com/IBM/cloudant-python-sdk/issues).
Before that, please search for similar issues. It's possible that someone has already reported the problem.

# PRs
We ask that an **issue is always opened prior to a PR** to give us the
opportunity to discuss the best place for the change before investing
your effort on a patch that we may not be able to accept.

The code in the repository is partly generated from the Cloudant OpenAPI
specification. This means PRs to code, tests and sometimes even markdown
are often inappropriate and we may need to make changes to the specification
instead. Please, first [look at the list of files](.github/CODEOWNERS) that
_should not_ be modified.

Before submitting your pull request, please ensure you've reviewed and adhere to our [AI policy](AI_CODE_POLICY.md).

# CI/CD
All builds run in GitHub Actions:

* `test` runs pylint, the test suite on all supported Python versions and a
  packaging check on every push to `main` and every pull request.
* `docs` builds the Sphinx documentation on pull requests.
* `codeql`, `dependency-review` and `sonarqube` provide the code and dependency scans.
* `release` is a manually triggered workflow that bumps the version on `main` and pushes a `v` prefixed tag.
* `publish` runs for those tags: it builds the distributions, publishes them to
  PyPI using [trusted publishing](https://docs.pypi.org/trusted-publishers/),
  creates the GitHub release and publishes the pydoc to `gh-pages`.

# General Information
For general guidance on contributing to this project, please see the
[general guidance for contributing](https://github.com/IBM/ibm-cloud-sdk-common/blob/main/CONTRIBUTING_python.md).
